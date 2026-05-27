"""
Pytest configuration and fixtures for testing
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app.core.constants import UserRole
from app.models.user import User
from app.core.security import hash_password


# Test database URL
TEST_DATABASE_URL = "sqlite:///./test_hospital.db"

# Create test engine
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create test session
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """
    Create a fresh database for each test
    """
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        # Drop all tables after test
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """
    Create a test client with database session override
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def test_admin_user(db_session):
    """
    Create a test admin user
    """
    user = User(
        name="Test Admin",
        email="admin@test.com",
        phone="1234567890",
        password_hash=hash_password("admin123"),
        role=UserRole.ADMIN,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_doctor_user(db_session):
    """
    Create a test doctor user
    """
    user = User(
        name="Test Doctor",
        email="doctor@test.com",
        phone="1234567891",
        password_hash=hash_password("doctor123"),
        role=UserRole.DOCTOR,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_nurse_user(db_session):
    """
    Create a test nurse user
    """
    user = User(
        name="Test Nurse",
        email="nurse@test.com",
        phone="1234567892",
        password_hash=hash_password("nurse123"),
        role=UserRole.NURSE,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_staff_user(db_session):
    """
    Create a test staff user
    """
    user = User(
        name="Test Staff",
        email="staff@test.com",
        phone="1234567893",
        password_hash=hash_password("staff123"),
        role=UserRole.STAFF,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def authenticated_admin_client(client, test_admin_user):
    """
    Create an authenticated admin client
    """
    response = client.post(
        "/auth/login",
        json={
            "email": "admin@test.com",
            "password": "admin123"
        }
    )
    assert response.status_code == 200
    return client


@pytest.fixture
def authenticated_doctor_client(client, test_doctor_user):
    """
    Create an authenticated doctor client
    """
    response = client.post(
        "/auth/login",
        json={
            "email": "doctor@test.com",
            "password": "doctor123"
        }
    )
    assert response.status_code == 200
    return client


@pytest.fixture
def authenticated_nurse_client(client, test_nurse_user):
    """
    Create an authenticated nurse client
    """
    response = client.post(
        "/auth/login",
        json={
            "email": "nurse@test.com",
            "password": "nurse123"
        }
    )
    assert response.status_code == 200
    return client

# Made with Bob
