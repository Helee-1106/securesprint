import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.deps import require_workspace_role
from app.models.workspace import WorkspaceRole
from app.models.security import SecurityChecklistItem, Vulnerability, RiskAssessment
from app.schemas.security import (
    ChecklistItemCreate, ChecklistItemOut,
    VulnerabilityCreate, VulnerabilityUpdate, VulnerabilityOut,
    RiskAssessmentCreate, RiskAssessmentOut,
)
from app.services.audit_service import log_action

router = APIRouter(prefix="/workspaces/{workspace_id}/projects/{project_id}/security", tags=["security"])


# ---- OWASP Checklist ----

@router.post("/checklist", response_model=ChecklistItemOut, status_code=status.HTTP_201_CREATED)
def create_checklist_item(
    workspace_id: str, project_id: str, payload: ChecklistItemCreate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.SECURITY_LEAD.value)),
):
    item = SecurityChecklistItem(project_id=uuid.UUID(project_id), category=payload.category,
                                  title=payload.title, description=payload.description)
    db.add(item)
    db.commit()
    db.refresh(item)
    log_action(db, "security_checklist.created", "checklist_item", str(item.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None)
    return item


@router.get("/checklist", response_model=list[ChecklistItemOut])
def list_checklist(
    workspace_id: str, project_id: str,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    return db.query(SecurityChecklistItem).filter(SecurityChecklistItem.project_id == uuid.UUID(project_id)).all()


@router.patch("/checklist/{item_id}/complete", response_model=ChecklistItemOut)
def complete_checklist_item(
    workspace_id: str, project_id: str, item_id: str, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    item = db.query(SecurityChecklistItem).filter(SecurityChecklistItem.id == uuid.UUID(item_id)).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checklist item not found")
    item.is_completed = True
    item.completed_by = membership.user_id
    item.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(item)
    log_action(db, "security_checklist.completed", "checklist_item", str(item.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None)
    return item


# ---- Vulnerabilities ----

@router.post("/vulnerabilities", response_model=VulnerabilityOut, status_code=status.HTTP_201_CREATED)
def create_vulnerability(
    workspace_id: str, project_id: str, payload: VulnerabilityCreate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.MEMBER.value)),
):
    vuln = Vulnerability(
        project_id=uuid.UUID(project_id), title=payload.title, description=payload.description,
        cve_id=payload.cve_id, severity=payload.severity, cvss_score=payload.cvss_score,
        affected_component=payload.affected_component, remediation=payload.remediation,
        discovered_by=membership.user_id,
        assigned_to=uuid.UUID(payload.assigned_to) if payload.assigned_to else None,
    )
    db.add(vuln)
    db.commit()
    db.refresh(vuln)
    log_action(db, "vulnerability.reported", "vulnerability", str(vuln.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None,
               metadata={"severity": payload.severity})
    return vuln


@router.get("/vulnerabilities", response_model=list[VulnerabilityOut])
def list_vulnerabilities(
    workspace_id: str, project_id: str, severity: str | None = None, status_filter: str | None = None,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    q = db.query(Vulnerability).filter(Vulnerability.project_id == uuid.UUID(project_id))
    if severity:
        q = q.filter(Vulnerability.severity == severity)
    if status_filter:
        q = q.filter(Vulnerability.status == status_filter)
    return q.order_by(Vulnerability.created_at.desc()).all()


@router.patch("/vulnerabilities/{vuln_id}", response_model=VulnerabilityOut)
def update_vulnerability(
    workspace_id: str, project_id: str, vuln_id: str, payload: VulnerabilityUpdate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.SECURITY_LEAD.value)),
):
    vuln = db.query(Vulnerability).filter(Vulnerability.id == uuid.UUID(vuln_id)).first()
    if not vuln:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vulnerability not found")

    data = payload.model_dump(exclude_unset=True)
    if "assigned_to" in data and data["assigned_to"]:
        data["assigned_to"] = uuid.UUID(data["assigned_to"])
    for field, value in data.items():
        setattr(vuln, field, value)
    if data.get("status") in ("mitigated", "closed"):
        vuln.resolved_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(vuln)
    log_action(db, "vulnerability.updated", "vulnerability", str(vuln.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None, metadata=data)
    return vuln


# ---- Risk Assessments ----

@router.post("/risks", response_model=RiskAssessmentOut, status_code=status.HTTP_201_CREATED)
def create_risk(
    workspace_id: str, project_id: str, payload: RiskAssessmentCreate, request: Request,
    db: Session = Depends(get_db),
    membership=Depends(require_workspace_role(WorkspaceRole.SECURITY_LEAD.value)),
):
    risk = RiskAssessment(
        project_id=uuid.UUID(project_id), title=payload.title, likelihood=payload.likelihood,
        impact=payload.impact, risk_score=payload.likelihood * payload.impact,
        mitigation_plan=payload.mitigation_plan,
        owner_id=uuid.UUID(payload.owner_id) if payload.owner_id else None,
    )
    db.add(risk)
    db.commit()
    db.refresh(risk)
    log_action(db, "risk.created", "risk_assessment", str(risk.id), actor_id=membership.user_id,
               workspace_id=uuid.UUID(workspace_id), ip_address=request.client.host if request.client else None)
    return risk


@router.get("/risks", response_model=list[RiskAssessmentOut])
def list_risks(
    workspace_id: str, project_id: str,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    return db.query(RiskAssessment).filter(RiskAssessment.project_id == uuid.UUID(project_id)).order_by(RiskAssessment.risk_score.desc()).all()


# ---- Dashboard summary ----

@router.get("/dashboard")
def security_dashboard(
    workspace_id: str, project_id: str,
    db: Session = Depends(get_db),
    _membership=Depends(require_workspace_role(WorkspaceRole.VIEWER.value)),
):
    pid = uuid.UUID(project_id)
    vulns = db.query(Vulnerability).filter(Vulnerability.project_id == pid).all()
    checklist = db.query(SecurityChecklistItem).filter(SecurityChecklistItem.project_id == pid).all()
    risks = db.query(RiskAssessment).filter(RiskAssessment.project_id == pid).all()

    severity_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
    open_count = 0
    for v in vulns:
        severity_counts[v.severity] = severity_counts.get(v.severity, 0) + 1
        if v.status not in ("mitigated", "closed"):
            open_count += 1

    checklist_done = sum(1 for c in checklist if c.is_completed)
    checklist_total = len(checklist)

    return {
        "vulnerability_severity_counts": severity_counts,
        "open_vulnerabilities": open_count,
        "total_vulnerabilities": len(vulns),
        "checklist_progress": {"completed": checklist_done, "total": checklist_total,
                                "percent": round((checklist_done / checklist_total * 100) if checklist_total else 0, 1)},
        "top_risks": sorted(
            [{"id": str(r.id), "title": r.title, "risk_score": r.risk_score} for r in risks],
            key=lambda x: -x["risk_score"],
        )[:5],
    }
