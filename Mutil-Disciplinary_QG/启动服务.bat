@echo off
chcp 65001 >nul
title Question Generator

echo ========================================
echo   Question Generator - Service Start
echo ========================================
echo.

REM Get script directory
set "SCRIPT_DIR=%~dp0"
set "BACKEND_DIR=%SCRIPT_DIR%backend"
set "FRONTEND_DIR=%SCRIPT_DIR%frontend"

echo Working from: %SCRIPT_DIR%
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found, please install Python 3.8+
    pause
    exit /b 1
)
echo [OK] Python installed
python --version

echo.
echo [1/4] Checking backend dependencies...
cd /d "%BACKEND_DIR%"
if not exist "venv" (
    echo [INFO] First run, creating virtual environment...
    python -m venv venv
)
venv\Scripts\python.exe -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [2/4] Checking frontend dependencies...
cd /d "%FRONTEND_DIR%"
if not exist "node_modules" (
    echo [INFO] First run, installing frontend dependencies...
    call npm install
)

echo.
echo [3/4] Starting backend service...
cd /d "%BACKEND_DIR%"
start "Backend Service" cmd /k "cd /d "%BACKEND_DIR%" && venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000"

echo.
echo [4/4] Waiting for backend to start...
timeout /t 3 /nobreak >nul

echo.
echo [OK] Backend running at http://127.0.0.1:8000
echo.
echo [Starting] Frontend service...
echo [OK] Frontend will run at http://127.0.0.1:5173
echo.
echo ========================================
echo   Services started!
echo.
echo   Backend:  http://127.0.0.1:8000
echo   Frontend: http://127.0.0.1:5173
echo.
echo   Press Ctrl+C to stop frontend
echo ========================================
echo.

cd /d "%FRONTEND_DIR%"
call npm run dev

pause
