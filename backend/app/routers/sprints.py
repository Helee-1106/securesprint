import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import require_workspace_role
from app.models.workspace import WorkspaceRole
from app.models.project import Project
from app.models.sprint import Sprint
from app.schemas.sprint import SprintCreate, SprintOut, SprintStatusUpdate
from app.services.audit_service import log_action

router = APIRouter(prefix="/workspaces/{workspace_id}/projects/{project_id}/sprints", tags=["sprints"])


def _get_project_or_404(db: Session, workspace_id: str, project_id: str) -> Project:
    project = db.query(Project).filter(Project.id == uuid.UUID(project_id), Project.workspace_id == uuid.UUID(workspace_id)).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


@router.post("", response_model=SprintOut, status_code=status.HTTP_201_CREATED)
def create_sprint(
    workspace_id: str, project_id: str, payload: SprintCreate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    _get_project_or_404(db, workspace_id, project_id)
    sprint = Sprint(project_id=uuid.UUID(project_id), name=payload.name, goal=payload.goal,
                     start_date=payload.start_date, end_date=payload.end_date)
    db.add(sprint)
    db.commit()
    db.refresh(sprint)
    log_action(db, "sprint.created", "sprint", str(sprint.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None)
    return sprint


@router.get("", response_model=list[SprintOut])
def list_sprints(
    workspace_id: str, project_id: str,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    _get_project_or_404(db, workspace_id, project_id)
    return db.query(Sprint).filter(Sprint.project_id == uuid.UUID(project_id)).all()


@router.patch("/{sprint_id}/status", response_model=SprintOut)
def update_sprint_status(
    workspace_id: str, project_id: str, sprint_id: str, payload: SprintStatusUpdate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    sprint = db.query(Sprint).filter(Sprint.id == uuid.UUID(sprint_id), Sprint.project_id == uuid.UUID(project_id)).first()
    if not sprint:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")
    sprint.status = payload.status
    db.commit()
    db.refresh(sprint)
    log_action(db, "sprint.status_updated", "sprint", str(sprint.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None,
               metadata={"status": payload.status})
    return sprint
