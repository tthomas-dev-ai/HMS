"""
Appointment Service
Handles appointment scheduling and management
"""

from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta

from app.models.appointment import Appointment
from app.models.patient import Patient
from app.models.user import User
from app.core.constants import AppointmentStatus, PatientStatus, UserRole
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    AuthorizationError,
    ConflictError
)


class AppointmentService:
    """Service for handling appointment operations"""
    
    @staticmethod
    def create_appointment(
        db: Session,
        patient_id: int,
        doctor_id: int,
        scheduled_time: datetime,
        notes: Optional[str] = None
    ) -> Appointment:
        """
        Create a new appointment.
        
        Args:
            db: Database session
            patient_id: Patient ID
            doctor_id: Doctor ID
            scheduled_time: Scheduled appointment time
            notes: Optional notes
            
        Returns:
            Created appointment object
            
        Raises:
            NotFoundError: If patient or doctor not found
            ValidationError: If scheduled time is invalid
            ConflictError: If doctor already has appointment at that time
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
        
        # Validate scheduled time is in the future
        if scheduled_time <= datetime.utcnow():
            raise ValidationError("Scheduled time must be in the future")
        
        # Check for conflicting appointments (within 30 minutes)
        time_window_start = scheduled_time - timedelta(minutes=30)
        time_window_end = scheduled_time + timedelta(minutes=30)
        
        conflicting_appointment = db.query(Appointment).filter(
            Appointment.doctor_id == doctor_id,
            Appointment.scheduled_time >= time_window_start,
            Appointment.scheduled_time <= time_window_end,
            Appointment.status.in_([
                AppointmentStatus.BOOKED,
                AppointmentStatus.WAITING,
                AppointmentStatus.IN_CONSULTATION
            ])
        ).first()
        
        if conflicting_appointment:
            raise ConflictError(
                f"Doctor already has an appointment at {scheduled_time}"
            )
        
        # Create appointment
        appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            scheduled_time=scheduled_time,
            status=AppointmentStatus.BOOKED,
            notes=notes
        )
        
        db.add(appointment)
        
        # Update patient status to BOOKED
        patient.status = PatientStatus.BOOKED  # type: ignore
        
        db.commit()
        db.refresh(appointment)
        
        return appointment
    
    @staticmethod
    def get_appointment_by_id(
        db: Session,
        appointment_id: int
    ) -> Appointment:
        """
        Get appointment by ID.
        
        Args:
            db: Database session
            appointment_id: Appointment ID
            
        Returns:
            Appointment object
            
        Raises:
            NotFoundError: If appointment not found
        """
        appointment = db.query(Appointment).filter(
            Appointment.id == appointment_id
        ).first()
        
        if not appointment:
            raise NotFoundError(f"Appointment with ID {appointment_id} not found")
        
        return appointment
    
    @staticmethod
    def get_appointments_by_patient(
        db: Session,
        patient_id: int,
        limit: int = 10
    ) -> List[Appointment]:
        """
        Get appointments for a patient.
        
        Args:
            db: Database session
            patient_id: Patient ID
            limit: Maximum number of results
            
        Returns:
            List of appointments
        """
        appointments = db.query(Appointment).filter(
            Appointment.patient_id == patient_id
        ).order_by(Appointment.scheduled_time.desc()).limit(limit).all()
        
        return appointments
    
    @staticmethod
    def get_appointments_by_doctor(
        db: Session,
        doctor_id: int,
        date: Optional[datetime] = None,
        status: Optional[AppointmentStatus] = None
    ) -> List[Appointment]:
        """
        Get appointments for a doctor.
        
        Args:
            db: Database session
            doctor_id: Doctor ID
            date: Optional date filter
            status: Optional status filter
            
        Returns:
            List of appointments
        """
        query = db.query(Appointment).filter(Appointment.doctor_id == doctor_id)
        
        if date:
            start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = start_of_day + timedelta(days=1)
            query = query.filter(
                Appointment.scheduled_time >= start_of_day,
                Appointment.scheduled_time < end_of_day
            )
        
        if status:
            query = query.filter(Appointment.status == status)
        
        appointments = query.order_by(Appointment.scheduled_time).all()
        
        return appointments
    
    @staticmethod
    def update_appointment_status(
        db: Session,
        appointment_id: int,
        new_status: AppointmentStatus,
        current_user: User
    ) -> Appointment:
        """
        Update appointment status.
        
        Args:
            db: Database session
            appointment_id: Appointment ID
            new_status: New status
            current_user: User making the change
            
        Returns:
            Updated appointment object
            
        Raises:
            NotFoundError: If appointment not found
            AuthorizationError: If user not authorized
            ValidationError: If status transition is invalid
        """
        appointment = AppointmentService.get_appointment_by_id(db, appointment_id)
        
        # Validate status transition
        if not appointment.can_transition_to(new_status):
            raise ValidationError(
                f"Cannot transition from {appointment.status} to {new_status}"
            )
        
        # Authorization check
        # DOCTOR, NURSE, STAFF, and ADMIN can update status
        if current_user.role not in [UserRole.DOCTOR, UserRole.NURSE, UserRole.STAFF, UserRole.ADMIN]:  # type: ignore
            raise AuthorizationError("Not authorized to update appointment status")
        
        # Update appointment status
        appointment.status = new_status  # type: ignore
        
        # Update patient status accordingly
        patient = db.query(Patient).filter(Patient.id == appointment.patient_id).first()  # type: ignore
        if patient:
            if new_status == AppointmentStatus.WAITING:
                patient.status = PatientStatus.WAITING  # type: ignore
            elif new_status == AppointmentStatus.IN_CONSULTATION:
                patient.status = PatientStatus.IN_CONSULTATION  # type: ignore
            elif new_status == AppointmentStatus.COMPLETED:
                patient.status = PatientStatus.COMPLETED  # type: ignore
        
        db.commit()
        db.refresh(appointment)
        
        return appointment
    
    @staticmethod
    def cancel_appointment(
        db: Session,
        appointment_id: int,
        current_user: User,
        cancellation_reason: Optional[str] = None
    ) -> Appointment:
        """
        Cancel an appointment.
        
        Args:
            db: Database session
            appointment_id: Appointment ID
            current_user: User cancelling the appointment
            cancellation_reason: Reason for cancellation
            
        Returns:
            Cancelled appointment object
            
        Raises:
            NotFoundError: If appointment not found
            AuthorizationError: If user not authorized
        """
        appointment = AppointmentService.get_appointment_by_id(db, appointment_id)
        
        # Authorization check
        # Patient can cancel their own appointment, or STAFF/ADMIN can cancel
        is_patient_owner = (
            current_user.role == UserRole.PATIENT and  # type: ignore
            appointment.patient.user_id == current_user.id  # type: ignore
        )
        is_staff = current_user.role in [UserRole.STAFF, UserRole.ADMIN]  # type: ignore
        
        if not (is_patient_owner or is_staff):
            raise AuthorizationError("Not authorized to cancel this appointment")
        
        # Update appointment
        appointment.status = AppointmentStatus.CANCELLED  # type: ignore
        appointment.notes = f"{appointment.notes or ''}\nCancellation reason: {cancellation_reason or 'Not provided'}"  # type: ignore
        
        # Update patient status
        patient = db.query(Patient).filter(Patient.id == appointment.patient_id).first()  # type: ignore
        if patient:
            patient.status = PatientStatus.CANCELLED  # type: ignore
        
        db.commit()
        db.refresh(appointment)
        
        return appointment
    
    @staticmethod
    def reschedule_appointment(
        db: Session,
        appointment_id: int,
        new_scheduled_time: datetime,
        current_user: User
    ) -> Appointment:
        """
        Reschedule an appointment.
        
        Args:
            db: Database session
            appointment_id: Appointment ID
            new_scheduled_time: New scheduled time
            current_user: User rescheduling
            
        Returns:
            Rescheduled appointment object
            
        Raises:
            NotFoundError: If appointment not found
            AuthorizationError: If user not authorized
            ValidationError: If new time is invalid
            ConflictError: If doctor has conflict at new time
        """
        appointment = AppointmentService.get_appointment_by_id(db, appointment_id)
        
        # Authorization check
        is_patient_owner = (
            current_user.role == UserRole.PATIENT and  # type: ignore
            appointment.patient.user_id == current_user.id  # type: ignore
        )
        is_staff = current_user.role in [UserRole.STAFF, UserRole.ADMIN]  # type: ignore
        
        if not (is_patient_owner or is_staff):
            raise AuthorizationError("Not authorized to reschedule this appointment")
        
        # Validate new time is in the future
        if new_scheduled_time <= datetime.utcnow():
            raise ValidationError("New scheduled time must be in the future")
        
        # Check for conflicts
        time_window_start = new_scheduled_time - timedelta(minutes=30)
        time_window_end = new_scheduled_time + timedelta(minutes=30)
        
        conflicting_appointment = db.query(Appointment).filter(
            Appointment.doctor_id == appointment.doctor_id,  # type: ignore
            Appointment.id != appointment_id,
            Appointment.scheduled_time >= time_window_start,
            Appointment.scheduled_time <= time_window_end,
            Appointment.status.in_([
                AppointmentStatus.BOOKED,
                AppointmentStatus.WAITING,
                AppointmentStatus.IN_CONSULTATION
            ])
        ).first()
        
        if conflicting_appointment:
            raise ConflictError(
                f"Doctor already has an appointment at {new_scheduled_time}"
            )
        
        # Update appointment
        appointment.scheduled_time = new_scheduled_time  # type: ignore
        
        db.commit()
        db.refresh(appointment)
        
        return appointment
    
    @staticmethod
    def get_available_slots(
        db: Session,
        doctor_id: int,
        date: datetime,
        slot_duration_minutes: int = 30
    ) -> List[datetime]:
        """
        Get available time slots for a doctor on a given date.
        
        Args:
            db: Database session
            doctor_id: Doctor ID
            date: Date to check
            slot_duration_minutes: Duration of each slot
            
        Returns:
            List of available datetime slots
        """
        # Define working hours (9 AM to 5 PM)
        start_time = date.replace(hour=9, minute=0, second=0, microsecond=0)
        end_time = date.replace(hour=17, minute=0, second=0, microsecond=0)
        
        # Get all booked appointments for the day
        booked_appointments = AppointmentService.get_appointments_by_doctor(
            db, doctor_id, date
        )
        
        booked_times = {
            appt.scheduled_time for appt in booked_appointments  # type: ignore
            if appt.status in [  # type: ignore
                AppointmentStatus.BOOKED,
                AppointmentStatus.WAITING,
                AppointmentStatus.IN_CONSULTATION
            ]
        }
        
        # Generate all possible slots
        available_slots = []
        current_slot = start_time
        
        while current_slot < end_time:
            # Check if slot is available (not within 30 minutes of any booked appointment)
            is_available = True
            for booked_time in booked_times:
                time_diff = abs((current_slot - booked_time).total_seconds() / 60)
                if time_diff < slot_duration_minutes:
                    is_available = False
                    break
            
            if is_available and current_slot > datetime.utcnow():
                available_slots.append(current_slot)
            
            current_slot += timedelta(minutes=slot_duration_minutes)
        
        return available_slots

# Made with Bob
