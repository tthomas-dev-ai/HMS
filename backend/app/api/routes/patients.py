"""
Patient API Routes
Handles patient registration, management, and status tracking
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.schemas.patient import (
    PatientRegisterRequest,
    PatientResponse,
    PatientUpdateRequest,
    PatientListResponse
)
from app.services.patient_service import PatientService
from app.services.auth_service import AuthService
from app.services.token_service import TokenService
from app.api.dependencies import (
    get_current_active_user,
    get_optional_user,
    require_medical_staff
)
from app.models.user import User
from app.core.constants import PatientType, PatientStatus, UserRole
from app.core.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError,
    AuthorizationError,
    to_http_exception
)
from app.schemas.patient import PatientCreate


router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register_patient(
    patient_data: PatientRegisterRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user)
):
    """
    Register a new patient for outpatient consultation.
    
    Supports three registration types:
    - **NEW**: Create new user account + patient record
    - **EXISTING**: Link to existing user account (requires authentication)
    - **GUEST**: Quick registration with email + phone only
    
    For NEW patients:
    - username, email, password, full_name, phone required
    - Creates user account automatically
    
    For EXISTING patients:
    - Must be authenticated
    - Links patient record to current user
    
    For GUEST patients:
    - guest_name, guest_email, guest_phone required
    - No user account created
    """
    try:
        user_id = None
        
        if patient_data.patient_type == PatientType.NEW:
            # Create new user account
            if not all([patient_data.username, patient_data.email, patient_data.password, 
                       patient_data.full_name, patient_data.phone]):
                raise ValidationError("Username, email, password, full_name, and phone required for NEW patients")
            
            from app.schemas.auth import RegisterRequest
            user_data = RegisterRequest(
                username=patient_data.username,  # type: ignore
                email=patient_data.email,  # type: ignore
                password=patient_data.password,  # type: ignore
                full_name=patient_data.full_name,  # type: ignore
                phone=patient_data.phone,  # type: ignore
                emergency_contact=patient_data.emergency_contact
            )
            user = AuthService.register_user(db, user_data)
            user_id = user.id  # type: ignore
            
            # Create patient record
            patient_create = PatientCreate(
                patient_type=PatientType.NEW,
                full_name=patient_data.full_name,  # type: ignore
                email=patient_data.email,  # type: ignore
                phone=patient_data.phone,  # type: ignore
                emergency_contact=patient_data.emergency_contact,
                symptoms=patient_data.symptoms,
                is_vip=patient_data.is_vip
            )
            
        elif patient_data.patient_type == PatientType.EXISTING:
            # Must be authenticated
            if not current_user:
                raise AuthorizationError("Authentication required for EXISTING patient registration")
            
            user_id = current_user.id  # type: ignore
            
            # Create patient record
            patient_create = PatientCreate(
                patient_type=PatientType.EXISTING,
                full_name=current_user.full_name,  # type: ignore
                email=current_user.email,  # type: ignore
                phone=current_user.phone,  # type: ignore
                emergency_contact=current_user.emergency_contact,  # type: ignore
                symptoms=patient_data.symptoms,
                is_vip=patient_data.is_vip
            )
            
        else:  # GUEST
            # Guest registration
            if not all([patient_data.guest_name, patient_data.guest_email, patient_data.guest_phone]):
                raise ValidationError("guest_name, guest_email, and guest_phone required for GUEST patients")
            
            patient_create = PatientCreate(
                patient_type=PatientType.GUEST,
                full_name=patient_data.guest_name,  # type: ignore
                email=patient_data.guest_email,  # type: ignore
                phone=patient_data.guest_phone,  # type: ignore
                emergency_contact=patient_data.emergency_contact,
                symptoms=patient_data.symptoms,
                is_vip=patient_data.is_vip
            )
        
        # Register patient
        patient = PatientService.register_patient(db, patient_create, user_id)
        
        # Assign token
        token = TokenService.assign_token(db, patient.id, patient_data.is_vip)  # type: ignore
        
        return {
            "success": True,
            "message": "Patient registered successfully",
            "patient_id": patient.id,  # type: ignore
            "token_number": token.token_number,  # type: ignore
            "is_priority": token.is_priority_token(),  # type: ignore
            "status": patient.status  # type: ignore
        }
        
    except (ConflictError, ValidationError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get patient details by ID.
    
    Authorization:
    - Patients can view their own record
    - Medical staff can view any patient
    """
    try:
        patient = PatientService.get_patient_by_id(db, patient_id)
        
        # Authorization check
        if current_user.role == UserRole.PATIENT:  # type: ignore
            if patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Not authorized to view this patient")
        
        return PatientResponse.model_validate(patient)
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve patient: {str(e)}"
        )


@router.get("/", response_model=PatientListResponse)
async def list_patients(
    status_filter: Optional[PatientStatus] = Query(None, description="Filter by status"),
    limit: int = Query(100, ge=1, le=500, description="Maximum number of results"),
    page: int = Query(1, ge=1, description="Page number"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    List patients (Medical staff only).
    
    Supports filtering by status and pagination.
    """
    try:
        if status_filter:
            patients = PatientService.get_patients_by_status(db, status_filter, limit)
        else:
            # Get all recent patients
            from app.models.patient import Patient
            patients = db.query(Patient).order_by(
                Patient.created_at.desc()
            ).limit(limit).offset((page - 1) * limit).all()
        
        patient_responses = [PatientResponse.model_validate(p) for p in patients]
        
        return PatientListResponse(
            success=True,
            patients=patient_responses,
            total=len(patient_responses),
            page=page,
            page_size=limit
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list patients: {str(e)}"
        )


@router.get("/queue/waiting", response_model=PatientListResponse)
async def get_waiting_queue(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get all patients in waiting queue, ordered by token number.
    
    Medical staff only.
    """
    try:
        patients = PatientService.get_waiting_patients(db)
        patient_responses = [PatientResponse.model_validate(p) for p in patients]
        
        return PatientListResponse(
            success=True,
            patients=patient_responses,
            total=len(patient_responses),
            page=1,
            page_size=len(patient_responses)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve queue: {str(e)}"
        )


@router.patch("/{patient_id}/status")
async def update_patient_status(
    patient_id: int,
    new_status: PatientStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Update patient status (Medical staff only).
    
    Valid transitions:
    - REGISTERED → BOOKED
    - BOOKED → WAITING
    - WAITING → IN_CONSULTATION
    - IN_CONSULTATION → COMPLETED
    - Any → EMERGENCY
    - Any → CANCELLED
    """
    try:
        patient = PatientService.update_patient_status(
            db, patient_id, new_status, current_user
        )
        
        return {
            "success": True,
            "message": f"Patient status updated to {new_status}",
            "patient_id": patient.id,  # type: ignore
            "status": patient.status  # type: ignore
        }
        
    except (NotFoundError, ValidationError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Status update failed: {str(e)}"
        )


@router.patch("/{patient_id}")
async def update_patient_info(
    patient_id: int,
    patient_data: PatientUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Update patient information.
    
    Authorization:
    - Patients can update their own record
    - Medical staff can update any patient
    """
    try:
        patient = PatientService.update_patient_info(
            db, patient_id, patient_data, current_user
        )
        
        return {
            "success": True,
            "message": "Patient information updated",
            "patient": PatientResponse.model_validate(patient)
        }
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Update failed: {str(e)}"
        )


@router.get("/{patient_id}/queue-position")
async def get_queue_position(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get patient's position in the waiting queue.
    
    Returns null if patient is not in WAITING status.
    """
    try:
        patient = PatientService.get_patient_by_id(db, patient_id)
        
        # Authorization check
        if current_user.role == UserRole.PATIENT:  # type: ignore
            if patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Not authorized to view this patient")
        
        position = PatientService.get_patient_queue_position(db, patient_id)
        
        return {
            "success": True,
            "patient_id": patient_id,
            "queue_position": position,
            "status": patient.status  # type: ignore
        }
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get queue position: {str(e)}"
        )


@router.get("/search/")
async def search_patients(
    q: str = Query(..., min_length=2, description="Search query"),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Search patients by name, email, or phone (Medical staff only).
    """
    try:
        patients = PatientService.search_patients(db, q, limit)
        patient_responses = [PatientResponse.model_validate(p) for p in patients]
        
        return {
            "success": True,
            "query": q,
            "results": patient_responses,
            "count": len(patient_responses)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )

# Made with Bob
