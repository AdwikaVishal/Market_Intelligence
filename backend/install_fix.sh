#!/bin/bash

# API Keys Configuration Fix - Installation Script
# This script installs the fix and helps you configure API keys

set -e  # Exit on error

echo "================================================================================"
echo "  API Keys Configuration Fix - Installation"
echo "================================================================================"
echo ""

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: Please run this script from the backend directory"
    echo "   cd backend && bash install_fix.sh"
    exit 1
fi

echo "✅ Running from backend directory"
echo ""

# Step 1: Install dependencies
echo "📦 Step 1: Installing dependencies..."
echo "   Installing pydantic-settings..."
pip install pydantic-settings==2.1.0 -q

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo ""

# Step 2: Check if .env exists
echo "📝 Step 2: Checking environment configuration..."
if [ -f ".env" ]; then
    echo "✅ .env file already exists"
    echo "   Keeping existing configuration"
else
    echo "⚠️  .env file not found"
    echo "   Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: You need to add your API keys to backend/.env"
    echo ""
    echo "   Minimum required (choose one):"
    echo "   - OPENAI_API_KEY (get from: https://platform.openai.com/api-keys)"
    echo "   - GROQ_API_KEY (FREE - get from: https://console.groq.com)"
    echo ""
    echo "   Also set:"
    echo "   - USE_MOCK_DATA=false"
    echo ""
fi
echo ""

# Step 3: Test configuration
echo "🧪 Step 3: Testing configuration..."
python test_api_keys.py

echo ""
echo "================================================================================"
echo "  Installation Complete!"
echo "================================================================================"
echo ""

# Check if API keys are configured
if grep -q "your_.*_key_here" .env || grep -q "GROQ_API_KEY=$" .env; then
    echo "⚠️  NEXT STEPS REQUIRED:"
    echo ""
    echo "1. Add your API keys to backend/.env"
    echo "   - Get FREE Groq key: https://console.groq.com"
    echo "   - Or OpenAI key: https://platform.openai.com/api-keys"
    echo ""
    echo "2. Set USE_MOCK_DATA=false in backend/.env"
    echo ""
    echo "3. Restart the backend:"
    echo "   uvicorn app.main:app --reload --port 8000"
    echo ""
    echo "4. Test again:"
    echo "   python backend/test_api_keys.py"
    echo ""
    echo "📚 Full guide: backend/SETUP_API_KEYS.md"
else
    echo "✅ API keys appear to be configured!"
    echo ""
    echo "🚀 NEXT STEPS:"
    echo ""
    echo "1. Restart the backend:"
    echo "   uvicorn app.main:app --reload --port 8000"
    echo ""
    echo "2. Test the API:"
    echo "   curl http://localhost:8000/api/v1/config/status"
    echo "   curl http://localhost:8000/api/v1/comparison/analyze/Microsoft"
    echo ""
    echo "3. Open the frontend:"
    echo "   http://localhost:5173"
    echo ""
fi

echo "================================================================================"
