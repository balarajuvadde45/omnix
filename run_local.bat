@echo off
REM Windows batch script to run Omnix Agent locally
REM Usage: run_local.bat

setlocal enabledelayedexpansion

echo ============================================
echo   Omnix Agent - Local Development Server
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://www.python.org
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment
    exit /b 1
)

@REM REM Install dependencies
@REM echo Installing dependencies...
@REM pip install -q -r requirements-dev.txt
@REM if %errorlevel% neq 0 (
@REM     echo ERROR: Failed to install dependencies
@REM     exit /b 1
@REM )

REM Start the server
echo.
echo ============================================
echo   Starting Omnix Agent...
echo   Server: http://127.0.0.1:8000
echo   Docs:   http://127.0.0.1:8000/docs
echo ============================================
echo.

python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

@REM echo.
@REM echo Server stopped.
@REM pause
