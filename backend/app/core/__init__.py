"""
Core module
Contains security, constants, and exceptions
"""

from app.core.constants import (
    UserRole,
    PatientType,
    PatientStatus,
    AppointmentStatus,
    VitalsSource,
    TriageSeverity,
    VALID_STATUS_TRANSITIONS,
    VALID_APPOINTMENT_TRANSITIONS,
    VITAL_RANGES,
    CRITICAL_VITAL_RANGES
)
from app.core.security import (
    hash_password,
    verify_password,
    generate_session_id,
    create_session_expiry,
    is_session_expired,
    validate_password_strength
)
from app.core.exceptions import (
    AppException,
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    ValidationError,
    ConflictError,
    InvalidStateTransitionError,
    TriageServiceError,
    TokenAssignmentError,
    to_http_exception
)

__all__ = [
    # Constants
    "UserRole",
    "PatientType",
    "PatientStatus",
    "AppointmentStatus",
    "VitalsSource",
    "TriageSeverity",
    "VALID_STATUS_TRANSITIONS",
    "VALID_APPOINTMENT_TRANSITIONS",
    "VITAL_RANGES",
    "CRITICAL_VITAL_RANGES",
    # Security
    "hash_password",
    "verify_password",
    "generate_session_id",
    "create_session_expiry",
    "is_session_expired",
    "validate_password_strength",
    # Exceptions
    "AppException",
    "AuthenticationError",
    "AuthorizationError",
    "NotFoundError",
    "ValidationError",
    "ConflictError",
    "InvalidStateTransitionError",
    "TriageServiceError",
    "TokenAssignmentError",
    "to_http_exception"
]

# Made with Bob
