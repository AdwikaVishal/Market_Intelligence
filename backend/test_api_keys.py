#!/usr/bin/env python3
"""
API Keys Configuration Test Script
Run this to verify your API keys are properly configured
"""

import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.config import get_settings
from app.core.api_clients import get_api_manager
import asyncio
import httpx


def print_header(text: str):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80)


def print_status(name: str, status: bool, details: str = ""):
    """Print status line"""
    icon = "✅" if status else "❌"
    print(f"{icon} {name:30} {'CONFIGURED' if status else 'NOT CONFIGURED':15} {details}")


async def test_openai():
    """Test OpenAI API"""
    settings = get_settings()
    if not settings.openai_api_key:
        return False, "No API key"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                "https://api.openai.com/v1/models",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"}
            )
            if response.status_code == 200:
                return True, "API key valid"
            else:
                return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)[:50]


async def test_groq():
    """Test Groq API"""
    settings = get_settings()
    if not settings.groq_api_key:
        return False, "No API key"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                "https://api.groq.com/openai/v1/models",
                headers={"Authorization": f"Bearer {settings.groq_api_key}"}
            )
            if response.status_code == 200:
                return True, "API key valid"
            else:
                return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)[:50]


async def test_serper():
    """Test Serper API"""
    settings = get_settings()
    api_key = settings.serper_key or settings.serpapi_key
    if not api_key:
        return False, "No API key"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                "https://google.serper.dev/search",
                headers={
                    "X-API-KEY": api_key,
                    "Content-Type": "application/json"
                },
                json={"q": "test", "num": 1}
            )
            if response.status_code == 200:
                return True, "API key valid"
            else:
                return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)[:50]


async def test_newsapi():
    """Test NewsAPI"""
    settings = get_settings()
    if not settings.newsapi_key:
        return False, "No API key"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                "https://newsapi.org/v2/everything",
                params={
                    "q": "test",
                    "pageSize": 1,
                    "apiKey": settings.newsapi_key
                }
            )
            if response.status_code == 200:
                return True, "API key valid"
            else:
                return False, f"HTTP {response.status_code}"
    except Exception as e:
        return False, str(e)[:50]


async def main():
    """Main test function"""
    print_header("API KEYS CONFIGURATION TEST")
    
    # Load settings
    settings = get_settings()
    
    # Print basic configuration
    print("\n📋 BASIC CONFIGURATION")
    print(f"   Environment: {settings.environment}")
    print(f"   Mock Mode: {settings.use_mock_data}")
    print(f"   .env file: {Path('backend/.env').exists()}")
    
    # Check LLM providers
    print_header("LLM PROVIDERS (at least one required)")
    print_status("OpenAI", bool(settings.openai_api_key), settings.openai_model)
    print_status("Groq", bool(settings.groq_api_key), settings.groq_model)
    print_status("Anthropic", bool(settings.anthropic_api_key), settings.anthropic_model)
    
    # Check data sources
    print_header("DATA SOURCES (recommended)")
    print_status("Serper/SerpAPI", settings.has_search_key, "For competitor discovery")
    print_status("NewsAPI", bool(settings.newsapi_key), "For company news")
    print_status("GNews", bool(settings.gnews_api_key), "Alternative news source")
    
    # Check optional services
    print_header("OPTIONAL SERVICES")
    print_status("Alpha Vantage", bool(settings.alpha_vantage_key), "Market data")
    print_status("Hunter.io", bool(settings.hunter_api_key), "Email verification")
    print_status("Prospeo", bool(settings.prospeo_api_key), "Email finding")
    
    # Test API connectivity
    print_header("API CONNECTIVITY TESTS (this may take a few seconds)")
    
    if settings.openai_api_key:
        print("🔄 Testing OpenAI...", end=" ", flush=True)
        success, msg = await test_openai()
        print(f"{'✅' if success else '❌'} {msg}")
    
    if settings.groq_api_key:
        print("🔄 Testing Groq...", end=" ", flush=True)
        success, msg = await test_groq()
        print(f"{'✅' if success else '❌'} {msg}")
    
    if settings.has_search_key:
        print("🔄 Testing Serper...", end=" ", flush=True)
        success, msg = await test_serper()
        print(f"{'✅' if success else '❌'} {msg}")
    
    if settings.newsapi_key:
        print("🔄 Testing NewsAPI...", end=" ", flush=True)
        success, msg = await test_newsapi()
        print(f"{'✅' if success else '❌'} {msg}")
    
    # Summary
    print_header("SUMMARY")
    
    missing = settings.get_missing_keys()
    
    if not missing:
        print("✅ All required API keys are configured!")
        print("✅ System is ready for real-time company analysis")
        print("\n🚀 Next steps:")
        print("   1. Start the backend: uvicorn app.main:app --reload")
        print("   2. Test analysis: curl http://localhost:8000/api/v1/comparison/analyze/Microsoft")
        print("   3. Open frontend: http://localhost:5173")
    else:
        print("⚠️  Some API keys are missing:")
        for key in missing:
            print(f"   - {key}")
        print("\n📖 Setup guide: backend/SETUP_API_KEYS.md")
        print("💡 Quick start: Get a free Groq API key from https://console.groq.com")
    
    # Recommendations
    if settings.has_llm_key and not settings.has_search_key:
        print("\n💡 RECOMMENDATION: Add SERPER_KEY for better competitor discovery")
    
    if settings.has_llm_key and not settings.has_news_key:
        print("💡 RECOMMENDATION: Add NEWSAPI_KEY for recent company news")
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
