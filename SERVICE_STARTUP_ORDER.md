# 🚀 Service Startup Order

## Docker Compose Dependency Chain

The services are configured to start in the following order with health check dependencies:

```
┌─────────────────────────────────────────────────────────────┐
│                     STARTUP SEQUENCE                         │
└─────────────────────────────────────────────────────────────┘

LEVEL 1: Foundation Services (Start First)
┌──────────────┐
│  PostgreSQL  │  Port: 5432
│  (postgres)  │  Health: pg_isready
└──────┬───────┘  Start: ~10 seconds
       │
       │
┌──────▼───────┐
│   Ollama     │  Port: 11434
│  (ollama)    │  Health: /api/tags
└──────┬───────┘  Start: ~2 minutes (first time - downloads model)
       │          Start: ~30 seconds (subsequent - model cached)
       │
       │
LEVEL 2: Triage Service (Depends on Ollama)
       │
┌──────▼───────┐
│  Triage API  │  Port: 8001
│ (triage-api) │  Health: /health
└──────┬───────┘  Start: ~20 seconds after Ollama
       │          Depends: ollama (healthy)
       │
       │
LEVEL 3: Backend Service (Depends on PostgreSQL + Triage API)
       │
┌──────▼───────┐
│  Backend API │  Port: 8000
│  (backend)   │  Health: /health
└──────┬───────┘  Start: ~40 seconds
       │          Depends: postgres (healthy), triage-api (healthy)
       │
       │
LEVEL 4: Frontend Service (Depends on Backend + Triage API)
       │
┌──────▼───────┐
│   Frontend   │  Port: 3000
│  (frontend)  │  Health: HTTP check
└──────────────┘  Start: ~20 seconds
                  Depends: backend (healthy), triage-api (healthy)
```

## Service Dependencies Matrix

| Service | Depends On | Condition | Port | Startup Time |
|---------|-----------|-----------|------|--------------|
| **postgres** | None | - | 5432 | ~10 seconds |
| **ollama** | None | - | 11434 | ~2 minutes (first), ~30s (cached) |
| **triage-api** | ollama | service_healthy | 8001 | ~20 seconds |
| **backend** | postgres, triage-api | service_healthy | 8000 | ~40 seconds |
| **frontend** | backend, triage-api | service_healthy | 3000 | ~20 seconds |

## Total Startup Time

### First Time (Model Download)
```
PostgreSQL:    10 seconds
Ollama:       120 seconds (downloads Llama 3.2 ~2GB)
Triage API:    20 seconds (waits for Ollama)
Backend:       40 seconds (waits for Postgres + Triage)
Frontend:      20 seconds (waits for Backend + Triage)
─────────────────────────
TOTAL:        ~3.5 minutes
```

### Subsequent Starts (Model Cached)
```
PostgreSQL:    10 seconds
Ollama:        30 seconds (model cached)
Triage API:    20 seconds
Backend:       40 seconds
Frontend:      20 seconds
─────────────────────────
TOTAL:        ~2 minutes
```

## Health Check Configuration

### PostgreSQL
```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U hospital_user -d hospital_db"]
  interval: 5s
  timeout: 3s
  retries: 10
  start_period: 10s
```

### Ollama
```yaml
healthcheck:
  test: ["CMD-SHELL", "curl -f http://localhost:11434/api/tags || exit 1"]
  interval: 30s
  timeout: 10s
  retries: 10
  start_period: 120s  # Long start period for model download
```

### Triage API
```yaml
healthcheck:
  test: ["CMD-SHELL", "curl -f http://localhost:8001/health || exit 1"]
  interval: 30s
  timeout: 10s
  retries: 5
  start_period: 20s
```

### Backend API
```yaml
healthcheck:
  test: ["CMD-SHELL", "curl -f http://localhost:8000/health || exit 1"]
  interval: 30s
  timeout: 10s
  retries: 5
  start_period: 40s
```

### Frontend
```yaml
healthcheck:
  test: ["CMD-SHELL", "wget --no-verbose --tries=1 --spider http://localhost:3000 || exit 1"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 20s
```

## Why This Order Matters

### 1. **Ollama Must Start First**
- Downloads and loads the Llama 3.2 model
- Takes the longest time (2 minutes first run)
- Triage API cannot function without it

### 2. **Triage API Before Backend/Frontend**
- Frontend calls Triage API directly during registration
- Backend may use Triage API for future features
- Both services need Triage API to be healthy

### 3. **Backend Before Frontend**
- Frontend makes API calls to Backend
- Backend initializes database schema
- Frontend needs Backend for authentication and data

## Monitoring Startup

### Watch All Services
```bash
docker-compose up -d
docker-compose logs -f
```

### Watch Specific Service
```bash
docker-compose logs -f ollama      # Watch model download
docker-compose logs -f triage-api  # Watch triage startup
docker-compose logs -f backend     # Watch backend init
docker-compose logs -f frontend    # Watch frontend build
```

### Check Service Status
```bash
docker-compose ps

# Expected output when all healthy:
NAME                    STATUS              PORTS
hospital_postgres       Up (healthy)        5432
hospital_ollama         Up (healthy)        11434
hospital_triage_api     Up (healthy)        8001
hospital_backend        Up (healthy)        8000
hospital_frontend       Up (healthy)        3000
```

### Verify Health Endpoints
```bash
# Check each service individually
curl http://localhost:5432  # PostgreSQL (connection test)
curl http://localhost:11434/api/tags  # Ollama
curl http://localhost:8001/health     # Triage API
curl http://localhost:8000/health     # Backend API
curl http://localhost:3000            # Frontend
```

## Troubleshooting Startup Issues

### Issue: Ollama Takes Too Long
```bash
# Check if model is downloading
docker-compose logs ollama | grep -i "pulling"

# Monitor download progress
docker-compose logs -f ollama

# If stuck, restart
docker-compose restart ollama
```

### Issue: Triage API Won't Start
```bash
# Check if Ollama is healthy
docker-compose ps ollama

# Verify Ollama endpoint
curl http://localhost:11434/api/tags

# Check triage-api logs
docker-compose logs triage-api

# Restart if needed
docker-compose restart triage-api
```

### Issue: Backend Won't Start
```bash
# Check dependencies
docker-compose ps postgres triage-api

# Verify both are healthy
curl http://localhost:5432  # Should connect
curl http://localhost:8001/health  # Should return 200

# Check backend logs
docker-compose logs backend

# Restart if needed
docker-compose restart backend
```

### Issue: Frontend Won't Start
```bash
# Check dependencies
docker-compose ps backend triage-api

# Verify both are healthy
curl http://localhost:8000/health  # Should return 200
curl http://localhost:8001/health  # Should return 200

# Check frontend logs
docker-compose logs frontend

# Rebuild if needed
docker-compose up -d --build frontend
```

## Force Restart All Services

```bash
# Stop all services
docker-compose down

# Remove volumes (optional - will re-download model)
docker-compose down -v

# Start fresh
docker-compose up -d

# Monitor startup
docker-compose logs -f
```

## Environment Variables

Ensure these are set in `.env` file:

```env
# Database
POSTGRES_DB=hospital_db
POSTGRES_USER=hospital_user
POSTGRES_PASSWORD=hospital_pass

# Backend
SECRET_KEY=change-this-to-a-secure-secret-key-min-32-chars
CORS_ORIGINS=http://localhost:5173,http://localhost:80,http://localhost:3000

# Frontend
VITE_API_URL=http://localhost:8000
VITE_TRIAGE_API_URL=http://localhost:8001
```

## Production Considerations

### 1. **Pre-pull Ollama Model**
```bash
# On production server, pre-download model
docker-compose up -d ollama
# Wait for model download to complete
# Then start other services
docker-compose up -d
```

### 2. **Increase Health Check Timeouts**
For slower servers, increase `start_period` values:
```yaml
ollama:
  healthcheck:
    start_period: 180s  # 3 minutes for slower servers

triage-api:
  healthcheck:
    start_period: 30s
```

### 3. **Resource Allocation**
Ensure Docker has sufficient resources:
- **RAM**: 8GB minimum (6GB for services + 2GB overhead)
- **CPU**: 4 cores recommended
- **Disk**: 15GB free space

---

**Made with Bob** 🚀