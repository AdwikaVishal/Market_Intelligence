#!/bin/bash

# MarketShield AI - Connection Testing Script
# Tests all frontend-backend connections

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "🧪 MarketShield AI - Connection Testing"
echo "=================================================="
echo ""

BACKEND_URL="http://localhost:8000"
API_URL="http://localhost:8000/api/v1"
FRONTEND_URL="http://localhost:5173"

PASSED=0
FAILED=0

# Function to test endpoint
test_endpoint() {
    local method=$1
    local url=$2
    local data=$3
    local description=$4
    
    echo -e "${BLUE}Testing: $description${NC}"
    echo -e "  ${YELLOW}$method $url${NC}"
    
    if [ "$method" = "GET" ]; then
        response=$(curl -s -w "\n%{http_code}" "$url" 2>/dev/null || echo "000")
    else
        response=$(curl -s -w "\n%{http_code}" -X "$method" "$url" \
            -H "Content-Type: application/json" \
            -d "$data" 2>/dev/null || echo "000")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [ "$http_code" = "200" ] || [ "$http_code" = "201" ]; then
        echo -e "  ${GREEN}✅ PASSED (HTTP $http_code)${NC}"
        PASSED=$((PASSED + 1))
        return 0
    else
        echo -e "  ${RED}❌ FAILED (HTTP $http_code)${NC}"
        if [ "$http_code" = "000" ]; then
            echo -e "  ${RED}   Connection failed - is the server running?${NC}"
        else
            echo -e "  ${RED}   Response: ${body:0:100}${NC}"
        fi
        FAILED=$((FAILED + 1))
        return 1
    fi
}

echo -e "${BLUE}📡 Testing Backend Health${NC}"
echo "=================================================="
test_endpoint "GET" "$BACKEND_URL/health" "" "Backend Health Check"
echo ""

echo -e "${BLUE}📊 Testing Market Data Endpoints${NC}"
echo "=================================================="
test_endpoint "GET" "$API_URL/market/NASDAQ:AAPL" "" "Get Market Data (Apple)"
test_endpoint "GET" "$API_URL/market/NSE:RELIANCE" "" "Get Market Data (Reliance)"
test_endpoint "GET" "$API_URL/market/search?q=Tesla" "" "Search Companies (Tesla)"
test_endpoint "GET" "$API_URL/market/NASDAQ:AAPL/news" "" "Get Company News (Apple)"
echo ""

echo -e "${BLUE}🤖 Testing Analysis Endpoints${NC}"
echo "=================================================="
test_endpoint "POST" "$API_URL/analysis/" \
    '{"headline":"Tesla stock surges 15% on record earnings"}' \
    "Analyze Headline (Positive)"
test_endpoint "POST" "$API_URL/analysis/" \
    '{"headline":"Apple faces lawsuit over privacy concerns"}' \
    "Analyze Headline (Negative)"
echo ""

echo -e "${BLUE}🏢 Testing Comparison Endpoints${NC}"
echo "=================================================="
test_endpoint "GET" "$API_URL/comparison/analyze/Apple" "" "Analyze Company (Apple)"
test_endpoint "GET" "$API_URL/comparison/analyze/Tesla" "" "Analyze Company (Tesla)"
test_endpoint "GET" "$API_URL/comparison/competitors/Nike?category=athletic%20footwear" "" "Get Competitors (Nike)"
echo ""

echo -e "${BLUE}🧠 Testing Market Intelligence Endpoints${NC}"
echo "=================================================="
test_endpoint "POST" "$API_URL/market-intelligence" \
    '{"company_name":"Nike","category":"athletic footwear"}' \
    "Generate Intelligence Report (Nike)"
test_endpoint "POST" "$API_URL/market-intelligence" \
    '{"company_name":"Stripe","category":"fintech payments"}' \
    "Generate Intelligence Report (Stripe)"
test_endpoint "GET" "$API_URL/market-intelligence/health" "" "Market Intelligence Health"
echo ""

echo -e "${BLUE}🌐 Testing Frontend${NC}"
echo "=================================================="
if curl -s "$FRONTEND_URL" > /dev/null 2>&1; then
    echo -e "  ${GREEN}✅ Frontend is accessible${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "  ${RED}❌ Frontend is not accessible${NC}"
    echo -e "  ${RED}   Is the frontend server running?${NC}"
    FAILED=$((FAILED + 1))
fi
echo ""

# Summary
echo "=================================================="
echo -e "${BLUE}📋 Test Summary${NC}"
echo "=================================================="
echo -e "Total Tests: $((PASSED + FAILED))"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed! Frontend and backend are properly connected.${NC}"
    echo ""
    echo -e "${BLUE}✅ Verified Features:${NC}"
    echo "   • Backend health check"
    echo "   • Real-time market data"
    echo "   • Company search"
    echo "   • News fetching"
    echo "   • Headline analysis"
    echo "   • Company comparison"
    echo "   • Market intelligence"
    echo "   • Frontend accessibility"
    echo ""
    echo -e "${GREEN}🚀 Your application is ready to use!${NC}"
    echo -e "   Frontend: ${GREEN}http://localhost:5173${NC}"
    echo -e "   Backend:  ${GREEN}http://localhost:8000${NC}"
    echo -e "   API Docs: ${GREEN}http://localhost:8000/docs${NC}"
    exit 0
else
    echo -e "${RED}⚠️  Some tests failed. Please check the errors above.${NC}"
    echo ""
    echo -e "${YELLOW}Common Issues:${NC}"
    echo "   1. Backend not running: Run ./start-dev.sh"
    echo "   2. Missing API keys: Check backend/.env"
    echo "   3. Port conflicts: Run ./stop-dev.sh then ./start-dev.sh"
    echo "   4. Dependencies missing: Run pip install -r backend/requirements.txt"
    echo ""
    echo -e "${BLUE}For detailed troubleshooting, see:${NC}"
    echo "   FRONTEND_BACKEND_CONNECTION_GUIDE.md"
    exit 1
fi
