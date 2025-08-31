@echo off
REM ALX Travel App - Celery Startup Script for Windows
REM This script helps you start the Celery worker and Django server

echo 🚀 Starting ALX Travel App with Celery Background Tasks...
echo ==================================================

REM Check if virtual environment is activated
if "%VIRTUAL_ENV%"=="" (
    echo ⚠️  Warning: Virtual environment not detected!
    echo    Please activate your virtual environment first:
    echo    venv\Scripts\activate
    echo.
)

REM Check if RabbitMQ is running (Windows service)
echo 🔍 Checking RabbitMQ status...
sc query RabbitMQ >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ RabbitMQ service found
) else (
    echo ❌ RabbitMQ service not found!
    echo    Please install and start RabbitMQ service
    echo    Download from: https://www.rabbitmq.com/download.html
    echo.
    pause
)

REM Start Celery worker in background
echo 🐰 Starting Celery worker...
cd /d "%~dp0"
start "Celery Worker" cmd /c "celery -A core worker --loglevel=info"
echo    Celery worker started in new window

REM Wait a moment for Celery to start
timeout /t 3 /nobreak >nul

REM Start Django server in background
echo 🌐 Starting Django server...
start "Django Server" cmd /c "python manage.py runserver"
echo    Django server started in new window

echo.
echo 🎉 All services are now running!
echo ==================================================
echo 📱 Django Server: http://127.0.0.1:8000/
echo 🐰 Celery Worker: Running in new window
echo 📧 Email Backend: Console (check terminal output)
echo.
echo 📋 To test the setup:
echo    1. Open http://127.0.0.1:8000/admin/ in your browser
echo    2. Create a test booking through the API
echo    3. Check Celery worker window for email task execution
echo.
echo 🛑 Close the command windows to stop services
echo.
pause
