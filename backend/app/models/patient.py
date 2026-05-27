"""
Patient Model
Represents patient records and registration information
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from app.core.constants import PatientType, PatientStatus


class Patient(Base):
    """
    Patient model for tracking patient registration and status.
    Supports NEW, EXISTING, and GUEST patient types.
    """
    __tablename__ = "patients"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # User Reference (nullable for guest patients)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=True)
    
    # Patient Type and Status
    patient_type = Column(Enum(PatientType), nullable=False)
    status = Column(Enum(PatientStatus), nullable=False, default=PatientStatus.REGISTERED, index=True)
    
    # Guest Patient Information (for GUEST type)
    guest_name = Column(String(255), nullable=True)
    guest_email = Column(String(255), nullable=True)
    guest_phone = Column(String(20), nullable=True)
    
    # Medical Information
    symptoms = Column(Text, nullable=True)
    
    # Token Assignment
    token_number = Column(Integer, nullable=True, index=True)
    
    # VIP Status
    is_vip = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="patient")
    vitals = relationship("Vitals", back_populates="patient", cascade="all, delete-orphan")
    triage_results = relationship("TriageResult", back_populates="patient", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="patient", cascade="all, delete-orphan")
    prescriptions = relationship("Prescription", back_populates="patient", cascade="all, delete-orphan")
    token_assignments = relationship("TokenAssignment", back_populates="patient", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Patient(id={self.id}, type='{self.patient_type}', status='{self.status}')>"
    
    def get_display_name(self) -> str:
        """Get patient display name based on type"""
        if isinstance(self.patient_type, PatientType) and self.patient_type == PatientType.GUEST:  # type: ignore
            return str(self.guest_name) if self.guest_name else "Guest Patient"  # type: ignore
        elif self.user:
            return str(self.user.full_name)
        return "Unknown Patient"
    
    def get_contact_info(self) -> dict:
        """Get patient contact information"""
        if isinstance(self.patient_type, PatientType) and self.patient_type == PatientType.GUEST:  # type: ignore
            return {
                "email": str(self.guest_email) if self.guest_email else None,  # type: ignore
                "phone": str(self.guest_phone) if self.guest_phone else None  # type: ignore
            }
        elif self.user:
            return {
                "email": str(self.user.email),
                "phone": str(self.user.phone),
                "emergency_contact": str(self.user.emergency_contact) if self.user.emergency_contact else None
            }
        return {}
    
    def to_dict(self):
        """Convert patient to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "patient_type": self.patient_type.value if isinstance(self.patient_type, PatientType) else str(self.patient_type),
            "status": self.status.value if isinstance(self.status, PatientStatus) else str(self.status),
            "guest_name": self.guest_name,
            "guest_email": self.guest_email,
            "guest_phone": self.guest_phone,
            "symptoms": self.symptoms,
            "token_number": self.token_number,
            "is_vip": self.is_vip,
            "display_name": self.get_display_name(),
            "contact_info": self.get_contact_info(),
            "created_at": self.created_at.isoformat() if self.created_at is not None else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at is not None else None
        }

# Made with Bob
