from datetime import date
from pydantic import BaseModel, Field

from app.models import DeviceStatus
from app.schemas.common import Timestamped


class DeviceBase(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    vendor: str
    model: str
    serial_number: str
    device_type: str
    deployment_date: date | None = None
    status: DeviceStatus = DeviceStatus.healthy


class DeviceCreate(DeviceBase):
    pass


class DeviceUpdate(BaseModel):
    name: str | None = None
    vendor: str | None = None
    model: str | None = None
    serial_number: str | None = None
    device_type: str | None = None
    deployment_date: date | None = None
    status: DeviceStatus | None = None


class DeviceRead(DeviceBase, Timestamped):
    id: int
