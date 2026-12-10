from pydantic import BaseModel, Field

class EncounterCreate(BaseModel):
    patient_name: str
    patient_id: str
    date_of_birth: str
    encounter_date: str
    provider: str
    diagnosis: str
    medications: list[str] = []
    vitals: dict = {}
    notes: str = ""

class EncounterOut(EncounterCreate):
    id: int

class SummaryOut(BaseModel):
    mode: str = Field(..., description="'gemini' or 'offline'")
    summary: str
    key_findings: list[str]
    follow_ups: list[str]
    missing_fields: list[str]
