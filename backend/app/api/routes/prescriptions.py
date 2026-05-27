"""
Prescriptions API Routes
Handles prescription creation, management, and PDF generation
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
import os

from app.database import get_db
from app.services.prescription_service import PrescriptionService
from app.services.pdf_service import PDFService
from app.api.dependencies import (
    get_current_active_user,
    require_doctor,
    require_medical_staff
)
from app.models.user import User
from app.core.constants import UserRole
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    AuthorizationError,
    to_http_exception
)


router = APIRouter(prefix="/prescriptions", tags=["Prescriptions"])


# Request/Response Schemas
class MedicineItem(BaseModel):
    """Schema for medicine item"""
    name: str = Field(..., min_length=1)
    dosage: str = Field(..., min_length=1)
    frequency: str = Field(..., min_length=1)
    duration: str = Field(..., min_length=1)


class PrescriptionCreateRequest(BaseModel):
    """Schema for creating prescription"""
    patient_id: int
    appointment_id: Optional[int] = None
    diagnosis: str = Field(..., min_length=1)
    medicines: List[MedicineItem] = Field(..., min_items=1)
    instructions: Optional[str] = None
    follow_up_date: Optional[datetime] = None


class PrescriptionUpdateRequest(BaseModel):
    """Schema for updating prescription"""
    diagnosis: Optional[str] = Field(None, min_length=1)
    medicines: Optional[List[MedicineItem]] = Field(None, min_items=1)
    instructions: Optional[str] = None
    follow_up_date: Optional[datetime] = None


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_prescription(
    prescription_data: PrescriptionCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_doctor)
):
    """
    Create a new prescription (Doctor only).
    
    **Requirements:**
    - Patient must exist
    - At least one medicine required
    - Diagnosis required
    
    **Automatically:**
    - Sets doctor_id to current user
    - Generates prescription ID
    - Ready for PDF generation
    """
    try:
        # Convert medicines to dict format
        medicines_list = [medicine.model_dump() for medicine in prescription_data.medicines]
        
        prescription = PrescriptionService.create_prescription(
            db=db,
            patient_id=prescription_data.patient_id,
            doctor_id=current_user.id,  # type: ignore
            appointment_id=prescription_data.appointment_id,
            diagnosis=prescription_data.diagnosis,
            medicines=medicines_list,
            instructions=prescription_data.instructions,
            follow_up_date=prescription_data.follow_up_date
        )
        
        return {
            "success": True,
            "message": "Prescription created successfully",
            "prescription_id": prescription.id,  # type: ignore
            "patient_id": prescription.patient_id,  # type: ignore
            "doctor_id": prescription.doctor_id,  # type: ignore
            "diagnosis": prescription.diagnosis,  # type: ignore
            "medicines_count": len(prescription.medicines),  # type: ignore
            "created_at": prescription.created_at.isoformat()  # type: ignore
        }
        
    except (NotFoundError, ValidationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create prescription: {str(e)}"
        )


@router.get("/{prescription_id}", response_model=dict)
async def get_prescription(
    prescription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get prescription details by ID.
    
    **Authorization:**
    - Patients can view their own prescriptions
    - Medical staff can view all prescriptions
    """
    try:
        prescription = PrescriptionService.get_prescription_by_id(db, prescription_id)
        
        # Authorization check
        if current_user.role == UserRole.PATIENT:  # type: ignore
            if prescription.patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Not authorized to view this prescription")
        
        return {
            "success": True,
            "prescription": {
                "id": prescription.id,  # type: ignore
                "patient_id": prescription.patient_id,  # type: ignore
                "doctor_id": prescription.doctor_id,  # type: ignore
                "appointment_id": prescription.appointment_id,  # type: ignore
                "diagnosis": prescription.diagnosis,  # type: ignore
                "medicines": prescription.medicines,  # type: ignore
                "instructions": prescription.instructions,  # type: ignore
                "follow_up_date": prescription.follow_up_date.isoformat() if prescription.follow_up_date else None,  # type: ignore
                "pdf_path": prescription.pdf_path,  # type: ignore
                "created_at": prescription.created_at.isoformat()  # type: ignore
            }
        }
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve prescription: {str(e)}"
        )


@router.get("/patient/{patient_id}", response_model=dict)
async def get_patient_prescriptions(
    patient_id: int,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get prescriptions for a patient.
    
    **Authorization:**
    - Patients can view their own prescriptions
    - Medical staff can view all patient prescriptions
    """
    try:
        # Authorization check
        if current_user.role == UserRole.PATIENT:  # type: ignore
            from app.services.patient_service import PatientService
            patient = PatientService.get_patient_by_id(db, patient_id)
            if patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Not authorized to view these prescriptions")
        
        prescriptions = PrescriptionService.get_prescriptions_by_patient(db, patient_id, limit)
        
        results = []
        for presc in prescriptions:
            results.append({
                "id": presc.id,  # type: ignore
                "doctor_id": presc.doctor_id,  # type: ignore
                "diagnosis": presc.diagnosis,  # type: ignore
                "medicines_count": len(presc.medicines),  # type: ignore
                "pdf_available": bool(presc.pdf_path),  # type: ignore
                "created_at": presc.created_at.isoformat()  # type: ignore
            })
        
        return {
            "success": True,
            "patient_id": patient_id,
            "prescriptions": results,
            "count": len(results)
        }
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve prescriptions: {str(e)}"
        )


@router.get("/doctor/{doctor_id}", response_model=dict)
async def get_doctor_prescriptions(
    doctor_id: int,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get prescriptions created by a doctor.
    
    Medical staff only.
    """
    try:
        prescriptions = PrescriptionService.get_prescriptions_by_doctor(db, doctor_id, limit)
        
        results = []
        for presc in prescriptions:
            results.append({
                "id": presc.id,  # type: ignore
                "patient_id": presc.patient_id,  # type: ignore
                "diagnosis": presc.diagnosis,  # type: ignore
                "medicines_count": len(presc.medicines),  # type: ignore
                "created_at": presc.created_at.isoformat()  # type: ignore
            })
        
        return {
            "success": True,
            "doctor_id": doctor_id,
            "prescriptions": results,
            "count": len(results)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve prescriptions: {str(e)}"
        )


@router.patch("/{prescription_id}", response_model=dict)
async def update_prescription(
    prescription_id: int,
    prescription_data: PrescriptionUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_doctor)
):
    """
    Update a prescription (Doctor only).
    
    Only the prescribing doctor can update their prescription.
    """
    try:
        # Convert medicines if provided
        medicines_list = None
        if prescription_data.medicines:
            medicines_list = [medicine.model_dump() for medicine in prescription_data.medicines]
        
        prescription = PrescriptionService.update_prescription(
            db=db,
            prescription_id=prescription_id,
            current_user=current_user,
            diagnosis=prescription_data.diagnosis,
            medicines=medicines_list,
            instructions=prescription_data.instructions,
            follow_up_date=prescription_data.follow_up_date
        )
        
        return {
            "success": True,
            "message": "Prescription updated successfully",
            "prescription_id": prescription.id  # type: ignore
        }
        
    except (NotFoundError, AuthorizationError, ValidationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update prescription: {str(e)}"
        )


@router.post("/{prescription_id}/generate-pdf", response_model=dict)
async def generate_prescription_pdf(
    prescription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Generate PDF for a prescription.
    
    Creates a professional PDF document with:
    - Hospital branding
    - Patient and doctor details
    - Diagnosis
    - Medicines table
    - Instructions
    - Doctor signature
    
    Medical staff only.
    """
    try:
        # Get prescription summary
        prescription_summary = PrescriptionService.get_prescription_summary(db, prescription_id)
        
        # Generate PDF
        pdf_path = PDFService.generate_prescription_pdf(prescription_summary)
        
        # Update prescription with PDF path
        PrescriptionService.set_pdf_path(db, prescription_id, pdf_path)
        
        return {
            "success": True,
            "message": "PDF generated successfully",
            "prescription_id": prescription_id,
            "pdf_path": pdf_path
        }
        
    except (NotFoundError, ValidationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate PDF: {str(e)}"
        )


@router.get("/{prescription_id}/pdf", response_class=FileResponse)
async def download_prescription_pdf(
    prescription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Download prescription PDF.
    
    **Authorization:**
    - Patients can download their own prescriptions
    - Medical staff can download all prescriptions
    
    If PDF doesn't exist, it will be generated automatically.
    """
    try:
        prescription = PrescriptionService.get_prescription_by_id(db, prescription_id)
        
        # Authorization check
        if current_user.role == UserRole.PATIENT:  # type: ignore
            if prescription.patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Not authorized to download this prescription")
        
        # Check if PDF exists, generate if not
        if not prescription.pdf_path or not os.path.exists(prescription.pdf_path):  # type: ignore
            prescription_summary = PrescriptionService.get_prescription_summary(db, prescription_id)
            pdf_path = PDFService.generate_prescription_pdf(prescription_summary)
            PrescriptionService.set_pdf_path(db, prescription_id, pdf_path)
        else:
            pdf_path = prescription.pdf_path  # type: ignore
        
        # Return PDF file
        return FileResponse(
            path=pdf_path,
            media_type="application/pdf",
            filename=f"prescription_{prescription_id}.pdf"
        )
        
    except (NotFoundError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download PDF: {str(e)}"
        )


@router.get("/search/", response_model=dict)
async def search_prescriptions(
    q: str = Query(..., min_length=2, description="Search query"),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Search prescriptions by diagnosis or patient name.
    
    Medical staff only.
    """
    try:
        prescriptions = PrescriptionService.search_prescriptions(db, q, limit)
        
        results = []
        for presc in prescriptions:
            results.append({
                "id": presc.id,  # type: ignore
                "patient_id": presc.patient_id,  # type: ignore
                "doctor_id": presc.doctor_id,  # type: ignore
                "diagnosis": presc.diagnosis,  # type: ignore
                "medicines_count": len(presc.medicines),  # type: ignore
                "created_at": presc.created_at.isoformat()  # type: ignore
            })
        
        return {
            "success": True,
            "query": q,
            "results": results,
            "count": len(results)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )

# Made with Bob
