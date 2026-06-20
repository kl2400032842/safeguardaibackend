from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models import User
from app.schemas import NotificationCreate, NotificationRead
from app.services.ops_service import create_notification, list_notifications

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=list[NotificationRead])
def get_notifications(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list_notifications(db)


@router.post("", response_model=NotificationRead)
def add_notification(payload: NotificationCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return create_notification(db, payload)
