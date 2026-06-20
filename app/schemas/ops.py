from datetime import date
from pydantic import BaseModel

from app.models import Severity
from app.schemas.common import Timestamped


class PredictionRead(Timestamped):
    id: int
    device_id: int
    failure_probability: float
    risk_score: float
    predicted_failure_date: date | None
    confidence_score: float
    model_version: str


class PredictionCreate(BaseModel):
    device_id: int


class AlertCreate(BaseModel):
    device_id: int | None = None
    title: str
    description: str
    severity: Severity
    status: str = "open"


class AlertUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    severity: Severity | None = None
    status: str | None = None
    escalation_level: int | None = None


class AlertRead(AlertCreate, Timestamped):
    id: int
    escalation_level: int


class MaintenanceCreate(BaseModel):
    device_id: int
    recommended_action: str
    priority: Severity = Severity.medium
    due_date: date | None = None
    status: str = "recommended"


class MaintenanceUpdate(BaseModel):
    recommended_action: str | None = None
    priority: Severity | None = None
    due_date: date | None = None
    status: str | None = None


class MaintenanceRead(MaintenanceCreate, Timestamped):
    id: int


class NotificationCreate(BaseModel):
    user_id: int | None = None
    title: str
    message: str
    channel: str = "in_app"


class NotificationRead(NotificationCreate, Timestamped):
    id: int
    is_read: bool


class RootCauseRead(BaseModel):
    device_id: int
    root_cause: str
    confidence: float
    contributing_factors: list[str]


class InsightRead(Timestamped):
    id: int
    device_id: int | None
    ai_explanation: str
    recommendations: str
    risk_factors: str
    confidence_score: float
