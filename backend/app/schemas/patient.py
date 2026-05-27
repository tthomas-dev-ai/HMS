"""
Patient Schemas
Pydantic models for patient-related requests and responses
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from app.core.constants import PatientType, PatientStatus


class PatientBase(BaseModel):
    """Base patient schema"""
    symptoms: Optional[str] = None


class PatientRegisterRequest(BaseModel):
    """Schema for patient registration"""
    patient_type: PatientType
    
    # For NEW and EXISTING patients (with user account)
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=8)
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, pattern=r"^\+?[0-9\-]+$")
    emergency_contact: Optional[str] = Field(None, pattern=r"^\+?[0-9\-]+$")
    
    # For GUEST patients
    guest_name: Optional[str] = Field(None, min_length=1, max_length=255)
    guest_email: Optional[EmailStr] = None
    guest_phone: Optional[str] = Field(None, pattern=r"^\+?[0-9\-]+$")
    
    # Common fields
    symptoms: Optional[str] = None
    is_vip: bool = False


class PatientCreate(BaseModel):
    """Schema for creating a patient (service layer)"""
    patient_type: PatientType
    full_name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    phone: str = Field(pattern=r"^\+?[0-9\-]+$")
    emergency_contact: Optional[str] = Field(None, pattern=r"^\+?[0-9\-]+$")
    symptoms: Optional[str] = None
    is_vip: bool = False


class PatientUpdate(BaseModel):
    """Schema for updating a patient (service layer)"""
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, pattern=r"^\+?[0-9\-]+$")
    emergency_contact: Optional[str] = Field(None, pattern=r"^\+?[0-9\-]+$")
    symptoms: Optional[str] = None


class PatientResponse(BaseModel):
    """Schema for patient response"""
    id: int
    user_id: Optional[int] = None
    patient_type: PatientType
    status: PatientStatus
    guest_name: Optional[str] = None
    guest_email: Optional[str] = None
    guest_phone: Optional[str] = None
    symptoms: Optional[str] = None
    token_number: Optional[int] = None
    is_vip: bool
    display_name: str
    contact_info: dict
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PatientUpdateRequest(BaseModel):
    """Schema for updating patient information"""
    symptoms: Optional[str] = None
    status: Optional[PatientStatus] = None
    is_vip: Optional[bool] = None


class PatientListResponse(BaseModel):
    """Schema for patient list response"""
    success: bool
    patients: list[PatientResponse]
    total: int
    page: int
    page_size: int

# Made with Bob
