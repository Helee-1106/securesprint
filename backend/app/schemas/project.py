from datetime import date, datetime
from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    key: str = Field(min_length=2, max_length=10)
    description: str = ""
    start_date: date | None = None
    target_date: date | None = None


class ProjectOut(BaseModel):
    id: str
    workspace_id: str
    name: str
    key: str
    description: str
    status: str
    start_date: date | None
    target_date: date | None
    created_at: datetime

    class Config:
        from_attributes = True
