# Aastha Hospitals - Project Structure

## Directory Layout

```
HMS/
├── backend/                          # FastAPI Backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI application entry point
│   │   ├── config.py                # Configuration settings
│   │   ├── database.py              # Database connection and session
│   │   │
│   │   ├── models/                  # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── patient.py
│   │   │   ├── vitals.py
│   │   │   ├── triage.py
│   │   │   ├── appointment.py
│   │   │   ├── prescription.py
│   │   │   ├── session.py
│   │   │   └── token.py
│   │   │
│   │   ├── schemas/                 # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── patient.py
│   │   │   ├── vitals.py
│   │   │   ├── triage.py
│   │   │   ├── appointment.py
│   │   │   ├── prescription.py
│   │   │   └── auth.py
│   │   │
│   │   ├── api/                     # API routes
│   │   │   ├── __init__.py
│   │   │   ├── deps.py              # Dependencies (auth, db session)
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── auth.py
│   │   │       ├── patients.py
│   │   │       ├── vitals.py
│   │   │       ├── triage.py
│   │   │       ├── appointments.py
│   │   │       ├── prescriptions.py
│   │   │       ├── tokens.py
│   │   │       └── admin.py
│   │   │
│   │   ├── services/                # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── patient_service.py
│   │   │   ├── vitals_service.py
│   │   │   ├── triage_service.py
│   │   │   ├── appointment_service.py
│   │   │   ├── prescription_service.py
│   │   │   ├── token_service.py
│   │   │   └── pdf_service.py
│   │   │
│   │   ├── core/                    # Core utilities
│   │   │   ├── __init__.py
│   │   │   ├── security.py          # Password hashing, session management
│   │   │   ├── constants.py         # Application constants
│   │   │   └── exceptions.py        # Custom exceptions
│   │   │
│   │   └── utils/                   # Helper functions
│   │       ├── __init__.py
│   │       ├── validators.py
│   │       └── formatters.py
│   │
│   ├── tests/                       # Backend tests
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_patients.py
│   │   ├── test_triage.py
│   │   └── test_appointments.py
│   │
│   ├── alembic/                     # Database migrations
│   │   ├── versions/
│   │   ├── env.py
│   │   └── script.py.mako
│   │
│   ├── scripts/                     # Utility scripts
│   │   ├── init_db.py              # Initialize database with schema
│   │   ├── seed_data.py            # Seed sample data
│   │   └── create_admin.py         # Create admin user
│   │
│   ├── requirements.txt             # Python dependencies
│   ├── Dockerfile                   # Backend container
│   ├── .env.example                 # Environment variables template
│   └── pytest.ini                   # Pytest configuration
│
├── frontend/                        # React Frontend
│   ├── public/
│   │   ├── index.html
│   │   ├── favicon.ico
│   │   └── assets/
│   │       ├── logo.svg
│   │       └── hospital-bg.jpg
│   │
│   ├── src/
│   │   ├── main.jsx                # Application entry point
│   │   ├── App.jsx                 # Root component
│   │   │
│   │   ├── components/             # Reusable components
│   │   │   ├── common/
│   │   │   │   ├── Header.jsx
│   │   │   │   ├── Footer.jsx
│   │   │   │   ├── Sidebar.jsx
│   │   │   │   ├── LoadingSpinner.jsx
│   │   │   │   ├── ErrorBoundary.jsx
│   │   │   │   └── ProtectedRoute.jsx
│   │   │   │
│   │   │   ├── patient/
│   │   │   │   ├── RegistrationForm.jsx
│   │   │   │   ├── VitalsForm.jsx
│   │   │   │   ├── PatientDashboard.jsx
│   │   │   │   ├── StatusCard.jsx
│   │   │   │   ├── AppointmentCard.jsx
│   │   │   │   └── PrescriptionList.jsx
│   │   │   │
│   │   │   ├── nurse/
│   │   │   │   ├── NurseDashboard.jsx
│   │   │   │   ├── TriagePanel.jsx
│   │   │   │   ├── VitalsEntry.jsx
│   │   │   │   ├── QueueManagement.jsx
│   │   │   │   └── PatientCard.jsx
│   │   │   │
│   │   │   ├── doctor/
│   │   │   │   ├── DoctorDashboard.jsx
│   │   │   │   ├── ConsultationPanel.jsx
│   │   │   │   ├── PrescriptionForm.jsx
│   │   │   │   ├── PatientHistory.jsx
│   │   │   │   └── AppointmentList.jsx
│   │   │   │
│   │   │   └── admin/
│   │   │       ├── AdminDashboard.jsx
│   │   │       ├── UserManagement.jsx
│   │   │       ├── UserForm.jsx
│   │   │       └── SystemStats.jsx
│   │   │
│   │   ├── pages/                  # Page components
│   │   │   ├── HomePage.jsx
│   │   │   ├── LoginPage.jsx
│   │   │   ├── RegisterPage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── NotFoundPage.jsx
│   │   │   └── UnauthorizedPage.jsx
│   │   │
│   │   ├── services/               # API services
│   │   │   ├── api.js              # Axios instance
│   │   │   ├── authService.js
│   │   │   ├── patientService.js
│   │   │   ├── vitalsService.js
│   │   │   ├── triageService.js
│   │   │   ├── appointmentService.js
│   │   │   ├── prescriptionService.js
│   │   │   └── adminService.js
│   │   │
│   │   ├── contexts/               # React contexts
│   │   │   ├── AuthContext.jsx
│   │   │   ├── ThemeContext.jsx
│   │   │   └── NotificationContext.jsx
│   │   │
│   │   ├── hooks/                  # Custom hooks
│   │   │   ├── useAuth.js
│   │   │   ├── usePatient.js
│   │   │   ├── useRealTimeStatus.js
│   │   │   ├── useNotification.js
│   │   │   └── useDebounce.js
│   │   │
│   │   ├── utils/                  # Utility functions
│   │   │   ├── constants.js
│   │   │   ├── validators.js
│   │   │   ├── formatters.js
│   │   │   └── helpers.js
│   │   │
│   │   ├── styles/                 # Global styles
│   │   │   ├── theme.js            # MUI + Carbon theme
│   │   │   ├── global.css
│   │   │   └── variables.css
│   │   │
│   │   └── assets/                 # Static assets
│   │       ├── images/
│   │       └── icons/
│   │
│   ├── tests/                      # Frontend tests
│   │   ├── components/
│   │   ├── pages/
│   │   └── utils/
│   │
│   ├── package.json
│   ├── vite.config.js
│   ├── Dockerfile
│   ├── .env.example
│   └── jest.config.js
│
├── patient_triage_agent/           # AI Triage Service (existing)
│   ├── agent.py
│   ├── test_cases.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── README.md
│
├── docs/                           # Documentation
│   ├── API.md                      # API documentation
│   ├── USER_GUIDE.md              # User manual
│   ├── DEPLOYMENT.md              # Deployment guide
│   └── ARCHITECTURE.md            # Architecture diagrams
│
├── scripts/                        # Project-level scripts
│   ├── setup.sh                   # Setup script (Linux/Mac)
│   ├── setup.bat                  # Setup script (Windows)
│   ├── start.sh                   # Start all services
│   └── stop.sh                    # Stop all services
│
├── docker-compose.yml             # Multi-container orchestration
├── .gitignore
├── README.md                      # Project README
├── TECHNICAL_SPECIFICATION.md     # This document
└── PROJECT_STRUCTURE.md           # This file
```

---

## Key Files Description

### Backend Core Files

#### [`backend/app/main.py`](backend/app/main.py:1)
FastAPI application initialization, middleware setup, CORS configuration, and route registration.

#### [`backend/app/config.py`](backend/app/config.py:1)
Application configuration using Pydantic Settings. Includes database URL, secret keys, session settings, and AI agent endpoint.

#### [`backend/app/database.py`](backend/app/database.py:1)
SQLAlchemy engine, session factory, and base model class. Handles database connections and transactions.

#### [`backend/app/api/deps.py`](backend/app/api/deps.py:1)
Dependency injection functions for authentication, database sessions, and role-based access control.

### Frontend Core Files

#### [`frontend/src/main.jsx`](frontend/src/main.jsx:1)
React application entry point with providers (Auth, Theme, Router).

#### [`frontend/src/App.jsx`](frontend/src/App.jsx:1)
Root component with routing configuration and layout structure.

#### [`frontend/src/services/api.js`](frontend/src/services/api.js:1)
Axios instance with interceptors for authentication, error handling, and request/response transformation.

#### [`frontend/src/contexts/AuthContext.jsx`](frontend/src/contexts/AuthContext.jsx:1)
Authentication context providing login, logout, and user state management.

---

## Configuration Files

### Backend Environment Variables (`.env`)
```env
# Database
DATABASE_URL=sqlite:///./hospital.db

# Security
SECRET_KEY=your-secret-key-here-change-in-production
SESSION_EXPIRE_HOURS=24

# AI Triage Agent
TRIAGE_AGENT_URL=http://triage-agent:8001

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Application
APP_NAME=Aastha Hospitals
APP_VERSION=1.0.0
DEBUG=True
```

### Frontend Environment Variables (`.env`)
```env
VITE_API_BASE_URL=http://localhost:8000/api
VITE_APP_NAME=Aastha Hospitals
VITE_APP_VERSION=1.0.0
```

### Docker Compose Configuration
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./data/hospital.db
      - TRIAGE_AGENT_URL=http://triage-agent:8001
    volumes:
      - ./backend:/app
      - sqlite_data:/app/data
      - prescriptions:/app/prescriptions
    depends_on:
      - triage-agent

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

  triage-agent:
    build: ./patient_triage_agent
    ports:
      - "8001:8001"
    depends_on:
      - ollama
    environment:
      - OLLAMA_HOST=http://ollama:11434

  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

volumes:
  sqlite_data:
  ollama_data:
  prescriptions:
```

---

## Development Workflow

### Initial Setup
```bash
# 1. Clone repository
git clone <repository-url>
cd HMS

# 2. Run setup script
./scripts/setup.sh  # Linux/Mac
# or
scripts\setup.bat   # Windows

# 3. Start all services
docker-compose up -d

# 4. Initialize database
docker-compose exec backend python scripts/init_db.py
docker-compose exec backend python scripts/seed_data.py

# 5. Access application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Development Commands
```bash
# View logs
docker-compose logs -f

# Run backend tests
docker-compose exec backend pytest

# Run frontend tests
docker-compose exec frontend npm test

# Access backend shell
docker-compose exec backend python

# Access database
docker-compose exec backend python -c "from app.database import SessionLocal; db = SessionLocal()"

# Restart specific service
docker-compose restart backend

# Stop all services
docker-compose down
```

---

## Code Organization Principles

### Backend
1. **Models**: SQLAlchemy ORM models representing database tables
2. **Schemas**: Pydantic models for request/response validation
3. **Services**: Business logic layer (no direct DB access in routes)
4. **API Routes**: Thin layer handling HTTP requests/responses
5. **Dependencies**: Reusable dependency injection functions

### Frontend
1. **Components**: Reusable UI components (presentational)
2. **Pages**: Route-level components (container)
3. **Services**: API communication layer
4. **Contexts**: Global state management
5. **Hooks**: Reusable stateful logic

---

## Naming Conventions

### Backend (Python)
- **Files**: `snake_case.py`
- **Classes**: `PascalCase`
- **Functions**: `snake_case()`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private**: `_leading_underscore`

### Frontend (JavaScript/React)
- **Files**: `PascalCase.jsx` (components), `camelCase.js` (utilities)
- **Components**: `PascalCase`
- **Functions**: `camelCase()`
- **Constants**: `UPPER_SNAKE_CASE`
- **Hooks**: `useCamelCase()`

---

## Import Order

### Backend
```python
# Standard library
import os
from datetime import datetime

# Third-party
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

# Local application
from app.models import User
from app.schemas import UserCreate
from app.services import user_service
```

### Frontend
```javascript
// React
import React, { useState, useEffect } from 'react';

// Third-party
import { Box, Button } from '@mui/material';
import axios from 'axios';

// Local
import { useAuth } from '../hooks/useAuth';
import { patientService } from '../services/patientService';
import Header from '../components/common/Header';
```

---

## Testing Structure

### Backend Tests
```python
# tests/test_patients.py
import pytest
from fastapi.testclient import TestClient

def test_register_new_patient(client: TestClient, db_session):
    """Test new patient registration"""
    response = client.post("/api/v1/patients/register", json={
        "patient_type": "NEW",
        "full_name": "Test Patient",
        "email": "test@example.com",
        "phone": "+91-9876543210"
    })
    assert response.status_code == 201
    assert response.json()["patient_type"] == "NEW"
```

### Frontend Tests
```javascript
// tests/components/RegistrationForm.test.jsx
import { render, screen, fireEvent } from '@testing-library/react';
import RegistrationForm from '../../components/patient/RegistrationForm';

test('renders registration form', () => {
  render(<RegistrationForm />);
  expect(screen.getByText('Patient Registration')).toBeInTheDocument();
});
```

---

## API Response Format

### Success Response
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "John Doe"
  },
  "message": "Operation successful"
}
```

### Error Response
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "email": ["Invalid email format"]
    }
  }
}
```

---

## Git Workflow

### Branch Strategy
- `main`: Production-ready code
- `develop`: Integration branch
- `feature/*`: New features
- `bugfix/*`: Bug fixes
- `hotfix/*`: Production hotfixes

### Commit Message Format
```
type(scope): subject

body

footer
```

**Types**: feat, fix, docs, style, refactor, test, chore

**Example**:
```
feat(patient): add guest registration flow

- Implement guest registration without account creation
- Add email and phone validation
- Update API documentation

Closes #123
```

---

## Documentation Standards

### Code Comments
```python
def assign_token(patient_id: int, severity: str, is_vip: bool) -> int:
    """
    Assign a token number to a patient based on severity and VIP status.
    
    Args:
        patient_id: Unique identifier for the patient
        severity: Triage severity level ("SEVERE" or "NORMAL")
        is_vip: Whether the patient has VIP status
        
    Returns:
        Assigned token number (1-19 for SEVERE/VIP, 20+ for regular)
        
    Raises:
        ValueError: If no tokens are available
    """
    # Implementation
```

### API Documentation
Use FastAPI's automatic OpenAPI documentation with detailed descriptions:
```python
@router.post("/register", response_model=PatientResponse, status_code=201)
async def register_patient(
    patient: PatientCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new patient for outpatient consultation.
    
    - **patient_type**: NEW, EXISTING, or GUEST
    - **full_name**: Patient's full name
    - **email**: Valid email address
    - **phone**: Contact number with country code
    
    Returns the created patient record with assigned ID.
    """
    # Implementation
```

---

## Performance Optimization

### Backend
- Use async endpoints for I/O operations
- Implement database query optimization (indexes, eager loading)
- Cache frequently accessed data
- Use background tasks for heavy operations (PDF generation)

### Frontend
- Implement code splitting and lazy loading
- Optimize images and assets
- Use React.memo for expensive components
- Implement virtual scrolling for long lists

---

## Security Checklist

- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (ORM usage)
- [ ] XSS protection (React auto-escaping)
- [ ] CSRF protection (session tokens)
- [ ] Rate limiting on authentication endpoints
- [ ] Secure password hashing (bcrypt)
- [ ] HTTP-only cookies for sessions
- [ ] HTTPS in production
- [ ] Environment variables for secrets
- [ ] Regular dependency updates

---

**Document Version:** 1.0.0  
**Last Updated:** May 26, 2026