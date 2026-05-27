# Aastha Hospitals - Implementation Roadmap

## Overview

This document provides a detailed, step-by-step implementation guide for building the Aastha Hospitals Outpatient Registration System. Follow these phases sequentially for optimal results.

---

## Phase 1: Foundation & Setup (Days 1-3)

### 1.1 Hospital Branding Design

**Objective:** Create professional hospital branding with AI-generated logo and trust-building slogan.

**Steps:**
1. Generate hospital logo using AI image generation
   - Style: Medical, professional, trustworthy
   - Colors: Blue (trust), Green (health), White (cleanliness)
   - Elements: Medical cross, heart symbol, or caduceus
   
2. Create slogan options:
   - "Caring for Life, Every Step of the Way"
   - "Your Health, Our Priority"
   - "Excellence in Healthcare, Compassion in Care"
   
3. Export assets:
   - Logo: SVG (scalable), PNG (multiple sizes: 512x512, 256x256, 128x128)
   - Favicon: 32x32, 16x16
   - Social media: 1200x630 (Open Graph)

**Deliverables:**
- `frontend/public/assets/logo.svg`
- `frontend/public/assets/logo-*.png`
- `frontend/public/favicon.ico`
- `docs/BRANDING_GUIDE.md`

---

### 1.2 Project Structure Setup

**Objective:** Create complete directory structure for frontend and backend.

**Commands:**
```bash
# Create main directories
mkdir -p backend/app/{models,schemas,api/v1,services,core,utils}
mkdir -p backend/tests
mkdir -p backend/scripts
mkdir -p backend/alembic/versions

mkdir -p frontend/src/{components/{common,patient,nurse,doctor,admin},pages,services,contexts,hooks,utils,styles,assets}
mkdir -p frontend/public/assets
mkdir -p frontend/tests

mkdir -p docs
mkdir -p scripts
```

**Deliverables:**
- Complete directory structure as per [`PROJECT_STRUCTURE.md`](PROJECT_STRUCTURE.md:1)
- Empty `__init__.py` files in Python packages
- Basic configuration files

---

### 1.3 Backend Foundation

**Objective:** Set up FastAPI application with database connection.

**Implementation Order:**

#### Step 1: Create `backend/requirements.txt`
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.0
pydantic-settings==2.1.0
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-dotenv==1.0.0
alembic==1.13.0
reportlab==4.0.7
requests==2.31.0
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
```

#### Step 2: Create `backend/app/config.py`
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Aastha Hospitals"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    DATABASE_URL: str = "sqlite:///./hospital.db"
    SECRET_KEY: str = "change-this-in-production"
    SESSION_EXPIRE_HOURS: int = 24
    
    TRIAGE_AGENT_URL: str = "http://localhost:11434"
    ALLOWED_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    
    class Config:
        env_file = ".env"

settings = Settings()
```

#### Step 3: Create `backend/app/database.py`
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite specific
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

#### Step 4: Create `backend/app/main.py`
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.APP_NAME} API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.APP_VERSION}
```

**Test:**
```bash
cd backend
python -m uvicorn app.main:app --reload
# Visit http://localhost:8000/docs
```

**Deliverables:**
- Working FastAPI application
- Database connection configured
- API documentation accessible

---

### 1.4 Frontend Foundation

**Objective:** Set up React application with Material-UI and routing.

**Implementation Order:**

#### Step 1: Create `frontend/package.json`
```json
{
  "name": "aastha-hospitals-frontend",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "test": "jest"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "@mui/material": "^5.14.20",
    "@mui/icons-material": "^5.14.19",
    "@emotion/react": "^11.11.1",
    "@emotion/styled": "^11.11.0",
    "@carbon/react": "^1.42.0",
    "axios": "^1.6.2",
    "react-query": "^3.39.3"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.1",
    "vite": "^5.0.7",
    "jest": "^29.7.0",
    "@testing-library/react": "^14.1.2",
    "@testing-library/jest-dom": "^6.1.5"
  }
}
```

#### Step 2: Create `frontend/vite.config.js`
```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

#### Step 3: Create `frontend/src/main.jsx`
```javascript
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './styles/global.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

#### Step 4: Create `frontend/src/App.jsx`
```javascript
import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { ThemeProvider, createTheme } from '@mui/material/styles'
import CssBaseline from '@mui/material/CssBaseline'
import HomePage from './pages/HomePage'

const theme = createTheme({
  palette: {
    primary: { main: '#1976d2' },
    secondary: { main: '#4caf50' },
  },
})

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Routes>
          <Route path="/" element={<HomePage />} />
        </Routes>
      </Router>
    </ThemeProvider>
  )
}

export default App
```

**Test:**
```bash
cd frontend
npm install
npm run dev
# Visit http://localhost:3000
```

**Deliverables:**
- Working React application
- Material-UI configured
- Routing setup complete

---

## Phase 2: Database & Authentication (Days 4-6)

### 2.1 Database Models

**Objective:** Implement all SQLAlchemy models as per schema.

**Implementation Order:**

1. **User Model** (`backend/app/models/user.py`)
2. **Patient Model** (`backend/app/models/patient.py`)
3. **Vitals Model** (`backend/app/models/vitals.py`)
4. **Triage Model** (`backend/app/models/triage.py`)
5. **Appointment Model** (`backend/app/models/appointment.py`)
6. **Prescription Model** (`backend/app/models/prescription.py`)
7. **Session Model** (`backend/app/models/session.py`)
8. **Token Model** (`backend/app/models/token.py`)

**Example: User Model**
```python
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # PATIENT, DOCTOR, NURSE, STAFF, ADMIN
    full_name = Column(String(255), nullable=False)
    emergency_contact = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

**Deliverables:**
- All 8 models implemented
- Relationships defined
- Indexes created

---

### 2.2 Pydantic Schemas

**Objective:** Create request/response validation schemas.

**Implementation Order:**

1. **User Schemas** (`backend/app/schemas/user.py`)
   - `UserBase`, `UserCreate`, `UserUpdate`, `UserResponse`
   
2. **Auth Schemas** (`backend/app/schemas/auth.py`)
   - `LoginRequest`, `LoginResponse`, `RegisterRequest`
   
3. **Patient Schemas** (`backend/app/schemas/patient.py`)
   - `PatientBase`, `PatientCreate`, `PatientResponse`
   
4. **Vitals Schemas** (`backend/app/schemas/vitals.py`)
5. **Triage Schemas** (`backend/app/schemas/triage.py`)
6. **Appointment Schemas** (`backend/app/schemas/appointment.py`)
7. **Prescription Schemas** (`backend/app/schemas/prescription.py`)

**Example: Auth Schemas**
```python
from pydantic import BaseModel, EmailStr

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    success: bool
    user: dict
    message: str

class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: str
    phone: str
    role: str = "PATIENT"
```

**Deliverables:**
- All schemas implemented
- Validation rules defined
- Example data documented

---

### 2.3 Authentication System

**Objective:** Implement session-based authentication with password hashing.

**Implementation Order:**

#### Step 1: Create `backend/app/core/security.py`
```python
from passlib.context import CryptContext
from datetime import datetime, timedelta
import secrets

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def generate_session_id() -> str:
    return secrets.token_urlsafe(32)

def create_session_expiry(hours: int = 24) -> datetime:
    return datetime.utcnow() + timedelta(hours=hours)
```

#### Step 2: Create `backend/app/services/auth_service.py`
```python
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.session import Session as SessionModel
from app.core.security import hash_password, verify_password, generate_session_id
from app.schemas.auth import LoginRequest, RegisterRequest

class AuthService:
    @staticmethod
    def register_user(db: Session, user_data: RegisterRequest) -> User:
        # Check if user exists
        # Hash password
        # Create user
        # Return user
        pass
    
    @staticmethod
    def login_user(db: Session, credentials: LoginRequest) -> tuple:
        # Verify credentials
        # Create session
        # Return user and session_id
        pass
    
    @staticmethod
    def logout_user(db: Session, session_id: str) -> bool:
        # Delete session
        pass
    
    @staticmethod
    def get_current_user(db: Session, session_id: str) -> User:
        # Validate session
        # Return user
        pass
```

#### Step 3: Create `backend/app/api/deps.py`
```python
from fastapi import Depends, HTTPException, Cookie
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.auth_service import AuthService

async def get_current_user(
    session_id: str = Cookie(None),
    db: Session = Depends(get_db)
):
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    user = AuthService.get_current_user(db, session_id)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    return user

def require_role(allowed_roles: list):
    def role_checker(current_user = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return role_checker
```

#### Step 4: Create `backend/app/api/v1/auth.py`
```python
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register")
async def register(user_data: RegisterRequest, db: Session = Depends(get_db)):
    user = AuthService.register_user(db, user_data)
    return {"success": True, "user": user}

@router.post("/login")
async def login(
    credentials: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    user, session_id = AuthService.login_user(db, credentials)
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        max_age=86400,  # 24 hours
        samesite="lax"
    )
    return {"success": True, "user": user}

@router.post("/logout")
async def logout(
    response: Response,
    session_id: str = Cookie(None),
    db: Session = Depends(get_db)
):
    AuthService.logout_user(db, session_id)
    response.delete_cookie("session_id")
    return {"success": True, "message": "Logged out successfully"}
```

**Deliverables:**
- Password hashing implemented
- Session management working
- Login/logout endpoints functional
- Role-based access control ready

---

### 2.4 Database Initialization Scripts

**Objective:** Create scripts to initialize database and seed sample data.

#### Script 1: `backend/scripts/init_db.py`
```python
from app.database import engine, Base
from app.models import *  # Import all models

def init_database():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_database()
```

#### Script 2: `backend/scripts/seed_data.py`
```python
from app.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password

def seed_sample_data():
    db = SessionLocal()
    
    # Create admin user
    admin = User(
        username="admin",
        email="admin@aastha.hospital",
        phone="+91-9876543210",
        password_hash=hash_password("Admin@123"),
        role="ADMIN",
        full_name="System Administrator"
    )
    db.add(admin)
    
    # Create sample doctor
    doctor = User(
        username="dr.sharma",
        email="sharma@aastha.hospital",
        phone="+91-9876543211",
        password_hash=hash_password("Doctor@123"),
        role="DOCTOR",
        full_name="Dr. Rajesh Sharma"
    )
    db.add(doctor)
    
    # Create sample nurse
    nurse = User(
        username="nurse.priya",
        email="priya@aastha.hospital",
        phone="+91-9876543212",
        password_hash=hash_password("Nurse@123"),
        role="NURSE",
        full_name="Priya Patel"
    )
    db.add(nurse)
    
    db.commit()
    print("Sample data seeded successfully!")

if __name__ == "__main__":
    seed_sample_data()
```

**Deliverables:**
- Database initialization script
- Sample data seeding script
- Admin, doctor, and nurse accounts created

---

## Phase 3: Core Backend Features (Days 7-10)

### 3.1 Patient Registration API

**Files to Create:**
- `backend/app/services/patient_service.py`
- `backend/app/api/v1/patients.py`

**Key Endpoints:**
- `POST /api/v1/patients/register` - Register new/existing/guest patient
- `GET /api/v1/patients/{id}` - Get patient details
- `GET /api/v1/patients/me` - Get current patient info
- `PATCH /api/v1/patients/{id}/status` - Update patient status

**Deliverables:**
- Patient registration working for all three types
- Patient data retrieval endpoints
- Status update functionality

---

### 3.2 Vitals Management

**Files to Create:**
- `backend/app/services/vitals_service.py`
- `backend/app/api/v1/vitals.py`

**Key Features:**
- Record vitals (patient-entered or nurse-verified)
- Track vitals history
- Nurse override capability
- Validation of vital ranges

**Deliverables:**
- Vitals recording API
- History retrieval
- Source tracking (patient vs nurse)

---

### 3.3 AI Triage Integration

**Files to Create:**
- `backend/app/services/triage_service.py`
- `backend/app/api/v1/triage.py`

**Integration Steps:**
1. Create HTTP client to communicate with triage agent
2. Format patient data for AI analysis
3. Parse AI response
4. Store triage results
5. Implement nurse override

**Key Endpoints:**
- `POST /api/v1/triage/analyze` - Analyze patient with AI
- `GET /api/v1/triage/patient/{id}` - Get triage results
- `POST /api/v1/triage/{id}/override` - Nurse override

**Deliverables:**
- AI triage integration complete
- Triage results stored in database
- Override mechanism working

---

### 3.4 Token Assignment System

**Files to Create:**
- `backend/app/services/token_service.py`
- `backend/app/api/v1/tokens.py`

**Algorithm Implementation:**
```python
def assign_token(patient_id: int, severity: str, is_vip: bool) -> int:
    today = date.today()
    
    # Get existing tokens for today
    existing_tokens = get_tokens_for_date(today)
    
    if severity == "SEVERE" or is_vip:
        # Try to assign from 1-19
        for token in range(1, 20):
            if token not in existing_tokens:
                return assign_and_save(patient_id, token, today)
        # If 1-19 full, use 20+
        return assign_next_available(patient_id, 20, existing_tokens, today)
    else:
        # Regular patients get 20+
        return assign_next_available(patient_id, 20, existing_tokens, today)
```

**Deliverables:**
- Token assignment logic implemented
- Daily reset mechanism
- Priority queue for SEVERE cases

---

### 3.5 Appointment Management

**Files to Create:**
- `backend/app/services/appointment_service.py`
- `backend/app/api/v1/appointments.py`

**State Machine Implementation:**
```python
VALID_TRANSITIONS = {
    "BOOKED": ["WAITING", "CANCELLED"],
    "WAITING": ["IN_CONSULTATION", "CANCELLED"],
    "IN_CONSULTATION": ["COMPLETED"],
    "COMPLETED": [],
    "CANCELLED": []
}

def update_appointment_status(appointment_id: int, new_status: str):
    appointment = get_appointment(appointment_id)
    if new_status not in VALID_TRANSITIONS[appointment.status]:
        raise ValueError("Invalid status transition")
    appointment.status = new_status
    save_appointment(appointment)
```

**Deliverables:**
- Appointment CRUD operations
- Status transition validation
- Doctor-patient assignment

---

### 3.6 Prescription System

**Files to Create:**
- `backend/app/services/prescription_service.py`
- `backend/app/services/pdf_service.py`
- `backend/app/api/v1/prescriptions.py`

**PDF Generation:**
```python
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def generate_prescription_pdf(prescription_data: dict) -> str:
    filename = f"prescription_{prescription_data['id']}.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    
    # Add hospital logo
    # Add patient details
    # Add diagnosis
    # Add medicines
    # Add doctor signature
    
    c.save()
    return filename
```

**Deliverables:**
- Prescription creation API
- PDF generation working
- Download endpoint functional

---

## Phase 4: Frontend Development (Days 11-16)

### 4.1 Authentication Context & Services

**Files to Create:**
- `frontend/src/contexts/AuthContext.jsx`
- `frontend/src/services/authService.js`
- `frontend/src/hooks/useAuth.js`

**Deliverables:**
- Login/logout functionality
- User state management
- Protected routes

---

### 4.2 Homepage & Branding

**Files to Create:**
- `frontend/src/pages/HomePage.jsx`
- `frontend/src/components/common/Header.jsx`
- `frontend/src/components/common/Footer.jsx`

**Design Elements:**
- Hospital logo prominently displayed
- Trust-building slogan
- Brief hospital information
- "Register for Outpatient Consultation" CTA button
- Login link

**Deliverables:**
- Professional homepage
- Responsive design
- Clear call-to-action

---

### 4.3 Patient Registration Flow

**Files to Create:**
- `frontend/src/pages/RegisterPage.jsx`
- `frontend/src/components/patient/RegistrationForm.jsx`
- `frontend/src/components/patient/VitalsForm.jsx`

**Features:**
- Three tabs: New | Existing | Guest
- Form validation
- Optional vitals entry
- AI triage result display

**Deliverables:**
- Complete registration flow
- All three patient types supported
- Vitals entry optional

---

### 4.4 Role-Based Dashboards

#### Patient Dashboard
**Files:** `frontend/src/components/patient/PatientDashboard.jsx`

**Features:**
- Current status badge
- Token number
- Estimated wait time
- Appointment details
- Vitals history
- Prescription downloads

#### Nurse Dashboard
**Files:** `frontend/src/components/nurse/NurseDashboard.jsx`

**Features:**
- Patient queue
- Vitals entry form
- Triage override
- Token assignment
- Emergency escalation

#### Doctor Dashboard
**Files:** `frontend/src/components/doctor/DoctorDashboard.jsx`

**Features:**
- Today's appointments
- Patient details
- Consultation notes
- Prescription creation
- Patient history

#### Admin Panel
**Files:** `frontend/src/components/admin/AdminDashboard.jsx`

**Features:**
- User management
- Role assignment
- System statistics
- Activity logs

**Deliverables:**
- All four dashboards functional
- Role-based access working
- Real-time updates

---

## Phase 5: Testing & Deployment (Days 17-20)

### 5.1 Backend Testing

**Test Files:**
- `backend/tests/test_auth.py`
- `backend/tests/test_patients.py`
- `backend/tests/test_triage.py`
- `backend/tests/test_appointments.py`

**Coverage Goals:**
- Unit tests: >80%
- Integration tests: Critical paths
- API endpoint tests: All endpoints

**Deliverables:**
- Comprehensive test suite
- All tests passing
- Coverage report generated

---

### 5.2 Frontend Testing

**Test Files:**
- `frontend/tests/components/RegistrationForm.test.jsx`
- `frontend/tests/pages/HomePage.test.jsx`

**Deliverables:**
- Component tests
- Integration tests
- E2E tests for critical flows

---

### 5.3 Docker Containerization

**Files to Create:**
- `docker-compose.yml` (root level)
- `backend/Dockerfile`
- `frontend/Dockerfile`

**Services:**
1. Backend (FastAPI)
2. Frontend (React + Nginx)
3. Triage Agent (existing)
4. Ollama (existing)

**Deliverables:**
- All services containerized
- Docker Compose working
- Volumes configured

---

### 5.4 Documentation

**Files to Create:**
- `README.md` (root level)
- `docs/API.md`
- `docs/USER_GUIDE.md`
- `docs/DEPLOYMENT.md`

**Deliverables:**
- Complete API documentation
- User guides for each role
- Deployment instructions
- Troubleshooting guide

---

## Success Criteria

### Technical
- [ ] All API endpoints functional
- [ ] AI triage accuracy >95%
- [ ] Response time <200ms
- [ ] Test coverage >80%
- [ ] Zero critical security issues

### Functional
- [ ] Patient registration working (all types)
- [ ] AI triage integration complete
- [ ] Token assignment logic correct
- [ ] Patient flow state machine working
- [ ] Prescription PDF generation functional
- [ ] All role dashboards operational

### User Experience
- [ ] Intuitive UI/UX
- [ ] Responsive design
- [ ] Real-time status updates
- [ ] Clear error messages
- [ ] Fast page loads (<2s)

---

## Risk Mitigation

### Technical Risks
1. **AI Model Accuracy**
   - Mitigation: Continuous testing with diverse cases
   - Fallback: Nurse override always available

2. **Database Performance**
   - Mitigation: Proper indexing, query optimization
   - Monitoring: Track slow queries

3. **Session Management**
   - Mitigation: Implement session cleanup
   - Security: HTTP-only cookies, CSRF protection

### Timeline Risks
1. **Scope Creep**
   - Mitigation: Stick to MVP features
   - Document future enhancements separately

2. **Integration Issues**
   - Mitigation: Test integrations early
   - Buffer: Add 20% time buffer

---

## Next Steps

After reviewing this plan:

1. **Approve the roadmap** or request modifications
2. **Switch to Code mode** to begin implementation
3. **Start with Phase 1** (Foundation & Setup)
4. **Progress sequentially** through phases
5. **Test continuously** as features are built

---

**Document Version:** 1.0.0  
**Last Updated:** May 26, 2026  
**Status:** Ready for Review