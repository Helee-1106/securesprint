import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import require_workspace_role
from app.models.workspace import WorkspaceRole
from app.models.task import Task
from app.schemas.ai import (
    TaskBreakdownRequest, TaskBreakdownResponse, GeneratedSubtask,
    SprintPlanRequest, SprintPlanResponse,
    SecurityRecommendationRequest, SecurityRecommendationResponse,
)
from app.services import ai_service
from app.services.audit_service import log_action

router = APIRouter(prefix="/workspaces/{workspace_id}/ai", tags=["ai"])


@router.post("/task-breakdown", response_model=TaskBreakdownResponse)
def task_breakdown(
    workspace_id: str, payload: TaskBreakdownRequest, request=None,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    raw = ai_service.generate_task_breakdown(payload.feature_description)
    subtasks = [GeneratedSubtask(**s) for s in raw]
    log_action(db, "ai.task_breakdown_generated", "project", payload.project_id, actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id))
    return TaskBreakdownResponse(subtasks=subtasks)


@router.post("/sprint-plan", response_model=SprintPlanResponse)
def sprint_plan(
    workspace_id: str, payload: SprintPlanRequest,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    backlog_tasks = db.query(Task).filter(
        Task.project_id == uuid.UUID(payload.project_id), Task.status == "backlog"
    ).all()
    task_dicts = [{"id": str(t.id), "priority": t.priority, "story_points": t.story_points} for t in backlog_tasks]
    result = ai_service.suggest_sprint_plan(task_dicts, payload.team_capacity_points)
    log_action(db, "ai.sprint_plan_generated", "project", payload.project_id, actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id))
    return SprintPlanResponse(**result)


@router.post("/security-recommendations", response_model=SecurityRecommendationResponse)
def security_recommendations(
    workspace_id: str, payload: SecurityRecommendationRequest,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    result = ai_service.recommend_security_practices(payload.context)
    log_action(db, "ai.security_recommendation_generated", "project", payload.project_id, actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id))
    return SecurityRecommendationResponse(**result)
