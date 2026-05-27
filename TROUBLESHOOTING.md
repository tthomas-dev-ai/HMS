# 🔧 Troubleshooting Guide - Aastha Hospitals

## PostgreSQL Not Starting - SOLVED! ✅

If you're getting the error: `[WARNING] hospital_postgres is not healthy yet (timeout after 30 attempts)`

### Quick Fix (Choose One):

#### Option 1: Use the Fix Script (Recommended)

**Linux/macOS:**
```bash
chmod +x fix-postgres.sh
./fix-postgres.sh
```

**Windows:**
```cmd
fix-postgres.bat
```

This script will:
- Stop all containers
- Remove old volumes
- Check if port 5432 is free
- Create .env file if missing
- Start PostgreSQL fresh
- Verify it's working

#### Option 2: Manual Fix

```bash
# 1. Stop everything
docker-compose down

# 2. Remove volumes (clean slate)
docker volume rm hms_postgres_data

# 3. Check if port 5432 is free
# Linux/macOS:
lsof -ti:5432 | xargs kill -9

# Windows:
netstat -ano | findstr :5432
# Then: taskkill /PID <PID> /F

# 4. Start PostgreSQL only
docker-compose up -d postgres

# 5. Wait 10 seconds
sleep 10

# 6. Check if it's working
docker-compose exec postgres pg_isready -U hospital_user -d hospital_db

# 7. If working, start other services
docker-compose up -d
```

---

## Common Issues & Solutions

### 1. Port Already in Use

**Error:** `Bind for 0.0.0.0:8000 failed: port is already allocated`

**Solution:**

**Find what's using the port:**

**Windows:**
```cmd
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

**Linux/macOS:**
```bash
lsof -ti:8000 | xargs kill -9
```

**Or change the port in docker-compose.yml:**
```yaml
backend:
  ports:
    - "8001:8000"  # Use 8001 instead
```

---

### 2. Docker Not Running

**Error:** `Cannot connect to the Docker daemon`

**Solution:**
1. Start Docker Desktop
2. Wait for it to fully start (whale icon in system tray)
3. Try again

**Verify Docker is running:**
```bash
docker info
```

---

### 3. Backend Not Starting

**Error:** Backend container exits or shows unhealthy

**Check logs:**
```bash
docker-compose logs backend
```

**Common causes:**

#### A. Database Connection Error
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution:**
```bash
# Restart PostgreSQL
docker-compose restart postgres

# Wait 10 seconds
sleep 10

# Restart backend
docker-compose restart backend
```

#### B. Python Dependencies Missing
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
# Rebuild backend
docker-compose build backend
docker-compose up -d backend
```

#### C. Database Not Initialized
```
relation "users" does not exist
```

**Solution:**
```bash
# Run initialization manually
docker-compose exec backend python scripts/init_db.py

# Restart backend
docker-compose restart backend
```

---

### 4. Frontend Not Loading

**Error:** Browser shows "502 Bad Gateway" or "Connection refused"

**Check if backend is ready:**
```bash
curl http://localhost:8000/api/health
```

**If backend not responding:**
```bash
# Check backend logs
docker-compose logs backend

# Restart backend
docker-compose restart backend

# Wait for backend to be healthy
docker-compose ps

# Then restart frontend
docker-compose restart frontend
```

**If frontend container not running:**
```bash
# Check logs
docker-compose logs frontend

# Rebuild if needed
docker-compose build frontend
docker-compose up -d frontend
```

---

### 5. AI Agent Not Responding

**Error:** AI triage requests fail or timeout

**Check AI agent status:**
```bash
docker-compose ps ai-agent
```

**Check logs:**
```bash
docker-compose logs ai-agent
```

**Common causes:**

#### A. Model Still Downloading (First Run)
```
pulling manifest
pulling <hash>...
```

**Solution:** Wait 5-10 minutes for model download to complete

**Check progress:**
```bash
docker-compose logs -f ai-agent
```

#### B. Insufficient Memory
```
Error: out of memory
```

**Solution:** Increase Docker memory limit
- Docker Desktop → Settings → Resources → Memory
- Set to at least 4GB

#### C. Model Not Loaded
```
model not found
```

**Solution:**
```bash
# Restart AI agent
docker-compose restart ai-agent

# Or pull model manually
docker-compose exec ai-agent ollama pull llama3.2
```

---

### 6. Permission Denied (Linux/macOS)

**Error:** `permission denied while trying to connect to the Docker daemon socket`

**Solution:**

**Option 1: Add user to docker group**
```bash
sudo usermod -aG docker $USER
newgrp docker
```

**Option 2: Use sudo**
```bash
sudo docker-compose up -d
```

---

### 7. .env File Missing

**Error:** Environment variables not set

**Solution:**
```bash
# Copy example file
cp .env.example .env

# Or create manually
cat > .env << 'EOF'
POSTGRES_DB=hospital_db
POSTGRES_USER=hospital_user
POSTGRES_PASSWORD=hospital_pass
SECRET_KEY=change-this-to-a-secure-secret-key-min-32-chars-long
SESSION_EXPIRE_HOURS=24
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173,http://localhost:80,http://localhost:3000
VITE_API_URL=http://localhost:8000
EOF
```

---

### 8. Database Connection Refused

**Error:** `Connection refused` or `could not connect to server`

**Check PostgreSQL is running:**
```bash
docker-compose ps postgres
```

**Check PostgreSQL logs:**
```bash
docker-compose logs postgres
```

**Test connection:**
```bash
docker-compose exec postgres psql -U hospital_user -d hospital_db -c "SELECT 1;"
```

**If not working:**
```bash
# Complete reset
docker-compose down -v
docker-compose up -d postgres
sleep 10
docker-compose up -d
```

---

### 9. Volumes Not Persisting

**Error:** Data lost after restart

**Check volumes:**
```bash
docker volume ls | grep hms
```

**Expected volumes:**
```
hms_postgres_data
hms_prescription_pdfs
hms_ollama_data
```

**If missing:**
```bash
# Recreate with volumes
docker-compose down
docker-compose up -d
```

---

### 10. Services Keep Restarting

**Check which service is restarting:**
```bash
docker-compose ps
```

**Check logs for that service:**
```bash
docker-compose logs <service-name>
```

**Common causes:**
- Health check failing
- Application crash
- Configuration error

**Solution:**
```bash
# View real-time logs
docker-compose logs -f <service-name>

# Fix the issue shown in logs
# Then restart
docker-compose restart <service-name>
```

---

## Diagnostic Commands

### Check All Services Status
```bash
docker-compose ps
```

### View All Logs
```bash
docker-compose logs
```

### View Specific Service Logs
```bash
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres
docker-compose logs ai-agent
```

### Follow Logs in Real-Time
```bash
docker-compose logs -f
```

### Check Service Health
```bash
# PostgreSQL
docker-compose exec postgres pg_isready -U hospital_user

# Backend
curl http://localhost:8000/api/health

# Frontend
curl http://localhost:80

# AI Agent
curl http://localhost:11434/api/tags
```

### Restart Specific Service
```bash
docker-compose restart backend
```

### Rebuild Service
```bash
docker-compose build backend
docker-compose up -d backend
```

### Complete Reset
```bash
# Stop everything and remove volumes
docker-compose down -v

# Start fresh
docker-compose up -d
```

---

## Performance Issues

### Slow Startup

**Cause:** AI agent downloading model (first run only)

**Solution:** Wait 5-10 minutes for model download

**Check progress:**
```bash
docker-compose logs -f ai-agent
```

### High Memory Usage

**Check memory usage:**
```bash
docker stats
```

**Solution:**
- Increase Docker memory limit (Settings → Resources)
- Reduce AI agent memory in docker-compose.yml:
```yaml
ai-agent:
  deploy:
    resources:
      limits:
        memory: 2G  # Reduce from 4G
```

### Slow API Responses

**Check backend logs:**
```bash
docker-compose logs backend
```

**Common causes:**
- Database connection slow
- AI agent not responding
- High load

**Solution:**
```bash
# Restart services
docker-compose restart backend
docker-compose restart postgres
```

---

## Network Issues

### Cannot Access Frontend

**Check if frontend is running:**
```bash
docker-compose ps frontend
```

**Check if port 80 is accessible:**
```bash
curl http://localhost:80
```

**If blocked by firewall:**
- Windows: Allow Docker in Windows Firewall
- macOS: System Preferences → Security → Allow Docker
- Linux: Check iptables rules

### Cannot Access Backend API

**Check if backend is running:**
```bash
docker-compose ps backend
```

**Test API:**
```bash
curl http://localhost:8000/api/health
```

**Check CORS settings in .env:**
```
CORS_ORIGINS=http://localhost:5173,http://localhost:80,http://localhost:3000
```

---

## Database Issues

### Cannot Connect to Database

**Test connection:**
```bash
docker-compose exec postgres psql -U hospital_user -d hospital_db
```

**If fails:**
```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres
```

### Database Tables Missing

**Run initialization:**
```bash
docker-compose exec backend python scripts/init_db.py
```

### Reset Database

**Complete database reset:**
```bash
# Stop backend
docker-compose stop backend

# Remove database volume
docker-compose down -v

# Start fresh
docker-compose up -d postgres
sleep 10
docker-compose up -d backend
```

---

## Getting Help

### Collect Diagnostic Information

```bash
# 1. Service status
docker-compose ps > diagnostic.txt

# 2. All logs
docker-compose logs >> diagnostic.txt

# 3. Docker info
docker info >> diagnostic.txt

# 4. System info
uname -a >> diagnostic.txt  # Linux/macOS
systeminfo >> diagnostic.txt  # Windows
```

### Check Documentation

- **DOCKER_STARTUP_GUIDE.md** - Complete Docker guide
- **RUN_APPLICATION_GUIDE.md** - Step-by-step instructions
- **DEPLOYMENT_GUIDE.md** - Production deployment

### Common Solutions Summary

| Issue | Quick Fix |
|-------|-----------|
| PostgreSQL not starting | Run `./fix-postgres.sh` or `fix-postgres.bat` |
| Port in use | Kill process or change port |
| Backend not starting | Check logs, restart PostgreSQL |
| Frontend 502 error | Wait for backend, then restart frontend |
| AI agent slow | Wait for model download (first run) |
| Permission denied | Add user to docker group or use sudo |
| Data lost | Check volumes exist |
| Services restarting | Check logs for errors |

---

## Prevention Tips

### Before Starting

1. **Check Docker is running**
   ```bash
   docker info
   ```

2. **Check ports are free**
   ```bash
   # Linux/macOS
   lsof -i :80 -i :8000 -i :5432 -i :11434
   
   # Windows
   netstat -ano | findstr ":80 :8000 :5432 :11434"
   ```

3. **Ensure .env file exists**
   ```bash
   ls -la .env
   ```

4. **Check disk space**
   ```bash
   df -h  # Linux/macOS
   ```

### Regular Maintenance

1. **Clean up old containers**
   ```bash
   docker system prune -a
   ```

2. **Check logs regularly**
   ```bash
   docker-compose logs --tail=100
   ```

3. **Backup database**
   ```bash
   docker-compose exec postgres pg_dump -U hospital_user hospital_db > backup.sql
   ```

---

## Still Having Issues?

If none of these solutions work:

1. **Complete clean start:**
   ```bash
   docker-compose down -v
   docker system prune -a
   docker-compose up -d
   ```

2. **Check system requirements:**
   - Docker Desktop installed and running
   - At least 4GB RAM available
   - At least 10GB disk space
   - Ports 80, 8000, 5432, 11434 available

3. **Review logs carefully:**
   ```bash
   docker-compose logs > full-logs.txt
   ```

4. **Check Docker Desktop settings:**
   - Resources → Memory: 4GB minimum
   - Resources → Disk: 10GB minimum

---

**Built with ❤️ for Aastha Hospitals**