@echo off
chcp 65001 >nul
title Forensic Platform Launcher

echo.
echo ════════════════════════════════════════════════════════════════
echo  🔬 FORENSIC ANALYSIS PLATFORM - LAUNCHER
echo ════════════════════════════════════════════════════════════════
echo.

cd /d "%~dp0"

REM ── Check Python ──────────────────────────────────────────────────
echo [1/4] Checking Python...
where python >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Install from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo ✅ Python OK
echo.

REM ── Check Node.js ─────────────────────────────────────────────────
echo [2/4] Checking Node.js...
where node >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found! Install from: https://nodejs.org/
    pause
    exit /b 1
)
echo ✅ Node.js OK
echo.

REM ── Check Python venv ─────────────────────────────────────────────
echo [3/4] Checking virtual environment...
if not exist ".venv\Scripts\activate.bat" (
    echo Creating .venv...
    python -m venv .venv
    if errorlevel 1 (
        echo ❌ Failed to create venv
        pause
        exit /b 1
    )
    call .venv\Scripts\activate.bat
    pip install --upgrade pip -q
    pip install -r requirements.txt -q
)
echo ✅ Virtual environment OK
echo.

REM ── Check npm packages ────────────────────────────────────────────
echo [4/4] Checking npm dependencies...
if not exist "node_modules\" (
    echo Installing npm packages...
    call npm install
    if errorlevel 1 (
        echo ❌ npm install failed
        pause
        exit /b 1
    )
)
echo ✅ npm packages OK
echo.

REM ── Start Services ────────────────────────────────────────────────
echo ════════════════════════════════════════════════════════════════
echo  🚀 Starting services...
echo ════════════════════════════════════════════════════════════════
echo.

timeout /t 1 /nobreak >nul

echo ▸ Backend (Flask - Port 5001)...
start "Backend [5001]" cmd /k "cd /d "%~dp0" && call .venv\Scripts\activate.bat && cd backend\web && echo Flask API running on http://localhost:5001 && echo. && python forensic_web_app.py"

timeout /t 2 /nobreak >nul

echo ▸ Frontend (Vite - Port 5173)...
start "Frontend [5173]" cmd /k "cd /d "%~dp0" && npm run dev"

timeout /t 2 /nobreak >nul

echo ▸ Swagger UI (Port 8080)...
start "Swagger [8080]" cmd /k "cd /d "%~dp0docs\api" && echo Swagger UI running on http://localhost:8080 && echo. && python -m http.server 8080"

echo.
echo ════════════════════════════════════════════════════════════════
echo  ✅ All services started!
echo ════════════════════════════════════════════════════════════════
echo.
echo  📱 Frontend:   http://localhost:5173
echo  🔧 Backend:    http://localhost:5001
echo  📚 Swagger:    http://localhost:8080
echo.
echo  Opening browser in 3 seconds...
echo.

timeout /t 3 /nobreak >nul

start http://localhost:5173
timeout /t 1 /nobreak >nul
start http://localhost:8080

echo.
echo  ✅ Platform ready! Close service windows to stop.
echo.
pause >nul