"""
Token Service
Handles token assignment for patient queue management
"""

from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, date

from app.models.token import TokenAssignment
from app.models.patient import Patient
from app.models.triage import TriageResult
from app.core.constants import SeverityLevel, PatientStatus
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    TokenAssignmentError
)


class TokenService:
    """Service for handling token assignment operations"""
    
    # Token ranges
    SEVERE_TOKEN_START = 1
    SEVERE_TOKEN_END = 19
    NORMAL_TOKEN_START = 20
    
    @staticmethod
    def assign_token(
        db: Session,
        patient_id: int,
        is_vip: bool = False
    ) -> TokenAssignment:
        """
        Assign a token to a patient based on severity and VIP status.
        
        Token Assignment Rules:
        - Tokens 1-19: Reserved for SEVERE cases or VIP patients
        - Tokens 20+: Regular patients
        
        Args:
            db: Database session
            patient_id: Patient ID
            is_vip: Whether patient is VIP
            
        Returns:
            Token assignment object
            
        Raises:
            NotFoundError: If patient not found
            TokenAssignmentError: If token assignment fails
        """
        # Get patient
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise NotFoundError(f"Patient with ID {patient_id} not found")
        
        # Check if patient already has a token for today
        today = date.today()
        existing_token = db.query(TokenAssignment).filter(
            TokenAssignment.patient_id == patient_id,
            TokenAssignment.assigned_date == today,
            TokenAssignment.is_active == True
        ).first()
        
        if existing_token:
            return existing_token
        
        # Get latest triage result
        triage = db.query(TriageResult).filter(
            TriageResult.patient_id == patient_id
        ).order_by(TriageResult.created_at.desc()).first()
        
        # Determine if patient needs priority token
        is_severe = triage and triage.severity == SeverityLevel.SEVERE  # type: ignore
        needs_priority = is_severe or is_vip
        
        # Get next available token
        if needs_priority:
            token_number = TokenService._get_next_priority_token(db, today)
        else:
            token_number = TokenService._get_next_regular_token(db, today)
        
        # Create token assignment
        token_assignment = TokenAssignment(
            patient_id=patient_id,
            token_number=token_number,
            assigned_date=today,
            is_active=True
        )
        
        db.add(token_assignment)
        
        # Update patient token number
        patient.token_number = token_number  # type: ignore
        
        db.commit()
        db.refresh(token_assignment)
        
        return token_assignment
    
    @staticmethod
    def _get_next_priority_token(db: Session, date: date) -> int:
        """
        Get next available priority token (1-19).
        
        Args:
            db: Database session
            date: Date for token assignment
            
        Returns:
            Next available priority token number
            
        Raises:
            TokenAssignmentError: If all priority tokens are taken
        """
        # Get all assigned priority tokens for today
        assigned_tokens = db.query(TokenAssignment.token_number).filter(
            TokenAssignment.assigned_date == date,
            TokenAssignment.is_active == True,
            TokenAssignment.token_number >= TokenService.SEVERE_TOKEN_START,
            TokenAssignment.token_number <= TokenService.SEVERE_TOKEN_END
        ).all()
        
        assigned_numbers = {token[0] for token in assigned_tokens}
        
        # Find first available token in priority range
        for token_num in range(TokenService.SEVERE_TOKEN_START, TokenService.SEVERE_TOKEN_END + 1):
            if token_num not in assigned_numbers:
                return token_num
        
        # If all priority tokens are taken, raise error
        raise TokenAssignmentError(
            "All priority tokens (1-19) are assigned. Please contact staff."
        )
    
    @staticmethod
    def _get_next_regular_token(db: Session, date: date) -> int:
        """
        Get next available regular token (20+).
        
        Args:
            db: Database session
            date: Date for token assignment
            
        Returns:
            Next available regular token number
        """
        # Get highest token number for today
        max_token = db.query(TokenAssignment.token_number).filter(
            TokenAssignment.assigned_date == date,
            TokenAssignment.is_active == True,
            TokenAssignment.token_number >= TokenService.NORMAL_TOKEN_START
        ).order_by(TokenAssignment.token_number.desc()).first()
        
        if max_token:
            return max_token[0] + 1
        else:
            return TokenService.NORMAL_TOKEN_START
    
    @staticmethod
    def get_token_by_patient(
        db: Session,
        patient_id: int
    ) -> Optional[TokenAssignment]:
        """
        Get active token for a patient.
        
        Args:
            db: Database session
            patient_id: Patient ID
            
        Returns:
            Token assignment or None
        """
        today = date.today()
        token = db.query(TokenAssignment).filter(
            TokenAssignment.patient_id == patient_id,
            TokenAssignment.assigned_date == today,
            TokenAssignment.is_active == True
        ).first()
        
        return token
    
    @staticmethod
    def get_token_by_number(
        db: Session,
        token_number: int,
        date: Optional[date] = None
    ) -> Optional[TokenAssignment]:
        """
        Get token assignment by token number.
        
        Args:
            db: Database session
            token_number: Token number
            date: Date (defaults to today)
            
        Returns:
            Token assignment or None
        """
        if date is None:
            date = datetime.today().date()
        
        token = db.query(TokenAssignment).filter(
            TokenAssignment.token_number == token_number,
            TokenAssignment.assigned_date == date,
            TokenAssignment.is_active == True
        ).first()
        
        return token
    
    @staticmethod
    def get_active_tokens(
        db: Session,
        date: Optional[date] = None,
        priority_only: bool = False
    ) -> list[TokenAssignment]:
        """
        Get all active tokens for a date.
        
        Args:
            db: Database session
            date: Date (defaults to today)
            priority_only: Only return priority tokens
            
        Returns:
            List of token assignments
        """
        if date is None:
            date = datetime.today().date()
        
        query = db.query(TokenAssignment).filter(
            TokenAssignment.assigned_date == date,
            TokenAssignment.is_active == True
        )
        
        if priority_only:
            query = query.filter(TokenAssignment.is_priority == True)
        
        tokens = query.order_by(TokenAssignment.token_number).all()
        
        return tokens
    
    @staticmethod
    def deactivate_token(
        db: Session,
        token_id: int
    ) -> TokenAssignment:
        """
        Deactivate a token (when patient consultation is complete).
        
        Args:
            db: Database session
            token_id: Token assignment ID
            
        Returns:
            Updated token assignment
            
        Raises:
            NotFoundError: If token not found
        """
        token = db.query(TokenAssignment).filter(TokenAssignment.id == token_id).first()
        
        if not token:
            raise NotFoundError(f"Token with ID {token_id} not found")
        
        token.is_active = False  # type: ignore
        db.commit()
        db.refresh(token)
        
        return token
    
    @staticmethod
    def get_queue_statistics(
        db: Session,
        date: Optional[date] = None
    ) -> dict:
        """
        Get queue statistics for a date.
        
        Args:
            db: Database session
            date: Date (defaults to today)
            
        Returns:
            Dictionary with queue statistics
        """
        if date is None:
            date = datetime.today().date()
        
        # Get all active tokens
        all_tokens = TokenService.get_active_tokens(db, date)
        priority_tokens = [t for t in all_tokens if t.is_priority]  # type: ignore
        regular_tokens = [t for t in all_tokens if not t.is_priority]  # type: ignore
        
        # Get patients in different statuses
        waiting_patients = db.query(Patient).join(TokenAssignment).filter(
            TokenAssignment.assigned_date == date,
            TokenAssignment.is_active == True,
            Patient.status == PatientStatus.WAITING
        ).count()
        
        in_consultation = db.query(Patient).join(TokenAssignment).filter(
            TokenAssignment.assigned_date == date,
            TokenAssignment.is_active == True,
            Patient.status == PatientStatus.IN_CONSULTATION
        ).count()
        
        completed = db.query(Patient).join(TokenAssignment).filter(
            TokenAssignment.assigned_date == date,
            Patient.status == PatientStatus.COMPLETED
        ).count()
        
        return {
            "date": date.isoformat(),
            "total_tokens": len(all_tokens),
            "priority_tokens": len(priority_tokens),
            "regular_tokens": len(regular_tokens),
            "priority_slots_available": TokenService.SEVERE_TOKEN_END - len(priority_tokens),
            "waiting": waiting_patients,
            "in_consultation": in_consultation,
            "completed": completed
        }
    
    @staticmethod
    def reassign_token(
        db: Session,
        patient_id: int,
        new_priority: bool
    ) -> TokenAssignment:
        """
        Reassign token to a patient (e.g., when severity changes).
        
        Args:
            db: Database session
            patient_id: Patient ID
            new_priority: New priority status
            
        Returns:
            New token assignment
            
        Raises:
            NotFoundError: If patient not found
        """
        # Deactivate current token
        current_token = TokenService.get_token_by_patient(db, patient_id)
        if current_token:
            TokenService.deactivate_token(db, current_token.id)  # type: ignore
        
        # Assign new token
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise NotFoundError(f"Patient with ID {patient_id} not found")
        
        return TokenService.assign_token(db, patient_id, is_vip=new_priority)

# Made with Bob
