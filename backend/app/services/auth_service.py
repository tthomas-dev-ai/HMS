"""
Authentication Service
Handles user authentication, registration, and session management
"""

from sqlalchemy.orm import Session
from typing import Optional, Tuple
from datetime import datetime

from app.models.user import User
from app.models.session import Session as SessionModel
from app.schemas.auth import RegisterRequest, LoginRequest
from app.core.security import (
    hash_password,
    verify_password,
    generate_session_id,
    create_session_expiry,
    validate_password_strength
)
from app.core.exceptions import (
    AuthenticationError,
    ConflictError,
    ValidationError,
    NotFoundError
)
from app.core.constants import UserRole


class AuthService:
    """Service for handling authentication operations"""
    
    @staticmethod
    def register_user(db: Session, user_data: RegisterRequest) -> User:
        """
        Register a new user.
        
        Args:
            db: Database session
            user_data: User registration data
            
        Returns:
            Created user object
            
        Raises:
            ConflictError: If username or email already exists
            ValidationError: If password is weak
        """
        # Check if username already exists
        existing_user = db.query(User).filter(User.username == user_data.username).first()
        if existing_user:
            raise ConflictError(f"Username '{user_data.username}' already exists")
        
        # Check if email already exists
        existing_email = db.query(User).filter(User.email == user_data.email).first()
        if existing_email:
            raise ConflictError(f"Email '{user_data.email}' already registered")
        
        # Validate password strength
        is_valid, error_message = validate_password_strength(user_data.password)
        if not is_valid:
            raise ValidationError(error_message)
        
        # Create new user
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=hash_password(user_data.password),
            full_name=user_data.full_name,
            phone=user_data.phone,
            emergency_contact=user_data.emergency_contact,
            role=UserRole.PATIENT,  # Default role for registration
            is_active=True
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return new_user
    
    @staticmethod
    def login_user(db: Session, credentials: LoginRequest) -> Tuple[User, str]:
        """
        Authenticate user and create session.
        
        Args:
            db: Database session
            credentials: Login credentials
            
        Returns:
            Tuple of (user, session_id)
            
        Raises:
            AuthenticationError: If credentials are invalid
        """
        # Find user by username
        user = db.query(User).filter(User.username == credentials.username).first()
        
        if not user:
            raise AuthenticationError("Invalid username or password")
        
        # Check if user is active
        if not user.is_active:
            raise AuthenticationError("Account is deactivated")
        
        # Verify password
        if not verify_password(credentials.password, user.password_hash):
            raise AuthenticationError("Invalid username or password")
        
        # Create new session
        session_id = generate_session_id()
        expires_at = create_session_expiry()
        
        new_session = SessionModel(
            session_id=session_id,
            user_id=user.id,
            expires_at=expires_at
        )
        
        db.add(new_session)
        db.commit()
        
        return user, session_id
    
    @staticmethod
    def logout_user(db: Session, session_id: str) -> bool:
        """
        Logout user by deleting session.
        
        Args:
            db: Database session
            session_id: Session ID to delete
            
        Returns:
            True if session was deleted
        """
        session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
        
        if session:
            db.delete(session)
            db.commit()
            return True
        
        return False
    
    @staticmethod
    def get_current_user(db: Session, session_id: str) -> Optional[User]:
        """
        Get current user from session ID.
        
        Args:
            db: Database session
            session_id: Session ID
            
        Returns:
            User object if session is valid, None otherwise
            
        Raises:
            AuthenticationError: If session is invalid or expired
        """
        if not session_id:
            raise AuthenticationError("No session provided")
        
        # Find session
        session = db.query(SessionModel).filter(SessionModel.session_id == session_id).first()
        
        if not session:
            raise AuthenticationError("Invalid session")
        
        # Check if session is expired
        if session.is_expired():
            db.delete(session)
            db.commit()
            raise AuthenticationError("Session expired")
        
        # Get user
        user = db.query(User).filter(User.id == session.user_id).first()
        
        if not user:
            raise AuthenticationError("User not found")
        
        if not user.is_active:
            raise AuthenticationError("Account is deactivated")
        
        return user
    
    @staticmethod
    def change_password(
        db: Session,
        user_id: int,
        current_password: str,
        new_password: str
    ) -> bool:
        """
        Change user password.
        
        Args:
            db: Database session
            user_id: User ID
            current_password: Current password
            new_password: New password
            
        Returns:
            True if password was changed
            
        Raises:
            NotFoundError: If user not found
            AuthenticationError: If current password is incorrect
            ValidationError: If new password is weak
        """
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise NotFoundError("User not found")
        
        # Verify current password
        if not verify_password(current_password, user.password_hash):
            raise AuthenticationError("Current password is incorrect")
        
        # Validate new password strength
        is_valid, error_message = validate_password_strength(new_password)
        if not is_valid:
            raise ValidationError(error_message)
        
        # Update password
        user.password_hash = hash_password(new_password)
        db.commit()
        
        # Invalidate all existing sessions for this user
        db.query(SessionModel).filter(SessionModel.user_id == user_id).delete()
        db.commit()
        
        return True
    
    @staticmethod
    def cleanup_expired_sessions(db: Session) -> int:
        """
        Clean up expired sessions from database.
        
        Args:
            db: Database session
            
        Returns:
            Number of sessions deleted
        """
        expired_sessions = db.query(SessionModel).filter(
            SessionModel.expires_at < datetime.utcnow()
        ).all()
        
        count = len(expired_sessions)
        
        for session in expired_sessions:
            db.delete(session)
        
        db.commit()
        
        return count

# Made with Bob
