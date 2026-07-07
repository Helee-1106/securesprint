import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.session import get_db
from app.core.deps import require_workspace_role
from app.models.workspace import WorkspaceRole
from app.models.project import Project
from app.models.task import Task, TaskComment
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatusMove, TaskOut, CommentCreate, CommentOut
from app.services.audit_service import log_action

router = APIRouter(prefix="/workspaces/{workspace_id}/projects/{project_id}/tasks", tags=["tasks"])


def _next_code(db: Session, project: Project) -> str:
    count = db.query(func.count(Task.id)).filter(Task.project_id == project.id).scalar() or 0
    return f"{project.key}-{count + 1}"


def _get_project_or_404(db: Session, workspace_id: str, project_id: str) -> Project:
    project = db.query(Project).filter(Project.id == uuid.UUID(project_id), Project.workspace_id == uuid.UUID(workspace_id)).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    workspace_id: str, project_id: str, payload: TaskCreate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    project = _get_project_or_404(db, workspace_id, project_id)
    task = Task(
        project_id=project.id,
        sprint_id=uuid.UUID(payload.sprint_id) if payload.sprint_id else None,
        code=_next_code(db, project),
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        task_type=payload.task_type,
        story_points=payload.story_points,
        assignee_id=uuid.UUID(payload.assignee_id) if payload.assignee_id else None,
        reporter_id=membership.user_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    log_action(db, "task.created", "task", str(task.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None)
    return task


@router.get("", response_model=list[TaskOut])
def list_tasks(
    workspace_id: str, project_id: str, sprint_id: str | None = None, status_filter: str | None = None,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    _get_project_or_404(db, workspace_id, project_id)
    q = db.query(Task).filter(Task.project_id == uuid.UUID(project_id))
    if sprint_id:
        q = q.filter(Task.sprint_id == uuid.UUID(sprint_id))
    if status_filter:
        q = q.filter(Task.status == status_filter)
    return q.order_by(Task.position).all()


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    workspace_id: str, project_id: str, task_id: str, payload: TaskUpdate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    task = db.query(Task).filter(Task.id == uuid.UUID(task_id), Task.project_id == uuid.UUID(project_id)).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        if field in ("sprint_id", "assignee_id") and value is not None:
            value = uuid.UUID(value)
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    log_action(db, "task.updated", "task", str(task.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None)
    return task


@router.patch("/{task_id}/move", response_model=TaskOut)
def move_task(
    workspace_id: str, project_id: str, task_id: str, payload: TaskStatusMove, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    """Drag-and-drop kanban move: updates column (status) and position within column."""
    task = db.query(Task).filter(Task.id == uuid.UUID(task_id), Task.project_id == uuid.UUID(project_id)).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    old_status = task.status
    task.status = payload.status
    task.position = payload.position
    db.commit()
    db.refresh(task)
    log_action(db, "task.moved", "task", str(task.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None,
               metadata={"from": old_status, "to": payload.status})
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    workspace_id: str, project_id: str, task_id: str, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.ADMIN.value)),
):
    task = db.query(Task).filter(Task.id == uuid.UUID(task_id), Task.project_id == uuid.UUID(project_id)).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    db.delete(task)
    db.commit()
    log_action(db, "task.deleted", "task", task_id, actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None)


@router.post("/{task_id}/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
def add_comment(
    workspace_id: str, project_id: str, task_id: str, payload: CommentCreate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    task = db.query(Task).filter(Task.id == uuid.UUID(task_id), Task.project_id == uuid.UUID(project_id)).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    comment = TaskComment(task_id=task.id, author_id=membership.user_id, body=payload.body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.get("/{task_id}/comments", response_model=list[CommentOut])
def list_comments(
    workspace_id: str, project_id: str, task_id: str,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    return db.query(TaskComment).filter(TaskComment.task_id == uuid.UUID(task_id)).order_by(TaskComment.created_at).all()
