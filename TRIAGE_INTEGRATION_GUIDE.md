# 🏥 AI Triage Integration Guide

## Overview

The Aastha Hospitals system now includes an **AI-powered pre-registration triage check** that analyzes patient symptoms and vitals before registration to determine severity level and recommend appropriate care pathways.

## Architecture

```
┌─────────────────┐
│   Frontend      │
│  (React + TS)   │
└────────┬────────┘
         │
         ├──────────────────┐
         │                  │
         ▼                  ▼
┌─────────────────┐  ┌──────────────────┐
│  Backend API    │  │  Triage API      │
│  (FastAPI)      │  │  (FastAPI)       │
│  Port: 8000     │  │  Port: 8001      │
└─────────────────┘  └────────┬─────────┘
                              │
                              ▼
                     ┌──────────────────┐
                     │  Ollama LLM      │
                     │  (Llama 3.2 3B)  │
                     │  Port: 11434     │
                     └──────────────────┘
```

## Services

### 1. **Ollama Service** (`ollama`)
- **Purpose**: Runs the Llama 3.2 3B language model
- **Port**: 11434
- **Container**: `hospital_ollama`
- **Resources**: 2-4GB RAM, 1-2 CPU cores
- **Startup Time**: ~2 minutes (downloads model on first run)

### 2. **Triage API Service** (`triage-api`)
- **Purpose**: FastAPI wrapper for AI triage analysis
- **Port**: 8001
- **Container**: `hospital_triage_api`
- **Depends On**: Ollama service
- **Endpoints**:
  - `GET /health` - Health check
  - `POST /api/triage/analyze` - Analyze patient vitals/symptoms

### 3. **Backend API** (`backend`)
- **Purpose**: Main hospital management system API
- **Port**: 8000
- **Container**: `hospital_backend`
- **Depends On**: PostgreSQL, Ollama (optional)

### 4. **Frontend** (`frontend`)
- **Purpose**: React web application
- **Port**: 3000
- **Container**: `hospital_frontend`
- **Depends On**: Backend API

### 5. **PostgreSQL** (`postgres`)
- **Purpose**: Production database
- **Port**: 5432
- **Container**: `hospital_postgres`

## Quick Start

### Prerequisites
- Docker Desktop installed and running
- At least 6GB free RAM
- 10GB free disk space (for Ollama model)

### Step 1: Start All Services

```bash
# Start all services (recommended order is automatic via depends_on)
docker-compose up -d

# Or start services individually in order:
docker-compose up -d postgres
docker-compose up -d ollama
docker-compose up -d triage-api
docker-compose up -d backend
docker-compose up -d frontend
```

### Step 2: Monitor Startup

```bash
# Watch all logs
docker-compose logs -f

# Watch specific service
docker-compose logs -f ollama
docker-compose logs -f triage-api
```

**Expected startup sequence:**
1. PostgreSQL: Ready in ~10 seconds
2. Ollama: Downloads model (~2GB), ready in ~2 minutes
3. Triage API: Waits for Ollama, ready in ~30 seconds after Ollama
4. Backend: Initializes database, ready in ~40 seconds
5. Frontend: Ready in ~20 seconds

### Step 3: Verify Services

```bash
# Check all services are healthy
docker-compose ps

# Test individual services
curl http://localhost:11434/api/tags          # Ollama
curl http://localhost:8001/health             # Triage API
curl http://localhost:8000/health             # Backend API
curl http://localhost:3000                    # Frontend
```

### Step 4: Access Application

Open browser: **http://localhost:3000**

## Patient Registration Flow with Triage

### User Journey

1. **Patient visits homepage** → Clicks "Register for Outpatient Consultation"

2. **Step 1: Select Patient Type**
   - NEW: First-time patient (creates account)
   - EXISTING: Returning patient (requires login)
   - GUEST: Quick registration (no account)

3. **Step 2: Basic Information**
   - NEW: Username, password, full name, email, phone
   - GUEST: Name, email/phone (at least one)

4. **Step 3: Symptoms & Vitals** (Optional but recommended)
   - Symptoms: Free-text description
   - Vitals: SpO2, Heart Rate, BP, Temperature, Respiratory Rate

5. **Click "Register" Button**
   - **If vitals/symptoms provided**: AI triage analysis runs
   - **If no data**: Direct registration (no triage)

6. **AI Triage Analysis** (if applicable)
   - System sends data to Triage API
   - Llama 3.2 analyzes against medical thresholds
   - Returns: SEVERE or NORMAL

7. **Triage Result Handling**

   **NORMAL Case:**
   - Registration proceeds automatically
   - Token assigned (20+)
   - Redirected to patient dashboard

   **SEVERE Case:**
   - ⚠️ Warning dialog appears
   - Shows critical condition alert
   - Displays analyzed data
   - Provides two options:
     - **"Call Emergency (108)"**: Opens phone dialer
     - **"Continue with Booking"**: Proceeds with registration
   
8. **Post-Registration**
   - Patient receives token number
   - Status: BOOKED
   - Can view real-time queue position

## Triage API Details

### Request Format

```json
POST http://localhost:8001/api/triage/analyze
Content-Type: application/json

{
  "symptoms": "Chest pain radiating to left arm, shortness of breath",
  "spo2": 88.0,
  "heart_rate": 135,
  "bp_systolic": 185,
  "bp_diastolic": 95,
  "temperature": 98.6,
  "respiratory_rate": 28
}
```

### Response Format

```json
{
  "severity": "SEVERE",
  "patient_text": "Symptoms: Chest pain radiating to left arm, shortness of breath. Vitals: SpO2: 88.0%, Heart Rate: 135 bpm, Blood Pressure: 185/95 mmHg, Temperature: 98.6°F, Respiratory Rate: 28 breaths/min",
  "raw_response": "SEVERE",
  "timestamp": "2026-05-27T06:00:00.000Z",
  "model": "llama3.2:3b",
  "recommendation": "⚠️ IMMEDIATE MEDICAL ATTENTION REQUIRED\n\nThis patient shows signs of a potentially life-threatening condition..."
}
```

### Critical Thresholds (AI Model)

The Llama 3.2 model is trained to detect:

**SEVERE Indicators:**
- Heart rate: <40 or >130 bpm
- Blood pressure: Systolic <90 or >180 mmHg
- Oxygen saturation: <90%
- Temperature: <95°F (35°C) or >104°F (40°C)
- Respiratory rate: <10 or >30 breaths/min
- Critical symptoms: Chest pain, difficulty breathing, altered consciousness, severe bleeding, stroke symptoms, seizures

**NORMAL Indicators:**
- Stable vitals within normal ranges
- Minor injuries or complaints
- Routine check-ups
- Mild symptoms without distress

## Environment Variables

### Frontend (.env)
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_TRIAGE_API_URL=http://localhost:8001
```

### Triage API (docker-compose.yml)
```yaml
environment:
  OLLAMA_ENDPOINT: http://ollama:11434
  PORT: 8001
```

### Backend (docker-compose.yml)
```yaml
environment:
  AI_TRIAGE_URL: http://triage-api:8001  # Optional, for future integration
```

## Troubleshooting

### Issue: Ollama service not starting
```bash
# Check logs
docker-compose logs ollama

# Common causes:
# - Insufficient RAM (needs 2-4GB)
# - Disk space (model is ~2GB)
# - Port 11434 already in use

# Solution: Increase Docker resources or free up space
```

### Issue: Triage API returns 500 error
```bash
# Check if Ollama is healthy
curl http://localhost:11434/api/tags

# Restart triage-api
docker-compose restart triage-api

# Check logs
docker-compose logs triage-api
```

### Issue: Frontend can't reach Triage API
```bash
# Verify CORS settings in triage API
# Check browser console for CORS errors
# Ensure VITE_TRIAGE_API_URL is set correctly

# Rebuild frontend with correct env
docker-compose up -d --build frontend
```

### Issue: Model download is slow
```bash
# The Llama 3.2 3B model is ~2GB
# First startup takes 2-5 minutes depending on internet speed
# Subsequent starts are instant (model is cached)

# Monitor download progress
docker-compose logs -f ollama
```

## Testing the Triage System

### Test Case 1: Normal Patient
```json
{
  "symptoms": "Routine checkup, feeling well",
  "spo2": 98,
  "heart_rate": 72,
  "bp_systolic": 120,
  "bp_diastolic": 80,
  "temperature": 98.6
}
```
**Expected**: NORMAL → Direct registration

### Test Case 2: Critical Patient
```json
{
  "symptoms": "Severe chest pain, difficulty breathing",
  "spo2": 85,
  "heart_rate": 140,
  "bp_systolic": 190,
  "bp_diastolic": 100,
  "temperature": 99.5
}
```
**Expected**: SEVERE → Warning dialog

### Test Case 3: No Vitals
```json
{
  "symptoms": "Minor headache"
}
```
**Expected**: NORMAL → Direct registration

## Performance Considerations

### Triage API Response Times
- **With cached model**: 2-5 seconds
- **First request**: 5-10 seconds (model loading)
- **Timeout**: 30 seconds (configurable)

### Scaling Recommendations
- **Low traffic (<100 patients/day)**: Single Ollama instance sufficient
- **Medium traffic (100-500/day)**: Consider GPU acceleration
- **High traffic (>500/day)**: Deploy multiple Ollama instances with load balancer

## Security Notes

1. **Triage API**: Currently allows all origins (CORS: "*")
   - **Production**: Restrict to specific frontend domain
   
2. **Model Data**: Patient data sent to local Ollama only
   - No external API calls
   - Data not stored by triage service
   
3. **HIPAA Compliance**: 
   - All data stays within your infrastructure
   - No third-party AI services used
   - Audit logs available in backend

## Maintenance

### Update Ollama Model
```bash
# Stop services
docker-compose down

# Remove old model volume
docker volume rm hms_ollama_data

# Restart (will download latest model)
docker-compose up -d ollama
```

### View Triage API Metrics
```bash
# Access FastAPI docs
open http://localhost:8001/docs

# Health check
curl http://localhost:8001/health
```

### Backup Considerations
- Ollama model: Stored in `ollama_data` volume (~2GB)
- No patient data stored in triage service
- All patient records in PostgreSQL (backup separately)

## Future Enhancements

1. **Triage History**: Store triage results in database for audit
2. **Nurse Override**: Allow nurses to review AI recommendations
3. **Multi-language**: Support regional languages in symptom analysis
4. **Advanced Models**: Upgrade to larger Llama models for better accuracy
5. **Integration**: Connect triage results to EHR systems

## Support

For issues or questions:
- Check logs: `docker-compose logs [service-name]`
- Verify health: `docker-compose ps`
- Restart service: `docker-compose restart [service-name]`
- Full reset: `docker-compose down -v && docker-compose up -d`

---

**Made with Bob** 🏥