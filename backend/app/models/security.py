import uuid
import enum
from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey, func, Text, Boolean, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class OwaspCategory(str, enum.Enum):
    A01_BROKEN_ACCESS_CONTROL = "A01_broken_access_control"
    A02_CRYPTO_FAILURES = "A02_cryptographic_failures"
    A03_INJECTION = "A03_injection"
    A04_INSECURE_DESIGN = "A04_insecure_design"
    A05_SECURITY_MISCONFIG = "A05_security_misconfiguration"
    A06_VULNERABLE_COMPONENTS = "A06_vulnerable_outdated_components"
    A07_AUTH_FAILURES = "A07_identification_auth_failures"
    A08_DATA_INTEGRITY = "A08_software_data_integrity_failures"
    A09_LOGGING_FAILURES = "A09_security_logging_failures"
    A10_SSRF = "A10_ssrf"


class SecurityChecklistItem(Base):
    __tablename__ = "security_checklist_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    category: Mapped[str] = mapped_column(String(100), nullable=False)  # OwaspCategory value
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project: Mapped["Project"] = relationship(back_populates="checklist_items")


class VulnerabilitySeverity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class VulnerabilityStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    MITIGATED = "mitigated"
    ACCEPTED_RISK = "accepted_risk"
    CLOSED = "closed"


class Vulnerability(Base):
    __tablename__ = "vulnerabilities"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    cve_id: Mapped[str] = mapped_column(String(50), nullable=True)
    severity: Mapped[str] = mapped_column(String(50), default=VulnerabilitySeverity.MEDIUM.value)
    cvss_score: Mapped[float] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default=VulnerabilityStatus.OPEN.value)
    affected_component: Mapped[str] = mapped_column(String(500), default="")
    remediation: Mapped[str] = mapped_column(Text, default="")
    discovered_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    assigned_to: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    resolved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    project: Mapped["Project"] = relationship(back_populates="vulnerabilities")


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    likelihood: Mapped[int] = mapped_column(default=1)  # 1-5
    impact: Mapped[int] = mapped_column(default=1)  # 1-5
    risk_score: Mapped[int] = mapped_column(default=1)  # likelihood * impact
    mitigation_plan: Mapped[str] = mapped_column(Text, default="")
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
