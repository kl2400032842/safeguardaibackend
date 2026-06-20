from datetime import date, datetime, timedelta, timezone

import httpx
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Alert, Device, Insight, Maintenance, Notification, Prediction, Severity, Telemetry
from app.schemas import AlertCreate, AlertUpdate, MaintenanceCreate, MaintenanceUpdate, NotificationCreate, TelemetryCreate


def create_telemetry(db: Session, payload: TelemetryCreate) -> Telemetry:
    if not db.get(Device, payload.device_id):
        raise HTTPException(status_code=404, detail="Device not found")
    data = payload.model_dump()
    data["timestamp"] = data["timestamp"] or datetime.now(timezone.utc)
    telemetry = Telemetry(**data)
    db.add(telemetry)
    db.commit()
    db.refresh(telemetry)
    return telemetry


def telemetry_for_device(db: Session, device_id: int, limit: int = 200) -> list[Telemetry]:
    return db.query(Telemetry).filter(Telemetry.device_id == device_id).order_by(Telemetry.timestamp.desc()).limit(limit).all()


async def generate_prediction(db: Session, device_id: int) -> Prediction:
    device = db.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    latest = db.query(Telemetry).filter(Telemetry.device_id == device_id).order_by(Telemetry.timestamp.desc()).first()
    payload = {"device_id": str(device_id), "device_type": device.device_type}
    if latest:
        payload.update(
            {
                "smart_reallocated_sectors": latest.smart_reallocated_sectors,
                "smart_pending_sectors": latest.smart_pending_sectors,
                "smart_uncorrectable_errors": latest.smart_uncorrectable_errors,
                "temperature_c": latest.temperature_c,
                "voltage_v": latest.voltage_v,
                "fan_rpm": latest.fan_rpm,
                "power_watts": latest.power_watts,
                "vibration_mm_s": latest.vibration_mm_s,
            }
        )
    data = await call_ai_engine("/predict", payload)
    predicted_days = int(data.get("predicted_days", 14))
    prediction = Prediction(
        device_id=device_id,
        failure_probability=float(data.get("failure_probability", 0)),
        risk_score=float(data.get("risk_score", 0)),
        predicted_failure_date=date.today() + timedelta(days=predicted_days),
        confidence_score=float(data.get("confidence", 0)),
        model_version="ai-engine",
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)
    return prediction


async def call_ai_engine(path: str, payload: dict) -> dict:
    settings = get_settings()
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.post(f"{settings.ai_engine_url}{path}", json=payload)
            response.raise_for_status()
            return response.json()
    except Exception:
        risk = min(100, int(max(0, payload.get("temperature_c", 0) - 40) * 2 + payload.get("smart_pending_sectors", 0) * 8))
        return {"failure_probability": risk, "risk_score": risk, "predicted_days": max(1, 30 - risk // 4), "confidence": 70}


def list_predictions(db: Session) -> list[Prediction]:
    return db.query(Prediction).order_by(Prediction.created_at.desc()).limit(200).all()


def predictions_for_device(db: Session, device_id: int) -> list[Prediction]:
    return db.query(Prediction).filter(Prediction.device_id == device_id).order_by(Prediction.created_at.desc()).all()


def create_alert(db: Session, payload: AlertCreate) -> Alert:
    alert = Alert(**payload.model_dump())
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def list_alerts(db: Session) -> list[Alert]:
    return db.query(Alert).order_by(Alert.created_at.desc()).all()


def update_alert(db: Session, alert_id: int, payload: AlertUpdate) -> Alert:
    alert = db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(alert, key, value)
    db.commit()
    db.refresh(alert)
    return alert


def delete_alert(db: Session, alert_id: int) -> None:
    alert = db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    db.delete(alert)
    db.commit()


def list_maintenance(db: Session) -> list[Maintenance]:
    return db.query(Maintenance).order_by(Maintenance.created_at.desc()).all()


def create_maintenance(db: Session, payload: MaintenanceCreate) -> Maintenance:
    item = Maintenance(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_maintenance(db: Session, item_id: int, payload: MaintenanceUpdate) -> Maintenance:
    item = db.get(Maintenance, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Maintenance item not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


def delete_maintenance(db: Session, item_id: int) -> None:
    item = db.get(Maintenance, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Maintenance item not found")
    db.delete(item)
    db.commit()


def create_notification(db: Session, payload: NotificationCreate) -> Notification:
    notification = Notification(**payload.model_dump())
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def list_notifications(db: Session) -> list[Notification]:
    return db.query(Notification).order_by(Notification.created_at.desc()).all()


def root_cause_for_device(db: Session, device_id: int) -> dict:
    latest = telemetry_for_device(db, device_id, limit=1)
    if not latest:
        return {"device_id": device_id, "root_cause": "Unknown", "confidence": 50, "contributing_factors": ["No telemetry available"]}
    row = latest[0]
    factors = []
    if row.temperature_c > 55:
        factors.append("Temperature increased")
    if row.fan_rpm < 3200:
        factors.append("Fan RPM dropped")
    if row.smart_pending_sectors > 0:
        factors.append("SMART pending sectors increased")
    root = "Cooling Failure" if row.fan_rpm < 3200 else "Thermal Failure" if row.temperature_c > 55 else "Storage Failure" if row.smart_pending_sectors > 0 else "Unknown"
    return {"device_id": device_id, "root_cause": root, "confidence": 88 if factors else 55, "contributing_factors": factors or ["No dominant factor detected"]}


def list_insights(db: Session, device_id: int | None = None) -> list[Insight]:
    query = db.query(Insight)
    if device_id is not None:
        query = query.filter(Insight.device_id == device_id)
    return query.order_by(Insight.created_at.desc()).all()
