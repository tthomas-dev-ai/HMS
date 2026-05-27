"""
Security Utilities
Password hashing, session management, and authentication helpers
"""

from passlib.context import CryptContext
from datetime import datetime, timedelta
import secrets
from typing import Optional
from app.config import settings

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against
        
    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def generate_session_id() -> str:
    """
    Generate a secure random session ID.
    
    Returns:
        URL-safe random string (32 bytes)
    """
    return secrets.token_urlsafe(32)


def create_session_expiry(hours: Optional[int] = None) -> datetime:
    """
    Create session expiry timestamp.
    
    Args:
        hours: Number of hours until expiry (default from settings)
        
    Returns:
        Datetime object for session expiry
    """
    if hours is None:
        hours = settings.SESSION_EXPIRE_HOURS
    return datetime.utcnow() + timedelta(hours=hours)


def is_session_expired(expires_at: datetime) -> bool:
    """
    Check if a session has expired.
    
    Args:
        expires_at: Session expiry datetime
        
    Returns:
        True if expired, False otherwise
    """
    return datetime.utcnow() > expires_at


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password strength.
    
    Args:
        password: Password to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"
    
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"
    
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit"
    
    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        return False, "Password must contain at least one special character"
    
    return True, ""

# Made with Bob
