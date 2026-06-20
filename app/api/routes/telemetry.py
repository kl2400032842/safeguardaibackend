from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models import User
from app.schemas import TelemetryCreate, TelemetryRead
from app.services.ops_service import create_telemetry, telemetry_for_device
from app.websocket.manager import manager

router = APIRouter(prefix="/telemetry", tags=["Telemetry"])


@router.post("", response_model=TelemetryRead)
async def ingest(payload: TelemetryCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    item = create_telemetry(db, payload)
    await manager.broadcast("risk_score_updated", {"device_id": payload.device_id, "temperature_c": payload.temperature_c, "fan_rpm": payload.fan_rpm})
    return item


@router.get("/history/{device_id}", response_model=list[TelemetryRead])
def history(device_id: int, limit: int = 200, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return telemetry_for_device(db, device_id, limit)


@router.get("/{device_id}", response_model=list[TelemetryRead])
def latest(device_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return telemetry_for_device(db, device_id, limit=1)
