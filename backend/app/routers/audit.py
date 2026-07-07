import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import require_workspace_role
from app.models.workspace import WorkspaceRole
from app.models.audit import AuditLog
from app.schemas.audit import AuditLogOut

router = APIRouter(prefix="/workspaces/{workspace_id}/audit-logs", tags=["audit"])


@router.get("", response_model=list[AuditLogOut])
def list_audit_logs(
    workspace_id: str, limit: int = 100, action: str | None = None,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.ADMIN.value)),
):
    q = db.query(AuditLog).filter(AuditLog.workspace_id == uuid.UUID(workspace_id))
    if action:
        q = q.filter(AuditLog.action == action)
    return q.order_by(AuditLog.created_at.desc()).limit(min(limit, 500)).all()
