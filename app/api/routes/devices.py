from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models import User, UserRole
from app.schemas import DeviceCreate, DeviceRead, DeviceUpdate
from app.services import device_service
from app.websocket.manager import manager

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.get("", response_model=list[DeviceRead])
def list_devices(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return device_service.list_devices(db, skip, limit)


@router.get("/{device_id}", response_model=DeviceRead)
def get_device(device_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return device_service.get_device(db, device_id)


@router.post("", response_model=DeviceRead)
async def create_device(payload: DeviceCreate, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager, UserRole.engineer))):
    device = device_service.create_device(db, payload)
    await manager.broadcast("device_status_changed", {"device_id": device.id, "status": device.status.value})
    return device


@router.put("/{device_id}", response_model=DeviceRead)
async def update_device(device_id: int, payload: DeviceUpdate, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager, UserRole.engineer))):
    device = device_service.update_device(db, device_id, payload)
    await manager.broadcast("device_status_changed", {"device_id": device.id, "status": device.status.value})
    return device


@router.delete("/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager))):
    device_service.delete_device(db, device_id)
    return {"message": "Device deleted"}
