"""
Appointments API Routes
Handles appointment scheduling and management
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field

from app.database import get_db
from app.services.appointment_service import AppointmentService
from app.api.dependencies import (
    get_current_active_user,
    require_medical_staff,
    require_doctor
)
from app.models.user import User
from app.core.constants import AppointmentStatus, UserRole
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    AuthorizationError,
    ConflictError,
    to_http_exception
)


router = APIRouter(prefix="/appointments", tags=["Appointments"])


# Request/Response Schemas
class AppointmentCreateRequest(BaseModel):
    """Schema for creating appointment"""
    patient_id: int
    doctor_id: int
    scheduled_time: datetime
    notes: Optional[str] = None


class AppointmentResponse(BaseModel):
    """Schema for appointment response"""
    id: int
    patient_id: int
    doctor_id: int
    scheduled_time: str
    status: str
    notes: Optional[str]
    created_at: str

    class Config:
        from_attributes = True


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_appointment(
    appointment_data: AppointmentCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Create a new appointment.
    
    **Requirements:**
    - Patient must exist
    - Doctor must exist and have DOCTOR role
    - Scheduled time must be in the future
    - No conflicting appointments (within 30 minutes)
    
    **Status Flow:**
    - Created with BOOKED status
    - Patient status updated to BOOKED
    
    Medical staff only.
    """
    try:
        appointment = AppointmentService.create_appointment(
            db=db,
            patient_id=appointment_data.patient_id,
            doctor_id=appointment_data.doctor_id,
            scheduled_time=appointment_data.scheduled_time,
            notes=appointment_data.notes
        )
        
        return {
            "success": True,
            "message": "Appointment created successfully",
            "appointment_id": appointment.id,  # type: ignore
            "patient_id": appointment.patient_id,  # type: ignore
            "doctor_id": appointment.doctor_id,  # type: ignore
            "scheduled_time": appointment.scheduled_time.isoformat(),  # type: ignore
            "status": appointment.status.value  # type: ignore
        }
        
    except (NotFoundError, ValidationError, ConflictError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create appointment: {str(e)}"
        )


@router.get("/{appointment_id}", response_model=dict)
async def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get appointment details by ID.
    
    **Authorization:**
    - Patients can view their own appointments
    - Medical staff can view all appointments
    """
    try:
        appointment = AppointmentService.get_appointment_by_id(db, appointment_id)
        
        # Authorization check
        if current_user.role == UserRole.PATIENT:  # type: ignore
            if appointment.patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Not authorized to view this appointment")
        
        return {
            "success": True,
            "appointment": {
                "id": appointment.id,  # type: ignore
                "patient_id": appointment.patient_id,  # type: ignore
                "doctor_id": appointment.doctor_id,  # type: ignore
                "scheduled_time": appointment.scheduled_time.isoformat(),  # type: ignore
                "status": appointment.status.value,  # type: ignore
                "notes": appointment.notes,  # type: ignore
                "created_at": appointment.created_at.isoformat()  # type: ignore
            }
        }
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve appointment: {str(e)}"
        )


@router.get("/patient/{patient_id}", response_model=dict)
async def get_patient_appointments(
    patient_id: int,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get appointments for a patient.
    
    **Authorization:**
    - Patients can view their own appointments
    - Medical staff can view all patient appointments
    """
    try:
        # Authorization check
        if current_user.role == UserRole.PATIENT:  # type: ignore
            from app.services.patient_service import PatientService
            patient = PatientService.get_patient_by_id(db, patient_id)
            if patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Not authorized to view these appointments")
        
        appointments = AppointmentService.get_appointments_by_patient(db, patient_id, limit)
        
        results = []
        for appt in appointments:
            results.append({
                "id": appt.id,  # type: ignore
                "doctor_id": appt.doctor_id,  # type: ignore
                "scheduled_time": appt.scheduled_time.isoformat(),  # type: ignore
                "status": appt.status.value,  # type: ignore
                "notes": appt.notes,  # type: ignore
                "created_at": appt.created_at.isoformat()  # type: ignore
            })
        
        return {
            "success": True,
            "patient_id": patient_id,
            "appointments": results,
            "count": len(results)
        }
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve appointments: {str(e)}"
        )


@router.get("/doctor/{doctor_id}", response_model=dict)
async def get_doctor_appointments(
    doctor_id: int,
    date: Optional[datetime] = Query(None, description="Filter by date"),
    status_filter: Optional[AppointmentStatus] = Query(None, description="Filter by status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get appointments for a doctor.
    
    Can filter by date and status.
    Medical staff only.
    """
    try:
        appointments = AppointmentService.get_appointments_by_doctor(
            db, doctor_id, date, status_filter
        )
        
        results = []
        for appt in appointments:
            results.append({
                "id": appt.id,  # type: ignore
                "patient_id": appt.patient_id,  # type: ignore
                "scheduled_time": appt.scheduled_time.isoformat(),  # type: ignore
                "status": appt.status.value,  # type: ignore
                "notes": appt.notes,  # type: ignore
                "created_at": appt.created_at.isoformat()  # type: ignore
            })
        
        return {
            "success": True,
            "doctor_id": doctor_id,
            "appointments": results,
            "count": len(results)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve appointments: {str(e)}"
        )


@router.patch("/{appointment_id}/status", response_model=dict)
async def update_appointment_status(
    appointment_id: int,
    new_status: AppointmentStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Update appointment status.
    
    **Valid Transitions:**
    - BOOKED → WAITING
    - WAITING → IN_CONSULTATION
    - IN_CONSULTATION → COMPLETED
    - Any → CANCELLED
    
    Also updates patient status accordingly.
    Medical staff only.
    """
    try:
        appointment = AppointmentService.update_appointment_status(
            db, appointment_id, new_status, current_user
        )
        
        return {
            "success": True,
            "message": f"Appointment status updated to {new_status.value}",
            "appointment_id": appointment.id,  # type: ignore
            "status": appointment.status.value  # type: ignore
        }
        
    except (NotFoundError, ValidationError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update status: {str(e)}"
        )


@router.post("/{appointment_id}/cancel", response_model=dict)
async def cancel_appointment(
    appointment_id: int,
    cancellation_reason: Optional[str] = Query(None, description="Reason for cancellation"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Cancel an appointment.
    
    **Authorization:**
    - Patients can cancel their own appointments
    - Staff/Admin can cancel any appointment
    """
    try:
        appointment = AppointmentService.cancel_appointment(
            db, appointment_id, current_user, cancellation_reason
        )
        
        return {
            "success": True,
            "message": "Appointment cancelled successfully",
            "appointment_id": appointment.id,  # type: ignore
            "status": appointment.status.value  # type: ignore
        }
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel appointment: {str(e)}"
        )


@router.patch("/{appointment_id}/reschedule", response_model=dict)
async def reschedule_appointment(
    appointment_id: int,
    new_scheduled_time: datetime = Query(..., description="New appointment time"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Reschedule an appointment.
    
    **Requirements:**
    - New time must be in the future
    - No conflicting appointments for the doctor
    
    **Authorization:**
    - Patients can reschedule their own appointments
    - Staff/Admin can reschedule any appointment
    """
    try:
        appointment = AppointmentService.reschedule_appointment(
            db, appointment_id, new_scheduled_time, current_user
        )
        
        return {
            "success": True,
            "message": "Appointment rescheduled successfully",
            "appointment_id": appointment.id,  # type: ignore
            "new_scheduled_time": appointment.scheduled_time.isoformat()  # type: ignore
        }
        
    except (NotFoundError, ValidationError, AuthorizationError, ConflictError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reschedule appointment: {str(e)}"
        )


@router.get("/doctor/{doctor_id}/available-slots", response_model=dict)
async def get_available_slots(
    doctor_id: int,
    date: datetime = Query(..., description="Date to check availability"),
    slot_duration: int = Query(30, ge=15, le=60, description="Slot duration in minutes"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get available time slots for a doctor on a specific date.
    
    **Working Hours:** 9 AM - 5 PM
    **Default Slot Duration:** 30 minutes
    
    Returns list of available datetime slots.
    """
    try:
        available_slots = AppointmentService.get_available_slots(
            db, doctor_id, date, slot_duration
        )
        
        return {
            "success": True,
            "doctor_id": doctor_id,
            "date": date.date().isoformat(),
            "slot_duration_minutes": slot_duration,
            "available_slots": [slot.isoformat() for slot in available_slots],
            "count": len(available_slots)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve available slots: {str(e)}"
        )

# Made with Bob
