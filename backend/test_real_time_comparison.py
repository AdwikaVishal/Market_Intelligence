"""
Test script for real-time company comparison feature
Run: python test_real_time_comparison.py
"""

import asyncio
import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from app.services.company_analysis_service import get_analysis_service
from app.core.api_clients import get_api_manager
from app.core.web_scraper import get_scraper


async def test_api_clients():
    """Test individual API clients"""
    print("\n" + "="*60)
    print("TESTING API CLIENTS")
    print("="*60)
    
    api_manager = get_api_manager()
    
    # Check which APIs are enabled
    print("\n✓ API Status:")
    print(f"  OpenAI: {'✓ Enabled' if api_manager.openai.enabled else '✗ Disabled (no key)'}")
    print(f"  Groq: {'✓ Enabled' if api_manager.groq.enabled else '✗ Disabled (no key)'}")
    print(f"  SerpAPI: {'✓ Enabled' if api_manager.serp.enabled else '✗ Disabled (no key)'}")
    print(f"  NewsAPI: {'✓ Enabled' if api_manager.news.enabled else '✗ Disabled (no key)'}")
    
    # Test news API
    if api_manager.news.enabled:
        print("\n✓ Testing NewsAPI...")
        try:
            news = await api_manager.news.get_company_news("Tesla", days_back=7, max_articles=3)
            print(f"  Found {len(news)} news articles")
            if news:
                print(f"  Latest: {news[0].get('title', 'N/A')}")
        except Exception as e:
            print(f"  ✗ Error: {e}")
    
    # Test SerpAPI
    if api_manager.serp.enabled:
        print("\n✓ Testing SerpAPI...")
        try:
            info = await api_manager.serp.search_company_info("Tesla")
            print(f"  Found {len(info)} characters of company info")
            print(f"  Preview: {info[:100]}...")
        except Exception as e:
            print(f"  ✗ Error: {e}")


async def test_web_scraper():
    """Test web scraper fallback"""
    print("\n" + "="*60)
    print("TESTING WEB SCRAPER")
    print("="*60)
    
    scraper = get_scraper()
    
    print("\n✓ Testing Wikipedia scraping...")
    try:
        wiki_data = await scraper.scrape_wikipedia("Tesla")
        if wiki_data:
            print(f"  Found {len(wiki_data)} characters")
            print(f"  Preview: {wiki_data[:150]}...")
        else:
            print("  ✗ No data found")
    except Exception as e:
        print(f"  ✗ Error: {e}")
    
    print("\n✓ Testing robots.txt check...")
    try:
        allowed = await scraper.check_robots_txt("wikipedia.org")
        print(f"  Wikipedia scraping allowed: {allowed}")
    except Exception as e:
        print(f"  ✗ Error: {e}")


async def test_company_analysis(company_name: str = "Tesla"):
    """Test full company analysis"""
    print("\n" + "="*60)
    print(f"TESTING COMPANY ANALYSIS: {company_name}")
    print("="*60)
    
    service = get_analysis_service()
    
    # Check mock mode
    mock_mode = os.getenv("USE_MOCK_DATA", "false").lower() == "true"
    print(f"\n✓ Mock Mode: {'ENABLED' if mock_mode else 'DISABLED'}")
    
    print(f"\n✓ Analyzing {company_name}...")
    print("  (This may take 10-30 seconds...)")
    
    try:
        result = await service.analyze_company_comprehensive(company_name)
        
        if result.get("success"):
            print("\n✓ Analysis successful!")
            
            # Display results
            analysis = result.get("analysis", {})
            
            print("\n" + "-"*60)
            print("OVERVIEW:")
            print("-"*60)
            overview = analysis.get("overview", "")
            print(overview[:300] + "..." if len(overview) > 300 else overview)
            
            print("\n" + "-"*60)
            print("COMPETITORS:")
            print("-"*60)
            competitors = analysis.get("competitors", [])
            for i, comp in enumerate(competitors[:5], 1):
                print(f"{i}. {comp.get('name', 'N/A')}")
                print(f"   Reason: {comp.get('reason', 'N/A')}")
            
            print("\n" + "-"*60)
            print("WATCHOUTS:")
            print("-"*60)
            watchouts = analysis.get("watchouts", [])
            for i, watchout in enumerate(watchouts[:5], 1):
                print(f"{i}. {watchout}")
            
            print("\n" + "-"*60)
            print("OUTREACH EMAIL:")
            print("-"*60)
            outreach = analysis.get("outreach", "")
            print(outreach[:300] + "..." if len(outreach) > 300 else outreach)
            
            print("\n" + "-"*60)
            print("MARKET DATA:")
            print("-"*60)
            market_data = result.get("market_data")
            if market_data:
                print(f"  Symbol: {market_data.get('symbol', 'N/A')}")
                print(f"  Price: ${market_data.get('price', 0):.2f}")
                print(f"  Market Cap: ${market_data.get('market_cap', 0):,.0f}")
                print(f"  Employees: {market_data.get('employees', 'N/A'):,}")
            else:
                print("  No market data available (private company or not found)")
            
            print("\n" + "-"*60)
            print("DATA SOURCES:")
            print("-"*60)
            sources = result.get("data_sources", {})
            for key, value in sources.items():
                print(f"  {key}: {value}")
            
            print("\n" + "-"*60)
            print("RECENT NEWS:")
            print("-"*60)
            news = result.get("recent_news", [])
            if news:
                for i, article in enumerate(news[:3], 1):
                    print(f"{i}. {article.get('title', 'N/A')}")
                    print(f"   Date: {article.get('date', 'N/A')} | Source: {article.get('source', 'N/A')}")
            else:
                print("  No recent news found")
            
            print("\n" + "="*60)
            print("✓ TEST PASSED")
            print("="*60)
            
        else:
            print("\n✗ Analysis failed!")
            print(f"  Error: {result.get('error', 'Unknown error')}")
            print(f"  Message: {result.get('message', 'No message')}")
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


async def test_cache():
    """Test caching functionality"""
    print("\n" + "="*60)
    print("TESTING CACHE")
    print("="*60)
    
    from app.core.cache import cache
    
    print("\n✓ Cache status:")
    stats = cache.get_stats()
    print(f"  Enabled: {stats.get('enabled', False)}")
    if stats.get('enabled'):
        print(f"  Total keys: {stats.get('total_keys', 0)}")
        print(f"  Hit rate: {stats.get('hit_rate', 0)}%")
    
    # Test cache operations
    print("\n✓ Testing cache operations...")
    test_key = "test_key_123"
    test_value = {"test": "data", "timestamp": "2024-01-20"}
    
    cache.set(test_key, test_value, ttl=60)
    retrieved = cache.get(test_key)
    
    if retrieved == test_value:
        print("  ✓ Cache set/get working")
    else:
        print("  ✗ Cache not working properly")
    
    cache.delete(test_key)


async def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("REAL-TIME COMPANY COMPARISON TEST SUITE")
    print("="*60)
    
    # Check environment
    print("\n✓ Environment Variables:")
    print(f"  OPENAI_API_KEY: {'✓ Set' if os.getenv('OPENAI_API_KEY') else '✗ Not set'}")
    print(f"  GROQ_API_KEY: {'✓ Set' if os.getenv('GROQ_API_KEY') else '✗ Not set'}")
    print(f"  SERPAPI_KEY: {'✓ Set' if os.getenv('SERPAPI_KEY') or os.getenv('SERPER_KEY') else '✗ Not set'}")
    print(f"  NEWSAPI_KEY: {'✓ Set' if os.getenv('NEWSAPI_KEY') else '✗ Not set'}")
    print(f"  USE_MOCK_DATA: {os.getenv('USE_MOCK_DATA', 'false')}")
    
    # Run tests
    await test_cache()
    await test_api_clients()
    await test_web_scraper()
    
    # Test company analysis
    test_companies = ["Tesla", "Stripe", "OpenAI"]
    
    print("\n" + "="*60)
    print("Which company would you like to analyze?")
    print("="*60)
    for i, company in enumerate(test_companies, 1):
        print(f"{i}. {company}")
    print("4. Custom company name")
    print("5. Skip analysis test")
    
    try:
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == "1":
            await test_company_analysis("Tesla")
        elif choice == "2":
            await test_company_analysis("Stripe")
        elif choice == "3":
            await test_company_analysis("OpenAI")
        elif choice == "4":
            company = input("Enter company name: ").strip()
            if company:
                await test_company_analysis(company)
        elif choice == "5":
            print("\n✓ Skipping analysis test")
        else:
            print("\n✗ Invalid choice")
    except KeyboardInterrupt:
        print("\n\n✓ Test interrupted by user")
    
    print("\n" + "="*60)
    print("TEST SUITE COMPLETE")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
