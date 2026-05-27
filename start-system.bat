@echo off
REM Complete System Startup Script for Windows
REM Ensures proper rebuild and startup of all services

echo.
echo ==========================================
echo   Aastha Hospitals - System Startup
echo ==========================================
echo.

echo [1/6] Stopping any running containers...
docker-compose down
echo.

echo [2/6] Removing old images to force rebuild...
docker-compose down --rmi local
echo.

echo [3/6] Building all images from scratch...
docker-compose build --no-cache
if errorlevel 1 (
    echo [ERROR] Build failed! Check the output above.
    pause
    exit /b 1
)
echo.

echo [4/6] Starting all services...
docker-compose up -d
echo.

echo [5/6] Waiting for services to start (60 seconds)...
timeout /t 60 /nobreak
echo.

echo [6/6] Checking service status...
docker-compose ps
echo.

echo ==========================================
echo   Access Information
echo ==========================================
echo.
echo Frontend:  http://localhost:5173
echo Backend:   http://localhost:8000
echo API Docs:  http://localhost:8000/docs
echo.
echo Test Credentials:
echo   Nurse:  nurse@aastha.com / nurse123
echo   Doctor: doctor@aastha.com / doctor123
echo   Admin:  admin@aastha.com / admin123
echo.
echo ==========================================
echo.

echo Opening frontend in browser...
timeout /t 3 /nobreak >nul
start http://localhost:3000

echo.
echo Press any key to exit...
pause >nul

@REM Made with Bob
