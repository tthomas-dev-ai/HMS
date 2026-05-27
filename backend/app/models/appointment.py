"""
Appointment Model
Manages patient-doctor appointments and consultation flow
"""

from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from app.core.constants import AppointmentStatus


class Appointment(Base):
    """
    Appointment model for managing patient consultations.
    Tracks status through: BOOKED → WAITING → IN_CONSULTATION → COMPLETED
    """
    __tablename__ = "appointments"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Appointment Status
    status = Column(Enum(AppointmentStatus), nullable=False, default=AppointmentStatus.BOOKED, index=True)
    
    # Scheduling
    scheduled_time = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("User", foreign_keys=[doctor_id], back_populates="appointments_as_doctor")
    prescriptions = relationship("Prescription", back_populates="appointment", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Appointment(id={self.id}, patient_id={self.patient_id}, status='{self.status}')>"
    
    def can_transition_to(self, new_status: AppointmentStatus) -> bool:
        """Check if transition to new status is valid"""
        from app.core.constants import VALID_APPOINTMENT_TRANSITIONS
        if not isinstance(self.status, AppointmentStatus):
            return False
        valid_transitions = VALID_APPOINTMENT_TRANSITIONS.get(self.status, [])
        return new_status in valid_transitions
    
    def to_dict(self):
        """Convert appointment to dictionary"""
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "status": self.status.value if isinstance(self.status, AppointmentStatus) else str(self.status),
            "scheduled_time": self.scheduled_time.isoformat() if self.scheduled_time is not None else None,
            "started_at": self.started_at.isoformat() if self.started_at is not None else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at is not None else None,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at is not None else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at is not None else None
        }

# Made with Bob
