@echo off
REM Script to initialize Ollama with Llama 3.2 model (Windows)
REM Run this after docker-compose up -d

echo.
echo 🔄 Initializing Ollama with Llama 3.2 model...
echo.

REM Wait for Ollama to be ready
echo ⏳ Waiting for Ollama service to be ready...
set max_attempts=30
set attempt=0

:wait_loop
docker exec hospital_ollama ollama list >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Ollama service is ready!
    goto pull_model
)

set /a attempt+=1
echo    Attempt %attempt%/%max_attempts%...
timeout /t 2 /nobreak >nul

if %attempt% lss %max_attempts% goto wait_loop

echo ❌ Ollama service failed to start after %max_attempts% attempts
exit /b 1

:pull_model
echo.
echo 📥 Pulling Llama 3.2 3B model (this may take 2-5 minutes)...
docker exec hospital_ollama ollama pull llama3.2:3b

echo.
echo ✅ Model initialization complete!
echo.
echo 📋 Available models:
docker exec hospital_ollama ollama list

echo.
echo 🎉 Ollama is ready to use!
echo    Test it: curl http://localhost:11434/api/tags

REM Made with Bob

@REM Made with Bob
