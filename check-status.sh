#!/bin/bash

# MarketShield AI - Status Check Script
# Quickly check if everything is running correctly

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║         MarketShield AI - System Status Check             ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Function to check if a port is in use
port_in_use() {
    lsof -i :"$1" >/dev/null 2>&1
}

# Function to check if a URL is accessible
url_accessible() {
    curl -s "$1" > /dev/null 2>&1
}

# Function to print status
print_status() {
    local status=$1
    local message=$2
    
    if [ "$status" = "ok" ]; then
        echo -e "  ${GREEN}✅ $message${NC}"
    elif [ "$status" = "warning" ]; then
        echo -e "  ${YELLOW}⚠️  $message${NC}"
    else
        echo -e "  ${RED}❌ $message${NC}"
    fi
}

# Check Backend
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}🔧 Backend Status${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

if port_in_use 8000; then
    print_status "ok" "Backend port 8000 is in use"
    
    if url_accessible "http://localhost:8000/health"; then
        print_status "ok" "Backend health check passed"
        
        # Get backend info
        health_response=$(curl -s http://localhost:8000/health)
        echo -e "  ${CYAN}ℹ️  Response: $health_response${NC}"
    else
        print_status "error" "Backend not responding to health check"
    fi
else
    print_status "error" "Backend is not running on port 8000"
    echo -e "  ${YELLOW}💡 Start with: ./start-dev.sh${NC}"
fi

echo ""

# Check Frontend
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}🎨 Frontend Status${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

if port_in_use 5173; then
    print_status "ok" "Frontend port 5173 is in use"
    
    if url_accessible "http://localhost:5173"; then
        print_status "ok" "Frontend is accessible"
    else
        print_status "warning" "Frontend port in use but not responding"
    fi
else
    print_status "error" "Frontend is not running on port 5173"
    echo -e "  ${YELLOW}💡 Start with: ./start-dev.sh${NC}"
fi

echo ""

# Check Configuration
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}⚙️  Configuration Status${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# Check backend .env
if [ -f "backend/.env" ]; then
    print_status "ok" "Backend .env file exists"
    
    # Check for API keys
    if grep -q "GROQ_API_KEY=.*[a-zA-Z0-9]" backend/.env; then
        print_status "ok" "GROQ_API_KEY is set"
    else
        print_status "warning" "GROQ_API_KEY is not set"
    fi
    
    if grep -q "GNEWS_API_KEY=.*[a-zA-Z0-9]" backend/.env; then
        print_status "ok" "GNEWS_API_KEY is set"
    else
        print_status "warning" "GNEWS_API_KEY is not set"
    fi
    
    if grep -q "ALPHA_VANTAGE_KEY=.*[a-zA-Z0-9]" backend/.env; then
        print_status "ok" "ALPHA_VANTAGE_KEY is set"
    else
        print_status "warning" "ALPHA_VANTAGE_KEY is not set"
    fi
else
    print_status "error" "Backend .env file not found"
fi

# Check frontend .env
if [ -f "marketshield-frontend/.env" ]; then
    print_status "ok" "Frontend .env file exists"
    
    if grep -q "VITE_API_URL" marketshield-frontend/.env; then
        api_url=$(grep "VITE_API_URL" marketshield-frontend/.env | cut -d'=' -f2)
        echo -e "  ${CYAN}ℹ️  API URL: $api_url${NC}"
    fi
else
    print_status "warning" "Frontend .env file not found"
fi

echo ""

# Check Dependencies
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}📦 Dependencies Status${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# Check Python
if command -v python3 >/dev/null 2>&1; then
    python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
    print_status "ok" "Python installed (version $python_version)"
else
    print_status "error" "Python 3 not found"
fi

# Check Node
if command -v node >/dev/null 2>&1; then
    node_version=$(node --version)
    print_status "ok" "Node.js installed (version $node_version)"
else
    print_status "error" "Node.js not found"
fi

# Check npm
if command -v npm >/dev/null 2>&1; then
    npm_version=$(npm --version)
    print_status "ok" "npm installed (version $npm_version)"
else
    print_status "error" "npm not found"
fi

# Check backend venv
if [ -d "backend/venv" ] || [ -d "backend/.venv" ]; then
    print_status "ok" "Backend virtual environment exists"
else
    print_status "warning" "Backend virtual environment not found"
fi

# Check frontend node_modules
if [ -d "marketshield-frontend/node_modules" ]; then
    print_status "ok" "Frontend dependencies installed"
else
    print_status "warning" "Frontend dependencies not installed"
fi

echo ""

# Check API Endpoints
if port_in_use 8000 && url_accessible "http://localhost:8000/health"; then
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}🔌 API Endpoints Status${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    
    # Test market endpoint
    if curl -s "http://localhost:8000/api/v1/market/NASDAQ:AAPL" > /dev/null 2>&1; then
        print_status "ok" "Market data endpoint working"
    else
        print_status "error" "Market data endpoint not responding"
    fi
    
    # Test news endpoint
    if curl -s "http://localhost:8000/api/v1/market/NASDAQ:AAPL/news" > /dev/null 2>&1; then
        print_status "ok" "News endpoint working"
    else
        print_status "warning" "News endpoint not responding"
    fi
    
    # Test analysis endpoint
    if curl -s -X POST "http://localhost:8000/api/v1/analysis/" \
        -H "Content-Type: application/json" \
        -d '{"headline":"test"}' > /dev/null 2>&1; then
        print_status "ok" "Analysis endpoint working"
    else
        print_status "error" "Analysis endpoint not responding"
    fi
    
    # Test comparison endpoint
    if curl -s "http://localhost:8000/api/v1/comparison/analyze/Apple" > /dev/null 2>&1; then
        print_status "ok" "Comparison endpoint working"
    else
        print_status "warning" "Comparison endpoint not responding"
    fi
    
    # Test market intelligence endpoint
    if curl -s "http://localhost:8000/api/v1/market-intelligence/health" > /dev/null 2>&1; then
        print_status "ok" "Market intelligence endpoint working"
    else
        print_status "warning" "Market intelligence endpoint not responding"
    fi
    
    echo ""
fi

# Check Logs
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}📋 Logs Status${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

if [ -d "logs" ]; then
    print_status "ok" "Logs directory exists"
    
    if [ -f "logs/backend.log" ]; then
        backend_log_size=$(du -h logs/backend.log | cut -f1)
        echo -e "  ${CYAN}ℹ️  Backend log size: $backend_log_size${NC}"
        
        # Check for recent errors
        if tail -n 50 logs/backend.log | grep -i "error" > /dev/null 2>&1; then
            print_status "warning" "Recent errors found in backend log"
            echo -e "  ${YELLOW}💡 Check with: tail -f logs/backend.log${NC}"
        fi
    fi
    
    if [ -f "logs/frontend.log" ]; then
        frontend_log_size=$(du -h logs/frontend.log | cut -f1)
        echo -e "  ${CYAN}ℹ️  Frontend log size: $frontend_log_size${NC}"
    fi
else
    print_status "warning" "Logs directory not found"
fi

echo ""

# Summary
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}📊 Summary${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

backend_running=false
frontend_running=false

if port_in_use 8000 && url_accessible "http://localhost:8000/health"; then
    backend_running=true
fi

if port_in_use 5173; then
    frontend_running=true
fi

if $backend_running && $frontend_running; then
    echo -e "${GREEN}"
    echo "  ╔════════════════════════════════════════════════════════╗"
    echo "  ║  ✅ System is running correctly!                      ║"
    echo "  ╚════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo -e "${GREEN}🚀 Access Points:${NC}"
    echo -e "   Frontend:  ${CYAN}http://localhost:5173${NC}"
    echo -e "   Backend:   ${CYAN}http://localhost:8000${NC}"
    echo -e "   API Docs:  ${CYAN}http://localhost:8000/docs${NC}"
    echo ""
    echo -e "${BLUE}📊 Quick Actions:${NC}"
    echo -e "   View logs:     ${YELLOW}tail -f logs/backend.log${NC}"
    echo -e "   Test APIs:     ${YELLOW}./test-connections.sh${NC}"
    echo -e "   Stop servers:  ${YELLOW}./stop-dev.sh${NC}"
elif $backend_running; then
    echo -e "${YELLOW}"
    echo "  ╔════════════════════════════════════════════════════════╗"
    echo "  ║  ⚠️  Backend running, but frontend is not             ║"
    echo "  ╚════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo -e "${YELLOW}💡 Start frontend with: ./start-dev.sh${NC}"
elif $frontend_running; then
    echo -e "${YELLOW}"
    echo "  ╔════════════════════════════════════════════════════════╗"
    echo "  ║  ⚠️  Frontend running, but backend is not             ║"
    echo "  ╚════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo -e "${YELLOW}💡 Start backend with: ./start-dev.sh${NC}"
else
    echo -e "${RED}"
    echo "  ╔════════════════════════════════════════════════════════╗"
    echo "  ║  ❌ System is not running                             ║"
    echo "  ╚════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo -e "${YELLOW}💡 Start with: ./start-dev.sh${NC}"
fi

echo ""
