from sqlalchemy import Column, Integer, String, Text, JSON
from .database import Base

class Encounter(Base):
    __tablename__ = "encounters"
    id = Column(Integer, primary_key=True, index=True)
    patient_name = Column(String(120), nullable=False)
    patient_id = Column(String(50), nullable=False, index=True)
    date_of_birth = Column(String(20), nullable=False)
    encounter_date = Column(String(20), nullable=False)
    provider = Column(String(120), nullable=False)
    diagnosis = Column(Text, nullable=False)
    medications = Column(JSON, default=list)
    vitals = Column(JSON, default=dict)
    notes = Column(Text, default="")
