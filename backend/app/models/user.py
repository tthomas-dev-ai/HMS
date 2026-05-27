"""
User Model
Represents users in the system with role-based access
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from app.core.constants import UserRole


class User(Base):
    """
    User model for all system users.
    Supports multiple roles: PATIENT, DOCTOR, NURSE, STAFF, ADMIN
    """
    __tablename__ = "users"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Authentication
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # User Information
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    emergency_contact = Column(String(20), nullable=True)
    
    # Role and Status
    role = Column(Enum(UserRole), nullable=False, default=UserRole.PATIENT)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    patient = relationship("Patient", back_populates="user", uselist=False, cascade="all, delete-orphan")
    
    # For doctors
    appointments_as_doctor = relationship(
        "Appointment",
        foreign_keys="Appointment.doctor_id",
        back_populates="doctor",
        cascade="all, delete-orphan"
    )
    prescriptions_as_doctor = relationship(
        "Prescription",
        foreign_keys="Prescription.doctor_id",
        back_populates="doctor",
        cascade="all, delete-orphan"
    )
    
    # For nurses
    vitals_recorded = relationship(
        "Vitals",
        foreign_keys="Vitals.recorded_by",
        back_populates="recorder",
        cascade="all, delete-orphan"
    )
    triage_overrides = relationship(
        "TriageResult",
        foreign_keys="TriageResult.override_by",
        back_populates="overrider",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"
    
    def to_dict(self):
        """Convert user to dictionary (excluding password)"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "phone": self.phone,
            "emergency_contact": self.emergency_contact,
            "role": self.role.value if isinstance(self.role, UserRole) else str(self.role),
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at is not None else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at is not None else None
        }

# Made with Bob
