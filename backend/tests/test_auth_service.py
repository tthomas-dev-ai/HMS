"""
Unit tests for authentication service
"""
import pytest
from datetime import datetime, timedelta

from app.services.auth_service import AuthService
from app.core.constants import UserRole
from app.core.exceptions import AuthenticationError, ValidationError, ConflictError
from app.core.security import verify_password


class TestAuthService:
    """Test cases for AuthService"""
    
    def test_register_user_success(self, db_session):
        """Test successful user registration"""
        auth_service = AuthService(db_session)
        
        user = auth_service.register_user(
            name="John Doe",
            email="john@example.com",
            phone="1234567890",
            password="SecurePass123!",
            role=UserRole.DOCTOR
        )
        
        assert user.id is not None
        assert user.name == "John Doe"
        assert user.email == "john@example.com"
        assert user.phone == "1234567890"
        assert user.role == UserRole.DOCTOR
        assert user.is_active is True
        assert verify_password("SecurePass123!", user.password_hash)
    
    def test_register_user_duplicate_email(self, db_session, test_admin_user):
        """Test registration with duplicate email"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(ConflictError) as exc_info:
            auth_service.register_user(
                name="Another User",
                email="admin@test.com",  # Duplicate
                phone="9876543210",
                password="SecurePass123!",
                role=UserRole.STAFF
            )
        
        assert "already registered" in str(exc_info.value).lower()
    
    def test_register_user_duplicate_phone(self, db_session, test_admin_user):
        """Test registration with duplicate phone"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(ConflictError) as exc_info:
            auth_service.register_user(
                name="Another User",
                email="another@test.com",
                phone="1234567890",  # Duplicate
                password="SecurePass123!",
                role=UserRole.STAFF
            )
        
        assert "already registered" in str(exc_info.value).lower()
    
    def test_register_user_weak_password(self, db_session):
        """Test registration with weak password"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(ValidationError) as exc_info:
            auth_service.register_user(
                name="John Doe",
                email="john@example.com",
                phone="1234567890",
                password="weak",  # Too short
                role=UserRole.DOCTOR
            )
        
        assert "password" in str(exc_info.value).lower()
    
    def test_login_success(self, db_session, test_admin_user):
        """Test successful login"""
        auth_service = AuthService(db_session)
        
        user, session = auth_service.login(
            email="admin@test.com",
            password="admin123"
        )
        
        assert user.id == test_admin_user.id
        assert session.user_id == test_admin_user.id
        assert session.session_id is not None
        assert session.is_active is True
        assert session.expires_at > datetime.utcnow()
    
    def test_login_invalid_email(self, db_session):
        """Test login with invalid email"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.login(
                email="nonexistent@test.com",
                password="password123"
            )
        
        assert "invalid" in str(exc_info.value).lower()
    
    def test_login_invalid_password(self, db_session, test_admin_user):
        """Test login with invalid password"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.login(
                email="admin@test.com",
                password="wrongpassword"
            )
        
        assert "invalid" in str(exc_info.value).lower()
    
    def test_login_inactive_user(self, db_session, test_admin_user):
        """Test login with inactive user"""
        test_admin_user.is_active = False
        db_session.commit()
        
        auth_service = AuthService(db_session)
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.login(
                email="admin@test.com",
                password="admin123"
            )
        
        assert "inactive" in str(exc_info.value).lower()
    
    def test_logout_success(self, db_session, test_admin_user):
        """Test successful logout"""
        auth_service = AuthService(db_session)
        
        # Login first
        user, session = auth_service.login(
            email="admin@test.com",
            password="admin123"
        )
        
        # Logout
        auth_service.logout(session.session_id)
        
        # Verify session is inactive
        db_session.refresh(session)
        assert session.is_active is False
    
    def test_logout_invalid_session(self, db_session):
        """Test logout with invalid session"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(AuthenticationError):
            auth_service.logout("invalid-session-id")
    
    def test_get_user_by_session_success(self, db_session, test_admin_user):
        """Test getting user by valid session"""
        auth_service = AuthService(db_session)
        
        # Login first
        user, session = auth_service.login(
            email="admin@test.com",
            password="admin123"
        )
        
        # Get user by session
        retrieved_user = auth_service.get_user_by_session(session.session_id)
        
        assert retrieved_user.id == test_admin_user.id
        assert retrieved_user.email == test_admin_user.email
    
    def test_get_user_by_session_invalid(self, db_session):
        """Test getting user by invalid session"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(AuthenticationError):
            auth_service.get_user_by_session("invalid-session-id")
    
    def test_get_user_by_session_expired(self, db_session, test_admin_user):
        """Test getting user by expired session"""
        auth_service = AuthService(db_session)
        
        # Login first
        user, session = auth_service.login(
            email="admin@test.com",
            password="admin123"
        )
        
        # Expire the session
        session.expires_at = datetime.utcnow() - timedelta(hours=1)
        db_session.commit()
        
        # Try to get user
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.get_user_by_session(session.session_id)
        
        assert "expired" in str(exc_info.value).lower()
    
    def test_change_password_success(self, db_session, test_admin_user):
        """Test successful password change"""
        auth_service = AuthService(db_session)
        
        auth_service.change_password(
            user_id=test_admin_user.id,
            old_password="admin123",
            new_password="NewSecurePass123!"
        )
        
        # Verify new password works
        user, session = auth_service.login(
            email="admin@test.com",
            password="NewSecurePass123!"
        )
        
        assert user.id == test_admin_user.id
    
    def test_change_password_wrong_old_password(self, db_session, test_admin_user):
        """Test password change with wrong old password"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.change_password(
                user_id=test_admin_user.id,
                old_password="wrongpassword",
                new_password="NewSecurePass123!"
            )
        
        assert "incorrect" in str(exc_info.value).lower()
    
    def test_change_password_weak_new_password(self, db_session, test_admin_user):
        """Test password change with weak new password"""
        auth_service = AuthService(db_session)
        
        with pytest.raises(ValidationError):
            auth_service.change_password(
                user_id=test_admin_user.id,
                old_password="admin123",
                new_password="weak"
            )
    
    def test_cleanup_expired_sessions(self, db_session, test_admin_user):
        """Test cleanup of expired sessions"""
        auth_service = AuthService(db_session)
        
        # Create multiple sessions
        user1, session1 = auth_service.login("admin@test.com", "admin123")
        user2, session2 = auth_service.login("admin@test.com", "admin123")
        
        # Expire one session
        session1.expires_at = datetime.utcnow() - timedelta(hours=1)
        db_session.commit()
        
        # Cleanup
        deleted_count = auth_service.cleanup_expired_sessions()
        
        assert deleted_count == 1
        
        # Verify expired session is deleted
        db_session.refresh(session1)
        assert session1.is_active is False
        
        # Verify active session still exists
        db_session.refresh(session2)
        assert session2.is_active is True
    
    def test_get_user_by_id(self, db_session, test_admin_user):
        """Test getting user by ID"""
        auth_service = AuthService(db_session)
        
        user = auth_service.get_user_by_id(test_admin_user.id)
        
        assert user.id == test_admin_user.id
        assert user.email == test_admin_user.email
    
    def test_get_user_by_id_not_found(self, db_session):
        """Test getting non-existent user by ID"""
        auth_service = AuthService(db_session)
        
        user = auth_service.get_user_by_id(99999)
        
        assert user is None

# Made with Bob
