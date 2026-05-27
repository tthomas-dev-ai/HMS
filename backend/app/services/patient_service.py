"""
Patient Service
Handles patient registration, management, and status updates
"""

from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.models.patient import Patient
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientUpdate
from app.core.constants import PatientType, PatientStatus
from app.core.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError,
    AuthorizationError
)


class PatientService:
    """Service for handling patient operations"""
    
    @staticmethod
    def register_patient(
        db: Session,
        patient_data: PatientCreate,
        user_id: Optional[int] = None
    ) -> Patient:
        """
        Register a new patient.
        
        Args:
            db: Database session
            patient_data: Patient registration data
            user_id: Optional user ID for existing users
            
        Returns:
            Created patient object
            
        Raises:
            ConflictError: If patient already registered
            ValidationError: If data is invalid
        """
        # Validate patient type
        if patient_data.patient_type not in [PatientType.NEW, PatientType.EXISTING, PatientType.GUEST]:
            raise ValidationError(f"Invalid patient type: {patient_data.patient_type}")
        
        # For EXISTING patients, user_id must be provided
        if patient_data.patient_type == PatientType.EXISTING and not user_id:
            raise ValidationError("User ID required for existing patients")
        
        # Check if user already has an active patient record
        if user_id:
            existing_patient = db.query(Patient).filter(
                Patient.user_id == user_id,
                Patient.status.in_([
                    PatientStatus.REGISTERED,
                    PatientStatus.BOOKED,
                    PatientStatus.WAITING,
                    PatientStatus.IN_CONSULTATION
                ])
            ).first()
            
            if existing_patient:
                raise ConflictError("Patient already has an active registration")
        
        # For GUEST patients, check if email/phone combination exists
        if patient_data.patient_type == PatientType.GUEST:
            existing_guest = db.query(Patient).filter(
                Patient.guest_email == patient_data.email,
                Patient.guest_phone == patient_data.phone,
                Patient.patient_type == PatientType.GUEST,
                Patient.status.in_([
                    PatientStatus.REGISTERED,
                    PatientStatus.BOOKED,
                    PatientStatus.WAITING,
                    PatientStatus.IN_CONSULTATION
                ])
            ).first()
            
            if existing_guest:
                raise ConflictError("Guest patient with this email/phone already registered")
        
        # Create new patient
        if patient_data.patient_type == PatientType.GUEST:
            # For GUEST patients, use guest_ fields
            new_patient = Patient(
                user_id=None,
                patient_type=patient_data.patient_type,
                guest_name=patient_data.full_name,
                guest_email=patient_data.email,
                guest_phone=patient_data.phone,
                symptoms=patient_data.symptoms,
                is_vip=patient_data.is_vip,
                status=PatientStatus.REGISTERED
            )
        else:
            # For NEW/EXISTING patients, link to user
            new_patient = Patient(
                user_id=user_id,
                patient_type=patient_data.patient_type,
                symptoms=patient_data.symptoms,
                is_vip=patient_data.is_vip,
                status=PatientStatus.REGISTERED
            )
        
        db.add(new_patient)
        db.commit()
        db.refresh(new_patient)
        
        return new_patient
    
    @staticmethod
    def get_patient_by_id(db: Session, patient_id: int) -> Patient:
        """
        Get patient by ID.
        
        Args:
            db: Database session
            patient_id: Patient ID
            
        Returns:
            Patient object
            
        Raises:
            NotFoundError: If patient not found
        """
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        
        if not patient:
            raise NotFoundError(f"Patient with ID {patient_id} not found")
        
        return patient
    
    @staticmethod
    def get_patient_by_user_id(db: Session, user_id: int) -> Optional[Patient]:
        """
        Get active patient record for a user.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Patient object or None
        """
        patient = db.query(Patient).filter(
            Patient.user_id == user_id,
            Patient.status.in_([
                PatientStatus.REGISTERED,
                PatientStatus.BOOKED,
                PatientStatus.WAITING,
                PatientStatus.IN_CONSULTATION
            ])
        ).order_by(Patient.created_at.desc()).first()
        
        return patient
    
    @staticmethod
    def update_patient_status(
        db: Session,
        patient_id: int,
        new_status: PatientStatus,
        current_user: User
    ) -> Patient:
        """
        Update patient status with role-based validation.
        
        Args:
            db: Database session
            patient_id: Patient ID
            new_status: New status
            current_user: User making the change
            
        Returns:
            Updated patient object
            
        Raises:
            NotFoundError: If patient not found
            AuthorizationError: If user not authorized
            ValidationError: If status transition is invalid
        """
        patient = PatientService.get_patient_by_id(db, patient_id)
        
        # Validate status transition
        if not patient.can_transition_to(new_status):
            raise ValidationError(
                f"Cannot transition from {patient.status} to {new_status}"
            )
        
        # Role-based authorization
        from app.core.constants import UserRole
        
        # Only NURSE, DOCTOR, STAFF, and ADMIN can update status
        if current_user.role not in [UserRole.NURSE, UserRole.DOCTOR, UserRole.STAFF, UserRole.ADMIN]:  # type: ignore
            raise AuthorizationError("Not authorized to update patient status")
        
        # Update status
        patient.status = new_status  # type: ignore
        
        # Update timestamps based on status
        if new_status == PatientStatus.WAITING:
            patient.checked_in_at = datetime.utcnow()  # type: ignore
        elif new_status == PatientStatus.IN_CONSULTATION:
            patient.consultation_started_at = datetime.utcnow()  # type: ignore
        elif new_status == PatientStatus.COMPLETED:
            patient.consultation_completed_at = datetime.utcnow()  # type: ignore
        
        db.commit()
        db.refresh(patient)
        
        return patient
    
    @staticmethod
    def update_patient_info(
        db: Session,
        patient_id: int,
        patient_data: PatientUpdate,
        current_user: User
    ) -> Patient:
        """
        Update patient information.
        
        Args:
            db: Database session
            patient_id: Patient ID
            patient_data: Updated patient data
            current_user: User making the change
            
        Returns:
            Updated patient object
            
        Raises:
            NotFoundError: If patient not found
            AuthorizationError: If user not authorized
        """
        patient = PatientService.get_patient_by_id(db, patient_id)
        
        # Authorization check
        from app.core.constants import UserRole
        
        # Patient can update their own info, or NURSE/STAFF/ADMIN can update
        if current_user.role == UserRole.PATIENT:  # type: ignore
            if patient.user_id != current_user.id:  # type: ignore
                raise AuthorizationError("Not authorized to update this patient")
        elif current_user.role not in [UserRole.NURSE, UserRole.STAFF, UserRole.ADMIN]:  # type: ignore
            raise AuthorizationError("Not authorized to update patient information")
        
        # Update fields
        if patient_data.full_name is not None:
            patient.full_name = patient_data.full_name  # type: ignore
        if patient_data.email is not None:
            patient.email = patient_data.email  # type: ignore
        if patient_data.phone is not None:
            patient.phone = patient_data.phone  # type: ignore
        if patient_data.emergency_contact is not None:
            patient.emergency_contact = patient_data.emergency_contact  # type: ignore
        if patient_data.symptoms is not None:
            patient.symptoms = patient_data.symptoms  # type: ignore
        
        db.commit()
        db.refresh(patient)
        
        return patient
    
    @staticmethod
    def get_patients_by_status(
        db: Session,
        status: PatientStatus,
        limit: int = 100
    ) -> List[Patient]:
        """
        Get patients by status.
        
        Args:
            db: Database session
            status: Patient status
            limit: Maximum number of results
            
        Returns:
            List of patients
        """
        patients = db.query(Patient).filter(
            Patient.status == status
        ).order_by(Patient.created_at.desc()).limit(limit).all()
        
        return patients
    
    @staticmethod
    def get_waiting_patients(db: Session) -> List[Patient]:
        """
        Get all patients in waiting status, ordered by token.
        
        Args:
            db: Database session
            
        Returns:
            List of waiting patients
        """
        patients = db.query(Patient).filter(
            Patient.status == PatientStatus.WAITING
        ).order_by(Patient.token_number).all()
        
        return patients
    
    @staticmethod
    def get_patient_queue_position(db: Session, patient_id: int) -> Optional[int]:
        """
        Get patient's position in the queue.
        
        Args:
            db: Database session
            patient_id: Patient ID
            
        Returns:
            Queue position (1-based) or None if not in queue
        """
        patient = PatientService.get_patient_by_id(db, patient_id)
        
        if patient.status != PatientStatus.WAITING or not patient.token_number:  # type: ignore
            return None
        
        # Count patients with lower token numbers
        position = db.query(Patient).filter(
            Patient.status == PatientStatus.WAITING,
            Patient.token_number < patient.token_number  # type: ignore
        ).count()
        
        return position + 1
    
    @staticmethod
    def search_patients(
        db: Session,
        query: str,
        limit: int = 50
    ) -> List[Patient]:
        """
        Search patients by name, email, or phone.
        
        Args:
            db: Database session
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching patients
        """
        search_pattern = f"%{query}%"
        
        patients = db.query(Patient).filter(
            (Patient.full_name.ilike(search_pattern)) |  # type: ignore
            (Patient.email.ilike(search_pattern)) |  # type: ignore
            (Patient.phone.ilike(search_pattern))  # type: ignore
        ).order_by(Patient.created_at.desc()).limit(limit).all()
        
        return patients

# Made with Bob
