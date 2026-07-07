from datetime import datetime
from pydantic import BaseModel, Field


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = ""


class WorkspaceOut(BaseModel):
    id: str
    name: str
    slug: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True


class MemberInvite(BaseModel):
    email: str
    role: str = "member"


class MemberOut(BaseModel):
    id: str
    user_id: str
    role: str
    email: str | None = None
    full_name: str | None = None

    class Config:
        from_attributes = True


class MemberRoleUpdate(BaseModel):
    role: str
