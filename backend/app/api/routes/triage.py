"""
Triage API Routes
Handles AI-powered patient triage and severity assessment
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from app.database import get_db
from app.services.triage_service import TriageService
from app.services.vitals_service import VitalsService
from app.api.dependencies import (
    get_current_active_user,
    require_nurse,
    require_medical_staff
)
from app.models.user import User
from app.core.constants import SeverityLevel
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    AuthorizationError,
    to_http_exception
)


router = APIRouter(prefix="/triage", tags=["Triage"])


# Request/Response Schemas
class TriageAnalyzeRequest(BaseModel):
    """Schema for triage analysis request"""
    patient_id: int
    symptoms: Optional[str] = None


class TriageOverrideRequest(BaseModel):
    """Schema for nurse override request"""
    new_severity: SeverityLevel
    override_reason: str


@router.post("/analyze", response_model=dict, status_code=status.HTTP_201_CREATED)
async def analyze_patient_triage(
    request: TriageAnalyzeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Analyze patient using AI triage agent.
    
    **Process:**
    1. Gets latest vitals for patient (prioritizes nurse-verified)
    2. Sends vitals + symptoms to AI agent (Llama 3.2)
    3. AI returns severity assessment (SEVERE or NORMAL)
    4. Falls back to rule-based triage if AI unavailable
    
    **Severity Levels:**
    - **SEVERE**: Requires emergency care, gets priority token (1-19)
    - **NORMAL**: Outpatient care, gets regular token (20+)
    
    Medical staff only.
    """
    try:
        # Get vitals for triage (prioritizes nurse-verified)
        vitals = VitalsService.get_vitals_for_triage(db, request.patient_id)
        
        if not vitals:
            raise ValidationError("No vitals found for patient. Please record vitals first.")
        
        # Perform AI triage analysis
        triage_result = await TriageService.analyze_patient(
            db=db,
            patient_id=request.patient_id,
            vitals=vitals,
            symptoms=request.symptoms
        )
        
        return {
            "success": True,
            "message": "Triage analysis completed",
            "triage_id": triage_result.id,  # type: ignore
            "severity": triage_result.severity.value,  # type: ignore
            "confidence_score": triage_result.confidence_score,  # type: ignore
            "ai_reasoning": triage_result.ai_reasoning,  # type: ignore
            "recommendations": triage_result.recommendations,  # type: ignore
            "is_overridden": triage_result.is_overridden,  # type: ignore
            "vitals_used": {
                "id": vitals.id,  # type: ignore
                "source": vitals.source.value,  # type: ignore
                "spo2": vitals.spo2,  # type: ignore
                "heart_rate": vitals.heart_rate,  # type: ignore
                "bp_systolic": vitals.bp_systolic,  # type: ignore
                "bp_diastolic": vitals.bp_diastolic,  # type: ignore
                "temperature": vitals.temperature,  # type: ignore
                "respiratory_rate": vitals.respiratory_rate  # type: ignore
            }
        }
        
    except (NotFoundError, ValidationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Triage analysis failed: {str(e)}"
        )


@router.post("/{triage_id}/override", response_model=dict)
async def override_triage_result(
    triage_id: int,
    override_data: TriageOverrideRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_nurse)
):
    """
    Override AI triage decision (Nurse only).
    
    Allows nurses to override the AI's severity assessment based on
    clinical judgment. Requires a reason for the override.
    
    **Use cases:**
    - AI missed critical symptoms
    - Patient condition changed
    - Clinical judgment differs from AI assessment
    """
    try:
        triage_result = TriageService.override_triage(
            db=db,
            triage_id=triage_id,
            new_severity=override_data.new_severity,
            override_reason=override_data.override_reason,
            nurse=current_user
        )
        
        return {
            "success": True,
            "message": "Triage result overridden successfully",
            "triage_id": triage_result.id,  # type: ignore
            "original_severity": triage_result.severity.value,  # type: ignore
            "new_severity": override_data.new_severity.value,
            "override_reason": triage_result.override_reason,  # type: ignore
            "overridden_by": current_user.full_name,  # type: ignore
            "overridden_at": triage_result.overridden_at.isoformat()  # type: ignore
        }
        
    except (NotFoundError, ValidationError, AuthorizationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Override failed: {str(e)}"
        )


@router.get("/patient/{patient_id}", response_model=dict)
async def get_patient_triage(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get latest triage result for a patient.
    
    Medical staff only.
    """
    try:
        triage_result = TriageService.get_triage_by_patient(db, patient_id)
        
        if not triage_result:
            return {
                "success": True,
                "message": "No triage result found for this patient",
                "triage": None
            }
        
        return {
            "success": True,
            "triage": {
                "id": triage_result.id,  # type: ignore
                "patient_id": triage_result.patient_id,  # type: ignore
                "severity": triage_result.severity.value,  # type: ignore
                "confidence_score": triage_result.confidence_score,  # type: ignore
                "ai_reasoning": triage_result.ai_reasoning,  # type: ignore
                "recommendations": triage_result.recommendations,  # type: ignore
                "is_overridden": triage_result.is_overridden,  # type: ignore
                "override_reason": triage_result.override_reason,  # type: ignore
                "overridden_by_id": triage_result.overridden_by_id,  # type: ignore
                "created_at": triage_result.created_at.isoformat()  # type: ignore
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve triage result: {str(e)}"
        )


@router.get("/{triage_id}", response_model=dict)
async def get_triage_by_id(
    triage_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get triage result by ID.
    
    Medical staff only.
    """
    try:
        triage_result = TriageService.get_triage_by_id(db, triage_id)
        
        return {
            "success": True,
            "triage": {
                "id": triage_result.id,  # type: ignore
                "patient_id": triage_result.patient_id,  # type: ignore
                "vitals_id": triage_result.vitals_id,  # type: ignore
                "severity": triage_result.severity.value,  # type: ignore
                "confidence_score": triage_result.confidence_score,  # type: ignore
                "ai_reasoning": triage_result.ai_reasoning,  # type: ignore
                "recommendations": triage_result.recommendations,  # type: ignore
                "is_overridden": triage_result.is_overridden,  # type: ignore
                "override_reason": triage_result.override_reason,  # type: ignore
                "overridden_by_id": triage_result.overridden_by_id,  # type: ignore
                "overridden_at": triage_result.overridden_at.isoformat() if triage_result.overridden_at else None,  # type: ignore
                "created_at": triage_result.created_at.isoformat()  # type: ignore
            }
        }
        
    except NotFoundError as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve triage result: {str(e)}"
        )


@router.get("/severe/list", response_model=dict)
async def get_severe_cases(
    limit: int = Query(50, ge=1, le=100, description="Maximum number of results"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get all severe triage cases.
    
    Returns patients with SEVERE severity assessment, ordered by most recent.
    Useful for emergency department monitoring.
    
    Medical staff only.
    """
    try:
        severe_cases = TriageService.get_severe_cases(db, limit)
        
        results = []
        for triage in severe_cases:
            results.append({
                "triage_id": triage.id,  # type: ignore
                "patient_id": triage.patient_id,  # type: ignore
                "severity": triage.severity.value,  # type: ignore
                "confidence_score": triage.confidence_score,  # type: ignore
                "ai_reasoning": triage.ai_reasoning,  # type: ignore
                "recommendations": triage.recommendations,  # type: ignore
                "is_overridden": triage.is_overridden,  # type: ignore
                "created_at": triage.created_at.isoformat()  # type: ignore
            })
        
        return {
            "success": True,
            "severe_cases": results,
            "count": len(results)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve severe cases: {str(e)}"
        )


@router.get("/statistics/summary", response_model=dict)
async def get_triage_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_medical_staff)
):
    """
    Get triage statistics summary.
    
    Returns counts of SEVERE vs NORMAL cases, override statistics, etc.
    Medical staff only.
    """
    try:
        from app.models.triage import TriageResult
        from sqlalchemy import func
        
        # Count by severity
        severity_counts = db.query(
            TriageResult.severity,
            func.count(TriageResult.id)
        ).group_by(TriageResult.severity).all()
        
        # Count overrides
        override_count = db.query(TriageResult).filter(
            TriageResult.is_overridden == True
        ).count()
        
        # Total triages
        total_count = db.query(TriageResult).count()
        
        severity_dict = {severity.value: count for severity, count in severity_counts}
        
        return {
            "success": True,
            "statistics": {
                "total_triages": total_count,
                "severe_cases": severity_dict.get("SEVERE", 0),
                "normal_cases": severity_dict.get("NORMAL", 0),
                "overridden_cases": override_count,
                "override_percentage": round((override_count / total_count * 100), 2) if total_count > 0 else 0
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve statistics: {str(e)}"
        )

# Made with Bob
