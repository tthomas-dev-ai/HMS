"""
Pydantic Schemas
Request and response models for API validation
"""

from app.schemas.user import (
    UserBase,
    UserCreate,
    UserUpdate,
    UserResponse,
    UserInDB
)

from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    LogoutResponse,
    PasswordChangeRequest,
    PasswordChangeResponse
)

from app.schemas.patient import (
    PatientBase,
    PatientRegisterRequest,
    PatientResponse,
    PatientUpdateRequest,
    PatientListResponse
)

__all__ = [
    # User schemas
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserInDB",
    # Auth schemas
    "LoginRequest",
    "LoginResponse",
    "RegisterRequest",
    "RegisterResponse",
    "LogoutResponse",
    "PasswordChangeRequest",
    "PasswordChangeResponse",
    # Patient schemas
    "PatientBase",
    "PatientRegisterRequest",
    "PatientResponse",
    "PatientUpdateRequest",
    "PatientListResponse",
]

# Made with Bob
