from datetime import date, datetime
from pydantic import BaseModel, Field


class SprintCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    goal: str = ""
    start_date: date | None = None
    end_date: date | None = None


class SprintOut(BaseModel):
    id: str
    project_id: str
    name: str
    goal: str
    status: str
    start_date: date | None
    end_date: date | None
    created_at: datetime

    class Config:
        from_attributes = True


class SprintStatusUpdate(BaseModel):
    status: str
