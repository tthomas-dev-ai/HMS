# 🐳 Docker Startup Guide - Aastha Hospitals

## ✅ YES! Running `docker-compose up` WILL Start Everything!

This guide explains how the Docker Compose configuration ensures all services start properly and in the correct order.

---

## 📋 Table of Contents

1. [Quick Answer](#quick-answer)
2. [What Gets Started](#what-gets-started)
3. [Startup Order & Dependencies](#startup-order--dependencies)
4. [Health Checks](#health-checks)
5. [Automatic Database Setup](#automatic-database-setup)
6. [Three Ways to Start](#three-ways-to-start)
7. [Verification Steps](#verification-steps)
8. [Troubleshooting](#troubleshooting)

---

## 🎯 Quick Answer

**YES!** Running `docker-compose up -d` will:

✅ Start PostgreSQL database  
✅ Start AI Triage Agent (with Llama 3.2)  
✅ Start Backend API (FastAPI)  
✅ Start Frontend (React + Nginx)  
✅ Initialize database with tables and test users  
✅ Wait for dependencies before starting dependent services  
✅ Perform health checks on all services  
✅ Restart services automatically if they crash  

**Everything is automated and orchestrated!**

---

## 🚀 What Gets Started

When you run `docker-compose up -d`, the following services start:

### 1. **PostgreSQL Database** (`postgres`)
- **Container**: `hospital_postgres`
- **Port**: 5432
- **Purpose**: Main database for all application data
- **Data**: Persistent storage in Docker volume
- **Health Check**: Checks if database accepts connections

### 2. **AI Triage Agent** (`ai-agent`)
- **Container**: `hospital_ai_agent`
- **Port**: 11434
- **Purpose**: Llama 3.2 model for patient triage
- **First Run**: Downloads model (~2GB, takes 5-10 minutes)
- **Subsequent Runs**: Uses cached model (starts in seconds)
- **Health Check**: Verifies API is responding

### 3. **Backend API** (`backend`)
- **Container**: `hospital_backend`
- **Port**: 8000
- **Purpose**: FastAPI server with all business logic
- **Startup Actions**:
  - Waits for PostgreSQL to be healthy
  - Runs database initialization script
  - Creates tables if they don't exist
  - Seeds test users (admin, doctor, nurse, staff)
  - Starts FastAPI server
- **Health Check**: Verifies API endpoint responds

### 4. **Frontend** (`frontend`)
- **Container**: `hospital_frontend`
- **Ports**: 80 (HTTP), 443 (HTTPS)
- **Purpose**: React application served by Nginx
- **Startup Actions**:
  - Waits for backend to be healthy
  - Serves static React build
  - Proxies API requests to backend
- **Health Check**: Verifies web server responds

### 5. **Redis** (Optional)
- **Container**: `hospital_redis`
- **Port**: 6379
- **Purpose**: Caching and session storage
- **Status**: Disabled by default (use `--profile with-redis` to enable)

---

## 🔄 Startup Order & Dependencies

The `docker-compose.yml` file defines dependencies to ensure services start in the correct order:

```
1. PostgreSQL starts first (no dependencies)
   ↓
2. AI Agent starts (no dependencies, can run in parallel)
   ↓
3. Backend waits for PostgreSQL to be HEALTHY
   ↓
4. Frontend waits for Backend to be HEALTHY
```

### Dependency Configuration

```yaml
backend:
  depends_on:
    postgres:
      condition: service_healthy  # Waits for health check to pass
    
frontend:
  depends_on:
    backend:
      condition: service_healthy  # Waits for health check to pass
```

**This ensures:**
- Backend never starts before database is ready
- Frontend never starts before backend is ready
- No connection errors or race conditions

---

## 🏥 Health Checks

Each service has a health check that Docker monitors:

### PostgreSQL Health Check
```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U hospital_user"]
  interval: 10s
  timeout: 5s
  retries: 5
```
**Checks**: Database accepts connections

### Backend Health Check
```yaml
healthcheck:
  test: ["CMD-SHELL", "curl -f http://localhost:8000/api/health || exit 1"]
  interval: 30s
  timeout: 10s
  retries: 5
  start_period: 40s
```
**Checks**: API endpoint responds with 200 OK

### Frontend Health Check
```yaml
healthcheck:
  test: ["CMD-SHELL", "curl -f http://localhost:80 || exit 1"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 20s
```
**Checks**: Web server responds

### AI Agent Health Check
```yaml
healthcheck:
  test: ["CMD-SHELL", "curl -f http://localhost:11434/api/tags || exit 1"]
  interval: 30s
  timeout: 10s
  retries: 10
  start_period: 120s
```
**Checks**: Ollama API responds (allows 2 minutes for model loading)

---

## 🗄️ Automatic Database Setup

The backend container automatically initializes the database on startup:

### What Happens:

1. **Backend starts** after PostgreSQL is healthy
2. **Runs initialization script**: `python scripts/init_db.py`
3. **Creates all tables** if they don't exist:
   - users
   - sessions
   - patients
   - vitals
   - triage_results
   - appointments
   - prescriptions
   - tokens
4. **Seeds test users** if database is empty:
   - Admin: admin@aastha.com / admin123
   - Doctor: doctor@aastha.com / doctor123
   - Nurse: nurse@aastha.com / nurse123
   - Staff: staff@aastha.com / staff123
5. **Starts FastAPI server**

### Backend Startup Command:
```bash
sh -c "
  echo 'Waiting for database...' &&
  sleep 5 &&
  echo 'Initializing database...' &&
  python scripts/init_db.py &&
  echo 'Starting backend server...' &&
  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"
```

**You don't need to run any manual database setup!**

---

## 🎬 Three Ways to Start

### Option 1: Simple Start (Recommended)
```bash
docker-compose up -d
```
**What it does:**
- Starts all services in detached mode
- Returns control to terminal immediately
- Services run in background

### Option 2: With Logs (For Debugging)
```bash
docker-compose up
```
**What it does:**
- Starts all services
- Shows live logs from all containers
- Press Ctrl+C to stop

### Option 3: Automated Script (Best Experience)

**Linux/macOS:**
```bash
chmod +x start-hospital-system.sh
./start-hospital-system.sh
```

**Windows:**
```cmd
start-hospital-system.bat
```

**What the script does:**
- Checks if Docker is running
- Creates .env file if missing
- Starts services in correct order
- Waits for each service to be healthy
- Shows colored status messages
- Verifies all services are running
- Opens browser automatically
- Provides access information

---

## ✅ Verification Steps

After starting, verify everything is running:

### 1. Check Service Status
```bash
docker-compose ps
```

**Expected output:**
```
NAME                   STATUS              PORTS
hospital_postgres      Up (healthy)        5432/tcp
hospital_ai_agent      Up (healthy)        11434/tcp
hospital_backend       Up (healthy)        8000/tcp
hospital_frontend      Up (healthy)        80/tcp, 443/tcp
```

All services should show **"Up (healthy)"**

### 2. Check Individual Services

**PostgreSQL:**
```bash
docker-compose exec postgres pg_isready -U hospital_user
```
Expected: `hospital_user:5432 - accepting connections`

**Backend API:**
```bash
curl http://localhost:8000/api/health
```
Expected: `{"status":"healthy"}`

**Frontend:**
```bash
curl http://localhost:80
```
Expected: HTML content

**AI Agent:**
```bash
curl http://localhost:11434/api/tags
```
Expected: JSON with model list

### 3. Test in Browser

1. **Open Frontend**: http://localhost:80
   - Should see Aastha Hospitals homepage
   
2. **Open API Docs**: http://localhost:8000/docs
   - Should see interactive API documentation
   
3. **Test Login**:
   - Go to http://localhost:80/login
   - Use: `nurse@aastha.com` / `nurse123`
   - Should access nurse dashboard

### 4. View Logs

**All services:**
```bash
docker-compose logs -f
```

**Specific service:**
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f ai-agent
docker-compose logs -f postgres
```

---

## 🐛 Troubleshooting

### Issue 1: Services Not Starting

**Check Docker:**
```bash
docker info
```
If error: Start Docker Desktop

**Check logs:**
```bash
docker-compose logs
```

**Restart services:**
```bash
docker-compose down
docker-compose up -d
```

### Issue 2: Port Already in Use

**Error:** `Bind for 0.0.0.0:8000 failed: port is already allocated`

**Solution:**

**Windows:**
```cmd
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Linux/macOS:**
```bash
lsof -ti:8000 | xargs kill -9
```

Or change port in `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Use 8001 instead
```

### Issue 3: Backend Not Healthy

**Check logs:**
```bash
docker-compose logs backend
```

**Common causes:**
- Database not ready (wait longer)
- Database connection error (check credentials)
- Python dependencies missing (rebuild: `docker-compose build backend`)

**Solution:**
```bash
docker-compose restart backend
```

### Issue 4: AI Agent Taking Too Long

**First run:** AI agent downloads Llama 3.2 model (~2GB)

**Check progress:**
```bash
docker-compose logs -f ai-agent
```

**Expected:** You'll see download progress

**Time:** 5-10 minutes on first run, then cached

**Subsequent runs:** Starts in seconds

### Issue 5: Frontend Shows 502 Bad Gateway

**Cause:** Backend not ready yet

**Solution:**
```bash
# Wait for backend to be healthy
docker-compose ps

# If backend is not healthy, check logs
docker-compose logs backend

# Restart if needed
docker-compose restart backend frontend
```

### Issue 6: Database Connection Error

**Check PostgreSQL:**
```bash
docker-compose ps postgres
```

**Check logs:**
```bash
docker-compose logs postgres
```

**Reset database:**
```bash
docker-compose down -v  # Removes volumes
docker-compose up -d
```

### Issue 7: Permission Denied (Linux/macOS)

**Error:** `permission denied while trying to connect to the Docker daemon socket`

**Solution:**
```bash
sudo usermod -aG docker $USER
newgrp docker
```

Or run with sudo:
```bash
sudo docker-compose up -d
```

---

## 📊 Service Startup Timeline

**First Run (with model download):**
```
0:00 - PostgreSQL starts
0:10 - PostgreSQL healthy
0:10 - AI Agent starts downloading model
0:15 - Backend starts, initializes database
0:30 - Backend healthy
0:35 - Frontend starts
0:40 - Frontend healthy
5:00 - AI Agent model download complete
5:10 - AI Agent healthy
```

**Subsequent Runs (model cached):**
```
0:00 - PostgreSQL starts
0:10 - PostgreSQL healthy
0:10 - AI Agent starts (model cached)
0:15 - Backend starts, initializes database
0:30 - Backend healthy
0:30 - AI Agent healthy
0:35 - Frontend starts
0:40 - Frontend healthy
```

**Total time:**
- First run: ~5-10 minutes (model download)
- Subsequent runs: ~40 seconds

---

## 🎯 Summary

### ✅ What Docker Compose Handles Automatically:

1. **Service Orchestration**
   - Starts services in correct order
   - Waits for dependencies
   - Handles health checks

2. **Database Setup**
   - Creates database
   - Runs migrations
   - Seeds test data

3. **Network Configuration**
   - Creates isolated network
   - Configures service discovery
   - Sets up port mappings

4. **Volume Management**
   - Persists database data
   - Stores AI model cache
   - Saves prescription PDFs

5. **Error Recovery**
   - Restarts failed services
   - Retries health checks
   - Maintains service availability

### 🚀 You Just Need to Run:

```bash
docker-compose up -d
```

**That's it!** Everything else is automated.

---

## 📞 Quick Reference

### Start System
```bash
docker-compose up -d
```

### Stop System
```bash
docker-compose down
```

### Restart Service
```bash
docker-compose restart backend
```

### View Logs
```bash
docker-compose logs -f
```

### Check Status
```bash
docker-compose ps
```

### Rebuild Service
```bash
docker-compose build backend
docker-compose up -d backend
```

### Reset Everything
```bash
docker-compose down -v
docker-compose up -d
```

---

## 🎉 Conclusion

**YES! Docker Compose will start everything automatically!**

The configuration includes:
- ✅ Proper dependency management
- ✅ Health checks for all services
- ✅ Automatic database initialization
- ✅ Service restart policies
- ✅ Network isolation
- ✅ Volume persistence

**Just run `docker-compose up -d` and you're good to go!**

For the best experience, use the provided startup scripts:
- **Linux/macOS**: `./start-hospital-system.sh`
- **Windows**: `start-hospital-system.bat`

---

**Built with ❤️ for Aastha Hospitals**