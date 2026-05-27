"""
Vitals API Routes
Handles patient vital signs recording and management
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel, Field

from app.database import get_db
from app.services.vitals_service import VitalsService
from app.api.dependencies import (
    get_current_active_user,
    require_nurse,
    require_medical_staff
)
from app.models.user import User
from app.core.constants import VitalsSource, UserRole
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    AuthorizationError,
    to_http_exception
)


router = APIRouter(prefix="/vitals", tags=["Vitals"])


# Request/Response Schemas
class VitalsRecordRequest(BaseModel):
    """Schema for recording vitals"""
    patient_id: int
    spo2: Optional[int] = Field(None, ge=0, le=100, description="Oxygen saturation (%)")
    heart_rate: Optional[int] = Field(None, ge=0, le=300, description="Heart rate (bpm)")
    bp_systolic: Optional[int] = Field(None, ge=0, le=300, description="Systolic BP (mmHg)")
    bp_diastolic: Optional[int] = Field(None, ge=0, le=200, description="Diastolic BP (mmHg)")
    temperature: Optional[float] = Field(None, ge=90.0, le=110.0, description="Temperature (°F)")
    respiratory_rate: Optional[int] = Field(None, ge=0, le=60, description="Respiratory rate (breaths/min)")
    notes: Optional[str] = None


class VitalsResponse(BaseModel):
    """Schema for vitals response"""
    id: int
    patient_id: int
    spo2: Optional[int]
    heart_rate: Optional[int]
    bp_systolic: Optional[int]
    bp_diastolic: Optional[int]
    temperature: Optional[float]
    respiratory_rate: Optional[int]
    source: VitalsSource
    recorded_by_id: Optional[int]
    notes: Optional[str]
    recorded_at: str
    is_critical: bool
    critical_reasons: List[str]

    class Config:
        from_attributes = True


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def record_vitals(
    vitals_data: VitalsRecordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Record patient vitals.
    
    **Source determination:**
    - NURSE role: Recorded as NURSE source (overrides patient data)
    - PATIENT role: Recorded as PATIENT source (can be overridden by nurse)
    
    **Validation ranges:**
    - SpO2: 0-100%
    - Heart Rate: 0-300 bpm
    - Blood Pressure: Systolic 0-300, Diastolic 0-200 mmHg
    - Temperature: 90-110°F
    - Respiratory Rate: 0-60 breaths/min
    """
    try:
        # Determine source based on user role
        if current_user.role == UserRole.NURSE:  # type: ignore
            source = VitalsSource.NURSE
            recorded_by_id = current_user.id  # type: ignore
        elif current_user.role == UserRole.PATIENT:  # type: ignore
            source = VitalsSource.PATIENT
            recorded_by_id = None
            
            # Verify patient is recording their own vitals
            from app.services.patient_service import PatientService
            patient = PatientService.get_patient_by_id(db, vitals_data.patient_id)
            if patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Patients can only record their own vitals")
        else:
            raise AuthorizationError("Only patients and nurses can record vitals")
        
        # Record vitals
        vitals = VitalsService.record_vitals(
            db=db,
            patient_id=vitals_data.patient_id,
            spo2=vitals_data.spo2,
            heart_rate=vitals_data.heart_rate,
            bp_systolic=vitals_data.bp_systolic,
            bp_diastolic=vitals_data.bp_diastolic,
            temperature=vitals_data.temperature,
            respiratory_rate=vitals_data.respiratory_rate,
            source=source,
            recorded_by_id=recorded_by_id,
            notes=vitals_data.notes
        )
        
        # Check for critical vitals
        critical_check = VitalsService.check_critical_vitals(vitals)
        
        return {
            "success": True,
            "message": "Vitals recorded successfully",
            "vitals_id": vitals.id,  # type: ignore
            "source": source.value,
            "is_critical": critical_check["is_critical"],
            "critical_reasons": critical_check["reasons"]
        }
        
    except (NotFoundError, ValidationError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to record vitals: {str(e)}"
        )


@router.get("/patient/{patient_id}", response_model=List[dict])
async def get_patient_vitals(
    patient_id: int,
    limit: int = Query(10, ge=1, le=50, description="Number of records to retrieve"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get vitals history for a patient (Medical staff only).
    
    Returns vitals ordered by most recent first.
    """
    try:
        vitals_list = VitalsService.get_patient_vitals(db, patient_id, limit)
        
        results = []
        for vitals in vitals_list:
            critical_check = VitalsService.check_critical_vitals(vitals)
            results.append({
                "id": vitals.id,  # type: ignore
                "spo2": vitals.spo2,  # type: ignore
                "heart_rate": vitals.heart_rate,  # type: ignore
                "bp_systolic": vitals.bp_systolic,  # type: ignore
                "bp_diastolic": vitals.bp_diastolic,  # type: ignore
                "temperature": vitals.temperature,  # type: ignore
                "respiratory_rate": vitals.respiratory_rate,  # type: ignore
                "source": vitals.source.value,  # type: ignore
                "recorded_by_id": vitals.recorded_by_id,  # type: ignore
                "notes": vitals.notes,  # type: ignore
                "recorded_at": vitals.recorded_at.isoformat(),  # type: ignore
                "is_critical": critical_check["is_critical"],
                "critical_reasons": critical_check["reasons"]
            })
        
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve vitals: {str(e)}"
        )


@router.get("/patient/{patient_id}/latest", response_model=dict)
async def get_latest_vitals(
    patient_id: int,
    source: Optional[VitalsSource] = Query(None, description="Filter by source (PATIENT or NURSE)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get latest vitals for a patient (Medical staff only).
    
    Can filter by source to get latest patient-entered or nurse-verified vitals.
    """
    try:
        vitals = VitalsService.get_latest_vitals(db, patient_id, source)
        
        if not vitals:
            return {
                "success": True,
                "message": "No vitals found for this patient",
                "vitals": None
            }
        
        critical_check = VitalsService.check_critical_vitals(vitals)
        
        return {
            "success": True,
            "vitals": {
                "id": vitals.id,  # type: ignore
                "spo2": vitals.spo2,  # type: ignore
                "heart_rate": vitals.heart_rate,  # type: ignore
                "bp_systolic": vitals.bp_systolic,  # type: ignore
                "bp_diastolic": vitals.bp_diastolic,  # type: ignore
                "temperature": vitals.temperature,  # type: ignore
                "respiratory_rate": vitals.respiratory_rate,  # type: ignore
                "source": vitals.source.value,  # type: ignore
                "recorded_by_id": vitals.recorded_by_id,  # type: ignore
                "notes": vitals.notes,  # type: ignore
                "recorded_at": vitals.recorded_at.isoformat(),  # type: ignore
                "is_critical": critical_check["is_critical"],
                "critical_reasons": critical_check["reasons"]
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve vitals: {str(e)}"
        )


@router.get("/patient/{patient_id}/nurse-verified", response_model=dict)
async def get_nurse_verified_vitals(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get latest nurse-verified vitals for a patient.
    
    Nurse vitals override patient-entered vitals for triage purposes.
    """
    try:
        vitals = VitalsService.get_nurse_verified_vitals(db, patient_id)
        
        if not vitals:
            return {
                "success": True,
                "message": "No nurse-verified vitals found",
                "vitals": None
            }
        
        critical_check = VitalsService.check_critical_vitals(vitals)
        
        return {
            "success": True,
            "vitals": {
                "id": vitals.id,  # type: ignore
                "spo2": vitals.spo2,  # type: ignore
                "heart_rate": vitals.heart_rate,  # type: ignore
                "bp_systolic": vitals.bp_systolic,  # type: ignore
                "bp_diastolic": vitals.bp_diastolic,  # type: ignore
                "temperature": vitals.temperature,  # type: ignore
                "respiratory_rate": vitals.respiratory_rate,  # type: ignore
                "recorded_by_id": vitals.recorded_by_id,  # type: ignore
                "notes": vitals.notes,  # type: ignore
                "recorded_at": vitals.recorded_at.isoformat(),  # type: ignore
                "is_critical": critical_check["is_critical"],
                "critical_reasons": critical_check["reasons"]
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve nurse-verified vitals: {str(e)}"
        )


@router.patch("/{vitals_id}", response_model=dict)
async def update_vitals(
    vitals_id: int,
    spo2: Optional[int] = Query(None, ge=0, le=100),
    heart_rate: Optional[int] = Query(None, ge=0, le=300),
    bp_systolic: Optional[int] = Query(None, ge=0, le=300),
    bp_diastolic: Optional[int] = Query(None, ge=0, le=200),
    temperature: Optional[float] = Query(None, ge=90.0, le=110.0),
    respiratory_rate: Optional[int] = Query(None, ge=0, le=60),
    notes: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_nurse)
):
    """
    Update vitals record (Nurse only).
    
    Only nurses can update vitals records.
    """
    try:
        vitals = VitalsService.update_vitals(
            db=db,
            vitals_id=vitals_id,
            current_user=current_user,
            spo2=spo2,
            heart_rate=heart_rate,
            bp_systolic=bp_systolic,
            bp_diastolic=bp_diastolic,
            temperature=temperature,
            respiratory_rate=respiratory_rate,
            notes=notes
        )
        
        return {
            "success": True,
            "message": "Vitals updated successfully",
            "vitals_id": vitals.id  # type: ignore
        }
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update vitals: {str(e)}"
        )


@router.get("/{vitals_id}/critical-check", response_model=dict)
async def check_critical_vitals(
    vitals_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Check if vitals indicate critical condition.
    
    Returns critical flags and reasons based on vital sign thresholds.
    """
    try:
        from app.models.vitals import Vitals
        vitals = db.query(Vitals).filter(Vitals.id == vitals_id).first()
        
        if not vitals:
            raise NotFoundError(f"Vitals with ID {vitals_id} not found")
        
        critical_check = VitalsService.check_critical_vitals(vitals)
        
        return {
            "success": True,
            "vitals_id": vitals_id,
            "is_critical": critical_check["is_critical"],
            "reasons": critical_check["reasons"]
        }
        
    except NotFoundError as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check critical vitals: {str(e)}"
        )

# Made with Bob
