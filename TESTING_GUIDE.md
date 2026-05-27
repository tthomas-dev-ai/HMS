# 🧪 Aastha Hospitals - Testing Guide

## 📋 Table of Contents
1. [Overview](#overview)
2. [Test Structure](#test-structure)
3. [Running Tests](#running-tests)
4. [Unit Tests](#unit-tests)
5. [Integration Tests](#integration-tests)
6. [End-to-End Tests](#end-to-end-tests)
7. [Test Coverage](#test-coverage)
8. [CI/CD Integration](#cicd-integration)

---

## 🎯 Overview

This guide covers all testing procedures for the Aastha Hospitals system, including unit tests, integration tests, and end-to-end tests.

### Test Philosophy
- **Comprehensive Coverage**: Aim for >80% code coverage
- **Fast Execution**: Unit tests should run in <5 seconds
- **Isolated**: Each test should be independent
- **Readable**: Tests serve as documentation
- **Maintainable**: Easy to update as code evolves

---

## 📁 Test Structure

```
backend/
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Pytest fixtures
│   ├── pytest.ini               # Pytest configuration
│   ├── test_auth_service.py     # Auth service tests
│   ├── test_patient_service.py  # Patient service tests
│   ├── test_vitals_service.py   # Vitals service tests
│   ├── test_triage_service.py   # Triage service tests
│   ├── test_api_auth.py         # Auth API tests
│   ├── test_api_patients.py     # Patient API tests
│   └── test_integration.py      # Integration tests

frontend/
├── tests/
│   ├── unit/
│   │   ├── components/          # Component tests
│   │   └── utils/               # Utility tests
│   ├── integration/
│   │   └── api/                 # API integration tests
│   └── e2e/
│       └── flows/               # End-to-end tests

patient_triage_agent/
└── test_cases.py                # AI agent tests
```

---

## 🚀 Running Tests

### Backend Tests

#### Run All Tests
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
pytest
```

#### Run Specific Test File
```bash
pytest tests/test_auth_service.py
```

#### Run Specific Test
```bash
pytest tests/test_auth_service.py::TestAuthService::test_login_success
```

#### Run with Coverage
```bash
pytest --cov=app --cov-report=html
```

#### Run by Marker
```bash
pytest -m unit          # Run only unit tests
pytest -m integration   # Run only integration tests
pytest -m auth          # Run only auth tests
```

#### Using Makefile
```bash
make test-backend       # Run all backend tests
make test              # Run all tests (backend + frontend + AI)
```

### Frontend Tests

#### Run All Tests
```bash
cd frontend
npm test
```

#### Run with Coverage
```bash
npm run test:coverage
```

#### Run E2E Tests
```bash
npm run test:e2e
```

### AI Agent Tests

#### Run AI Tests
```bash
cd patient_triage_agent
python test_cases.py
```

---

## 🔬 Unit Tests

### Backend Unit Tests

#### Test Structure
```python
"""
Unit tests for [service/module name]
"""
import pytest
from app.services.example_service import ExampleService

class TestExampleService:
    """Test cases for ExampleService"""
    
    def test_feature_success(self, db_session):
        """Test successful feature execution"""
        service = ExampleService(db_session)
        result = service.do_something()
        assert result is not None
    
    def test_feature_failure(self, db_session):
        """Test feature failure handling"""
        service = ExampleService(db_session)
        with pytest.raises(ValidationError):
            service.do_something_invalid()
```

#### Available Fixtures

**Database Fixtures:**
- `db_session`: Fresh database session for each test
- `client`: FastAPI test client

**User Fixtures:**
- `test_admin_user`: Admin user
- `test_doctor_user`: Doctor user
- `test_nurse_user`: Nurse user
- `test_staff_user`: Staff user

**Authenticated Client Fixtures:**
- `authenticated_admin_client`: Logged-in admin client
- `authenticated_doctor_client`: Logged-in doctor client
- `authenticated_nurse_client`: Logged-in nurse client

#### Example: Testing Authentication

```python
def test_login_success(client, test_admin_user):
    """Test successful login"""
    response = client.post(
        "/auth/login",
        json={
            "email": "admin@test.com",
            "password": "admin123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert data["user"]["email"] == "admin@test.com"
```

#### Example: Testing Patient Registration

```python
def test_register_new_patient(authenticated_nurse_client):
    """Test new patient registration"""
    response = authenticated_nurse_client.post(
        "/patients/",
        json={
            "name": "John Doe",
            "phone": "1234567890",
            "email": "john@example.com",
            "patient_type": "NEW",
            "symptoms": "Fever and cough"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["status"] == "REGISTERED"
```

### Frontend Unit Tests

#### Component Testing with React Testing Library

```typescript
import { render, screen, fireEvent } from '@testing-library/react';
import { LoginPage } from './LoginPage';

describe('LoginPage', () => {
  it('renders login form', () => {
    render(<LoginPage />);
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
  });

  it('submits form with valid credentials', async () => {
    render(<LoginPage />);
    
    fireEvent.change(screen.getByLabelText(/email/i), {
      target: { value: 'nurse@test.com' }
    });
    fireEvent.change(screen.getByLabelText(/password/i), {
      target: { value: 'nurse123' }
    });
    
    fireEvent.click(screen.getByRole('button', { name: /login/i }));
    
    // Assert success
  });
});
```

---

## 🔗 Integration Tests

Integration tests verify that multiple components work together correctly.

### Backend Integration Tests

#### Example: Complete Patient Flow

```python
@pytest.mark.integration
def test_complete_patient_flow(authenticated_nurse_client, test_doctor_user):
    """Test complete patient flow from registration to consultation"""
    
    # 1. Register patient
    register_response = authenticated_nurse_client.post(
        "/patients/",
        json={
            "name": "Jane Doe",
            "phone": "9876543210",
            "email": "jane@example.com",
            "patient_type": "NEW"
        }
    )
    assert register_response.status_code == 201
    patient_id = register_response.json()["id"]
    
    # 2. Record vitals
    vitals_response = authenticated_nurse_client.post(
        "/vitals/",
        json={
            "patient_id": patient_id,
            "spo2": 95,
            "heart_rate": 80,
            "bp_systolic": 120,
            "bp_diastolic": 80,
            "temperature": 98.6,
            "source": "NURSE"
        }
    )
    assert vitals_response.status_code == 201
    
    # 3. Trigger AI triage
    triage_response = authenticated_nurse_client.post(
        "/triage/analyze",
        json={
            "patient_id": patient_id,
            "vitals_id": vitals_response.json()["id"]
        }
    )
    assert triage_response.status_code == 201
    
    # 4. Update patient status
    status_response = authenticated_nurse_client.patch(
        f"/patients/{patient_id}/status",
        json={"status": "WAITING"}
    )
    assert status_response.status_code == 200
    
    # 5. Verify patient in queue
    queue_response = authenticated_nurse_client.get("/patients/queue")
    assert queue_response.status_code == 200
    patients = queue_response.json()
    assert any(p["id"] == patient_id for p in patients)
```

### Frontend Integration Tests

#### Example: Patient Registration Flow

```typescript
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { PatientRegistrationPage } from './PatientRegistrationPage';

describe('Patient Registration Flow', () => {
  it('completes full registration process', async () => {
    render(
      <BrowserRouter>
        <PatientRegistrationPage />
      </BrowserRouter>
    );
    
    // Step 1: Select patient type
    fireEvent.click(screen.getByText(/new patient/i));
    fireEvent.click(screen.getByText(/next/i));
    
    // Step 2: Enter basic info
    fireEvent.change(screen.getByLabelText(/name/i), {
      target: { value: 'John Doe' }
    });
    fireEvent.change(screen.getByLabelText(/phone/i), {
      target: { value: '1234567890' }
    });
    fireEvent.click(screen.getByText(/next/i));
    
    // Step 3: Enter symptoms
    fireEvent.change(screen.getByLabelText(/symptoms/i), {
      target: { value: 'Fever and cough' }
    });
    fireEvent.click(screen.getByText(/submit/i));
    
    // Verify success
    await waitFor(() => {
      expect(screen.getByText(/registration successful/i)).toBeInTheDocument();
    });
  });
});
```

---

## 🌐 End-to-End Tests

E2E tests simulate real user interactions across the entire system.

### Using Playwright

#### Setup
```bash
cd frontend
npm install -D @playwright/test
npx playwright install
```

#### Example: Complete User Journey

```typescript
import { test, expect } from '@playwright/test';

test.describe('Complete Patient Journey', () => {
  test('patient can register and check status', async ({ page }) => {
    // Navigate to homepage
    await page.goto('http://localhost:5173');
    
    // Click register button
    await page.click('text=Register for Outpatient Consultation');
    
    // Select NEW patient
    await page.click('text=New Patient');
    await page.click('text=Next');
    
    // Fill registration form
    await page.fill('input[name="name"]', 'Test Patient');
    await page.fill('input[name="phone"]', '1234567890');
    await page.fill('input[name="email"]', 'test@example.com');
    await page.click('text=Next');
    
    // Enter symptoms
    await page.fill('textarea[name="symptoms"]', 'Fever and headache');
    await page.click('text=Submit');
    
    // Verify success
    await expect(page.locator('text=Registration Successful')).toBeVisible();
    
    // Check status
    await page.click('text=View Status');
    await expect(page.locator('text=REGISTERED')).toBeVisible();
  });
  
  test('nurse can process patient', async ({ page }) => {
    // Login as nurse
    await page.goto('http://localhost:5173/login');
    await page.fill('input[name="email"]', 'nurse@aastha.com');
    await page.fill('input[name="password"]', 'nurse123');
    await page.click('text=Login');
    
    // Navigate to queue
    await expect(page.locator('text=Patient Queue')).toBeVisible();
    
    // Select first patient
    await page.click('button:has-text("View"):first');
    
    // Enter vitals
    await page.fill('input[name="spo2"]', '95');
    await page.fill('input[name="heart_rate"]', '80');
    await page.fill('input[name="bp_systolic"]', '120');
    await page.fill('input[name="bp_diastolic"]', '80');
    await page.fill('input[name="temperature"]', '98.6');
    await page.click('text=Save Vitals');
    
    // Verify triage
    await expect(page.locator('text=AI Triage Analysis')).toBeVisible();
  });
});
```

---

## 📊 Test Coverage

### Viewing Coverage Reports

#### Backend Coverage
```bash
cd backend
pytest --cov=app --cov-report=html
# Open htmlcov/index.html in browser
```

#### Frontend Coverage
```bash
cd frontend
npm run test:coverage
# Open coverage/lcov-report/index.html in browser
```

### Coverage Goals

| Component | Target Coverage |
|-----------|----------------|
| Services | >90% |
| API Routes | >85% |
| Models | >80% |
| Utils | >90% |
| Components | >75% |
| Overall | >80% |

---

## 🔄 CI/CD Integration

### GitHub Actions Workflow

Create `.github/workflows/test.yml`:

```yaml
name: Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd backend
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        cd backend
        pytest --cov=app --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./backend/coverage.xml

  frontend-tests:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install dependencies
      run: |
        cd frontend
        npm ci
    
    - name: Run tests
      run: |
        cd frontend
        npm test -- --coverage
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./frontend/coverage/lcov.info

  ai-agent-tests:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd patient_triage_agent
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        cd patient_triage_agent
        python test_cases.py
```

---

## 🐛 Debugging Tests

### Running Tests in Debug Mode

```bash
# Backend
pytest -vv --pdb  # Drop into debugger on failure

# Frontend
npm test -- --watch  # Watch mode for development
```

### Common Issues

#### Issue: Database Locked
```bash
# Solution: Ensure test database is cleaned up
rm test_hospital.db
pytest
```

#### Issue: Port Already in Use
```bash
# Solution: Kill process using the port
# Linux/Mac
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

#### Issue: Tests Timeout
```bash
# Solution: Increase timeout
pytest --timeout=300
```

---

## 📝 Best Practices

### Writing Good Tests

1. **Arrange-Act-Assert Pattern**
```python
def test_example():
    # Arrange: Set up test data
    user = create_test_user()
    
    # Act: Execute the code being tested
    result = service.process_user(user)
    
    # Assert: Verify the results
    assert result.success is True
```

2. **Use Descriptive Names**
```python
# Good
def test_login_fails_with_invalid_password():
    pass

# Bad
def test_login():
    pass
```

3. **Test One Thing at a Time**
```python
# Good
def test_user_creation():
    user = create_user()
    assert user.id is not None

def test_user_email_validation():
    with pytest.raises(ValidationError):
        create_user(email="invalid")

# Bad
def test_user():
    user = create_user()
    assert user.id is not None
    with pytest.raises(ValidationError):
        create_user(email="invalid")
```

4. **Use Fixtures for Common Setup**
```python
@pytest.fixture
def sample_patient():
    return {
        "name": "Test Patient",
        "phone": "1234567890",
        "email": "test@example.com"
    }

def test_patient_registration(sample_patient):
    result = register_patient(sample_patient)
    assert result.success
```

---

## 🎯 Test Checklist

Before deploying to production, ensure:

- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] Code coverage >80%
- [ ] No critical security vulnerabilities
- [ ] Performance tests pass
- [ ] E2E tests for critical flows pass
- [ ] AI agent tests pass
- [ ] Database migrations tested
- [ ] Error handling tested
- [ ] Edge cases covered

---

## 📞 Support

For testing issues:
1. Check test logs
2. Review test documentation
3. Run tests in verbose mode
4. Check CI/CD pipeline logs
5. Contact development team

---

**Last Updated:** May 26, 2026  
**Version:** 1.0.0  
**Status:** Testing Framework Ready