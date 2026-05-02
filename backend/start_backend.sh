#!/bin/bash
# MarketShield AI Backend Startup Script

echo "=========================================="
echo "MarketShield AI Backend - Starting"
echo "=========================================="

# Check if we're in the backend directory
if [ ! -f "app/main.py" ]; then
    echo "Error: Must run from backend directory"
    echo "Usage: cd backend && ./start_backend.sh"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Error: .env file not found"
    echo "Please copy .env.example to .env and configure your API keys"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ] && [ ! -d "../venv" ]; then
    echo "Warning: No virtual environment found"
    echo "Consider creating one: python -m venv venv"
    echo ""
fi

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
elif [ -d "../venv" ]; then
    echo "Activating virtual environment..."
    source ../venv/bin/activate
fi

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "Error: FastAPI not installed"
    echo "Install dependencies: pip install -r requirements.txt"
    exit 1
fi

echo ""
echo "Starting FastAPI server..."
echo "API will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo "Health check: http://localhost:8000/health"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
