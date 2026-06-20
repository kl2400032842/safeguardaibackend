from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models import User, UserRole
from app.schemas import AlertCreate, AlertRead, AlertUpdate
from app.services.ops_service import create_alert, delete_alert, list_alerts, update_alert
from app.websocket.manager import manager

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=list[AlertRead])
def get_alerts(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list_alerts(db)


@router.post("", response_model=AlertRead)
async def add_alert(payload: AlertCreate, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager, UserRole.engineer))):
    alert = create_alert(db, payload)
    await manager.broadcast("new_alert", {"alert_id": alert.id, "severity": alert.severity.value, "title": alert.title})
    return alert


@router.put("/{alert_id}", response_model=AlertRead)
def edit_alert(alert_id: int, payload: AlertUpdate, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager, UserRole.engineer))):
    return update_alert(db, alert_id, payload)


@router.delete("/{alert_id}")
def remove_alert(alert_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.it_manager))):
    delete_alert(db, alert_id)
    return {"message": "Alert deleted"}
