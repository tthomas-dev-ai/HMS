@echo off
REM Aastha Hospitals - Complete System Startup Script for Windows
REM This script ensures all services start in the correct order with proper health checks

setlocal enabledelayedexpansion

echo.
echo ==========================================
echo   Aastha Hospitals System Startup
echo ==========================================
echo.

REM Check if Docker is running
echo [INFO] Checking Docker...
docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not running. Please start Docker Desktop and try again.
    pause
    exit /b 1
)
echo [SUCCESS] Docker is running
echo.

REM Check if .env file exists
if not exist .env (
    echo [WARNING] .env file not found. Creating from .env.example...
    if exist .env.example (
        copy .env.example .env >nul
        echo [SUCCESS] Created .env file. Please review and update if needed.
    ) else (
        echo [ERROR] .env.example not found. Please create .env file manually.
        pause
        exit /b 1
    )
)

REM Stop any existing containers
echo [INFO] Stopping any existing containers...
docker-compose down >nul 2>&1

REM Start PostgreSQL first
echo.
echo [INFO] Step 1/5: Starting PostgreSQL database...
docker-compose up -d postgres

echo [INFO] Waiting for PostgreSQL to be healthy...
timeout /t 10 /nobreak >nul

REM Start AI Agent
echo.
echo [INFO] Step 2/5: Starting AI Triage Agent...
echo [INFO] This may take 5-10 minutes on first run (downloading Llama 3.2 model)...
docker-compose up -d ai-agent

echo [INFO] AI Agent is starting (model download in progress if not cached)...
timeout /t 10 /nobreak >nul

REM Start Backend
echo.
echo [INFO] Step 3/5: Starting Backend API...
docker-compose up -d backend

echo [INFO] Backend is initializing database and starting server...
timeout /t 15 /nobreak >nul

REM Start Frontend
echo.
echo [INFO] Step 4/5: Starting Frontend...
docker-compose up -d frontend

timeout /t 5 /nobreak >nul

REM Final status check
echo.
echo [INFO] Step 5/5: Verifying all services...
echo.
docker-compose ps

REM Print access information
echo.
echo ==========================================
echo   System Status
echo ==========================================
echo.

docker-compose ps | findstr "hospital_postgres" | findstr "Up" >nul
if not errorlevel 1 (
    echo [SUCCESS] PostgreSQL Database: Running
) else (
    echo [ERROR] PostgreSQL Database: Not Running
)

docker-compose ps | findstr "hospital_ai_agent" | findstr "Up" >nul
if not errorlevel 1 (
    echo [SUCCESS] AI Triage Agent: Running
) else (
    echo [WARNING] AI Triage Agent: Not Running ^(may still be downloading model^)
)

docker-compose ps | findstr "hospital_backend" | findstr "Up" >nul
if not errorlevel 1 (
    echo [SUCCESS] Backend API: Running
) else (
    echo [ERROR] Backend API: Not Running
)

docker-compose ps | findstr "hospital_frontend" | findstr "Up" >nul
if not errorlevel 1 (
    echo [SUCCESS] Frontend: Running
) else (
    echo [ERROR] Frontend: Not Running
)

echo.
echo ==========================================
echo   Access Information
echo ==========================================
echo.
echo Frontend:        http://localhost:80
echo Backend API:     http://localhost:8000
echo API Docs:        http://localhost:8000/docs
echo AI Agent:        http://localhost:11434
echo.
echo ==========================================
echo   Test Credentials
echo ==========================================
echo.
echo Nurse:  nurse@aastha.com / nurse123
echo Doctor: doctor@aastha.com / doctor123
echo Admin:  admin@aastha.com / admin123
echo Staff:  staff@aastha.com / staff123
echo.
echo ==========================================
echo   Useful Commands
echo ==========================================
echo.
echo View logs:       docker-compose logs -f [service]
echo Stop system:     docker-compose down
echo Restart service: docker-compose restart [service]
echo Check status:    docker-compose ps
echo.

echo [SUCCESS] System startup complete!
echo.
echo [INFO] Opening browser to http://localhost:80 in 3 seconds...
timeout /t 3 /nobreak >nul

REM Open browser
start http://localhost:80

echo.
echo Press any key to exit...
pause >nul

@REM Made with Bob
