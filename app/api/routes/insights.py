from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models import User
from app.schemas import InsightRead, RootCauseRead
from app.services.ops_service import list_insights, root_cause_for_device

router = APIRouter(tags=["AI Insights"])


@router.get("/root-cause/{device_id}", response_model=RootCauseRead)
def root_cause(device_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return root_cause_for_device(db, device_id)


@router.get("/insights", response_model=list[InsightRead])
def insights(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list_insights(db)


@router.get("/insights/{device_id}", response_model=list[InsightRead])
def insights_for_device(device_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list_insights(db, device_id)
