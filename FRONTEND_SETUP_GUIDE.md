# Frontend Setup Guide
**Aastha Hospitals Outpatient Registration System**

## 📋 Current Status

### ✅ Completed (Backend - 100%)
- Complete FastAPI backend with 40 endpoints
- 8 database models with relationships
- 8 service layer modules
- AI triage integration (Llama 3.2)
- PDF prescription generation
- Session-based authentication
- Role-based access control

### 🚧 In Progress (Frontend - 5%)
- ✅ Project configuration files
- ⏳ React application structure
- ⏳ Components and pages
- ⏳ State management
- ⏳ API integration

---

## 🎯 Frontend Architecture Plan

### Technology Stack
- **Framework:** React 18.2 with TypeScript
- **Build Tool:** Vite 5.0
- **UI Libraries:** 
  - Material-UI 5.14 (primary components)
  - IBM Carbon 1.45 (data tables, forms)
- **Routing:** React Router DOM 6.20
- **State Management:** Zustand 4.4
- **HTTP Client:** Axios 1.6
- **Date Handling:** date-fns 3.0

### Project Structure
```
frontend/
├── public/
│   ├── index.html
│   └── assets/
│       └── logo.svg
├── src/
│   ├── api/              # API client and endpoints
│   │   ├── client.ts
│   │   ├── auth.ts
│   │   ├── patients.ts
│   │   ├── vitals.ts
│   │   ├── triage.ts
│   │   ├── appointments.ts
│   │   └── prescriptions.ts
│   ├── components/       # Reusable components
│   │   ├── common/
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── Loading.tsx
│   │   ├── auth/
│   │   │   ├── LoginForm.tsx
│   │   │   └── RegisterForm.tsx
│   │   ├── patient/
│   │   │   ├── PatientCard.tsx
│   │   │   ├── QueuePosition.tsx
│   │   │   └── StatusBadge.tsx
│   │   └── forms/
│   │       ├── VitalsForm.tsx
│   │       ├── TriageForm.tsx
│   │       └── PrescriptionForm.tsx
│   ├── pages/            # Page components
│   │   ├── HomePage.tsx
│   │   ├── LoginPage.tsx
│   │   ├── RegisterPage.tsx
│   │   ├── patient/
│   │   │   ├── PatientDashboard.tsx
│   │   │   └── PatientRegistration.tsx
│   │   ├── nurse/
│   │   │   ├── NurseDashboard.tsx
│   │   │   ├── TriageQueue.tsx
│   │   │   └── VitalsEntry.tsx
│   │   ├── doctor/
│   │   │   ├── DoctorDashboard.tsx
│   │   │   ├── ConsultationRoom.tsx
│   │   │   └── PrescriptionWriter.tsx
│   │   └── admin/
│   │       ├── AdminDashboard.tsx
│   │       └── UserManagement.tsx
│   ├── store/            # Zustand stores
│   │   ├── authStore.ts
│   │   ├── patientStore.ts
│   │   └── notificationStore.ts
│   ├── types/            # TypeScript types
│   │   ├── api.ts
│   │   ├── models.ts
│   │   └── enums.ts
│   ├── utils/            # Utility functions
│   │   ├── constants.ts
│   │   ├── formatters.ts
│   │   └── validators.ts
│   ├── theme/            # Theme configuration
│   │   ├── muiTheme.ts
│   │   └── carbonTheme.ts
│   ├── App.tsx           # Main app component
│   ├── main.tsx          # Entry point
│   └── router.tsx        # Route configuration
├── package.json          # ✅ Created
├── vite.config.ts        # ✅ Created
├── tsconfig.json         # ✅ Created
└── tsconfig.node.json    # ✅ Created
```

---

## 🚀 Setup Instructions

### 1. Install Dependencies

```bash
cd frontend
npm install
```

This will install:
- React and React DOM
- TypeScript
- Vite
- Material-UI and IBM Carbon
- Axios for API calls
- Zustand for state management
- React Router for navigation
- date-fns for date formatting

### 2. Environment Configuration

Create `.env` file:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=Aastha Hospitals
VITE_APP_VERSION=1.0.0
```

### 3. Start Development Server

```bash
npm run dev
```

Frontend will be available at: `http://localhost:3000`

---

## 📝 Implementation Checklist

### Phase 1: Core Setup (Next Steps)
- [ ] Create `src/main.tsx` - Application entry point
- [ ] Create `src/App.tsx` - Main app component
- [ ] Create `src/router.tsx` - Route configuration
- [ ] Create `src/theme/muiTheme.ts` - Material-UI theme
- [ ] Create `src/theme/carbonTheme.ts` - IBM Carbon theme

### Phase 2: API Integration
- [ ] Create `src/api/client.ts` - Axios client with interceptors
- [ ] Create `src/api/auth.ts` - Authentication endpoints
- [ ] Create `src/api/patients.ts` - Patient endpoints
- [ ] Create `src/api/vitals.ts` - Vitals endpoints
- [ ] Create `src/api/triage.ts` - Triage endpoints
- [ ] Create `src/api/appointments.ts` - Appointment endpoints
- [ ] Create `src/api/prescriptions.ts` - Prescription endpoints

### Phase 3: State Management
- [ ] Create `src/store/authStore.ts` - Authentication state
- [ ] Create `src/store/patientStore.ts` - Patient data state
- [ ] Create `src/store/notificationStore.ts` - Notifications

### Phase 4: Common Components
- [ ] Create `src/components/common/Header.tsx`
- [ ] Create `src/components/common/Footer.tsx`
- [ ] Create `src/components/common/Sidebar.tsx`
- [ ] Create `src/components/common/Loading.tsx`

### Phase 5: Authentication
- [ ] Create `src/pages/HomePage.tsx` - Landing page
- [ ] Create `src/pages/LoginPage.tsx` - Login page
- [ ] Create `src/pages/RegisterPage.tsx` - Registration page
- [ ] Create `src/components/auth/LoginForm.tsx`
- [ ] Create `src/components/auth/RegisterForm.tsx`

### Phase 6: Patient Features
- [ ] Create `src/pages/patient/PatientRegistration.tsx`
- [ ] Create `src/pages/patient/PatientDashboard.tsx`
- [ ] Create `src/components/patient/PatientCard.tsx`
- [ ] Create `src/components/patient/QueuePosition.tsx`
- [ ] Create `src/components/patient/StatusBadge.tsx`

### Phase 7: Nurse Features
- [ ] Create `src/pages/nurse/NurseDashboard.tsx`
- [ ] Create `src/pages/nurse/TriageQueue.tsx`
- [ ] Create `src/pages/nurse/VitalsEntry.tsx`
- [ ] Create `src/components/forms/VitalsForm.tsx`
- [ ] Create `src/components/forms/TriageForm.tsx`

### Phase 8: Doctor Features
- [ ] Create `src/pages/doctor/DoctorDashboard.tsx`
- [ ] Create `src/pages/doctor/ConsultationRoom.tsx`
- [ ] Create `src/pages/doctor/PrescriptionWriter.tsx`
- [ ] Create `src/components/forms/PrescriptionForm.tsx`

### Phase 9: Admin Features
- [ ] Create `src/pages/admin/AdminDashboard.tsx`
- [ ] Create `src/pages/admin/UserManagement.tsx`

### Phase 10: Polish & Testing
- [ ] Add loading states
- [ ] Add error handling
- [ ] Add form validation
- [ ] Add real-time updates
- [ ] Add responsive design
- [ ] Test all user flows

---

## 🎨 Design Guidelines

### Hospital Branding
**Name:** Aastha Hospitals
**Tagline:** "Caring for Life, Healing with Heart"

**Color Palette:**
- Primary: `#1976D2` (Blue - Trust, Healthcare)
- Secondary: `#2E7D32` (Green - Health, Growth)
- Error: `#D32F2F` (Red - Alerts)
- Warning: `#F57C00` (Orange - Warnings)
- Success: `#388E3C` (Green - Success)

**Typography:**
- Headings: Roboto Bold
- Body: Roboto Regular
- Monospace: Roboto Mono (for data)

### UI Principles
1. **Clarity:** Clear labels and instructions
2. **Accessibility:** WCAG 2.1 AA compliance
3. **Responsiveness:** Mobile-first design
4. **Consistency:** Uniform spacing and styling
5. **Feedback:** Loading states and confirmations

---

## 🔗 API Integration

### Authentication Flow
```typescript
// Login
POST /api/v1/auth/login
Body: { username, password }
Response: { session_id, user }

// Store session_id in localStorage
// Add to all subsequent requests as:
// Authorization: Bearer <session_id>
```

### Patient Registration Flow
```typescript
// 1. Register patient
POST /api/v1/patients/register
Body: { patient_type, ... }
Response: { patient_id, token_number }

// 2. Record vitals (optional)
POST /api/v1/vitals/
Body: { patient_id, spo2, heart_rate, ... }

// 3. Run triage
POST /api/v1/triage/analyze
Body: { patient_id, symptoms }
Response: { severity, recommendations }

// 4. Check queue position
GET /api/v1/patients/{id}/queue-position
Response: { queue_position, status }
```

---

## 📊 State Management

### Auth Store
```typescript
interface AuthState {
  user: User | null;
  sessionId: string | null;
  isAuthenticated: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  register: (data: RegisterData) => Promise<void>;
}
```

### Patient Store
```typescript
interface PatientState {
  currentPatient: Patient | null;
  patients: Patient[];
  queuePosition: number | null;
  fetchPatient: (id: number) => Promise<void>;
  updateStatus: (id: number, status: string) => Promise<void>;
}
```

---

## 🧪 Testing Strategy

### Unit Tests
- Component rendering
- Form validation
- Utility functions
- Store actions

### Integration Tests
- API integration
- Authentication flow
- Patient registration flow
- Triage workflow

### E2E Tests
- Complete user journeys
- Role-based workflows
- Error scenarios

---

## 📦 Build & Deployment

### Development Build
```bash
npm run dev
```

### Production Build
```bash
npm run build
```

Output: `dist/` directory

### Preview Production Build
```bash
npm run preview
```

---

## 🔧 Configuration Files

### ✅ Completed Files

#### package.json
- All dependencies configured
- Scripts for dev, build, preview
- React 18.2, TypeScript 5.2, Vite 5.0

#### vite.config.ts
- React plugin configured
- Path aliases (@/ → ./src/)
- Proxy to backend API
- Port 3000

#### tsconfig.json
- Strict mode enabled
- Path mapping configured
- ES2020 target
- React JSX

#### tsconfig.node.json
- Node-specific TypeScript config
- For Vite configuration

---

## 🚀 Next Steps

### Immediate (Session 1)
1. Create main application files (main.tsx, App.tsx, router.tsx)
2. Set up theme configuration
3. Create API client with authentication
4. Build authentication pages (Login, Register)

### Short Term (Sessions 2-3)
1. Implement patient registration flow
2. Create patient dashboard
3. Build nurse triage interface
4. Implement vitals recording

### Medium Term (Sessions 4-5)
1. Doctor consultation interface
2. Prescription writer with PDF
3. Admin panel
4. Real-time updates

### Long Term (Sessions 6+)
1. Comprehensive testing
2. Performance optimization
3. Accessibility improvements
4. Documentation

---

## 📚 Resources

### Documentation
- [React Docs](https://react.dev/)
- [Material-UI](https://mui.com/)
- [IBM Carbon](https://carbondesignsystem.com/)
- [Zustand](https://github.com/pmndrs/zustand)
- [Vite](https://vitejs.dev/)

### Backend API
- Swagger UI: http://localhost:8000/docs
- API Testing Guide: `API_TESTING_GUIDE.md`
- Technical Specs: `TECHNICAL_SPECIFICATION.md`

---

**Status:** Frontend configuration complete. Ready to begin React application development.

**Last Updated:** 2026-05-26
**Version:** 1.0.0