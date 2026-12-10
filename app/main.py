from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from . import models, schemas
from .ai_service import summarize_encounter, extract_encounter, ai_mode

Base.metadata.create_all(bind=engine)
app = FastAPI(title="AI Encounter Insights", version="1.0.0")

@app.get("/health")
def health():
    return {"status": "ok", "ai_mode": ai_mode()}

@app.post("/encounters", response_model=schemas.EncounterOut, status_code=201)
def create_encounter(payload: schemas.EncounterCreate, db: Session = Depends(get_db)):
    enc = models.Encounter(**payload.model_dump())
    db.add(enc); db.commit(); db.refresh(enc)
    return enc

@app.get("/encounters/{encounter_id}", response_model=schemas.EncounterOut)
def get_encounter(encounter_id: int, db: Session = Depends(get_db)):
    enc = db.get(models.Encounter, encounter_id)
    if not enc:
        raise HTTPException(404, "Encounter not found")
    return enc

@app.post("/encounters/{encounter_id}/summarize", response_model=schemas.SummaryOut)
def summarize(encounter_id: int, db: Session = Depends(get_db)):
    enc = db.get(models.Encounter, encounter_id)
    if not enc:
        raise HTTPException(404, "Encounter not found")
    return summarize_encounter(enc)

@app.post("/encounters/{encounter_id}/extract")
def extract(encounter_id: int, db: Session = Depends(get_db)):
    enc = db.get(models.Encounter, encounter_id)
    if not enc:
        raise HTTPException(404, "Encounter not found")
    return extract_encounter(enc)
