# 🚀 Quick Fix Guide - Start the Hospital System

## Issue 1: npm ci --only=production Error ✅ FIXED

**Error:** `npm ci --only=production` flag is deprecated

**Fix Applied:** Updated `frontend/Dockerfile` to use `npm ci` without the deprecated flag.

---

## 🎯 How to Start the System (Updated Steps)

### Step 1: Clean Up Previous Build Attempts

```bash
# Stop all containers
docker-compose down

# Remove old images (optional but recommended)
docker-compose down --rmi all

# Or just remove volumes
docker-compose down -v
```

### Step 2: Rebuild with Fixed Dockerfile

```bash
# Rebuild all images with the fix
docker-compose build --no-cache

# Or rebuild just frontend
docker-compose build --no-cache frontend
```

### Step 3: Start Everything

```bash
# Start all services
docker-compose up -d

# Or start with logs to see progress
docker-compose up
```

### Step 4: Verify Services

```bash
# Check status (wait 30-60 seconds)
docker-compose ps

# Expected output:
# NAME                   STATUS
# hospital_postgres      Up (healthy)
# hospital_backend       Up (healthy)
# hospital_frontend      Up (healthy)
# hospital_ai_agent      Up (healthy)
```

---

## 🔧 Alternative: Run Without Docker (If Docker Issues Persist)

### Backend (Terminal 1)

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/macOS)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python scripts/init_db.py

# Start backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (Terminal 2)

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### AI Agent (Terminal 3)

```bash
cd patient_triage_agent

# Start with Docker Compose
docker-compose up -d

# Or install Ollama locally and run
ollama serve
ollama pull llama3.2
python agent.py
```

---

## ✅ Access Points

After starting:

- **Frontend**: http://localhost:5173 (dev) or http://localhost:80 (Docker)
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **AI Agent**: http://localhost:11434

---

## 🔑 Test Credentials

```
Nurse:  nurse@aastha.com / nurse123
Doctor: doctor@aastha.com / doctor123
Admin:  admin@aastha.com / admin123
Staff:  staff@aastha.com / staff123
```

---

## 🐛 Common Issues After Fix

### Issue: Build Still Failing

**Solution 1: Clear Docker cache**
```bash
docker system prune -a
docker-compose build --no-cache
docker-compose up -d
```

**Solution 2: Check package.json exists**
```bash
# Make sure package.json is in frontend directory
ls frontend/package.json
```

### Issue: Frontend Container Exits

**Check logs:**
```bash
docker-compose logs frontend
```

**Common causes:**
- Build failed (check logs)
- Nginx config error (check nginx.conf)
- Port 80 in use (change to 8080)

**Solution:**
```bash
# Rebuild frontend
docker-compose build frontend
docker-compose up -d frontend
```

### Issue: Backend Database Error

**Solution:**
```bash
# Run fix-postgres script
fix-postgres.bat  # Windows
./fix-postgres.sh  # Linux/macOS

# Or manually
docker-compose down -v
docker-compose up -d postgres
timeout /t 15  # Wait 15 seconds
docker-compose up -d
```

---

## 📋 Complete Fresh Start (Nuclear Option)

If nothing works, complete reset:

```bash
# 1. Stop everything
docker-compose down -v

# 2. Remove all Docker data
docker system prune -a --volumes

# 3. Rebuild from scratch
docker-compose build --no-cache

# 4. Start
docker-compose up -d

# 5. Wait 60 seconds
timeout /t 60

# 6. Check status
docker-compose ps
```

---

## 🎯 Verification Checklist

After starting, verify:

- [ ] PostgreSQL is healthy: `docker-compose ps postgres`
- [ ] Backend is healthy: `curl http://localhost:8000/api/health`
- [ ] Frontend is accessible: `curl http://localhost:80`
- [ ] AI Agent is running: `curl http://localhost:11434/api/tags`
- [ ] Can login: Open http://localhost:80/login
- [ ] Can register patient: Click "Register for Outpatient Consultation"

---

## 📞 Quick Commands Reference

```bash
# Start
docker-compose up -d

# Stop
docker-compose down

# Restart service
docker-compose restart backend

# View logs
docker-compose logs -f

# Check status
docker-compose ps

# Rebuild
docker-compose build --no-cache

# Complete reset
docker-compose down -v && docker-compose up -d
```

---

## 🎉 Success Indicators

System is working when:

1. ✅ All 4 services show "Up (healthy)"
2. ✅ Frontend loads at http://localhost:80
3. ✅ API docs load at http://localhost:8000/docs
4. ✅ Can login with test credentials
5. ✅ Can register a new patient
6. ✅ Nurse can see patient queue

---

## 📚 Documentation Files

- **QUICK_FIX.md** - This file (quick fixes)
- **TROUBLESHOOTING.md** - Complete troubleshooting guide
- **DOCKER_STARTUP_GUIDE.md** - Docker details
- **RUN_APPLICATION_GUIDE.md** - Step-by-step instructions
- **DEPLOYMENT_GUIDE.md** - Production deployment

---

**Status: npm Error FIXED ✅**

**Next Step: Run `docker-compose build --no-cache && docker-compose up -d`**