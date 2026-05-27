"""
Vitals Model
Stores patient vital signs with source tracking
"""

from sqlalchemy import Column, Integer, Float, Text, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from app.core.constants import VitalsSource


class Vitals(Base):
    """
    Vitals model for storing patient vital signs.
    Tracks source (PATIENT or NURSE) to distinguish self-reported vs verified data.
    """
    __tablename__ = "vitals"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    recorded_by = Column(Integer, ForeignKey("users.id"), nullable=True)  # Nurse who recorded
    
    # Vital Signs
    spo2 = Column(Float, nullable=True)  # Oxygen saturation (%)
    heart_rate = Column(Integer, nullable=True)  # Heart rate (bpm)
    bp_systolic = Column(Integer, nullable=True)  # Blood pressure systolic (mmHg)
    bp_diastolic = Column(Integer, nullable=True)  # Blood pressure diastolic (mmHg)
    temperature = Column(Float, nullable=True)  # Temperature (°F)
    respiratory_rate = Column(Integer, nullable=True)  # Respiratory rate (breaths/min)
    
    # Metadata
    source = Column(Enum(VitalsSource), nullable=False)  # PATIENT or NURSE
    notes = Column(Text, nullable=True)
    
    # Timestamps
    recorded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    patient = relationship("Patient", back_populates="vitals")
    recorder = relationship("User", foreign_keys=[recorded_by], back_populates="vitals_recorded")
    
    def __repr__(self):
        return f"<Vitals(id={self.id}, patient_id={self.patient_id}, source='{self.source}')>"
    
    def to_dict(self):
        """Convert vitals to dictionary"""
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "recorded_by": self.recorded_by,
            "spo2": self.spo2,
            "heart_rate": self.heart_rate,
            "bp_systolic": self.bp_systolic,
            "bp_diastolic": self.bp_diastolic,
            "temperature": self.temperature,
            "respiratory_rate": self.respiratory_rate,
            "source": self.source.value if isinstance(self.source, VitalsSource) else str(self.source),
            "notes": self.notes,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at is not None else None
        }

# Made with Bob
