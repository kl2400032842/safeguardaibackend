from fastapi import APIRouter

from app.api.routes import alerts, auth, devices, health, insights, maintenance, notifications, predictions, telemetry

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(devices.router)
api_router.include_router(telemetry.router)
api_router.include_router(predictions.router)
api_router.include_router(alerts.router)
api_router.include_router(maintenance.router)
api_router.include_router(insights.router)
api_router.include_router(notifications.router)
