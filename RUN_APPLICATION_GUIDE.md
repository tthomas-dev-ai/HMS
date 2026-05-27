# 🚀 Aastha Hospitals - Step-by-Step Run Guide

## 📋 Quick Navigation
- [Prerequisites](#prerequisites)
- [Option 1: Docker (Recommended)](#option-1-docker-recommended)
- [Option 2: Local Development](#option-2-local-development)
- [Option 3: Individual Services](#option-3-individual-services)
- [Accessing the Application](#accessing-the-application)
- [Test Credentials](#test-credentials)
- [Troubleshooting](#troubleshooting)

---

## ✅ Prerequisites

### Required Software

**For Docker Setup (Recommended):**
- Docker Desktop 20.x or higher
- Docker Compose 2.x or higher
- Git

**For Local Development:**
- Python 3.11 or 3.12 (NOT 3.13)
- Node.js 18.x or higher
- npm 9.x or higher
- Git

### System Requirements
- **RAM:** Minimum 4GB (8GB recommended)
- **Storage:** 10GB free space
- **OS:** Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)

---

## 🐳 Option 1: Docker (Recommended)

### Step 1: Install Docker

#### Windows
1. Download Docker Desktop from https://www.docker.com/products/docker-desktop
2. Run the installer
3. Restart your computer
4. Open Docker Desktop and wait for it to start

#### macOS
1. Download Docker Desktop from https://www.docker.com/products/docker-desktop
2. Drag Docker.app to Applications folder
3. Open Docker from Applications
4. Wait for Docker to start

#### Linux (Ubuntu/Debian)
```bash
# Update package index
sudo apt update

# Install Docker
curl -fsSL https://get.docker.com | sh

# Add your user to docker group
sudo usermod -aG docker $USER

# Install Docker Compose
sudo apt install docker-compose-plugin

# Log out and log back in for group changes to take effect
```

### Step 2: Verify Docker Installation

```bash
# Check Docker version
docker --version
# Should show: Docker version 20.x.x or higher

# Check Docker Compose version
docker-compose --version
# Should show: Docker Compose version 2.x.x or higher

# Test Docker
docker run hello-world
# Should download and run a test container
```

### Step 3: Clone the Repository

```bash
# Clone the repository
git clone <repository-url>

# Navigate to project directory
cd HMS

# Verify you're in the right directory
ls
# Should see: backend/, frontend/, patient_triage_agent/, docker-compose.yml, etc.
```

### Step 4: Configure Environment

```bash
# Copy environment example file
cp .env.example .env

# Edit the .env file (use any text editor)
# Windows: notepad .env
# macOS/Linux: nano .env

# IMPORTANT: Change these values:
# - SECRET_KEY: Use a secure random string (min 32 characters)
# - POSTGRES_PASSWORD: Use a strong password
# - REDIS_PASSWORD: Use a strong password
```

**Minimum Required Changes in .env:**
```bash
SECRET_KEY=your-very-secure-random-secret-key-min-32-characters-long-change-this
POSTGRES_PASSWORD=your_secure_database_password_123
REDIS_PASSWORD=your_secure_redis_password_123
```

### Step 5: Start All Services

```bash
# Build and start all services
docker-compose up -d

# This will:
# 1. Download all required Docker images
# 2. Build custom images for backend, frontend, and AI agent
# 3. Start PostgreSQL database
# 4. Start backend API
# 5. Start frontend
# 6. Start AI triage agent
# 7. Start Redis (optional)

# First time setup takes 5-10 minutes
# Subsequent starts take 10-30 seconds
```

### Step 6: Verify Services are Running

```bash
# Check all services status
docker-compose ps

# Should show all services as "Up" or "running"
# Example output:
# NAME                    STATUS
# hospital_backend        Up (healthy)
# hospital_frontend       Up (healthy)
# hospital_postgres       Up (healthy)
# hospital_ai_agent       Up (healthy)
# hospital_redis          Up (healthy)
```

### Step 7: View Logs (Optional)

```bash
# View logs from all services
docker-compose logs -f

# View logs from specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f ai-agent

# Press Ctrl+C to stop viewing logs
```

### Step 8: Initialize Database (First Time Only)

```bash
# The database is automatically initialized on first run
# To manually initialize or reset:
docker-compose exec backend python scripts/init_db.py
```

### Step 9: Access the Application

Open your web browser and navigate to:
- **Frontend:** http://localhost:80
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs
- **AI Agent:** http://localhost:11434

**You should see the Aastha Hospitals homepage!**

---

## 💻 Option 2: Local Development

### Step 1: Install Python

#### Windows
1. Download Python 3.11 from https://www.python.org/downloads/
2. Run installer
3. **IMPORTANT:** Check "Add Python to PATH"
4. Click "Install Now"
5. Verify installation:
```bash
python --version
# Should show: Python 3.11.x
```

#### macOS
```bash
# Using Homebrew
brew install python@3.11

# Verify installation
python3.11 --version
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
python3.11 --version
```

### Step 2: Install Node.js

#### Windows/macOS
1. Download Node.js 18.x from https://nodejs.org/
2. Run installer
3. Verify installation:
```bash
node --version
# Should show: v18.x.x

npm --version
# Should show: 9.x.x or higher
```

#### Linux (Ubuntu/Debian)
```bash
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs
node --version
npm --version
```

### Step 3: Clone Repository

```bash
git clone <repository-url>
cd HMS
```

### Step 4: Setup Backend

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# You should see (venv) in your terminal prompt

# Install dependencies
pip install -r requirements.txt

# This takes 2-5 minutes

# Copy environment file
cp .env.example .env

# Edit .env file
# Windows: notepad .env
# macOS/Linux: nano .env

# Initialize database
python scripts/init_db.py

# You should see: "Database initialized successfully!"
```

### Step 5: Setup Frontend

```bash
# Open a NEW terminal window
# Navigate to frontend directory
cd HMS/frontend

# Install dependencies
npm install

# This takes 3-5 minutes

# Copy environment file
cp .env.example .env

# Edit .env file if needed
# Windows: notepad .env
# macOS/Linux: nano .env
```

### Step 6: Setup AI Agent

```bash
# Open a NEW terminal window
# Navigate to AI agent directory
cd HMS/patient_triage_agent

# Start with Docker (recommended)
docker-compose up -d

# OR install Ollama locally:
# 1. Install Ollama from https://ollama.com/download
# 2. Pull the model:
ollama pull llama3.2
# 3. Start the agent:
python agent.py
```

### Step 7: Start All Services

**Terminal 1 - Backend:**
```bash
cd HMS/backend
source venv/bin/activate  # Windows: venv\Scripts\activate
uvicorn app.main:app --reload --port 8000

# You should see:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Application startup complete.
```

**Terminal 2 - Frontend:**
```bash
cd HMS/frontend
npm run dev

# You should see:
# VITE v5.0.0  ready in XXX ms
# ➜  Local:   http://localhost:5173/
```

**Terminal 3 - AI Agent:**
```bash
cd HMS/patient_triage_agent
docker-compose up

# OR if running locally:
python agent.py
```

### Step 8: Access the Application

Open your web browser:
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs

---

## 🔧 Option 3: Individual Services

### Start Only Backend

```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

### Start Only Frontend

```bash
cd frontend
npm run dev
```

### Start Only AI Agent

```bash
cd patient_triage_agent
docker-compose up -d
```

---

## 🌐 Accessing the Application

### Main Application URLs

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:80 (Docker)<br>http://localhost:5173 (Local) | Main application interface |
| **Backend API** | http://localhost:8000 | REST API endpoints |
| **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| **AI Agent** | http://localhost:11434 | Triage AI service |

### Application Features

1. **Homepage**
   - Hospital information
   - Patient registration button
   - Contact information

2. **Patient Registration**
   - Choose patient type (NEW/EXISTING/GUEST)
   - Enter personal information
   - Optional vitals entry
   - Get token number

3. **Staff Login**
   - Login with test credentials
   - Access role-specific dashboard

4. **Nurse Dashboard**
   - View patient queue
   - Enter/update vitals
   - Review AI triage results
   - Assign tokens

5. **Doctor Dashboard**
   - View assigned patients
   - Review patient history
   - Write prescriptions
   - Generate PDF prescriptions

6. **Admin Dashboard**
   - Manage users
   - View statistics
   - System configuration

---

## 🔑 Test Credentials

### Staff Login Credentials

```
Nurse Account:
Email: nurse@aastha.com
Password: nurse123

Doctor Account:
Email: doctor@aastha.com
Password: doctor123

Admin Account:
Email: admin@aastha.com
Password: admin123

Staff Account:
Email: staff@aastha.com
Password: staff123
```

### Patient Registration

For testing patient registration:
- Use any valid email and phone number
- Choose patient type: NEW, EXISTING, or GUEST
- Optionally enter vitals for AI triage

---

## 🔍 Verifying Everything Works

### 1. Check Backend Health

```bash
# Using curl
curl http://localhost:8000/health

# Using browser
# Navigate to: http://localhost:8000/health
# Should show: {"status":"healthy"}
```

### 2. Check Frontend

```bash
# Open browser to:
# Docker: http://localhost:80
# Local: http://localhost:5173

# You should see the Aastha Hospitals homepage
```

### 3. Check API Documentation

```bash
# Open browser to: http://localhost:8000/docs
# You should see interactive API documentation
# Try the "GET /health" endpoint
```

### 4. Check AI Agent

```bash
# Using curl
curl http://localhost:11434/api/tags

# Should return list of available models
```

### 5. Test Complete Flow

1. **Register a Patient:**
   - Go to homepage
   - Click "Register for Outpatient Consultation"
   - Fill in details
   - Submit

2. **Login as Nurse:**
   - Go to http://localhost/login
   - Use nurse credentials
   - View patient queue

3. **Enter Vitals:**
   - Select patient from queue
   - Enter vital signs
   - Save vitals

4. **Review Triage:**
   - View AI triage results
   - Confirm or override

5. **Login as Doctor:**
   - Logout and login as doctor
   - View patient queue
   - Open patient consultation

6. **Write Prescription:**
   - Enter diagnosis
   - Add medicines
   - Generate PDF

---

## 🛑 Stopping the Application

### Docker Setup

```bash
# Stop all services
docker-compose down

# Stop and remove all data (including database)
docker-compose down -v

# Stop specific service
docker-compose stop backend
```

### Local Development

```bash
# In each terminal window, press:
Ctrl + C

# Then deactivate Python virtual environment (backend terminal):
deactivate
```

---

## 🔄 Restarting the Application

### Docker Setup

```bash
# Start services
docker-compose up -d

# Restart specific service
docker-compose restart backend

# Restart all services
docker-compose restart
```

### Local Development

```bash
# Just run the start commands again in each terminal
```

---

## 🐛 Troubleshooting

### Issue: Port Already in Use

**Error:** "Port 8000 is already in use"

**Solution:**

**Windows:**
```bash
# Find process using port
netstat -ano | findstr :8000

# Kill process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

**macOS/Linux:**
```bash
# Find and kill process
lsof -ti:8000 | xargs kill -9
```

### Issue: Docker Not Starting

**Error:** "Cannot connect to Docker daemon"

**Solution:**
1. Make sure Docker Desktop is running
2. Restart Docker Desktop
3. Check Docker status:
```bash
docker ps
```

### Issue: Database Connection Error

**Error:** "Could not connect to database"

**Solution:**

**Docker:**
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

**Local:**
```bash
# Reinitialize database
cd backend
python scripts/init_db.py
```

### Issue: Frontend Not Loading

**Error:** "Cannot GET /"

**Solution:**

**Docker:**
```bash
# Rebuild frontend
docker-compose build frontend
docker-compose up -d frontend
```

**Local:**
```bash
# Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Issue: AI Agent Not Responding

**Error:** "Connection refused to AI agent"

**Solution:**
```bash
# Check if AI agent is running
docker-compose ps ai-agent

# Restart AI agent
docker-compose restart ai-agent

# Check logs
docker-compose logs ai-agent

# If model not downloaded, wait 5-10 minutes for first-time setup
```

### Issue: Python Version Error

**Error:** "Python 3.13 not compatible"

**Solution:**
- Use Python 3.11 or 3.12
- Create new virtual environment with correct version:
```bash
python3.11 -m venv venv
```

### Issue: npm Install Fails

**Error:** "npm ERR! code ERESOLVE"

**Solution:**
```bash
# Use legacy peer deps
npm install --legacy-peer-deps

# OR clear cache
npm cache clean --force
npm install
```

---

## 📊 Monitoring Services

### View Service Status

```bash
# Docker
docker-compose ps

# Check resource usage
docker stats
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Check Health

```bash
# Backend health
curl http://localhost:8000/health

# Frontend health
curl http://localhost:80/health

# AI agent health
curl http://localhost:11434/api/tags
```

---

## 🎯 Next Steps After Running

1. **Explore the Application:**
   - Register a test patient
   - Login as different roles
   - Test all workflows

2. **Read Documentation:**
   - API_TESTING_GUIDE.md - Test API endpoints
   - TECHNICAL_SPECIFICATION.md - Understand the system
   - DEPLOYMENT_GUIDE.md - Deploy to production

3. **Customize:**
   - Update hospital branding
   - Configure email/SMS notifications
   - Add custom features

4. **Deploy:**
   - Follow DEPLOYMENT_GUIDE.md
   - Set up production environment
   - Configure SSL/TLS

---

## 📞 Getting Help

### Check Logs First
```bash
# Docker
docker-compose logs -f

# Local - check terminal output
```

### Common Commands

```bash
# Restart everything
docker-compose restart

# Rebuild everything
docker-compose build --no-cache
docker-compose up -d

# Clean start
docker-compose down -v
docker-compose up -d

# Check what's running
docker-compose ps
docker ps
```

### Documentation
- README.md - Project overview
- TECHNICAL_SPECIFICATION.md - API details
- DEPLOYMENT_GUIDE.md - Deployment help
- TESTING_GUIDE.md - Testing procedures

---

## ✅ Success Checklist

After following this guide, you should have:

- [ ] All services running
- [ ] Frontend accessible at http://localhost:80 or http://localhost:5173
- [ ] Backend API accessible at http://localhost:8000
- [ ] API docs accessible at http://localhost:8000/docs
- [ ] AI agent running at http://localhost:11434
- [ ] Able to register a patient
- [ ] Able to login as staff
- [ ] Able to view patient queue
- [ ] Able to enter vitals
- [ ] Able to view triage results
- [ ] Able to write prescriptions

---

**🎉 Congratulations! Your Aastha Hospitals system is now running! 🎉**

**Quick Access:**
- Frontend: http://localhost:80 (Docker) or http://localhost:5173 (Local)
- API Docs: http://localhost:8000/docs
- Test Login: nurse@aastha.com / nurse123

**Need Help?** Check the troubleshooting section or review the logs!