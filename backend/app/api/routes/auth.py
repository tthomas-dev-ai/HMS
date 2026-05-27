"""
Authentication API Routes
Handles user authentication, registration, and session management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    LogoutResponse,
    PasswordChangeRequest
)
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService
from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.core.exceptions import (
    AuthenticationError,
    ConflictError,
    ValidationError,
    to_http_exception
)


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: RegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new user account.
    
    - **username**: Unique username (3-100 characters)
    - **email**: Valid email address
    - **password**: Strong password (min 8 characters)
    - **full_name**: User's full name
    - **phone**: Contact phone number
    - **emergency_contact**: Optional emergency contact number
    
    Returns user details and success message.
    """
    try:
        user = AuthService.register_user(db, user_data)
        
        return RegisterResponse(
            success=True,
            message="User registered successfully",
            user=UserResponse.model_validate(user)
        )
    except (ConflictError, ValidationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login", response_model=LoginResponse)
async def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Authenticate user and create session.
    
    - **username**: User's username
    - **password**: User's password
    
    Returns session ID (use as Bearer token) and user details.
    """
    try:
        user, session_id = AuthService.login_user(db, credentials)
        
        return LoginResponse(
            success=True,
            message="Login successful",
            session_id=session_id,
            user=UserResponse.model_validate(user)
        )
    except AuthenticationError as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Logout current user and invalidate session.
    
    Requires authentication (Bearer token in Authorization header).
    """
    try:
        # Get session ID from current user's active session
        from app.models.session import Session as SessionModel
        session = db.query(SessionModel).filter(
            SessionModel.user_id == current_user.id  # type: ignore
        ).order_by(SessionModel.created_at.desc()).first()
        
        if session:
            AuthService.logout_user(db, session.session_id)  # type: ignore
        
        return LogoutResponse(
            success=True,
            message="Logout successful"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Logout failed: {str(e)}"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current authenticated user's information.
    
    Requires authentication (Bearer token in Authorization header).
    """
    return UserResponse.model_validate(current_user)


@router.post("/change-password")
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Change current user's password.
    
    - **current_password**: Current password for verification
    - **new_password**: New password (min 8 characters)
    
    Requires authentication. All existing sessions will be invalidated.
    """
    try:
        AuthService.change_password(
            db,
            current_user.id,  # type: ignore
            password_data.current_password,
            password_data.new_password
        )
        
        return {
            "success": True,
            "message": "Password changed successfully. Please login again."
        }
    except (AuthenticationError, ValidationError) as e:
        raise to_http_exception(e)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Password change failed: {str(e)}"
        )


@router.post("/cleanup-sessions")
async def cleanup_expired_sessions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Clean up expired sessions (Admin only).
    
    Maintenance endpoint to remove expired sessions from database.
    """
    from app.core.constants import UserRole
    
    if current_user.role != UserRole.ADMIN:  # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    try:
        count = AuthService.cleanup_expired_sessions(db)
        
        return {
            "success": True,
            "message": f"Cleaned up {count} expired sessions"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cleanup failed: {str(e)}"
        )

# Made with Bob
