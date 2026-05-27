# 🚀 Quick Start Guide - Aastha Hospitals HMS

## Prerequisites

- **Docker Desktop** installed and running
- **Minimum Requirements**:
  - RAM: 8GB (6GB for services + 2GB overhead)
  - Disk: 15GB free space
  - CPU: 4 cores recommended

## Step-by-Step Setup

### Step 1: Start Services

```bash
# Start all services
docker-compose up -d

# Monitor startup
docker-compose logs -f
```

**Expected Output:**
```
✓ Container hospital_postgres       Started
✓ Container hospital_ollama         Started
✓ Container hospital_triage_api     Started
✓ Container hospital_backend        Started
✓ Container hospital_frontend       Started
```

### Step 2: Initialize Ollama Model

The Ollama service starts but needs the Llama 3.2 model to be pulled manually.

**On Linux/Mac:**
```bash
chmod +x scripts/init-ollama.sh
./scripts/init-ollama.sh
```

**On Windows:**
```cmd
scripts\init-ollama.bat
```

**Or manually:**
```bash
docker exec hospital_ollama ollama pull llama3.2:3b
```

This will download the ~2GB model (takes 2-5 minutes depending on internet speed).

### Step 3: Verify All Services

```bash
# Check service status
docker-compose ps

# All services should show "Up (healthy)"
```

**Test endpoints:**
```bash
# PostgreSQL
docker exec hospital_postgres pg_isready -U hospital_user

# Ollama
curl http://localhost:11434/api/tags

# Triage API
curl http://localhost:8001/health

# Backend API
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000
```

### Step 4: Access Application

Open your browser: **http://localhost:3000**

## Default Test Credentials

### Admin Account
- **Username**: `admin`
- **Password**: `admin123`
- **Role**: ADMIN

### Doctor Account
- **Username**: `doctor1`
- **Password**: `doctor123`
- **Role**: DOCTOR

### Nurse Account
- **Username**: `nurse1`
- **Password**: `nurse123`
- **Role**: NURSE

## Testing the AI Triage System

### 1. Register a New Patient

1. Go to homepage → Click **"Register for Outpatient Consultation"**
2. Select **"New Patient"** or **"Guest Registration"**
3. Fill in basic information
4. **Important**: Fill in symptoms and vitals (Step 3)

### 2. Test NORMAL Case

**Symptoms**: "Routine checkup, feeling well"
**Vitals**:
- SpO2: 98%
- Heart Rate: 72 bpm
- BP: 120/80 mmHg
- Temperature: 98.6°F

**Expected**: Direct registration, no warning dialog

### 3. Test SEVERE Case

**Symptoms**: "Severe chest pain, difficulty breathing"
**Vitals**:
- SpO2: 85%
- Heart Rate: 140 bpm
- BP: 190/100 mmHg
- Temperature: 99.5°F

**Expected**: 
- ⚠️ Warning dialog appears
- Shows "IMMEDIATE MEDICAL ATTENTION REQUIRED"
- Options: "Call Emergency (108)" or "Continue with Booking"

## Service Ports

| Service | Port | URL |
|---------|------|-----|
| Frontend | 3000 | http://localhost:3000 |
| Backend API | 8000 | http://localhost:8000 |
| Triage API | 8001 | http://localhost:8001 |
| Ollama | 11434 | http://localhost:11434 |
| PostgreSQL | 5432 | localhost:5432 |

## Common Commands

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f triage-api
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Restart Services
```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart triage-api
docker-compose restart backend
```

### Stop Services
```bash
# Stop all services
docker-compose down

# Stop and remove volumes (fresh start)
docker-compose down -v
```

### Rebuild Services
```bash
# Rebuild all
docker-compose up -d --build

# Rebuild specific service
docker-compose up -d --build backend
```

## Troubleshooting

### Issue: Ollama container fails to start

**Solution**: Use the official Ollama image (already configured in docker-compose.yml)
```bash
docker-compose down
docker-compose up -d ollama
# Wait for Ollama to start
./scripts/init-ollama.sh  # or init-ollama.bat on Windows
```

### Issue: Triage API shows "unhealthy"

**Check if Ollama has the model:**
```bash
docker exec hospital_ollama ollama list
```

**If model is missing:**
```bash
docker exec hospital_ollama ollama pull llama3.2:3b
docker-compose restart triage-api
```

### Issue: Backend database errors

**Reinitialize database:**
```bash
docker-compose down -v
docker-compose up -d postgres
# Wait 10 seconds
docker-compose up -d backend
```

### Issue: Frontend can't connect to APIs

**Check environment variables:**
```bash
# Verify .env file exists with:
VITE_API_BASE_URL=http://localhost:8000
VITE_TRIAGE_API_URL=http://localhost:8001

# Rebuild frontend
docker-compose up -d --build frontend
```

### Issue: Port already in use

**Find and kill process:**
```bash
# Linux/Mac
lsof -ti:3000 | xargs kill -9
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

## Development Workflow

### 1. Make Code Changes

**Backend changes:**
```bash
# Edit files in backend/
docker-compose restart backend
```

**Frontend changes:**
```bash
# Edit files in frontend/
# Hot reload is automatic (Vite dev server)
```

**Triage API changes:**
```bash
# Edit files in patient_triage_agent/
docker-compose restart triage-api
```

### 2. View Database

```bash
# Connect to PostgreSQL
docker exec -it hospital_postgres psql -U hospital_user -d hospital_db

# List tables
\dt

# Query data
SELECT * FROM users;
SELECT * FROM patients;
```

### 3. Test API Endpoints

**Using curl:**
```bash
# Health check
curl http://localhost:8000/health

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Triage analysis
curl -X POST http://localhost:8001/api/triage/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "symptoms": "Chest pain",
    "spo2": 85,
    "heart_rate": 140
  }'
```

**Using API docs:**
- Backend: http://localhost:8000/docs
- Triage: http://localhost:8001/docs

## Production Deployment

### 1. Update Environment Variables

Create `.env` file:
```env
# Database
POSTGRES_DB=hospital_db
POSTGRES_USER=hospital_user
POSTGRES_PASSWORD=<strong-password>

# Backend
SECRET_KEY=<generate-secure-key-min-32-chars>
SESSION_EXPIRE_HOURS=24
CORS_ORIGINS=https://yourdomain.com

# Frontend
VITE_API_BASE_URL=https://api.yourdomain.com
VITE_TRIAGE_API_URL=https://triage.yourdomain.com
```

### 2. Use Production Docker Compose

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### 3. Set Up Reverse Proxy (Nginx)

Configure Nginx to proxy:
- Frontend: yourdomain.com → localhost:3000
- Backend: api.yourdomain.com → localhost:8000
- Triage: triage.yourdomain.com → localhost:8001

### 4. Enable HTTPS

Use Let's Encrypt with Certbot:
```bash
certbot --nginx -d yourdomain.com -d api.yourdomain.com -d triage.yourdomain.com
```

## Next Steps

1. ✅ **Explore the Application**: Login with test credentials
2. ✅ **Test Patient Registration**: Try both NORMAL and SEVERE cases
3. ✅ **Review Documentation**: 
   - `TRIAGE_INTEGRATION_GUIDE.md` - Complete triage system guide
   - `SERVICE_STARTUP_ORDER.md` - Service dependencies
   - `TECHNICAL_SPECIFICATION.md` - System architecture
4. ✅ **Customize**: Modify branding, add features, adjust thresholds

## Support

For issues or questions:
- Check logs: `docker-compose logs [service-name]`
- Verify health: `docker-compose ps`
- Restart service: `docker-compose restart [service-name]`
- Full reset: `docker-compose down -v && docker-compose up -d`

---

**Made with Bob** 🏥