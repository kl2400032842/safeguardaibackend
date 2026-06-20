from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Device
from app.schemas import DeviceCreate, DeviceUpdate


def list_devices(db: Session, skip: int = 0, limit: int = 100) -> list[Device]:
    return db.query(Device).offset(skip).limit(limit).all()


def get_device(db: Session, device_id: int) -> Device:
    device = db.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


def create_device(db: Session, payload: DeviceCreate) -> Device:
    device = Device(**payload.model_dump())
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


def update_device(db: Session, device_id: int, payload: DeviceUpdate) -> Device:
    device = get_device(db, device_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(device, key, value)
    db.commit()
    db.refresh(device)
    return device


def delete_device(db: Session, device_id: int) -> None:
    device = get_device(db, device_id)
    db.delete(device)
    db.commit()
