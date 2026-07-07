from datetime import datetime
from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str = ""
    sprint_id: str | None = None
    priority: str = "medium"
    task_type: str = "feature"
    story_points: int | None = None
    assignee_id: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    sprint_id: str | None = None
    priority: str | None = None
    task_type: str | None = None
    story_points: int | None = None
    assignee_id: str | None = None


class TaskStatusMove(BaseModel):
    status: str
    position: int = 0


class TaskOut(BaseModel):
    id: str
    project_id: str
    sprint_id: str | None
    code: str
    title: str
    description: str
    status: str
    priority: str
    task_type: str
    story_points: int | None
    assignee_id: str | None
    reporter_id: str | None
    position: int
    ai_generated: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    body: str = Field(min_length=1)


class CommentOut(BaseModel):
    id: str
    task_id: str
    author_id: str | None
    body: str
    created_at: datetime

    class Config:
        from_attributes = True
