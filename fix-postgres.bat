@echo off
REM PostgreSQL Troubleshooting and Fix Script for Windows
REM This script helps diagnose and fix PostgreSQL startup issues

setlocal enabledelayedexpansion

echo.
echo ==========================================
echo   PostgreSQL Troubleshooting
echo ==========================================
echo.

REM Step 1: Stop all containers
echo [INFO] Step 1: Stopping all containers...
docker-compose down
echo [SUCCESS] Containers stopped
echo.

REM Step 2: Remove volumes
echo [WARNING] Step 2: Removing old volumes (this will delete data)...
docker volume rm hms_postgres_data 2>nul
echo [SUCCESS] Volumes removed
echo.

REM Step 3: Check if port 5432 is available
echo [INFO] Step 3: Checking if port 5432 is available...
netstat -ano | findstr :5432 | findstr LISTENING >nul
if not errorlevel 1 (
    echo [ERROR] Port 5432 is in use!
    echo [INFO] Processes using port 5432:
    netstat -ano | findstr :5432
    echo.
    set /p kill="Kill these processes? (y/n): "
    if /i "!kill!"=="y" (
        for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5432 ^| findstr LISTENING') do (
            taskkill /PID %%a /F 2>nul
        )
        echo [SUCCESS] Processes killed
    ) else (
        echo [ERROR] Please free port 5432 manually and try again
        pause
        exit /b 1
    )
) else (
    echo [SUCCESS] Port 5432 is available
)
echo.

REM Step 4: Create .env if missing
if not exist .env (
    echo [INFO] Step 4: Creating .env file...
    (
        echo # Database Configuration
        echo POSTGRES_DB=hospital_db
        echo POSTGRES_USER=hospital_user
        echo POSTGRES_PASSWORD=hospital_pass
        echo.
        echo # Backend Configuration
        echo SECRET_KEY=change-this-to-a-secure-secret-key-min-32-chars-long
        echo SESSION_EXPIRE_HOURS=24
        echo LOG_LEVEL=INFO
        echo.
        echo # CORS Origins
        echo CORS_ORIGINS=http://localhost:5173,http://localhost:80,http://localhost:3000
        echo.
        echo # API URL for Frontend
        echo VITE_API_URL=http://localhost:8000
    ) > .env
    echo [SUCCESS] .env file created
) else (
    echo [SUCCESS] Step 4: .env file exists
)
echo.

REM Step 5: Start PostgreSQL only
echo [INFO] Step 5: Starting PostgreSQL...
docker-compose up -d postgres
echo.

REM Step 6: Wait and check
echo [INFO] Step 6: Waiting for PostgreSQL to start (30 seconds)...
timeout /t 5 /nobreak >nul

set "success=0"
for /L %%i in (1,1,25) do (
    docker-compose exec -T postgres pg_isready -U hospital_user -d hospital_db >nul 2>&1
    if not errorlevel 1 (
        set "success=1"
        goto :postgres_ready
    )
    echo|set /p="."
    timeout /t 1 /nobreak >nul
)

:postgres_ready
echo.
if "%success%"=="1" (
    echo [SUCCESS] PostgreSQL is ready!
    echo.
    echo [INFO] Container status:
    docker-compose ps postgres
    echo.
    echo [INFO] Recent logs:
    docker-compose logs --tail=20 postgres
    echo.
    echo [SUCCESS] PostgreSQL is working correctly!
    echo.
    echo [INFO] You can now start other services:
    echo   docker-compose up -d
    echo.
    pause
    exit /b 0
) else (
    echo.
    echo [ERROR] PostgreSQL failed to start after 30 seconds
    echo.
    echo [INFO] Container status:
    docker-compose ps postgres
    echo.
    echo [INFO] Full logs:
    docker-compose logs postgres
    echo.
    echo [ERROR] Please check the logs above for errors
    pause
    exit /b 1
)

@REM Made with Bob
