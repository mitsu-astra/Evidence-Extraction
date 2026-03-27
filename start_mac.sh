#!/bin/bash

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$PROJECT_DIR/../.venv"

echo ""
echo "════════════════════════════════════════════════════════════════"
echo " FORENSIC ANALYSIS PLATFORM - LAUNCHER (macOS)"
echo "════════════════════════════════════════════════════════════════"
echo ""

cd "$PROJECT_DIR"

# ── Check Python ──────────────────────────────────────────────────
echo "[1/4] Checking Python..."
if ! command -v python3 &>/dev/null; then
    echo "❌ Python not found! Install from: https://www.python.org/downloads/"
    exit 1
fi
python3 --version
echo "✅ Python OK"
echo ""

# ── Check Node.js ─────────────────────────────────────────────────
echo "[2/4] Checking Node.js..."
if ! command -v node &>/dev/null; then
    echo "❌ Node.js not found! Install from: https://nodejs.org/"
    exit 1
node --version
fi
echo "✅ Node.js OK"
echo ""

# ── Check Python venv ─────────────────────────────────────────────
echo "[3/4] Checking virtual environment..."
if [ ! -f "$VENV_DIR/bin/activate" ]; then
    echo "Creating .venv..."
    if [ $? -ne 0 ]; then
        echo "❌ Failed to create venv"
        exit 1
    fi
    source "$VENV_DIR/bin/activate"
    pip install --upgrade pip -q
    pip install -r "$PROJECT_DIR/requirements.txt" -q
    if [ -f "$PROJECT_DIR/requirements_web.txt" ]; then
        pip install -r "$PROJECT_DIR/requirements_web.txt" -q
    fi
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install Python packages"
        exit 1
    fi
    pip install -r "$PROJECT_DIR/requirements.txt" -q
else
    source "$VENV_DIR/bin/activate"
fi
echo "✅ Virtual environment OK"
echo ""

# ── Check npm packages ────────────────────────────────────────────
echo "[4/4] Checking npm dependencies..."
if [ ! -d "$PROJECT_DIR/node_modules" ]; then
    echo "Installing npm packages..."
    if [ $? -ne 0 ]; then
        echo "❌ npm install failed"
        exit 1
    fi
else
    echo "  node_modules already present"
    npm install
fi
echo "✅ npm packages OK"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo " Starting services..."
echo "════════════════════════════════════════════════════════════════"
echo ""

# ── Start Backend (Flask - Port 5001) ─────────────────────────────
echo "▸ Backend (Flask - Port 5001)..."
source "$VENV_DIR/bin/activate"
python "$PROJECT_DIR/backend/web/forensic_web_app.py" &
BACKEND_PID=$!
sleep 2

# ── Start Frontend (Vite - Port 5173) ─────────────────────────────
echo "▸ Frontend (Vite - Port 5173)..."
cd "$PROJECT_DIR"
npm run dev &
FRONTEND_PID=$!
sleep 2

# ── Start Swagger UI (Port 8080) ──────────────────────────────────
SWAGGER_PID=""
if [ -d "$PROJECT_DIR/docs/api" ]; then
    echo "▸ Swagger UI (Port 8080)..."
    cd "$PROJECT_DIR/docs/api"
    python3 -m http.server 8080 &
    SWAGGER_PID=$!
fi

sleep 3

echo ""
echo "════════════════════════════════════════════════════════════════"
echo " ✅ All services started!"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "  Frontend:   http://localhost:5173"
echo "  Backend:    http://localhost:5001"
echo "  Swagger:    http://localhost:8080"
echo ""

# Open browser
open http://localhost:5173

echo "  ✅ Platform ready!"
echo "  Press Ctrl+C to stop all services."
echo ""

# Trap Ctrl+C to kill all background processes
cleanup() {
    echo ""
    echo "Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    [ -n "$SWAGGER_PID" ] && kill $SWAGGER_PID 2>/dev/null
    echo "All services stopped."
    exit 0
}
trap cleanup SIGINT SIGTERM

# Wait for all background processes
wait
