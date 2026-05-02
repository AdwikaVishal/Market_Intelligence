#!/usr/bin/env python3
"""
Test script to verify Groq API configuration
Run this to check if your Groq API key is properly loaded
"""

import sys
import os
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.core.config import get_settings
from app.core.api_clients import get_api_manager
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_groq_config():
    """Test Groq configuration and API connectivity"""
    
    print("="*80)
    print("GROQ API CONFIGURATION TEST")
    print("="*80)
    
    # Test 1: Check settings
    print("\n1. Checking environment configuration...")
    settings = get_settings()
    
    print(f"   Environment: {settings.environment}")
    print(f"   Mock Mode: {settings.use_mock_data}")
    print(f"   LLM Provider: {settings.get_llm_provider() or 'NONE'}")
    print(f"   OpenAI Key: {'✓ Configured' if settings.openai_api_key else '✗ Not configured'}")
    print(f"   Groq Key: {'✓ Configured' if settings.groq_api_key else '✗ Not configured'}")
    
    if settings.groq_api_key:
        print(f"   Groq Key Value: {settings.groq_api_key[:10]}...{settings.groq_api_key[-4:]}")
        print(f"   Groq Model: {settings.groq_model}")
    
    # Test 2: Check API manager
    print("\n2. Checking API manager initialization...")
    api_manager = get_api_manager()
    
    print(f"   OpenAI client enabled: {api_manager.openai.enabled}")
    print(f"   Groq client enabled: {api_manager.groq.enabled}")
    
    if not api_manager.groq.enabled:
        print("\n❌ FAILED: Groq client is not enabled!")
        print("   Check that GROQ_API_KEY is set in backend/.env")
        return False
    
    # Test 3: Try a simple API call
    print("\n3. Testing Groq API connectivity...")
    try:
        test_context = {
            "news": [
                {"title": "Test Company announces new product", "date": "2024-01-15"}
            ],
            "web_info": "Test Company is a technology company.",
            "competitors_raw": ["Competitor A", "Competitor B"],
            "market_data": {
                "symbol": "TEST",
                "price": 100.0,
                "market_cap": 1000000000
            }
        }
        
        print("   Sending test request to Groq API...")
        result = await api_manager.groq.analyze_company("Test Company", test_context)
        
        print("\n✅ SUCCESS: Groq API is working!")
        print(f"   Response keys: {list(result.keys())}")
        print(f"   Overview length: {len(result.get('overview', ''))} chars")
        print(f"   Competitors found: {len(result.get('competitors', []))}")
        print(f"   Watchouts found: {len(result.get('watchouts', []))}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ FAILED: Groq API call failed!")
        print(f"   Error: {str(e)}")
        return False


async def test_full_analysis():
    """Test full company analysis pipeline"""
    print("\n" + "="*80)
    print("FULL ANALYSIS TEST")
    print("="*80)
    
    from app.services.company_analysis_service import get_analysis_service
    
    service = get_analysis_service()
    
    print("\n4. Testing full analysis for Microsoft...")
    try:
        result = await service.analyze_company_comprehensive("Microsoft", force_refresh=True)
        
        if result.get("success"):
            print("\n✅ SUCCESS: Full analysis completed!")
            print(f"   Company: {result.get('company')}")
            print(f"   Category: {result.get('category')}")
            print(f"   LLM Provider: {result.get('data_sources', {}).get('llm')}")
            print(f"   Overview: {result['analysis']['overview'][:200]}...")
            print(f"   Competitors: {len(result['analysis']['competitors'])}")
            print(f"   Watchouts: {len(result['analysis']['watchouts'])}")
            print(f"   News articles: {len(result.get('recent_news', []))}")
            return True
        else:
            print(f"\n❌ FAILED: Analysis returned error")
            print(f"   Error: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"\n❌ FAILED: Analysis raised exception")
        print(f"   Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\nStarting Groq configuration tests...\n")
    
    # Run tests
    loop = asyncio.get_event_loop()
    
    config_ok = loop.run_until_complete(test_groq_config())
    
    if config_ok:
        full_ok = loop.run_until_complete(test_full_analysis())
        
        if full_ok:
            print("\n" + "="*80)
            print("✅ ALL TESTS PASSED!")
            print("="*80)
            print("\nYour backend is ready to use Groq for company analysis.")
            print("You can now call: GET /api/v1/comparison/analyze/Microsoft")
            sys.exit(0)
    
    print("\n" + "="*80)
    print("❌ TESTS FAILED")
    print("="*80)
    print("\nPlease fix the issues above and try again.")
    sys.exit(1)
