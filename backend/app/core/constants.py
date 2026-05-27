"""
Application Constants
Centralized constants for the application
"""

from enum import Enum


class UserRole(str, Enum):
    """User roles in the system"""
    PATIENT = "PATIENT"
    DOCTOR = "DOCTOR"
    NURSE = "NURSE"
    STAFF = "STAFF"
    ADMIN = "ADMIN"


class PatientType(str, Enum):
    """Patient registration types"""
    NEW = "NEW"
    EXISTING = "EXISTING"
    GUEST = "GUEST"


class PatientStatus(str, Enum):
    """Patient status throughout the consultation flow"""
    REGISTERED = "REGISTERED"
    BOOKED = "BOOKED"
    WAITING = "WAITING"
    IN_CONSULTATION = "IN_CONSULTATION"
    COMPLETED = "COMPLETED"
    EMERGENCY = "EMERGENCY"
    CANCELLED = "CANCELLED"


class AppointmentStatus(str, Enum):
    """Appointment status"""
    BOOKED = "BOOKED"
    WAITING = "WAITING"
    IN_CONSULTATION = "IN_CONSULTATION"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class VitalsSource(str, Enum):
    """Source of vital signs data"""
    PATIENT = "PATIENT"
    NURSE = "NURSE"


class SeverityLevel(str, Enum):
    """Triage severity levels"""
    SEVERE = "SEVERE"
    NORMAL = "NORMAL"



class TriageSeverity(str, Enum):
    """Triage severity levels"""
    SEVERE = "SEVERE"
    NORMAL = "NORMAL"


# Valid state transitions for patient status
VALID_STATUS_TRANSITIONS = {
    PatientStatus.REGISTERED: [PatientStatus.BOOKED, PatientStatus.EMERGENCY],
    PatientStatus.BOOKED: [PatientStatus.WAITING, PatientStatus.EMERGENCY, PatientStatus.CANCELLED],
    PatientStatus.WAITING: [PatientStatus.IN_CONSULTATION, PatientStatus.EMERGENCY, PatientStatus.CANCELLED],
    PatientStatus.IN_CONSULTATION: [PatientStatus.COMPLETED, PatientStatus.EMERGENCY],
    PatientStatus.COMPLETED: [],
    PatientStatus.EMERGENCY: [PatientStatus.IN_CONSULTATION, PatientStatus.COMPLETED],
    PatientStatus.CANCELLED: []
}

# Valid state transitions for appointments
VALID_APPOINTMENT_TRANSITIONS = {
    AppointmentStatus.BOOKED: [AppointmentStatus.WAITING, AppointmentStatus.CANCELLED],
    AppointmentStatus.WAITING: [AppointmentStatus.IN_CONSULTATION, AppointmentStatus.CANCELLED],
    AppointmentStatus.IN_CONSULTATION: [AppointmentStatus.COMPLETED],
    AppointmentStatus.COMPLETED: [],
    AppointmentStatus.CANCELLED: []
}

# Vital signs normal ranges (for reference)
VITAL_RANGES = {
    "heart_rate": {"min": 60, "max": 100, "unit": "bpm"},
    "bp_systolic": {"min": 90, "max": 120, "unit": "mmHg"},
    "bp_diastolic": {"min": 60, "max": 80, "unit": "mmHg"},
    "spo2": {"min": 95, "max": 100, "unit": "%"},
    "temperature": {"min": 97.0, "max": 99.0, "unit": "°F"},
    "respiratory_rate": {"min": 12, "max": 20, "unit": "breaths/min"}
}

# Critical vital ranges (triggers SEVERE triage)
CRITICAL_VITAL_RANGES = {
    "heart_rate": {"min": 40, "max": 130},
    "bp_systolic": {"min": 90, "max": 180},
    "spo2": {"min": 90, "max": 100},
    "temperature_f": {"min": 95.0, "max": 104.0},
    "respiratory_rate": {"min": 10, "max": 30}
}

# Made with Bob
