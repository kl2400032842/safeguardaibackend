from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models import User
from app.schemas import PredictionCreate, PredictionRead
from app.services.ops_service import generate_prediction, list_predictions, predictions_for_device
from app.websocket.manager import manager

router = APIRouter(tags=["Predictions"])


@router.post("/predict", response_model=PredictionRead)
async def predict(payload: PredictionCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    prediction = await generate_prediction(db, payload.device_id)
    await manager.broadcast("prediction_generated", {"device_id": payload.device_id, "risk_score": prediction.risk_score})
    return prediction


@router.get("/predictions", response_model=list[PredictionRead])
def predictions(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list_predictions(db)


@router.get("/predictions/{device_id}", response_model=list[PredictionRead])
def by_device(device_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return predictions_for_device(db, device_id)
