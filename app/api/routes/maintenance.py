from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models import User, UserRole
from app.schemas import MaintenanceCreate, MaintenanceRead, MaintenanceUpdate
from app.services.ops_service import create_maintenance, delete_maintenance, list_maintenance, update_maintenance
from app.websocket.manager import manager

router = APIRouter(prefix="/maintenance", tags=["Maintenance"])


@router.get("", response_model=list[MaintenanceRead])
def get_items(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list_maintenance(db)


@router.post("", response_model=MaintenanceRead)
async def add_item(payload: MaintenanceCreate, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager, UserRole.engineer))):
    item = create_maintenance(db, payload)
    await manager.broadcast("maintenance_created", {"maintenance_id": item.id, "device_id": item.device_id, "priority": item.priority.value})
    return item


@router.put("/{item_id}", response_model=MaintenanceRead)
def edit_item(item_id: int, payload: MaintenanceUpdate, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager, UserRole.engineer))):
    return update_maintenance(db, item_id, payload)


@router.delete("/{item_id}")
def remove_item(item_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager))):
    delete_maintenance(db, item_id)
    return {"message": "Maintenance item deleted"}
