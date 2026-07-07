from datetime import datetime
from pydantic import BaseModel


class AuditLogOut(BaseModel):
    id: str
    workspace_id: str | None
    actor_id: str | None
    action: str
    entity_type: str
    entity_id: str | None
    ip_address: str | None
    created_at: datetime

    class Config:
        from_attributes = True
