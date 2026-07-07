import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import require_workspace_role
from app.models.workspace import WorkspaceRole
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectOut
from app.services.audit_service import log_action

router = APIRouter(prefix="/workspaces/{workspace_id}/projects", tags=["projects"])


@router.post("", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    workspace_id: str,
    payload: ProjectCreate,
    request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.ADMIN.value)),
):
    project = Project(
        workspace_id=uuid.UUID(workspace_id),
        name=payload.name,
        key=payload.key.upper(),
        description=payload.description,
        start_date=payload.start_date,
        target_date=payload.target_date,
    )
    db.add(project)
    db.commit()
    db.refresh(project)

    log_action(db, "project.created", "project", str(project.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None)
    return project


@router.get("", response_model=list[ProjectOut])
def list_projects(
    workspace_id: str,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    return db.query(Project).filter(Project.workspace_id == uuid.UUID(workspace_id)).all()


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    workspace_id: str,
    project_id: str,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    project = db.query(Project).filter(Project.id == uuid.UUID(project_id), Project.workspace_id == uuid.UUID(workspace_id)).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project
