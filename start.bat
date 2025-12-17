@echo off
REM APK Analysis Platform Startup Script

echo ==========================================
echo  APK Malware Analysis Platform
echo  Startup Script v1.0
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or later from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Installing backend dependencies...
cd backend
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing requirements...
pip install -r requirements.txt --quiet

echo.
echo [2/5] Initializing database...
python -c "from core.database import init_database; init_database()"

echo.
echo [3/5] Starting backend server...
start "APK Analysis Backend" cmd /k "cd /d %cd% && venv\Scripts\activate.bat && python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000"

cd ..

echo.
echo [4/5] Installing frontend dependencies...
cd frontend

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo WARNING: Node.js is not installed
    echo Please install Node.js from https://nodejs.org/
    echo Skipping frontend...
    cd ..
    goto :skip_frontend
)

if not exist "node_modules" (
    echo Installing npm packages...
    call npm install
)

echo.
echo [5/5] Starting frontend server...
start "APK Analysis Frontend" cmd /k "cd /d %cd% && npm run dev"

cd ..

:skip_frontend

echo.
echo ==========================================
echo  Servers Started!
echo ==========================================
echo.
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://localhost:3000
echo.
echo Press Ctrl+C in each window to stop the servers
echo.

pause
