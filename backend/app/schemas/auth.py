"""
Authentication Schemas
Pydantic models for authentication requests and responses
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from app.schemas.user import UserResponse


class LoginRequest(BaseModel):
    """Schema for login request"""
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=8)


class LoginResponse(BaseModel):
    """Schema for login response"""
    success: bool
    message: str
    session_id: str
    user: UserResponse


class RegisterRequest(BaseModel):
    """Schema for user registration"""
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: str = Field(..., pattern=r"^\+?[0-9\-]+$")
    emergency_contact: Optional[str] = Field(None, pattern=r"^\+?[0-9\-]+$")


class RegisterResponse(BaseModel):
    """Schema for registration response"""
    success: bool
    message: str
    user: UserResponse


class LogoutResponse(BaseModel):
    """Schema for logout response"""
    success: bool
    message: str


class PasswordChangeRequest(BaseModel):
    """Schema for password change"""
    current_password: str = Field(..., min_length=8)
    new_password: str = Field(..., min_length=8)


class PasswordChangeResponse(BaseModel):
    """Schema for password change response"""
    success: bool
    message: str

# Made with Bob
