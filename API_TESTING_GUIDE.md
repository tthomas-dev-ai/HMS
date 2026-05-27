# API Testing Guide
**Aastha Hospitals Outpatient Registration System**

This guide provides step-by-step instructions for testing the implemented API endpoints.

---

## 🚀 Getting Started

### 1. Start the Backend Server

```bash
# Navigate to backend directory
cd backend

# Install dependencies (if not already done)
pip install -r requirements.txt

# Initialize database with sample data
python scripts/init_db.py

# Start the server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### 2. Sample Test Accounts

The database is pre-seeded with these accounts:

| Username | Password | Role | Email |
|----------|----------|------|-------|
| admin | Admin@123 | ADMIN | admin@aastha.hospital |
| dr.sharma | Doctor@123 | DOCTOR | dr.sharma@aastha.hospital |
| dr.patel | Doctor@123 | DOCTOR | dr.patel@aastha.hospital |
| nurse.rita | Nurse@123 | NURSE | nurse.rita@aastha.hospital |
| nurse.priya | Nurse@123 | NURSE | nurse.priya@aastha.hospital |
| staff.raj | Staff@123 | STAFF | staff.raj@aastha.hospital |

---

## 📋 API Endpoints Testing

### Base URL
```
http://localhost:8000/api/v1
```

---

## 1. Authentication Endpoints

### 1.1 Register New User

**Endpoint:** `POST /api/v1/auth/register`

**Request Body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass@123",
  "full_name": "John Doe",
  "phone": "+1234567890",
  "emergency_contact": "+0987654321"
}
```

**Expected Response (201):**
```json
{
  "success": true,
  "message": "User registered successfully",
  "user": {
    "id": 7,
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "role": "PATIENT",
    "is_active": true
  }
}
```

**cURL Command:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass@123",
    "full_name": "John Doe",
    "phone": "+1234567890"
  }'
```

---

### 1.2 Login

**Endpoint:** `POST /api/v1/auth/login`

**Request Body:**
```json
{
  "username": "admin",
  "password": "Admin@123"
}
```

**Expected Response (200):**
```json
{
  "success": true,
  "message": "Login successful",
  "session_id": "abc123def456...",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@aastha.hospital",
    "full_name": "Admin User",
    "role": "ADMIN",
    "is_active": true
  }
}
```

**Important:** Save the `session_id` - you'll need it for authenticated requests!

**cURL Command:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "Admin@123"
  }'
```

---

### 1.3 Get Current User Info

**Endpoint:** `GET /api/v1/auth/me`

**Headers:**
```
Authorization: Bearer <session_id>
```

**Expected Response (200):**
```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@aastha.hospital",
  "full_name": "Admin User",
  "role": "ADMIN",
  "is_active": true
}
```

**cURL Command:**
```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer <your_session_id>"
```

---

### 1.4 Change Password

**Endpoint:** `POST /api/v1/auth/change-password`

**Headers:**
```
Authorization: Bearer <session_id>
```

**Request Body:**
```json
{
  "current_password": "Admin@123",
  "new_password": "NewAdmin@456"
}
```

**Expected Response (200):**
```json
{
  "success": true,
  "message": "Password changed successfully. Please login again."
}
```

---

### 1.5 Logout

**Endpoint:** `POST /api/v1/auth/logout`

**Headers:**
```
Authorization: Bearer <session_id>
```

**Expected Response (200):**
```json
{
  "success": true,
  "message": "Logout successful"
}
```

---

## 2. Patient Registration Endpoints

### 2.1 Register NEW Patient (with new user account)

**Endpoint:** `POST /api/v1/patients/register`

**Request Body:**
```json
{
  "patient_type": "NEW",
  "username": "patient_john",
  "email": "patient@example.com",
  "password": "Patient@123",
  "full_name": "John Patient",
  "phone": "+1234567890",
  "emergency_contact": "+0987654321",
  "symptoms": "Fever and cough for 3 days",
  "is_vip": false
}
```

**Expected Response (201):**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": 4,
  "token_number": 20,
  "is_priority": false,
  "status": "REGISTERED"
}
```

**cURL Command:**
```bash
curl -X POST "http://localhost:8000/api/v1/patients/register" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_type": "NEW",
    "username": "patient_john",
    "email": "patient@example.com",
    "password": "Patient@123",
    "full_name": "John Patient",
    "phone": "+1234567890",
    "symptoms": "Fever and cough for 3 days",
    "is_vip": false
  }'
```

---

### 2.2 Register EXISTING Patient (authenticated user)

**Endpoint:** `POST /api/v1/patients/register`

**Headers:**
```
Authorization: Bearer <session_id>
```

**Request Body:**
```json
{
  "patient_type": "EXISTING",
  "symptoms": "Headache and dizziness",
  "is_vip": false
}
```

**Expected Response (201):**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": 5,
  "token_number": 21,
  "is_priority": false,
  "status": "REGISTERED"
}
```

---

### 2.3 Register GUEST Patient (no account)

**Endpoint:** `POST /api/v1/patients/register`

**Request Body:**
```json
{
  "patient_type": "GUEST",
  "guest_name": "Jane Guest",
  "guest_email": "guest@example.com",
  "guest_phone": "+1122334455",
  "emergency_contact": "+5544332211",
  "symptoms": "Chest pain",
  "is_vip": false
}
```

**Expected Response (201):**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": 6,
  "token_number": 22,
  "is_priority": false,
  "status": "REGISTERED"
}
```

---

### 2.4 Register VIP/SEVERE Patient (Priority Token 1-19)

**Endpoint:** `POST /api/v1/patients/register`

**Request Body:**
```json
{
  "patient_type": "GUEST",
  "guest_name": "Emergency Patient",
  "guest_email": "emergency@example.com",
  "guest_phone": "+9988776655",
  "symptoms": "Severe chest pain, difficulty breathing",
  "is_vip": true
}
```

**Expected Response (201):**
```json
{
  "success": true,
  "message": "Patient registered successfully",
  "patient_id": 7,
  "token_number": 1,
  "is_priority": true,
  "status": "REGISTERED"
}
```

---

### 2.5 Get Patient Details

**Endpoint:** `GET /api/v1/patients/{patient_id}`

**Headers:**
```
Authorization: Bearer <session_id>
```

**Expected Response (200):**
```json
{
  "id": 4,
  "user_id": 7,
  "patient_type": "NEW",
  "status": "REGISTERED",
  "full_name": "John Patient",
  "email": "patient@example.com",
  "phone": "+1234567890",
  "symptoms": "Fever and cough for 3 days",
  "token_number": 20,
  "is_vip": false,
  "created_at": "2026-05-26T06:00:00"
}
```

**cURL Command:**
```bash
curl -X GET "http://localhost:8000/api/v1/patients/4" \
  -H "Authorization: Bearer <your_session_id>"
```

---

### 2.6 List All Patients (Medical Staff Only)

**Endpoint:** `GET /api/v1/patients/`

**Headers:**
```
Authorization: Bearer <nurse_or_doctor_session_id>
```

**Query Parameters:**
- `status_filter` (optional): Filter by status (REGISTERED, WAITING, etc.)
- `limit` (optional): Max results (default: 100)
- `page` (optional): Page number (default: 1)

**Expected Response (200):**
```json
{
  "success": true,
  "patients": [
    {
      "id": 1,
      "full_name": "Sample Patient 1",
      "status": "REGISTERED",
      "token_number": 20
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 100
}
```

---

### 2.7 Get Waiting Queue

**Endpoint:** `GET /api/v1/patients/queue/waiting`

**Headers:**
```
Authorization: Bearer <medical_staff_session_id>
```

**Expected Response (200):**
```json
{
  "success": true,
  "patients": [
    {
      "id": 7,
      "token_number": 1,
      "full_name": "Emergency Patient",
      "status": "WAITING"
    },
    {
      "id": 4,
      "token_number": 20,
      "full_name": "John Patient",
      "status": "WAITING"
    }
  ],
  "total": 2,
  "page": 1,
  "page_size": 2
}
```

---

### 2.8 Update Patient Status

**Endpoint:** `PATCH /api/v1/patients/{patient_id}/status`

**Headers:**
```
Authorization: Bearer <medical_staff_session_id>
```

**Query Parameters:**
- `new_status`: New status value (BOOKED, WAITING, IN_CONSULTATION, COMPLETED)

**Example:**
```
PATCH /api/v1/patients/4/status?new_status=WAITING
```

**Expected Response (200):**
```json
{
  "success": true,
  "message": "Patient status updated to WAITING",
  "patient_id": 4,
  "status": "WAITING"
}
```

**cURL Command:**
```bash
curl -X PATCH "http://localhost:8000/api/v1/patients/4/status?new_status=WAITING" \
  -H "Authorization: Bearer <medical_staff_session_id>"
```

---

### 2.9 Get Queue Position

**Endpoint:** `GET /api/v1/patients/{patient_id}/queue-position`

**Headers:**
```
Authorization: Bearer <session_id>
```

**Expected Response (200):**
```json
{
  "success": true,
  "patient_id": 4,
  "queue_position": 2,
  "status": "WAITING"
}
```

---

### 2.10 Search Patients

**Endpoint:** `GET /api/v1/patients/search/`

**Headers:**
```
Authorization: Bearer <medical_staff_session_id>
```

**Query Parameters:**
- `q`: Search query (min 2 characters)
- `limit` (optional): Max results (default: 50)

**Example:**
```
GET /api/v1/patients/search/?q=john&limit=10
```

**Expected Response (200):**
```json
{
  "success": true,
  "query": "john",
  "results": [
    {
      "id": 4,
      "full_name": "John Patient",
      "email": "patient@example.com",
      "phone": "+1234567890"
    }
  ],
  "count": 1
}
```

---

## 🧪 Testing Workflow

### Complete Patient Registration Flow

1. **Register a NEW patient:**
```bash
curl -X POST "http://localhost:8000/api/v1/patients/register" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_type": "NEW",
    "username": "test_patient",
    "email": "test@example.com",
    "password": "Test@123",
    "full_name": "Test Patient",
    "phone": "+1234567890",
    "symptoms": "Fever",
    "is_vip": false
  }'
```

2. **Login as nurse:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "nurse.rita",
    "password": "Nurse@123"
  }'
```

3. **View waiting queue:**
```bash
curl -X GET "http://localhost:8000/api/v1/patients/queue/waiting" \
  -H "Authorization: Bearer <nurse_session_id>"
```

4. **Update patient to WAITING:**
```bash
curl -X PATCH "http://localhost:8000/api/v1/patients/4/status?new_status=WAITING" \
  -H "Authorization: Bearer <nurse_session_id>"
```

5. **Check queue position:**
```bash
curl -X GET "http://localhost:8000/api/v1/patients/4/queue-position" \
  -H "Authorization: Bearer <nurse_session_id>"
```

---

## 🔍 Testing with Swagger UI

1. Open browser: `http://localhost:8000/docs`
2. Click "Authorize" button
3. Enter session ID from login response
4. Test endpoints interactively

---

## ✅ Expected Behaviors

### Token Assignment
- **Priority tokens (1-19):** Assigned to VIP patients or SEVERE triage cases
- **Regular tokens (20+):** Assigned to normal patients
- Tokens are daily and reset each day

### Patient Status Flow
```
REGISTERED → BOOKED → WAITING → IN_CONSULTATION → COMPLETED
           ↓
        EMERGENCY (can transition from any status)
           ↓
        CANCELLED (can transition from any status)
```

### Authorization
- **PATIENT:** Can view/update own records only
- **NURSE/STAFF:** Can view/update all patients
- **DOCTOR:** Can view all patients, update consultation status
- **ADMIN:** Full access to all endpoints

---

## 🐛 Common Issues

### 1. "Authorization header missing"
- Make sure to include the `Authorization: Bearer <session_id>` header
- Session ID comes from the login response

### 2. "Invalid session" or "Session expired"
- Sessions expire after 24 hours
- Login again to get a new session ID

### 3. "Not authorized to view this patient"
- Patients can only view their own records
- Use a medical staff account to view all patients

### 4. "Cannot transition from X to Y"
- Follow the valid status transition flow
- Some transitions are not allowed (e.g., COMPLETED → WAITING)

---

## 📊 Next Steps

After testing these endpoints, the following will be implemented:
- Vitals recording endpoints
- AI triage integration endpoints
- Appointment management endpoints
- Prescription generation endpoints
- Token management endpoints

---

**Last Updated:** 2026-05-26
**API Version:** 1.0.0