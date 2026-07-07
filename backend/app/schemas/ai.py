from pydantic import BaseModel


class TaskBreakdownRequest(BaseModel):
    feature_description: str
    project_id: str


class GeneratedSubtask(BaseModel):
    title: str
    description: str
    task_type: str = "feature"
    estimated_points: int | None = None


class TaskBreakdownResponse(BaseModel):
    subtasks: list[GeneratedSubtask]


class SprintPlanRequest(BaseModel):
    project_id: str
    sprint_length_days: int = 14
    team_capacity_points: int = 20


class SprintPlanResponse(BaseModel):
    recommended_tasks: list[str]  # task ids
    rationale: str
    total_points: int


class SecurityRecommendationRequest(BaseModel):
    project_id: str
    context: str  # e.g. "adding user file upload feature"


class SecurityRecommendationResponse(BaseModel):
    recommendations: list[str]
    relevant_owasp_categories: list[str]
