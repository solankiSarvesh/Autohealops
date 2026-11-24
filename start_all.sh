#!/bin/bash

# AutoHealOps - All-in-One Startup Script
# Starts Backend API (with Slack listener), Master Orchestrator, Autonomous Watchdog, and React Dashboard.
# Only 'minikube start' needs to be run separately.

# Ensure NVM is loaded for Node.js
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
export PATH="$HOME/.local/bin:$PATH"

# Resolve absolute path to autohealops root directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

echo "=============================================="
echo "    Starting AutoHealOps Autonomous System    "
echo "=============================================="

# Check Minikube status
if command -v minikube >/dev/null 2>&1; then
    if ! minikube status 2>/dev/null | grep -q "host: Running"; then
        echo "⚠️  [Notice] Minikube is not currently running."
        echo "   Please run 'minikube start' in a separate terminal for Kubernetes monitoring."
    else
        echo "✅ Minikube cluster is active."
    fi
fi

# 1. Start FastAPI Backend & Slack Socket Mode listener
echo "[1/4] Starting Backend API & Slack Listener (Port 8001)..."
cd "$BACKEND_DIR"
source venv/bin/activate
export PYTHONPATH="$BACKEND_DIR"
uvicorn app.api.main:app --host 0.0.0.0 --port 8001 > "$SCRIPT_DIR/api.log" 2>&1 &
API_PID=$!
echo "      -> API running on PID $API_PID (logs: api.log)"

# 2. Start Master Orchestrator loop
echo "[2/4] Starting Master Orchestrator loop..."
PYTHONPATH="$BACKEND_DIR" python3 app/orchestrator.py > "$SCRIPT_DIR/orchestrator.log" 2>&1 &
ORCH_PID=$!
echo "      -> Orchestrator running on PID $ORCH_PID (logs: orchestrator.log)"

# 3. Start Autonomous Watchdog Monitor (replaces Prometheus/Grafana)
echo "[3/4] Starting Autonomous Watchdog Monitor..."
PYTHONPATH="$BACKEND_DIR" python3 -m app.monitoring.watchdog_monitor > "$SCRIPT_DIR/watchdog.log" 2>&1 &
WATCHDOG_PID=$!
echo "      -> Watchdog Monitor running on PID $WATCHDOG_PID (logs: watchdog.log)"

# 4. Start React Frontend Dashboard
echo "[4/4] Starting React Dashboard (Port 5173)..."
cd "$FRONTEND_DIR"
npm run dev -- --host > "$SCRIPT_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo "      -> Frontend running on PID $FRONTEND_PID (logs: frontend.log)"

echo "=============================================="
echo "✅ All AutoHealOps systems are ONLINE!"
echo "👉 Web Dashboard:    http://localhost:5173"
echo "👉 Backend API:       http://localhost:8001"
echo "👉 Slack Channel:     #devops-alerts"
echo "👉 Credentials:       test@test.com / 123"
echo "=============================================="
echo "Press CTRL+C to stop all services..."

# Cleanup on exit
trap "echo -e '\nStopping all services...'; kill $API_PID $ORCH_PID $WATCHDOG_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM EXIT
wait
