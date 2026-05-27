# Aastha Hospitals - Outpatient Registration System
## Technical Specification Document

---

## 1. Executive Summary

**Project Name:** Aastha Hospitals Outpatient Registration System  
**Version:** 1.0.0  
**Date:** May 26, 2026  
**Objective:** Build a production-grade outpatient registration and triage system with AI-assisted severity detection

### Key Features
- AI-powered patient triage using local Llama 3.2 model
- Role-based access control (PATIENT, DOCTOR, NURSE, STAFF, ADMIN)
- Real-time patient flow tracking
- Automated token assignment based on severity
- Digital prescription generation with PDF export
- Session-based authentication
- Responsive Material Design UI

---

## 2. Technology Stack

### Frontend
- **Framework:** React 18+ (Latest LTS)
- **UI Library:** Material-UI (MUI) v5 + IBM Carbon Design System
- **State Management:** React Context API + React Query
- **Routing:** React Router v6
- **HTTP Client:** Axios
- **PDF Generation:** react-pdf/renderer
- **Build Tool:** Vite

### Backend
- **Framework:** FastAPI 0.104+
- **Language:** Python 3.11+
- **Database:** SQLite (development) with SQLAlchemy ORM
- **Authentication:** Session-based with secure cookies
- **API Documentation:** OpenAPI/Swagger (auto-generated)
- **PDF Generation:** ReportLab
- **Validation:** Pydantic v2

### AI/ML
- **LLM Runtime:** Ollama
- **Model:** Llama 3.2 3B
- **Integration:** Existing Patient Triage Agent (HTTP API)

### DevOps
- **Containerization:** Docker + Docker Compose
- **Local Development:** Hot reload for both frontend and backend
- **Testing:** pytest (backend), Jest + React Testing Library (frontend)

---

## 3. System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        A[React Frontend<br/>Material-UI + Carbon]
    end
    
    subgraph "API Layer"
        B[FastAPI Backend<br/>Port 8000]
    end
    
    subgraph "AI Layer"
        C[Patient Triage Agent<br/>Port 11434]
        D[Ollama + Llama 3.2]
    end
    
    subgraph "Data Layer"
        E[SQLite Database<br/>hospital.db]
    end
    
    A -->|REST API| B
    B -->|HTTP| C
    C -->|Inference| D
    B -->|SQLAlchemy| E
    
    style A fill:#e3f2fd
    style B fill:#fff3e0
    style C fill:#f3e5f5
    style D fill:#f3e5f5
    style E fill:#e8f5e9
```

---

## 4. Database Schema

### 4.1 Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK(role IN ('PATIENT', 'DOCTOR', 'NURSE', 'STAFF', 'ADMIN')),
    full_name VARCHAR(255) NOT NULL,
    emergency_contact VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 4.2 Patients Table
```sql
CREATE TABLE patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE,
    patient_type VARCHAR(20) NOT NULL CHECK(patient_type IN ('NEW', 'EXISTING', 'GUEST')),
    guest_email VARCHAR(255),
    guest_phone VARCHAR(20),
    guest_name VARCHAR(255),
    symptoms TEXT,
    status VARCHAR(30) NOT NULL DEFAULT 'REGISTERED' 
        CHECK(status IN ('REGISTERED', 'BOOKED', 'WAITING', 'IN_CONSULTATION', 'COMPLETED', 'EMERGENCY')),
    token_number INTEGER,
    is_vip BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### 4.3 Vitals Table
```sql
CREATE TABLE vitals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    spo2 DECIMAL(5,2),
    heart_rate INTEGER,
    bp_systolic INTEGER,
    bp_diastolic INTEGER,
    temperature DECIMAL(5,2),
    respiratory_rate INTEGER,
    source VARCHAR(20) NOT NULL CHECK(source IN ('PATIENT', 'NURSE')),
    recorded_by INTEGER,
    notes TEXT,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (recorded_by) REFERENCES users(id)
);
```

### 4.4 Triage Results Table
```sql
CREATE TABLE triage_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    vitals_id INTEGER,
    severity VARCHAR(20) NOT NULL CHECK(severity IN ('SEVERE', 'NORMAL')),
    ai_response TEXT,
    confidence_score DECIMAL(5,2),
    override_by INTEGER,
    override_reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (vitals_id) REFERENCES vitals(id),
    FOREIGN KEY (override_by) REFERENCES users(id)
);
```

### 4.5 Appointments Table
```sql
CREATE TABLE appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'BOOKED'
        CHECK(status IN ('BOOKED', 'WAITING', 'IN_CONSULTATION', 'COMPLETED', 'CANCELLED')),
    scheduled_time TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id)
);
```

### 4.6 Prescriptions Table
```sql
CREATE TABLE prescriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER NOT NULL,
    patient_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    diagnosis TEXT,
    medicines TEXT NOT NULL,
    instructions TEXT,
    pdf_path VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (appointment_id) REFERENCES appointments(id) ON DELETE CASCADE,
    FOREIGN KEY (patient_id) REFERENCES patients(id),
    FOREIGN KEY (doctor_id) REFERENCES users(id)
);
```

### 4.7 Sessions Table
```sql
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id VARCHAR(255) UNIQUE NOT NULL,
    user_id INTEGER NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### 4.8 Token Management Table
```sql
CREATE TABLE token_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    token_number INTEGER NOT NULL,
    assigned_date DATE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    UNIQUE(token_number, assigned_date)
);
```

---

## 5. API Endpoints

### 5.1 Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/me` - Get current user

### 5.2 Patient Management
- `POST /api/patients/register` - Register patient (new/existing/guest)
- `GET /api/patients/{id}` - Get patient details
- `GET /api/patients/me` - Get current patient info
- `PATCH /api/patients/{id}/status` - Update patient status
- `GET /api/patients/queue` - Get waiting queue

### 5.3 Vitals Management
- `POST /api/vitals` - Record vitals
- `GET /api/vitals/patient/{patient_id}` - Get patient vitals history
- `PATCH /api/vitals/{id}` - Update vitals (nurse override)

### 5.4 Triage
- `POST /api/triage/analyze` - Analyze patient with AI
- `GET /api/triage/patient/{patient_id}` - Get triage results
- `POST /api/triage/{id}/override` - Nurse override triage result

### 5.5 Appointments
- `POST /api/appointments` - Create appointment
- `GET /api/appointments/{id}` - Get appointment details
- `GET /api/appointments/patient/{patient_id}` - Get patient appointments
- `GET /api/appointments/doctor/{doctor_id}` - Get doctor appointments
- `PATCH /api/appointments/{id}/status` - Update appointment status

### 5.6 Prescriptions
- `POST /api/prescriptions` - Create prescription
- `GET /api/prescriptions/{id}` - Get prescription
- `GET /api/prescriptions/{id}/pdf` - Download prescription PDF
- `GET /api/prescriptions/patient/{patient_id}` - Get patient prescriptions

### 5.7 Token Management
- `POST /api/tokens/assign` - Assign token to patient
- `GET /api/tokens/current` - Get current token being served
- `GET /api/tokens/queue` - Get token queue

### 5.8 Admin
- `POST /api/admin/users` - Create user (doctor/nurse/staff)
- `GET /api/admin/users` - List all users
- `PATCH /api/admin/users/{id}` - Update user
- `DELETE /api/admin/users/{id}` - Deactivate user

---

## 6. Patient Flow State Machine

```mermaid
stateDiagram-v2
    [*] --> REGISTERED: Patient registers
    REGISTERED --> BOOKED: Appointment created
    BOOKED --> WAITING: Patient arrives
    WAITING --> IN_CONSULTATION: Nurse moves patient
    IN_CONSULTATION --> COMPLETED: Doctor completes
    COMPLETED --> [*]
    
    REGISTERED --> EMERGENCY: AI detects SEVERE
    BOOKED --> EMERGENCY: Nurse override
    WAITING --> EMERGENCY: Condition worsens
    EMERGENCY --> IN_CONSULTATION: Emergency care
```

### State Transitions
1. **REGISTERED** → **BOOKED**: Appointment scheduled
2. **BOOKED** → **WAITING**: Patient checks in
3. **WAITING** → **IN_CONSULTATION**: Nurse calls patient
4. **IN_CONSULTATION** → **COMPLETED**: Doctor finishes consultation
5. **Any State** → **EMERGENCY**: Severe condition detected

---

## 7. Token Assignment Logic

### Rules
1. **Tokens 1-19**: Reserved for SEVERE cases and VIP patients
2. **Tokens 20+**: Regular patients (NORMAL severity)
3. **Daily Reset**: Tokens reset at midnight
4. **Priority Queue**: SEVERE patients always get priority

### Algorithm
```python
def assign_token(patient_id: int, severity: str, is_vip: bool) -> int:
    today = date.today()
    
    if severity == "SEVERE" or is_vip:
        # Find next available token in 1-19 range
        token = get_next_available_token(1, 19, today)
        if token is None:
            # If 1-19 full, use 20+
            token = get_next_available_token(20, 999, today)
    else:
        # Regular patients get 20+
        token = get_next_available_token(20, 999, today)
    
    return token
```

---

## 8. Frontend Architecture

### 8.1 Component Structure
```
src/
├── components/
│   ├── common/
│   │   ├── Header.jsx
│   │   ├── Footer.jsx
│   │   ├── Sidebar.jsx
│   │   └── LoadingSpinner.jsx
│   ├── patient/
│   │   ├── RegistrationForm.jsx
│   │   ├── VitalsForm.jsx
│   │   ├── PatientDashboard.jsx
│   │   └── StatusCard.jsx
│   ├── nurse/
│   │   ├── NurseDashboard.jsx
│   │   ├── TriagePanel.jsx
│   │   ├── VitalsEntry.jsx
│   │   └── QueueManagement.jsx
│   ├── doctor/
│   │   ├── DoctorDashboard.jsx
│   │   ├── ConsultationPanel.jsx
│   │   ├── PrescriptionForm.jsx
│   │   └── PatientHistory.jsx
│   └── admin/
│       ├── AdminDashboard.jsx
│       ├── UserManagement.jsx
│       └── SystemSettings.jsx
├── pages/
│   ├── HomePage.jsx
│   ├── LoginPage.jsx
│   ├── RegisterPage.jsx
│   └── DashboardPage.jsx
├── services/
│   ├── api.js
│   ├── auth.js
│   └── websocket.js
├── contexts/
│   ├── AuthContext.jsx
│   └── ThemeContext.jsx
├── hooks/
│   ├── useAuth.js
│   ├── usePatient.js
│   └── useRealTimeStatus.js
└── utils/
    ├── constants.js
    ├── validators.js
    └── formatters.js
```

### 8.2 Key Pages

#### Homepage
- Hospital logo and slogan
- Brief hospital information
- "Register for Outpatient Consultation" CTA button
- Login link for existing users

#### Patient Registration
- Three tabs: New Patient | Existing Patient | Guest
- Form fields based on patient type
- Optional vitals entry section
- AI triage result display

#### Patient Dashboard
- Current status badge
- Token number display
- Estimated wait time
- Appointment details
- Vitals history
- Prescription downloads

#### Nurse Dashboard
- Patient queue with filters
- Vitals entry form
- Triage override controls
- Token assignment
- Emergency escalation button

#### Doctor Dashboard
- Today's appointments
- Current patient details
- Consultation notes
- Prescription creation
- Patient history view

#### Admin Panel
- User management (CRUD)
- Role assignment
- System statistics
- Activity logs

---

## 9. Security Considerations

### Authentication
- Session-based with secure HTTP-only cookies
- Password hashing with bcrypt
- Session expiration (24 hours)
- CSRF protection

### Authorization
- Role-based access control (RBAC)
- Endpoint-level permission checks
- Resource ownership validation

### Data Protection
- Input validation with Pydantic
- SQL injection prevention (SQLAlchemy ORM)
- XSS protection (React auto-escaping)
- Sensitive data encryption at rest

### API Security
- Rate limiting
- CORS configuration
- Request size limits
- Error message sanitization

---

## 10. Sample Data

### Admin User
```json
{
  "username": "admin",
  "email": "admin@aastha.hospital",
  "password": "Admin@123",
  "role": "ADMIN",
  "full_name": "System Administrator"
}
```

### Sample Doctor
```json
{
  "username": "dr.sharma",
  "email": "sharma@aastha.hospital",
  "role": "DOCTOR",
  "full_name": "Dr. Rajesh Sharma",
  "phone": "+91-9876543210"
}
```

### Sample Nurse
```json
{
  "username": "nurse.priya",
  "email": "priya@aastha.hospital",
  "role": "NURSE",
  "full_name": "Priya Patel",
  "phone": "+91-9876543211"
}
```

### Sample Patient
```json
{
  "username": "patient001",
  "email": "patient@example.com",
  "role": "PATIENT",
  "full_name": "Amit Kumar",
  "phone": "+91-9876543212",
  "emergency_contact": "+91-9876543213"
}
```

---

## 11. Testing Strategy

### Backend Tests
- Unit tests for business logic
- Integration tests for API endpoints
- Database transaction tests
- AI agent integration tests

### Frontend Tests
- Component unit tests
- Integration tests for user flows
- E2E tests for critical paths
- Accessibility tests

### Test Coverage Goals
- Backend: >80%
- Frontend: >70%
- Critical paths: 100%

---

## 12. Deployment Architecture

```mermaid
graph LR
    A[Docker Compose] --> B[Frontend Container<br/>Nginx + React]
    A --> C[Backend Container<br/>FastAPI + Uvicorn]
    A --> D[Triage Agent Container<br/>Python + Ollama]
    A --> E[Ollama Container<br/>Llama 3.2]
    
    C --> F[SQLite Volume]
    D --> E
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#fff3e0
    style D fill:#e8f5e9
    style E fill:#fce4ec
    style F fill:#fff9c4
```

### Docker Services
1. **frontend**: React app served by Nginx
2. **backend**: FastAPI application
3. **triage-agent**: Patient triage service
4. **ollama**: LLM runtime

### Volumes
- `sqlite_data`: Database persistence
- `ollama_data`: Model storage
- `prescriptions`: PDF storage

---

## 13. Development Workflow

### Setup
1. Clone repository
2. Run `docker-compose up -d`
3. Access frontend at `http://localhost:3000`
4. Access backend at `http://localhost:8000`
5. Access API docs at `http://localhost:8000/docs`

### Hot Reload
- Frontend: Vite dev server with HMR
- Backend: Uvicorn with `--reload` flag

### Database Migrations
- Use Alembic for schema migrations
- Seed data script for initial setup

---

## 14. Performance Considerations

### Backend
- Connection pooling for database
- Async endpoints for I/O operations
- Response caching where appropriate
- Background tasks for PDF generation

### Frontend
- Code splitting by route
- Lazy loading for heavy components
- Image optimization
- Service worker for offline support

### AI Agent
- Request queuing for concurrent triage
- Response caching for similar cases
- Model warm-up on startup

---

## 15. Monitoring & Logging

### Logging
- Structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR
- Separate logs for audit trail

### Metrics
- API response times
- Database query performance
- AI agent inference time
- Active sessions count

### Health Checks
- `/health` endpoint for backend
- Database connectivity check
- AI agent availability check

---

## 16. Future Enhancements

### Phase 2
- WebSocket for real-time updates
- SMS notifications for appointments
- Multi-language support
- Mobile app (React Native)

### Phase 3
- PostgreSQL migration for production
- Redis for session management
- Kubernetes deployment
- Advanced analytics dashboard

### Phase 4
- Telemedicine integration
- Electronic Health Records (EHR)
- Insurance claim processing
- Pharmacy integration

---

## 17. Compliance & Standards

### Medical Standards
- Follow HIPAA guidelines (where applicable)
- Maintain audit logs for all patient data access
- Implement data retention policies

### Code Standards
- PEP 8 for Python
- ESLint + Prettier for JavaScript
- Type hints for Python
- PropTypes for React components

### Documentation
- API documentation (OpenAPI)
- Code comments for complex logic
- User manual for each role
- Deployment guide

---

## 18. Success Metrics

### Technical KPIs
- API response time < 200ms (95th percentile)
- AI triage accuracy > 95%
- System uptime > 99%
- Page load time < 2 seconds

### Business KPIs
- Patient registration time < 5 minutes
- Average wait time reduction by 30%
- Doctor consultation efficiency +20%
- Patient satisfaction score > 4.5/5

---

## 19. Risk Mitigation

### Technical Risks
- **AI Model Accuracy**: Continuous validation with test cases
- **Database Performance**: Indexing and query optimization
- **Session Management**: Implement session cleanup

### Operational Risks
- **Data Loss**: Regular backups
- **System Downtime**: Health monitoring and alerts
- **Security Breach**: Regular security audits

---

## 20. Project Timeline Estimate

### Phase 1: Foundation (Week 1-2)
- Project setup and structure
- Database schema implementation
- Basic authentication system
- Hospital branding

### Phase 2: Core Features (Week 3-4)
- Patient registration flow
- AI triage integration
- Vitals management
- Token assignment

### Phase 3: Role Dashboards (Week 5-6)
- Patient dashboard
- Nurse dashboard
- Doctor dashboard
- Admin panel

### Phase 4: Advanced Features (Week 7-8)
- Prescription generation
- Real-time updates
- PDF export
- Queue management

### Phase 5: Testing & Deployment (Week 9-10)
- Comprehensive testing
- Bug fixes
- Documentation
- Docker deployment setup

---

**Document Version:** 1.0.0  
**Last Updated:** May 26, 2026  
**Status:** Ready for Implementation