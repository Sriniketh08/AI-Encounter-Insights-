import os
os.environ["DATABASE_URL"] = "sqlite:///./test_ai_encounters.db"
os.environ.pop("GOOGLE_API_KEY", None)
os.environ.pop("GEMINI_API_KEY", None)
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

client = TestClient(app)

def setup_module():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

def _create():
    payload = {"patient_name": "Test Patient", "patient_id": "P-9999",
               "date_of_birth": "1990-01-01", "encounter_date": "2026-12-10",
               "provider": "Dr. Test", "diagnosis": "Test follow-up",
               "medications": ["Drug 10mg"], "vitals": {"bp": "120/80"},
               "notes": "Stable. Recheck in 3 months."}
    r = client.post("/encounters", json=payload)
    assert r.status_code == 201, r.text
    return r.json()["id"]

def test_health_offline():
    assert client.get("/health").json()["ai_mode"] == "offline"

def test_summarize_offline():
    eid = _create()
    r = client.post(f"/encounters/{eid}/summarize")
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["mode"] == "offline"
    assert "Test Patient" in data["summary"]
    assert "Test follow-up" in data["summary"]
    assert isinstance(data["key_findings"], list) and data["key_findings"]
    assert isinstance(data["follow_ups"], list)

def test_extract():
    eid = _create()
    r = client.post(f"/encounters/{eid}/extract")
    assert r.status_code == 200
    assert r.json()["diagnosis"] == "Test follow-up"
    assert r.json()["medications"] == ["Drug 10mg"]
