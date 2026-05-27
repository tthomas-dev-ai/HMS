# Aastha Hospitals - Frontend Application

React + TypeScript frontend for the Outpatient Registration System with AI-powered triage.

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

### Installation

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.example .env

# Start development server
npm run dev
```

The application will be available at `http://localhost:3000`

## 📁 Project Structure

```
frontend/
├── src/
│   ├── api/              # API client and service modules
│   │   ├── client.ts     # Axios instance with interceptors
│   │   ├── auth.ts       # Authentication API
│   │   └── patients.ts   # Patients API
│   ├── components/       # Reusable React components
│   │   └── common/       # Common components
│   ├── pages/            # Page components
│   │   ├── HomePage.tsx
│   │   ├── LoginPage.tsx
│   │   ├── RegisterPage.tsx
│   │   ├── patient/      # Patient role pages
│   │   ├── doctor/       # Doctor role pages
│   │   ├── nurse/        # Nurse role pages
│   │   └── admin/        # Admin role pages
│   ├── store/            # Zustand state management
│   │   ├── authStore.ts
│   │   └── notificationStore.ts
│   ├── theme/            # Material-UI theme configuration
│   │   └── muiTheme.ts
│   ├── types/            # TypeScript type definitions
│   │   └── index.ts
│   ├── App.tsx           # Main app component with routing
│   ├── main.tsx          # Application entry point
│   └── index.css         # Global styles
├── index.html            # HTML template
├── package.json          # Dependencies and scripts
├── tsconfig.json         # TypeScript configuration
├── vite.config.ts        # Vite build configuration
└── README.md            # This file
```

## 🎨 Technology Stack

- **React 18.2** - UI library
- **TypeScript 5.2** - Type safety
- **Vite 5.0** - Build tool and dev server
- **Material-UI 5.14** - UI component library
- **IBM Carbon 1.45** - Data tables and forms
- **Zustand 4.4** - State management
- **Axios 1.6** - HTTP client
- **React Router 6.20** - Routing

## 🔑 Features Implemented

### Core Infrastructure
- ✅ Axios client with authentication interceptors
- ✅ Session-based authentication with localStorage
- ✅ Zustand stores for auth and notifications
- ✅ Material-UI theme with hospital branding
- ✅ TypeScript types for all API models
- ✅ Protected routes with role-based access control

### Pages
- ✅ HomePage with hospital branding
- ✅ LoginPage with test credentials
- ✅ Dashboard placeholders for all roles

### API Integration
- ✅ Authentication API (login, register, logout)
- ✅ Patients API (register, list, update, queue)
- ✅ Error handling and notifications

## 🎯 User Roles

The application supports 5 user roles:

1. **PATIENT** - Register, view status, track queue position
2. **DOCTOR** - View consultations, prescribe medicines, generate PDFs
3. **NURSE** - Record vitals, triage patients, manage queue
4. **STAFF** - Assist with patient flow
5. **ADMIN** - Manage users and system configuration

## 🔐 Test Credentials

```
Admin:
  Email: admin@hospital.com
  Password: Admin@123

Doctor:
  Email: dr.sharma@hospital.com
  Password: Doctor@123

Nurse:
  Email: nurse.rita@hospital.com
  Password: Nurse@123
```

## 📝 Available Scripts

```bash
# Development
npm run dev          # Start dev server with hot reload

# Build
npm run build        # Build for production
npm run preview      # Preview production build

# Linting
npm run lint         # Run ESLint
```

## 🌐 API Configuration

The frontend connects to the backend API. Configure the API URL in `.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## 🎨 Theming

The application uses a custom Material-UI theme with hospital branding:

- **Primary Color**: Professional Blue (#1976d2)
- **Secondary Color**: Emergency Red (#dc004e)
- **Success Color**: Healthy Green (#2e7d32)

Status colors are defined for:
- Patient flow states (REGISTERED, BOOKED, WAITING, etc.)
- Severity levels (SEVERE, NORMAL)
- User roles (ADMIN, DOCTOR, NURSE, etc.)

## 🔄 State Management

### Auth Store
- User authentication state
- Session management
- Login/logout actions
- Auto-refresh on app load

### Notification Store
- Toast notifications
- Success/error/warning/info messages
- Auto-dismiss after duration

## 🚧 Next Steps

### Immediate (Phase 1)
- [ ] Complete patient registration form (NEW/EXISTING/GUEST)
- [ ] Build patient dashboard with real-time queue position
- [ ] Implement vitals entry form

### Short Term (Phase 2)
- [ ] Nurse triage interface
- [ ] Doctor consultation interface
- [ ] Prescription writer with PDF preview

### Medium Term (Phase 3)
- [ ] Admin panel for user management
- [ ] Real-time status updates with polling
- [ ] Advanced queue management

## 📚 Documentation

- [Technical Specification](../TECHNICAL_SPECIFICATION.md)
- [Implementation Roadmap](../IMPLEMENTATION_ROADMAP.md)
- [API Testing Guide](../API_TESTING_GUIDE.md)
- [Frontend Setup Guide](../FRONTEND_SETUP_GUIDE.md)

## 🐛 Known Issues

- TypeScript errors are expected until `npm install` is run
- Some dashboard pages are placeholders
- Real-time updates not yet implemented

## 🤝 Contributing

1. Follow the existing code structure
2. Use TypeScript for type safety
3. Follow Material-UI design patterns
4. Write clean, documented code
5. Test all user flows

## 📄 License

Copyright © 2024 Aastha Hospitals. All rights reserved.