#!/bin/bash
#
# Seraphic CLI - Unified Launcher
# This script starts both the Python backend and the React frontend.

# --- Configuration ---
BACKEND_DIR="/home/marcus/Desktop/axismundi"
FRONTEND_DIR="/home/marcus/Desktop/axismundi/seraphic_frontend"
PYTHON_BIN="$BACKEND_DIR/venv/bin/python"
SERVER_SCRIPT="$BACKEND_DIR/server.py"

# --- Cleanup Function ---
# This function will be called when you exit the script (e.g., with Ctrl+C)
cleanup() {
    echo -e "

🦋 Shutting down Seraphic CLI... 🐬"
    # Kill the backend server process
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID
        echo "Sovereign backend server stopped."
    fi
    # The frontend (npm run dev) will be stopped by this script exiting.
    exit 0
}

# Trap the exit signal to run our cleanup function
trap cleanup SIGINT SIGTERM

# --- Step 1: Start the Backend Server ---
echo "✨ Igniting Axis Mundi Sovereign Server in the background... ✨"
"$PYTHON_BIN" "$SERVER_SCRIPT" &
# Capture the Process ID (PID) of the background server
BACKEND_PID=$!
echo "Backend is alive with PID: $BACKEND_PID"
sleep 2 # Give the server a moment to start up

# --- Step 2: Start the Frontend Interface ---
echo -e "
🌴 Manifesting Tropical Paradise Frontend... 🌴"
cd "$FRONTEND_DIR"

# Check if node_modules exists, if not, run npm install
if [ ! -d "node_modules" ]; then
    echo "First time setup: Installing frontend dependencies..."
    npm install
fi

# Start the frontend development server
npm run dev

# --- Final Cleanup ---
# This will run if the frontend process stops for any reason
cleanup
