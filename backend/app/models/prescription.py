"""
Prescription Model
Manages digital prescriptions with PDF generation
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Prescription(Base):
    """
    Prescription model for storing doctor prescriptions.
    Supports PDF generation for download/print.
    """
    __tablename__ = "prescriptions"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    appointment_id = Column(Integer, ForeignKey("appointments.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Prescription Details
    diagnosis = Column(Text, nullable=True)
    medicines = Column(Text, nullable=False)  # JSON or formatted text
    instructions = Column(Text, nullable=True)
    
    # PDF Storage
    pdf_path = Column(String(500), nullable=True)  # Path to generated PDF
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    appointment = relationship("Appointment", back_populates="prescriptions")
    patient = relationship("Patient", back_populates="prescriptions")
    doctor = relationship("User", foreign_keys=[doctor_id], back_populates="prescriptions_as_doctor")
    
    def __repr__(self):
        return f"<Prescription(id={self.id}, patient_id={self.patient_id}, doctor_id={self.doctor_id})>"
    
    def to_dict(self):
        """Convert prescription to dictionary"""
        return {
            "id": self.id,
            "appointment_id": self.appointment_id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "diagnosis": self.diagnosis,
            "medicines": self.medicines,
            "instructions": self.instructions,
            "pdf_path": self.pdf_path,
            "created_at": self.created_at.isoformat() if self.created_at is not None else None
        }

# Made with Bob
