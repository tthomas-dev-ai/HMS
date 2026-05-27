"""
Vitals Service
Handles recording and management of patient vital signs
"""

from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.models.vitals import Vitals
from app.models.patient import Patient
from app.models.user import User
from app.core.constants import VitalsSource, UserRole
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    AuthorizationError
)


class VitalsService:
    """Service for handling vitals operations"""
    
    @staticmethod
    def record_vitals(
        db: Session,
        patient_id: int,
        spo2: Optional[int],
        heart_rate: Optional[int],
        bp_systolic: Optional[int],
        bp_diastolic: Optional[int],
        temperature: Optional[float],
        respiratory_rate: Optional[int],
        source: VitalsSource,
        recorded_by_id: Optional[int] = None,
        notes: Optional[str] = None
    ) -> Vitals:
        """
        Record patient vitals.
        
        Args:
            db: Database session
            patient_id: Patient ID
            spo2: Oxygen saturation (%)
            heart_rate: Heart rate (bpm)
            bp_systolic: Systolic blood pressure (mmHg)
            bp_diastolic: Diastolic blood pressure (mmHg)
            temperature: Body temperature (°F)
            respiratory_rate: Respiratory rate (breaths/min)
            source: Source of vitals (PATIENT or NURSE)
            recorded_by_id: ID of user who recorded (for NURSE source)
            notes: Additional notes
            
        Returns:
            Created vitals object
            
        Raises:
            NotFoundError: If patient not found
            ValidationError: If vitals data is invalid
        """
        # Verify patient exists
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise NotFoundError(f"Patient with ID {patient_id} not found")
        
        # Validate vitals ranges
        if spo2 is not None and (spo2 < 0 or spo2 > 100):
            raise ValidationError("SpO2 must be between 0 and 100")
        
        if heart_rate is not None and (heart_rate < 0 or heart_rate > 300):
            raise ValidationError("Heart rate must be between 0 and 300")
        
        if bp_systolic is not None and (bp_systolic < 0 or bp_systolic > 300):
            raise ValidationError("Systolic BP must be between 0 and 300")
        
        if bp_diastolic is not None and (bp_diastolic < 0 or bp_diastolic > 200):
            raise ValidationError("Diastolic BP must be between 0 and 200")
        
        if temperature is not None and (temperature < 90.0 or temperature > 110.0):
            raise ValidationError("Temperature must be between 90 and 110°F")
        
        if respiratory_rate is not None and (respiratory_rate < 0 or respiratory_rate > 60):
            raise ValidationError("Respiratory rate must be between 0 and 60")
        
        # For NURSE source, recorded_by_id is required
        if source == VitalsSource.NURSE and not recorded_by_id:
            raise ValidationError("recorded_by_id required for nurse-recorded vitals")
        
        # Create vitals record
        new_vitals = Vitals(
            patient_id=patient_id,
            spo2=spo2,
            heart_rate=heart_rate,
            bp_systolic=bp_systolic,
            bp_diastolic=bp_diastolic,
            temperature=temperature,
            respiratory_rate=respiratory_rate,
            source=source,
            recorded_by_id=recorded_by_id,
            notes=notes
        )
        
        db.add(new_vitals)
        db.commit()
        db.refresh(new_vitals)
        
        return new_vitals
    
    @staticmethod
    def get_patient_vitals(
        db: Session,
        patient_id: int,
        limit: int = 10
    ) -> List[Vitals]:
        """
        Get vitals history for a patient.
        
        Args:
            db: Database session
            patient_id: Patient ID
            limit: Maximum number of records
            
        Returns:
            List of vitals records
        """
        vitals = db.query(Vitals).filter(
            Vitals.patient_id == patient_id
        ).order_by(Vitals.recorded_at.desc()).limit(limit).all()
        
        return vitals
    
    @staticmethod
    def get_latest_vitals(
        db: Session,
        patient_id: int,
        source: Optional[VitalsSource] = None
    ) -> Optional[Vitals]:
        """
        Get latest vitals for a patient.
        
        Args:
            db: Database session
            patient_id: Patient ID
            source: Optional filter by source
            
        Returns:
            Latest vitals record or None
        """
        query = db.query(Vitals).filter(Vitals.patient_id == patient_id)
        
        if source:
            query = query.filter(Vitals.source == source)
        
        vitals = query.order_by(Vitals.recorded_at.desc()).first()
        
        return vitals
    
    @staticmethod
    def get_nurse_verified_vitals(
        db: Session,
        patient_id: int
    ) -> Optional[Vitals]:
        """
        Get latest nurse-verified vitals for a patient.
        Nurse vitals override patient-entered vitals.
        
        Args:
            db: Database session
            patient_id: Patient ID
            
        Returns:
            Latest nurse vitals or None
        """
        return VitalsService.get_latest_vitals(
            db,
            patient_id,
            source=VitalsSource.NURSE
        )
    
    @staticmethod
    def get_vitals_for_triage(
        db: Session,
        patient_id: int
    ) -> Optional[Vitals]:
        """
        Get vitals to use for triage.
        Prioritizes nurse-verified vitals over patient-entered.
        
        Args:
            db: Database session
            patient_id: Patient ID
            
        Returns:
            Vitals record to use for triage
        """
        # First try to get nurse-verified vitals
        nurse_vitals = VitalsService.get_nurse_verified_vitals(db, patient_id)
        if nurse_vitals:
            return nurse_vitals
        
        # Fall back to patient-entered vitals
        return VitalsService.get_latest_vitals(
            db,
            patient_id,
            source=VitalsSource.PATIENT
        )
    
    @staticmethod
    def update_vitals(
        db: Session,
        vitals_id: int,
        current_user: User,
        spo2: Optional[int] = None,
        heart_rate: Optional[int] = None,
        bp_systolic: Optional[int] = None,
        bp_diastolic: Optional[int] = None,
        temperature: Optional[float] = None,
        respiratory_rate: Optional[int] = None,
        notes: Optional[str] = None
    ) -> Vitals:
        """
        Update vitals record.
        
        Args:
            db: Database session
            vitals_id: Vitals ID
            current_user: User making the update
            spo2: Updated SpO2
            heart_rate: Updated heart rate
            bp_systolic: Updated systolic BP
            bp_diastolic: Updated diastolic BP
            temperature: Updated temperature
            respiratory_rate: Updated respiratory rate
            notes: Updated notes
            
        Returns:
            Updated vitals object
            
        Raises:
            NotFoundError: If vitals not found
            AuthorizationError: If user not authorized
        """
        vitals = db.query(Vitals).filter(Vitals.id == vitals_id).first()
        
        if not vitals:
            raise NotFoundError(f"Vitals with ID {vitals_id} not found")
        
        # Only NURSE can update vitals
        if current_user.role != UserRole.NURSE:  # type: ignore
            raise AuthorizationError("Only nurses can update vitals")
        
        # Update fields
        if spo2 is not None:
            vitals.spo2 = spo2  # type: ignore
        if heart_rate is not None:
            vitals.heart_rate = heart_rate  # type: ignore
        if bp_systolic is not None:
            vitals.bp_systolic = bp_systolic  # type: ignore
        if bp_diastolic is not None:
            vitals.bp_diastolic = bp_diastolic  # type: ignore
        if temperature is not None:
            vitals.temperature = temperature  # type: ignore
        if respiratory_rate is not None:
            vitals.respiratory_rate = respiratory_rate  # type: ignore
        if notes is not None:
            vitals.notes = notes  # type: ignore
        
        db.commit()
        db.refresh(vitals)
        
        return vitals
    
    @staticmethod
    def check_critical_vitals(vitals: Vitals) -> dict:
        """
        Check if vitals indicate critical condition.
        
        Args:
            vitals: Vitals object
            
        Returns:
            Dictionary with critical flags and reasons
        """
        critical_flags = {
            "is_critical": False,
            "reasons": []
        }
        
        # Check SpO2 (critical if < 90%)
        if vitals.spo2 and vitals.spo2 < 90:  # type: ignore
            critical_flags["is_critical"] = True
            critical_flags["reasons"].append(f"Low SpO2: {vitals.spo2}%")
        
        # Check heart rate (critical if < 40 or > 120)
        if vitals.heart_rate:  # type: ignore
            if vitals.heart_rate < 40:  # type: ignore
                critical_flags["is_critical"] = True
                critical_flags["reasons"].append(f"Low heart rate: {vitals.heart_rate} bpm")
            elif vitals.heart_rate > 120:  # type: ignore
                critical_flags["is_critical"] = True
                critical_flags["reasons"].append(f"High heart rate: {vitals.heart_rate} bpm")
        
        # Check blood pressure (critical if systolic < 90 or > 180)
        if vitals.bp_systolic:  # type: ignore
            if vitals.bp_systolic < 90:  # type: ignore
                critical_flags["is_critical"] = True
                critical_flags["reasons"].append(f"Low BP: {vitals.bp_systolic}/{vitals.bp_diastolic or 'N/A'}")
            elif vitals.bp_systolic > 180:  # type: ignore
                critical_flags["is_critical"] = True
                critical_flags["reasons"].append(f"High BP: {vitals.bp_systolic}/{vitals.bp_diastolic or 'N/A'}")
        
        # Check temperature (critical if < 95 or > 103)
        if vitals.temperature:  # type: ignore
            if vitals.temperature < 95.0:  # type: ignore
                critical_flags["is_critical"] = True
                critical_flags["reasons"].append(f"Low temperature: {vitals.temperature}°F")
            elif vitals.temperature > 103.0:  # type: ignore
                critical_flags["is_critical"] = True
                critical_flags["reasons"].append(f"High temperature: {vitals.temperature}°F")
        
        # Check respiratory rate (critical if < 12 or > 25)
        if vitals.respiratory_rate:  # type: ignore
            if vitals.respiratory_rate < 12:  # type: ignore
                critical_flags["is_critical"] = True
                critical_flags["reasons"].append(f"Low respiratory rate: {vitals.respiratory_rate} breaths/min")
            elif vitals.respiratory_rate > 25:  # type: ignore
                critical_flags["is_critical"] = True
                critical_flags["reasons"].append(f"High respiratory rate: {vitals.respiratory_rate} breaths/min")
        
        return critical_flags

# Made with Bob
