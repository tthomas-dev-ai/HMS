"""
Prescription Service
Handles prescription creation and management
"""

from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.models.prescription import Prescription
from app.models.patient import Patient
from app.models.user import User
from app.models.appointment import Appointment
from app.core.constants import UserRole, AppointmentStatus
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    AuthorizationError
)


class PrescriptionService:
    """Service for handling prescription operations"""
    
    @staticmethod
    def create_prescription(
        db: Session,
        patient_id: int,
        doctor_id: int,
        appointment_id: Optional[int],
        diagnosis: str,
        medicines: List[dict],
        instructions: Optional[str] = None,
        follow_up_date: Optional[datetime] = None
    ) -> Prescription:
        """
        Create a new prescription.
        
        Args:
            db: Database session
            patient_id: Patient ID
            doctor_id: Doctor ID
            appointment_id: Optional appointment ID
            diagnosis: Diagnosis text
            medicines: List of medicine dictionaries with name, dosage, frequency, duration
            instructions: Additional instructions
            follow_up_date: Optional follow-up date
            
        Returns:
            Created prescription object
            
        Raises:
            NotFoundError: If patient or doctor not found
            ValidationError: If data is invalid
        """
        # Verify patient exists
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise NotFoundError(f"Patient with ID {patient_id} not found")
        
        # Verify doctor exists and has correct role
        doctor = db.query(User).filter(User.id == doctor_id).first()
        if not doctor:
            raise NotFoundError(f"Doctor with ID {doctor_id} not found")
        
        if doctor.role != UserRole.DOCTOR:  # type: ignore
            raise ValidationError(f"User {doctor_id} is not a doctor")
        
        # Verify appointment if provided
        if appointment_id:
            appointment = db.query(Appointment).filter(
                Appointment.id == appointment_id
            ).first()
            if not appointment:
                raise NotFoundError(f"Appointment with ID {appointment_id} not found")
        
        # Validate medicines list
        if not medicines or len(medicines) == 0:
            raise ValidationError("At least one medicine is required")
        
        for medicine in medicines:
            if not medicine.get("name"):
                raise ValidationError("Medicine name is required")
            if not medicine.get("dosage"):
                raise ValidationError("Medicine dosage is required")
        
        # Create prescription
        prescription = Prescription(
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_id=appointment_id,
            diagnosis=diagnosis,
            medicines=medicines,
            instructions=instructions,
            follow_up_date=follow_up_date
        )
        
        db.add(prescription)
        db.commit()
        db.refresh(prescription)
        
        return prescription
    
    @staticmethod
    def get_prescription_by_id(
        db: Session,
        prescription_id: int
    ) -> Prescription:
        """
        Get prescription by ID.
        
        Args:
            db: Database session
            prescription_id: Prescription ID
            
        Returns:
            Prescription object
            
        Raises:
            NotFoundError: If prescription not found
        """
        prescription = db.query(Prescription).filter(
            Prescription.id == prescription_id
        ).first()
        
        if not prescription:
            raise NotFoundError(f"Prescription with ID {prescription_id} not found")
        
        return prescription
    
    @staticmethod
    def get_prescriptions_by_patient(
        db: Session,
        patient_id: int,
        limit: int = 10
    ) -> List[Prescription]:
        """
        Get prescriptions for a patient.
        
        Args:
            db: Database session
            patient_id: Patient ID
            limit: Maximum number of results
            
        Returns:
            List of prescriptions
        """
        prescriptions = db.query(Prescription).filter(
            Prescription.patient_id == patient_id
        ).order_by(Prescription.created_at.desc()).limit(limit).all()
        
        return prescriptions
    
    @staticmethod
    def get_prescriptions_by_doctor(
        db: Session,
        doctor_id: int,
        limit: int = 50
    ) -> List[Prescription]:
        """
        Get prescriptions created by a doctor.
        
        Args:
            db: Database session
            doctor_id: Doctor ID
            limit: Maximum number of results
            
        Returns:
            List of prescriptions
        """
        prescriptions = db.query(Prescription).filter(
            Prescription.doctor_id == doctor_id
        ).order_by(Prescription.created_at.desc()).limit(limit).all()
        
        return prescriptions
    
    @staticmethod
    def update_prescription(
        db: Session,
        prescription_id: int,
        current_user: User,
        diagnosis: Optional[str] = None,
        medicines: Optional[List[dict]] = None,
        instructions: Optional[str] = None,
        follow_up_date: Optional[datetime] = None
    ) -> Prescription:
        """
        Update a prescription.
        
        Args:
            db: Database session
            prescription_id: Prescription ID
            current_user: User making the update
            diagnosis: Updated diagnosis
            medicines: Updated medicines list
            instructions: Updated instructions
            follow_up_date: Updated follow-up date
            
        Returns:
            Updated prescription object
            
        Raises:
            NotFoundError: If prescription not found
            AuthorizationError: If user not authorized
        """
        prescription = PrescriptionService.get_prescription_by_id(db, prescription_id)
        
        # Only the prescribing doctor can update
        if current_user.id != prescription.doctor_id:  # type: ignore
            raise AuthorizationError("Only the prescribing doctor can update this prescription")
        
        # Update fields
        if diagnosis is not None:
            prescription.diagnosis = diagnosis  # type: ignore
        if medicines is not None:
            if len(medicines) == 0:
                raise ValidationError("At least one medicine is required")
            prescription.medicines = medicines  # type: ignore
        if instructions is not None:
            prescription.instructions = instructions  # type: ignore
        if follow_up_date is not None:
            prescription.follow_up_date = follow_up_date  # type: ignore
        
        db.commit()
        db.refresh(prescription)
        
        return prescription
    
    @staticmethod
    def set_pdf_path(
        db: Session,
        prescription_id: int,
        pdf_path: str
    ) -> Prescription:
        """
        Set the PDF path for a prescription.
        
        Args:
            db: Database session
            prescription_id: Prescription ID
            pdf_path: Path to generated PDF
            
        Returns:
            Updated prescription object
            
        Raises:
            NotFoundError: If prescription not found
        """
        prescription = PrescriptionService.get_prescription_by_id(db, prescription_id)
        
        prescription.pdf_path = pdf_path  # type: ignore
        
        db.commit()
        db.refresh(prescription)
        
        return prescription
    
    @staticmethod
    def get_prescription_summary(
        db: Session,
        prescription_id: int
    ) -> dict:
        """
        Get a formatted summary of a prescription.
        
        Args:
            db: Database session
            prescription_id: Prescription ID
            
        Returns:
            Dictionary with prescription summary
        """
        prescription = PrescriptionService.get_prescription_by_id(db, prescription_id)
        
        # Get related data
        patient = db.query(Patient).filter(Patient.id == prescription.patient_id).first()  # type: ignore
        doctor = db.query(User).filter(User.id == prescription.doctor_id).first()  # type: ignore
        
        return {
            "prescription_id": prescription.id,  # type: ignore
            "date": prescription.created_at.strftime("%Y-%m-%d %H:%M"),  # type: ignore
            "patient": {
                "name": patient.full_name if patient else "Unknown",  # type: ignore
                "id": patient.id if patient else None  # type: ignore
            },
            "doctor": {
                "name": doctor.full_name if doctor else "Unknown",  # type: ignore
                "id": doctor.id if doctor else None  # type: ignore
            },
            "diagnosis": prescription.diagnosis,  # type: ignore
            "medicines": prescription.medicines,  # type: ignore
            "instructions": prescription.instructions,  # type: ignore
            "follow_up_date": prescription.follow_up_date.strftime("%Y-%m-%d") if prescription.follow_up_date else None,  # type: ignore
            "pdf_available": bool(prescription.pdf_path)  # type: ignore
        }
    
    @staticmethod
    def search_prescriptions(
        db: Session,
        query: str,
        limit: int = 50
    ) -> List[Prescription]:
        """
        Search prescriptions by diagnosis or patient name.
        
        Args:
            db: Database session
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching prescriptions
        """
        search_pattern = f"%{query}%"
        
        prescriptions = db.query(Prescription).join(Patient).filter(
            (Prescription.diagnosis.ilike(search_pattern)) |  # type: ignore
            (Patient.full_name.ilike(search_pattern))  # type: ignore
        ).order_by(Prescription.created_at.desc()).limit(limit).all()
        
        return prescriptions

# Made with Bob
