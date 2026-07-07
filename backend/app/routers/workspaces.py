import re
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import get_current_user, require_workspace_role
from app.models.user import User
from app.models.workspace import Workspace, WorkspaceMember, WorkspaceRole
from app.schemas.workspace import WorkspaceCreate, WorkspaceOut, MemberInvite, MemberOut, MemberRoleUpdate
from app.services.audit_service import log_action

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


def _slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return f"{base}-{uuid.uuid4().hex[:6]}"


@router.post("", response_model=WorkspaceOut, status_code=status.HTTP_201_CREATED)
def create_workspace(payload: WorkspaceCreate, request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ws = Workspace(name=payload.name, slug=_slugify(payload.name), description=payload.description)
    db.add(ws)
    db.flush()

    owner_membership = WorkspaceMember(workspace_id=ws.id, user_id=current_user.id, role=WorkspaceRole.OWNER.value)
    db.add(owner_membership)
    db.commit()
    db.refresh(ws)

    log_action(db, "workspace.created", "workspace", str(ws.id), actor_id=current_user.id, workspace_id=ws.id,
               ip_address=request.client.host if request.client else None)
    return WorkspaceOut(id=str(ws.id), name=ws.name, slug=ws.slug, description=ws.description, created_at=ws.created_at)


@router.get("", response_model=list[WorkspaceOut])
def list_my_workspaces(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    memberships = db.query(WorkspaceMember).filter(WorkspaceMember.user_id == current_user.id).all()
    ws_ids = [m.workspace_id for m in memberships]
    workspaces = db.query(Workspace).filter(Workspace.id.in_(ws_ids)).all()
    return [WorkspaceOut(id=str(w.id), name=w.name, slug=w.slug, description=w.description, created_at=w.created_at) for w in workspaces]


@router.post("/{workspace_id}/members", response_model=MemberOut, status_code=status.HTTP_201_CREATED)
def invite_member(
    workspace_id: str,
    payload: MemberInvite,
    request: Request,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.ADMIN.value)),
):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User with that email not found")

    existing = db.query(WorkspaceMember).filter(
        WorkspaceMember.workspace_id == uuid.UUID(workspace_id), WorkspaceMember.user_id == user.id
    ).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already a member")

    member = WorkspaceMember(workspace_id=uuid.UUID(workspace_id), user_id=user.id, role=payload.role)
    db.add(member)
    db.commit()
    db.refresh(member)

    log_action(db, "workspace.member_invited", "workspace_member", str(member.id),
               actor_id=_membership.user_id, workspace_id=uuid.UUID(workspace_id),
               ip_address=request.client.host if request.client else None, metadata={"invited_email": payload.email, "role": payload.role})
    return MemberOut(id=str(member.id), user_id=str(user.id), role=member.role, email=user.email, full_name=user.full_name)


@router.get("/{workspace_id}/members", response_model=list[MemberOut])
def list_members(
    workspace_id: str,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    members = db.query(WorkspaceMember).filter(WorkspaceMember.workspace_id == uuid.UUID(workspace_id)).all()
    result = []
    for m in members:
        u = db.query(User).filter(User.id == m.user_id).first()
        result.append(MemberOut(id=str(m.id), user_id=str(m.user_id), role=m.role, email=u.email if u else None, full_name=u.full_name if u else None))
    return result


@router.patch("/{workspace_id}/members/{member_id}", response_model=MemberOut)
def update_member_role(
    workspace_id: str,
    member_id: str,
    payload: MemberRoleUpdate,
    request: Request,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.ADMIN.value)),
):
    member = db.query(WorkspaceMember).filter(
        WorkspaceMember.id == uuid.UUID(member_id), WorkspaceMember.workspace_id == uuid.UUID(workspace_id)
    ).first()
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")

    member.role = payload.role
    db.commit()
    db.refresh(member)

    log_action(db, "workspace.member_role_updated", "workspace_member", str(member.id),
               actor_id=_membership.user_id, workspace_id=uuid.UUID(workspace_id),
               ip_address=request.client.host if request.client else None, metadata={"new_role": payload.role})

    u = db.query(User).filter(User.id == member.user_id).first()
    return MemberOut(id=str(member.id), user_id=str(member.user_id), role=member.role, email=u.email if u else None, full_name=u.full_name if u else None)
