#!/bin/bash

# MarketShield AI - Stop Development Servers Script

set -e

echo "🛑 MarketShield AI - Stopping Development Environment"
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to kill process by PID
kill_process() {
    local pid=$1
    local name=$2
    
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
        echo -e "${BLUE}Stopping $name (PID: $pid)...${NC}"
        kill "$pid" 2>/dev/null || true
        sleep 1
        
        # Force kill if still running
        if kill -0 "$pid" 2>/dev/null; then
            echo -e "${YELLOW}Force stopping $name...${NC}"
            kill -9 "$pid" 2>/dev/null || true
        fi
        
        echo -e "${GREEN}✅ $name stopped${NC}"
    else
        echo -e "${YELLOW}⚠️  $name is not running${NC}"
    fi
}

# Stop backend
if [ -f ".backend.pid" ]; then
    BACKEND_PID=$(cat .backend.pid)
    kill_process "$BACKEND_PID" "Backend"
    rm .backend.pid
else
    echo -e "${YELLOW}⚠️  Backend PID file not found${NC}"
    # Try to find and kill by port
    if lsof -ti:8000 >/dev/null 2>&1; then
        echo -e "${BLUE}Found process on port 8000, stopping...${NC}"
        lsof -ti:8000 | xargs kill -9 2>/dev/null || true
        echo -e "${GREEN}✅ Backend stopped${NC}"
    fi
fi

# Stop frontend
if [ -f ".frontend.pid" ]; then
    FRONTEND_PID=$(cat .frontend.pid)
    kill_process "$FRONTEND_PID" "Frontend"
    rm .frontend.pid
else
    echo -e "${YELLOW}⚠️  Frontend PID file not found${NC}"
    # Try to find and kill by port
    if lsof -ti:5173 >/dev/null 2>&1; then
        echo -e "${BLUE}Found process on port 5173, stopping...${NC}"
        lsof -ti:5173 | xargs kill -9 2>/dev/null || true
        echo -e "${GREEN}✅ Frontend stopped${NC}"
    fi
fi

# Additional cleanup - kill any remaining processes on the ports
echo -e "${BLUE}🧹 Cleaning up any remaining processes...${NC}"

if lsof -ti:8000 >/dev/null 2>&1; then
    lsof -ti:8000 | xargs kill -9 2>/dev/null || true
fi

if lsof -ti:5173 >/dev/null 2>&1; then
    lsof -ti:5173 | xargs kill -9 2>/dev/null || true
fi

echo ""
echo -e "${GREEN}=================================================="
echo -e "✅ MarketShield AI stopped successfully"
echo -e "==================================================${NC}"
echo ""
echo -e "${BLUE}📋 Logs are preserved in:${NC}"
echo -e "   logs/backend.log"
echo -e "   logs/frontend.log"
echo ""
echo -e "${BLUE}🚀 To start again:${NC}"
echo -e "   Run: ${GREEN}./start-dev.sh${NC}"
echo ""
