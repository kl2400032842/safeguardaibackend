import os

os.environ["DATABASE_URL"] = "sqlite:///./test_deviceguard.db"

from fastapi.testclient import TestClient

from app.database.session import Base, engine
from main import app


client = TestClient(app)


def setup_module():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def token() -> str:
    payload = {"email": "admin@example.com", "full_name": "Admin User", "password": "StrongPass123", "role": "admin"}
    client.post("/api/v1/auth/register", json=payload)
    response = client.post("/api/v1/auth/login", json={"email": payload["email"], "password": payload["password"]})
    return response.json()["access_token"]


def test_health():
    assert client.get("/api/v1/health").status_code == 200


def test_auth_device_telemetry_prediction_flow():
    access = token()
    headers = {"Authorization": f"Bearer {access}"}
    device_payload = {
        "name": "Edge Gateway NYC-01",
        "vendor": "Dell",
        "model": "XR-12",
        "serial_number": "SN-001",
        "device_type": "storage",
        "status": "healthy",
    }
    device = client.post("/api/v1/devices", json=device_payload, headers=headers)
    assert device.status_code == 200
    device_id = device.json()["id"]
    telemetry = client.post(
        "/api/v1/telemetry",
        json={"device_id": device_id, "temperature_c": 68, "fan_rpm": 2400, "voltage_v": 11.1, "power_watts": 210, "smart_pending_sectors": 5},
        headers=headers,
    )
    assert telemetry.status_code == 200
    prediction = client.post("/api/v1/predict", json={"device_id": device_id}, headers=headers)
    assert prediction.status_code == 200
    assert "risk_score" in prediction.json()
