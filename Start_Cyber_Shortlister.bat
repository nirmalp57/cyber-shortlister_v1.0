@echo off
title Cyber-Shortlister v1.0 Server
cd /d "%~dp0"

echo ===================================================
echo   Starting Cyber-Shortlister (Local Offline Mode)
echo ===================================================

:: Create virtual environment if missing
if not exist "venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate virtual environment
call "venv\Scripts\activate.bat"

:: Install/verify packages if fastapi isn't installed yet
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements.txt
)

:: Open the browser automatically after 2 seconds
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8000"

:: Start the local FastAPI server
echo Server running at http://127.0.0.1:8000 (Close this window to stop)
uvicorn app:app --reload --port 8000

pause
