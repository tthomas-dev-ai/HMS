"""
API Dependencies
Reusable dependencies for FastAPI endpoints
"""

from typing import Optional
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.services.auth_service import AuthService
from app.core.constants import UserRole
from app.core.exceptions import AuthenticationError, to_http_exception


async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user from session.
    
    Args:
        authorization: Authorization header with session ID
        db: Database session
        
    Returns:
        Current user object
        
    Raises:
        HTTPException: If authentication fails
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing"
        )
    
    # Extract session ID from header
    # Expected format: "Bearer <session_id>" or just "<session_id>"
    session_id = authorization
    if authorization.startswith("Bearer "):
        session_id = authorization[7:]
    
    try:
        user = AuthService.get_current_user(db, session_id)
        return user
    except AuthenticationError as e:
        raise to_http_exception(e)


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to ensure user is active.
    
    Args:
        current_user: Current user from get_current_user
        
    Returns:
        Active user object
        
    Raises:
        HTTPException: If user is not active
    """
    if not current_user.is_active:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated"
        )
    return current_user


def require_role(*allowed_roles: UserRole):
    """
    Dependency factory to require specific user roles.
    
    Args:
        allowed_roles: Roles that are allowed to access the endpoint
        
    Returns:
        Dependency function
        
    Example:
        @router.get("/admin-only", dependencies=[Depends(require_role(UserRole.ADMIN))])
    """
    async def role_checker(
        current_user: User = Depends(get_current_active_user)
    ) -> User:
        if current_user.role not in allowed_roles:  # type: ignore
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(r.value for r in allowed_roles)}"
            )
        return current_user
    
    return role_checker


# Convenience dependencies for common role checks
async def require_admin(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require ADMIN role"""
    if current_user.role != UserRole.ADMIN:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


async def require_doctor(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require DOCTOR role"""
    if current_user.role != UserRole.DOCTOR:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Doctor access required"
        )
    return current_user


async def require_nurse(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require NURSE role"""
    if current_user.role != UserRole.NURSE:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Nurse access required"
        )
    return current_user


async def require_staff(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require STAFF role"""
    if current_user.role != UserRole.STAFF:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Staff access required"
        )
    return current_user


async def require_medical_staff(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Require DOCTOR, NURSE, or STAFF role"""
    if current_user.role not in [UserRole.DOCTOR, UserRole.NURSE, UserRole.STAFF, UserRole.ADMIN]:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Medical staff access required"
        )
    return current_user


# Optional authentication (user may or may not be logged in)
async def get_optional_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Dependency to get current user if authenticated, None otherwise.
    
    Args:
        authorization: Authorization header with session ID
        db: Database session
        
    Returns:
        User object if authenticated, None otherwise
    """
    if not authorization:
        return None
    
    session_id = authorization
    if authorization.startswith("Bearer "):
        session_id = authorization[7:]
    
    try:
        user = AuthService.get_current_user(db, session_id)
        return user
    except AuthenticationError:
        return None

# Made with Bob
