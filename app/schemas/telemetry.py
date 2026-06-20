from datetime import datetime
from pydantic import BaseModel

from app.schemas.common import Timestamped


class TelemetryCreate(BaseModel):
    device_id: int
    timestamp: datetime | None = None
    smart_reallocated_sectors: float = 0
    smart_pending_sectors: float = 0
    smart_uncorrectable_errors: float = 0
    temperature_c: float = 0
    voltage_v: float = 0
    fan_rpm: float = 0
    power_watts: float = 0
    vibration_mm_s: float = 0


class TelemetryRead(TelemetryCreate, Timestamped):
    id: int
    timestamp: datetime
