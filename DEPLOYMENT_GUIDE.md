# 🚀 Aastha Hospitals - Deployment Guide

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Production Deployment](#production-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Environment Configuration](#environment-configuration)
6. [Database Migration](#database-migration)
7. [Monitoring & Logging](#monitoring--logging)
8. [Troubleshooting](#troubleshooting)

---

## 🔧 Prerequisites

### Required Software
- **Python:** 3.11 or 3.12 (avoid 3.13 due to pydantic-core compatibility)
- **Node.js:** 18.x or higher
- **npm:** 9.x or higher
- **Docker:** 20.x or higher
- **Docker Compose:** 2.x or higher
- **Git:** Latest version

### System Requirements
- **RAM:** Minimum 4GB (8GB recommended)
- **Storage:** 10GB free space
- **OS:** Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)

---

## 💻 Local Development Setup

### 1. Clone Repository
```bash
git clone <repository-url>
cd HMS
```

### 2. Backend Setup

#### Create Virtual Environment
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

#### Install Dependencies
```bash
pip install -r requirements.txt
```

#### Configure Environment
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# DATABASE_URL=sqlite:///./hospital.db
# SECRET_KEY=your-secret-key-here
# AI_TRIAGE_URL=http://localhost:11434
```

#### Initialize Database
```bash
python scripts/init_db.py
```

#### Run Backend Server
```bash
uvicorn app.main:app --reload --port 8000
```

**Backend will be available at:** http://localhost:8000  
**API Documentation:** http://localhost:8000/docs

### 3. Frontend Setup

#### Install Dependencies
```bash
cd frontend
npm install
```

#### Configure Environment
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# VITE_API_URL=http://localhost:8000
```

#### Run Development Server
```bash
npm run dev
```

**Frontend will be available at:** http://localhost:5173

### 4. AI Triage Agent Setup

#### Using Docker (Recommended)
```bash
cd patient_triage_agent
docker-compose up -d
```

#### Manual Setup (Alternative)
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull Llama 3.2 model
ollama pull llama3.2

# Run the agent
python agent.py
```

#### Verify Installation
```bash
python test_cases.py
```

**AI Agent will be available at:** http://localhost:11434

---

## 🏭 Production Deployment

### Option 1: Traditional Server Deployment

#### 1. Server Preparation
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3-pip -y

# Install Node.js 18
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs -y

# Install Nginx
sudo apt install nginx -y

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
```

#### 2. Backend Deployment
```bash
# Clone repository
git clone <repository-url> /var/www/hospital-app
cd /var/www/hospital-app/backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure production environment
cp .env.example .env
nano .env  # Edit with production settings

# Initialize database
python scripts/init_db.py

# Install Gunicorn
pip install gunicorn

# Create systemd service
sudo nano /etc/systemd/system/hospital-backend.service
```

**hospital-backend.service:**
```ini
[Unit]
Description=Hospital Management Backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/hospital-app/backend
Environment="PATH=/var/www/hospital-app/backend/venv/bin"
ExecStart=/var/www/hospital-app/backend/venv/bin/gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

```bash
# Start backend service
sudo systemctl daemon-reload
sudo systemctl start hospital-backend
sudo systemctl enable hospital-backend
```

#### 3. Frontend Deployment
```bash
cd /var/www/hospital-app/frontend

# Install dependencies
npm install

# Build for production
npm run build

# Copy build to Nginx
sudo cp -r dist/* /var/www/html/hospital/
```

#### 4. Nginx Configuration
```bash
sudo nano /etc/nginx/sites-available/hospital
```

**hospital nginx config:**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /var/www/html/hospital;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket support (if needed)
    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/hospital /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 5. SSL Certificate (Let's Encrypt)
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

#### 6. AI Agent Deployment
```bash
cd /var/www/hospital-app/patient_triage_agent
docker-compose up -d
```

### Option 2: Cloud Deployment (AWS/Azure/GCP)

#### AWS Deployment
1. **EC2 Instance:** t3.medium or larger
2. **RDS:** PostgreSQL for production database
3. **S3:** Store prescription PDFs
4. **CloudFront:** CDN for frontend
5. **ECS/EKS:** Container orchestration for AI agent

#### Azure Deployment
1. **App Service:** For backend and frontend
2. **Azure Database:** PostgreSQL
3. **Blob Storage:** For PDFs
4. **Container Instances:** For AI agent

#### GCP Deployment
1. **Compute Engine:** VM instances
2. **Cloud SQL:** PostgreSQL
3. **Cloud Storage:** For PDFs
4. **Cloud Run:** For containerized services

---

## 🐳 Docker Deployment

### Complete Docker Compose Setup

Create `docker-compose.yml` in project root:

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: hospital_db
      POSTGRES_USER: hospital_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U hospital_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Backend API
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      DATABASE_URL: postgresql://hospital_user:${DB_PASSWORD}@postgres:5432/hospital_db
      SECRET_KEY: ${SECRET_KEY}
      AI_TRIAGE_URL: http://ai-agent:11434
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./backend:/app
      - prescription_pdfs:/app/prescriptions
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000

  # Frontend
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "80:80"
    depends_on:
      - backend
    environment:
      VITE_API_URL: http://backend:8000

  # AI Triage Agent
  ai-agent:
    build:
      context: ./patient_triage_agent
      dockerfile: Dockerfile
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

volumes:
  postgres_data:
  prescription_pdfs:
  ollama_data:
```

### Backend Dockerfile

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create prescriptions directory
RUN mkdir -p /app/prescriptions

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile

Create `frontend/Dockerfile`:

```dockerfile
# Build stage
FROM node:18-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build application
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built files
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

### Frontend Nginx Config

Create `frontend/nginx.conf`:

```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Deploy with Docker Compose

```bash
# Create .env file
cat > .env << EOF
DB_PASSWORD=your_secure_password
SECRET_KEY=your_secret_key_here
EOF

# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

---

## ⚙️ Environment Configuration

### Backend Environment Variables

```bash
# Database
DATABASE_URL=sqlite:///./hospital.db  # Development
# DATABASE_URL=postgresql://user:pass@host:5432/dbname  # Production

# Security
SECRET_KEY=your-secret-key-min-32-characters-long
SESSION_EXPIRE_HOURS=24

# AI Service
AI_TRIAGE_URL=http://localhost:11434

# CORS
CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]

# File Storage
PRESCRIPTION_PDF_DIR=./prescriptions

# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Frontend Environment Variables

```bash
# API Configuration
VITE_API_URL=http://localhost:8000

# Application
VITE_APP_NAME=Aastha Hospitals
VITE_APP_VERSION=1.0.0

# Features
VITE_ENABLE_AI_TRIAGE=true
VITE_AUTO_REFRESH_INTERVAL=30000  # milliseconds
```

---

## 🗄️ Database Migration

### Development to Production

#### 1. Export Development Data
```bash
cd backend
python scripts/export_data.py
```

#### 2. Setup Production Database
```bash
# PostgreSQL
createdb hospital_db
psql hospital_db < schema.sql
```

#### 3. Import Data
```bash
python scripts/import_data.py
```

### Using Alembic for Migrations

```bash
# Install Alembic
pip install alembic

# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

---

## 📊 Monitoring & Logging

### Application Monitoring

#### 1. Install Monitoring Tools
```bash
pip install prometheus-client
pip install sentry-sdk
```

#### 2. Configure Sentry (Error Tracking)
```python
# backend/app/main.py
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0,
)
```

#### 3. Add Prometheus Metrics
```python
from prometheus_client import Counter, Histogram

request_count = Counter('http_requests_total', 'Total HTTP requests')
request_duration = Histogram('http_request_duration_seconds', 'HTTP request duration')
```

### Logging Configuration

```python
# backend/app/config.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

### Log Rotation

```bash
# Install logrotate
sudo apt install logrotate

# Create logrotate config
sudo nano /etc/logrotate.d/hospital-app
```

```
/var/www/hospital-app/backend/app.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload hospital-backend
    endscript
}
```

---

## 🔍 Troubleshooting

### Common Issues

#### 1. Backend Won't Start
```bash
# Check Python version
python --version  # Should be 3.11 or 3.12

# Check dependencies
pip list

# Check database connection
python -c "from app.database import engine; print(engine)"

# Check logs
tail -f app.log
```

#### 2. Frontend Build Fails
```bash
# Clear cache
rm -rf node_modules package-lock.json
npm install

# Check Node version
node --version  # Should be 18+

# Build with verbose output
npm run build -- --verbose
```

#### 3. AI Agent Not Responding
```bash
# Check Docker container
docker ps | grep ollama

# Check logs
docker logs patient_triage_agent

# Restart container
docker-compose restart ai-agent

# Test endpoint
curl http://localhost:11434/api/generate -d '{"model":"llama3.2","prompt":"test"}'
```

#### 4. Database Connection Issues
```bash
# Check database file
ls -la hospital.db

# Check permissions
chmod 644 hospital.db

# Recreate database
rm hospital.db
python scripts/init_db.py
```

#### 5. CORS Errors
```python
# backend/app/main.py
# Update CORS origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://your-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Performance Issues

#### 1. Slow API Responses
- Enable database query logging
- Add database indexes
- Implement caching (Redis)
- Use connection pooling

#### 2. High Memory Usage
- Reduce worker processes
- Implement pagination
- Optimize database queries
- Clear old sessions

#### 3. Frontend Loading Slow
- Enable code splitting
- Optimize images
- Use CDN for static assets
- Enable gzip compression

---

## 🔐 Security Checklist

### Pre-Production
- [ ] Change all default passwords
- [ ] Generate strong SECRET_KEY
- [ ] Enable HTTPS/SSL
- [ ] Configure firewall rules
- [ ] Set up database backups
- [ ] Enable rate limiting
- [ ] Configure CORS properly
- [ ] Remove debug mode
- [ ] Set secure session cookies
- [ ] Implement input validation

### Post-Production
- [ ] Monitor error logs
- [ ] Set up alerts
- [ ] Regular security updates
- [ ] Backup verification
- [ ] Performance monitoring
- [ ] User access audit
- [ ] Penetration testing
- [ ] Compliance review

---

## 📞 Support

### Documentation
- Technical Specification: `TECHNICAL_SPECIFICATION.md`
- API Testing Guide: `API_TESTING_GUIDE.md`
- Frontend Setup: `FRONTEND_SETUP_GUIDE.md`
- Implementation Summary: `FINAL_IMPLEMENTATION_SUMMARY.md`

### Getting Help
1. Check documentation files
2. Review error logs
3. Search GitHub issues
4. Contact development team

---

## 🎯 Next Steps

1. **Complete Testing**
   - Run all test suites
   - Perform load testing
   - Conduct security audit

2. **Deploy to Staging**
   - Set up staging environment
   - Deploy and test
   - User acceptance testing

3. **Production Deployment**
   - Follow deployment checklist
   - Monitor closely
   - Have rollback plan ready

4. **Post-Deployment**
   - Monitor performance
   - Collect user feedback
   - Plan iterations

---

**Last Updated:** May 26, 2026  
**Version:** 1.0.0  
**Status:** Ready for Deployment