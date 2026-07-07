from datetime import datetime
from pydantic import BaseModel, Field


class ChecklistItemCreate(BaseModel):
    category: str
    title: str
    description: str = ""


class ChecklistItemOut(BaseModel):
    id: str
    project_id: str
    category: str
    title: str
    description: str
    is_completed: bool
    completed_by: str | None
    completed_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True


class VulnerabilityCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str = ""
    cve_id: str | None = None
    severity: str = "medium"
    cvss_score: float | None = None
    affected_component: str = ""
    remediation: str = ""
    assigned_to: str | None = None


class VulnerabilityUpdate(BaseModel):
    status: str | None = None
    severity: str | None = None
    remediation: str | None = None
    assigned_to: str | None = None


class VulnerabilityOut(BaseModel):
    id: str
    project_id: str
    title: str
    description: str
    cve_id: str | None
    severity: str
    cvss_score: float | None
    status: str
    affected_component: str
    remediation: str
    discovered_by: str | None
    assigned_to: str | None
    created_at: datetime
    resolved_at: datetime | None

    class Config:
        from_attributes = True


class RiskAssessmentCreate(BaseModel):
    title: str
    likelihood: int = Field(ge=1, le=5)
    impact: int = Field(ge=1, le=5)
    mitigation_plan: str = ""
    owner_id: str | None = None


class RiskAssessmentOut(BaseModel):
    id: str
    project_id: str
    title: str
    likelihood: int
    impact: int
    risk_score: int
    mitigation_plan: str
    owner_id: str | None
    created_at: datetime

    class Config:
        from_attributes = True
