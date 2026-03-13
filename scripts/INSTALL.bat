@echo off
title Forensic Platform - Installer

echo.
echo ════════════════════════════════════════════════════════════════
echo  🔬 FORENSIC PLATFORM - ONE-TIME SETUP
echo ════════════════════════════════════════════════════════════════
echo.

cd /d "%~dp0\.."

REM ── Check Python ──────────────────────────────────────────────────
echo [1/3] Checking Python...
where python >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found!
    echo.
    echo Please install Python 3.11+ from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)
python --version
echo ✅ Python OK
echo.

REM ── Check Node.js ─────────────────────────────────────────────────
echo [2/3] Checking Node.js...
where node >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found!
    echo.
    echo Install options:
    echo   1. Download from: https://nodejs.org/
    echo   2. Or use winget: winget install OpenJS.NodeJS.LTS
    echo.
    pause
    exit /b 1
)
node --version
echo ✅ Node.js OK
echo.

REM ── Install Dependencies ──────────────────────────────────────────
echo [3/3] Installing dependencies...
echo.

echo ▸ Creating Python virtual environment...
if exist ".venv" (
    echo   .venv already exists, skipping creation
) else (
    python -m venv .venv
    if errorlevel 1 (
        echo ❌ Failed to create venv
        pause
        exit /b 1
    )
)

echo ▸ Activating venv and installing Python packages...
call .venv\Scripts\activate.bat
pip install --upgrade pip -q
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Some Python packages failed to install
    echo Check the errors above
    pause
    exit /b 1
)
echo ✅ Python packages installed

echo.
echo ▸ Installing npm packages...
if exist "node_modules" (
    echo   node_modules already exists, skipping
) else (
    call npm install
    if errorlevel 1 (
        echo ❌ npm install failed
        pause
        exit /b 1
    )
)
echo ✅ npm packages installed

echo.

REM ─────────────────────────────────────────────────────────────────────────────────
REM  ALL DONE
REM ─────────────────────────────────────────────────────────────────────────────────
echo ════════════════════════════════════════════════════════════════
echo  ✅ INSTALLATION COMPLETE!
echo ════════════════════════════════════════════════════════════════
echo.
echo  Everything is installed. To start the platform:
echo.
echo    Double-click START_ALL.bat in the project root
echo.
echo  Or run: cd .. && START_ALL.bat
echo.
pause
