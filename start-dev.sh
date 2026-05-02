#!/bin/bash

# MarketShield AI - Development Startup Script
# This script starts both backend and frontend servers

set -e

echo "🚀 MarketShield AI - Starting Development Environment"
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if a port is in use
port_in_use() {
    lsof -i :"$1" >/dev/null 2>&1
}

# Check prerequisites
echo -e "${BLUE}📋 Checking prerequisites...${NC}"

if ! command_exists python3; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi

if ! command_exists node; then
    echo -e "${RED}❌ Node.js is not installed${NC}"
    exit 1
fi

if ! command_exists npm; then
    echo -e "${RED}❌ npm is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ All prerequisites met${NC}"

# Check if ports are available
echo -e "${BLUE}🔍 Checking ports...${NC}"

if port_in_use 8000; then
    echo -e "${YELLOW}⚠️  Port 8000 is already in use (Backend)${NC}"
    echo -e "${YELLOW}   Attempting to kill existing process...${NC}"
    lsof -ti:8000 | xargs kill -9 2>/dev/null || true
    sleep 2
fi

if port_in_use 5173; then
    echo -e "${YELLOW}⚠️  Port 5173 is already in use (Frontend)${NC}"
    echo -e "${YELLOW}   Attempting to kill existing process...${NC}"
    lsof -ti:5173 | xargs kill -9 2>/dev/null || true
    sleep 2
fi

echo -e "${GREEN}✅ Ports are available${NC}"

# Check backend .env file
echo -e "${BLUE}🔑 Checking backend configuration...${NC}"

if [ ! -f "backend/.env" ]; then
    echo -e "${RED}❌ backend/.env file not found${NC}"
    echo -e "${YELLOW}   Creating from backend/.env.example...${NC}"
    if [ -f "backend/.env.example" ]; then
        cp backend/.env.example backend/.env
        echo -e "${YELLOW}⚠️  Please edit backend/.env and add your API keys${NC}"
        exit 1
    else
        echo -e "${RED}❌ backend/.env.example not found${NC}"
        exit 1
    fi
fi

# Check for required API keys
if ! grep -q "GROQ_API_KEY=.*[a-zA-Z0-9]" backend/.env; then
    echo -e "${YELLOW}⚠️  GROQ_API_KEY not set in backend/.env${NC}"
fi

if ! grep -q "GNEWS_API_KEY=.*[a-zA-Z0-9]" backend/.env; then
    echo -e "${YELLOW}⚠️  GNEWS_API_KEY not set in backend/.env${NC}"
fi

echo -e "${GREEN}✅ Backend configuration found${NC}"

# Check frontend .env file
echo -e "${BLUE}🔑 Checking frontend configuration...${NC}"

if [ ! -f "marketshield-frontend/.env" ]; then
    echo -e "${YELLOW}⚠️  marketshield-frontend/.env not found, creating...${NC}"
    echo "VITE_API_URL=http://localhost:8000/api/v1" > marketshield-frontend/.env
fi

echo -e "${GREEN}✅ Frontend configuration found${NC}"

# Install backend dependencies if needed
echo -e "${BLUE}📦 Checking backend dependencies...${NC}"

if [ ! -d "backend/venv" ] && [ ! -d "backend/.venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found, creating...${NC}"
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
    echo -e "${GREEN}✅ Backend dependencies installed${NC}"
else
    echo -e "${GREEN}✅ Backend virtual environment found${NC}"
fi

# Install frontend dependencies if needed
echo -e "${BLUE}📦 Checking frontend dependencies...${NC}"

if [ ! -d "marketshield-frontend/node_modules" ]; then
    echo -e "${YELLOW}⚠️  Node modules not found, installing...${NC}"
    cd marketshield-frontend
    npm install
    cd ..
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
else
    echo -e "${GREEN}✅ Frontend dependencies found${NC}"
fi

# Create log directory
mkdir -p logs

# Start backend
echo -e "${BLUE}🚀 Starting backend server...${NC}"

cd backend

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Start backend in background
nohup uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > ../logs/backend.log 2>&1 &
BACKEND_PID=$!

cd ..

echo -e "${GREEN}✅ Backend started (PID: $BACKEND_PID)${NC}"
echo -e "${GREEN}   Backend URL: http://localhost:8000${NC}"
echo -e "${GREEN}   API Docs: http://localhost:8000/docs${NC}"

# Wait for backend to be ready
echo -e "${BLUE}⏳ Waiting for backend to be ready...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Backend is ready!${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}❌ Backend failed to start${NC}"
        echo -e "${YELLOW}   Check logs/backend.log for details${NC}"
        kill $BACKEND_PID 2>/dev/null || true
        exit 1
    fi
    sleep 1
done

# Start frontend
echo -e "${BLUE}🚀 Starting frontend server...${NC}"

cd marketshield-frontend

# Start frontend in background
nohup npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!

cd ..

echo -e "${GREEN}✅ Frontend started (PID: $FRONTEND_PID)${NC}"

# Wait for frontend to be ready
echo -e "${BLUE}⏳ Waiting for frontend to be ready...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:5173 > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Frontend is ready!${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${YELLOW}⚠️  Frontend may still be starting...${NC}"
        break
    fi
    sleep 1
done

# Save PIDs to file for cleanup
echo "$BACKEND_PID" > .backend.pid
echo "$FRONTEND_PID" > .frontend.pid

# Print success message
echo ""
echo -e "${GREEN}=================================================="
echo -e "🎉 MarketShield AI is now running!"
echo -e "==================================================${NC}"
echo ""
echo -e "${BLUE}📍 Access Points:${NC}"
echo -e "   Frontend:  ${GREEN}http://localhost:5173${NC}"
echo -e "   Backend:   ${GREEN}http://localhost:8000${NC}"
echo -e "   API Docs:  ${GREEN}http://localhost:8000/docs${NC}"
echo ""
echo -e "${BLUE}📊 Logs:${NC}"
echo -e "   Backend:   ${YELLOW}tail -f logs/backend.log${NC}"
echo -e "   Frontend:  ${YELLOW}tail -f logs/frontend.log${NC}"
echo ""
echo -e "${BLUE}🛑 To stop:${NC}"
echo -e "   Run: ${YELLOW}./stop-dev.sh${NC}"
echo ""
echo -e "${BLUE}💡 Features Available:${NC}"
echo -e "   ✅ Dashboard with real-time market data"
echo -e "   ✅ AI Headline Analyzer"
echo -e "   ✅ Company Comparison"
echo -e "   ✅ Market Overview"
echo -e "   ✅ Watchlist"
echo -e "   ✅ Market Intelligence"
echo ""
echo -e "${GREEN}Happy analyzing! 🚀${NC}"
echo ""

# Keep script running and show logs
echo -e "${BLUE}📋 Showing live logs (Ctrl+C to exit, servers will keep running)...${NC}"
echo ""

# Trap Ctrl+C to prevent killing servers
trap 'echo -e "\n${YELLOW}Logs stopped. Servers are still running.${NC}\n${YELLOW}Run ./stop-dev.sh to stop servers.${NC}"; exit 0' INT

# Show combined logs
tail -f logs/backend.log logs/frontend.log
