#!/bin/bash
# Quick verification script for Groq configuration

echo "=========================================="
echo "Groq Configuration Verification"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found"
    exit 1
fi

# Check if GROQ_API_KEY is set
if grep -q "GROQ_API_KEY=your_groq_api_key_here" .env; then
    echo "❌ Error: GROQ_API_KEY is still set to placeholder"
    echo "   Please update GROQ_API_KEY in .env with your actual key"
    exit 1
fi

if grep -q "GROQ_API_KEY=" .env; then
    GROQ_KEY=$(grep "GROQ_API_KEY=" .env | head -1 | cut -d'=' -f2)
    if [ -n "$GROQ_KEY" ]; then
        echo "✅ GROQ_API_KEY found in .env"
        echo "   Value: ${GROQ_KEY:0:10}...${GROQ_KEY: -4}"
    else
        echo "❌ Error: GROQ_API_KEY is empty"
        exit 1
    fi
else
    echo "❌ Error: GROQ_API_KEY not found in .env"
    exit 1
fi

# Check USE_MOCK_DATA setting
if grep -q "USE_MOCK_DATA=false" .env; then
    echo "✅ Mock mode disabled (USE_MOCK_DATA=false)"
elif grep -q "USE_MOCK_DATA=true" .env; then
    echo "⚠️  Warning: Mock mode enabled (USE_MOCK_DATA=true)"
    echo "   Set USE_MOCK_DATA=false to use real APIs"
else
    echo "⚠️  Warning: USE_MOCK_DATA not found in .env"
fi

echo ""
echo "=========================================="
echo "Running Python configuration test..."
echo "=========================================="
echo ""

# Run the Python test script
python test_groq_config.py
