"""
Company Analysis Service
Orchestrates real-time data collection and LLM analysis for company comparison
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import yfinance as yf

from ..core.api_clients import get_api_manager
from ..core.web_scraper import get_scraper
from ..core.cache import cache
from ..core.config import get_settings
from ..scrapers.news_scraper import get_news_headlines

logger = logging.getLogger(__name__)


class CompanyAnalysisService:
    """Service for comprehensive company analysis"""
    
    def __init__(self):
        self.api_manager = get_api_manager()
        self.scraper = get_scraper()
        self.settings = get_settings()
        self.use_mock = self.settings.USE_MOCK_DATA
    
    async def analyze_company_comprehensive(
        self,
        company_name: str,
        force_refresh: bool = False
    ) -> Dict[str, Any]:
        """
        Get comprehensive company analysis with real-time data
        
        Args:
            company_name: Company to analyze
            force_refresh: Skip cache and fetch fresh data
            
        Returns:
            Complete analysis with overview, competitors, watchouts, outreach
        """
        # Check mock mode
        if self.use_mock:
            logger.info(f"Mock mode enabled - returning mock data for {company_name}")
            return self._get_mock_analysis(company_name)
        
        # Check cache
        cache_key = f"company_analysis_v2_{company_name.lower()}"
        if not force_refresh:
            cached = cache.get(cache_key)
            if cached:
                logger.info(f"Cache hit for {company_name}")
                return cached
        
        try:
            logger.info(f"Starting real-time analysis for {company_name}")
            
            # Step 1: Detect category
            category = await self._detect_category(company_name)
            logger.info(f"Detected category: {category}")
            
            # Step 2: Gather all data concurrently
            market_data, context_data, scraped_data = await asyncio.gather(
                self._get_market_data(company_name),
                self.api_manager.gather_context_data(company_name, category),
                self.scraper.scrape_company_info(company_name),
                return_exceptions=True
            )
            
            # Handle exceptions
            if isinstance(market_data, Exception):
                logger.warning(f"Market data error: {market_data}")
                market_data = None
            
            if isinstance(context_data, Exception):
                logger.warning(f"Context data error: {context_data}")
                context_data = {"news": [], "web_info": "", "competitors_raw": []}
            
            if isinstance(scraped_data, Exception):
                logger.warning(f"Scraping error: {scraped_data}")
                scraped_data = {"overview": "", "source": "none"}
            
            # Step 3: Try to get news from gnews if NewsAPI failed
            if not context_data.get("news"):
                try:
                    news_articles = await get_news_headlines(company_name, days_back=30, max_articles=10)
                    context_data["news"] = news_articles
                    logger.info(f"Got {len(news_articles)} news articles from gnews")
                except Exception as e:
                    logger.warning(f"News scraping also failed: {e}")
            
            # Step 4: Enrich context with market data and scraped info
            context_data["market_data"] = market_data
            if not context_data.get("web_info") and scraped_data.get("overview"):
                context_data["web_info"] = scraped_data["overview"]
            
            # Step 5: Get LLM analysis
            logger.info(f"Requesting LLM analysis for {company_name}")
            try:
                analysis = await self.api_manager.get_llm_analysis(company_name, context_data)
            except Exception as llm_error:
                logger.error(f"LLM analysis failed: {llm_error}")
                
                # Graceful degradation - use rule-based analysis
                logger.info("Falling back to rule-based analysis")
                analysis = self._generate_fallback_analysis(
                    company_name,
                    context_data,
                    market_data,
                    category
                )
            
            # Step 6: Build final response
            result = {
                "success": True,
                "company": company_name,
                "category": category,
                "analysis": {
                    "overview": analysis.get("overview", ""),
                    "competitors": analysis.get("competitors", []),
                    "watchouts": analysis.get("watchouts", []),
                    "outreach": analysis.get("outreach", "")
                },
                "market_data": market_data,
                "recent_news": context_data.get("news", [])[:5],
                "data_sources": {
                    "llm": "groq",
                    "news": "newsapi" if context_data.get("news") else "gnews",
                    "web": scraped_data.get("source", "none"),
                    "market": "yfinance" if market_data else "none"
                },
                "timestamp": datetime.utcnow().isoformat(),
                "cache_ttl": 3600  # 1 hour
            }
            
            # Cache for 1 hour
            cache.set(cache_key, result, ttl=3600)
            
            logger.info(f"Successfully analyzed {company_name}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing {company_name}: {e}", exc_info=True)
            
            # Return partial data if available
            return {
                "success": False,
                "error": str(e),
                "company": company_name,
                "message": "Analysis failed - check API keys and try again",
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def _detect_category(self, company_name: str) -> str:
        """Detect company category using LLM"""
        try:
            if self.api_manager.groq_client:
                response = await asyncio.to_thread(
                    self.api_manager.groq_client.chat.completions.create,
                    model=self.settings.GROQ_MODEL,
                    messages=[
                        {
                            "role": "user",
                            "content": (
                                f"What industry category does '{company_name}' belong to? "
                                "Choose ONE: technology, automotive, finance, healthcare, retail, "
                                "energy, telecommunications, aerospace, manufacturing, media, "
                                "real_estate, consumer_goods, pharmaceuticals, food_beverage, "
                                "transportation. Reply with just the category name."
                            )
                        }
                    ],
                    temperature=0.3,
                    max_tokens=20
                )
                category = response.choices[0].message.content.strip().lower()
                return category if category else "technology"
        except Exception as e:
            logger.warning(f"Category detection failed: {e}")

        return "technology"  # Default fallback
    
    async def _get_market_data(self, company_name: str) -> Optional[Dict[str, Any]]:
        """Get market data from yfinance"""
        try:
            # Find stock symbol
            symbol = self._find_stock_symbol(company_name)
            if not symbol:
                logger.info(f"No stock symbol found for {company_name}")
                return None
            
            # Get data
            ticker = yf.Ticker(symbol)
            info = ticker.info
            hist = ticker.history(period="1d")
            
            if hist.empty:
                return None
            
            current_price = float(hist['Close'].iloc[-1])
            
            return {
                "symbol": symbol,
                "price": current_price,
                "market_cap": info.get('marketCap', 0),
                "pe_ratio": info.get('trailingPE'),
                "revenue": info.get('totalRevenue', 0),
                "employees": info.get('fullTimeEmployees', 0),
                "currency": info.get('currency', 'USD'),
                "industry": info.get('industry', ''),
                "sector": info.get('sector', '')
            }
            
        except Exception as e:
            logger.warning(f"Market data error for {company_name}: {e}")
            return None
    
    def _find_stock_symbol(self, company_name: str) -> Optional[str]:
        """Find stock symbol for company"""
        # Common mappings
        symbol_map = {
            "apple": "AAPL", "microsoft": "MSFT", "google": "GOOGL",
            "alphabet": "GOOGL", "amazon": "AMZN", "tesla": "TSLA",
            "meta": "META", "facebook": "META", "nvidia": "NVDA",
            "netflix": "NFLX", "adobe": "ADBE", "salesforce": "CRM",
            "oracle": "ORCL", "intel": "INTC", "cisco": "CSCO",
            "ibm": "IBM", "walmart": "WMT", "jpmorgan": "JPM",
            "visa": "V", "mastercard": "MA", "johnson": "JNJ",
            "procter": "PG", "coca cola": "KO", "pepsi": "PEP",
            "disney": "DIS", "nike": "NKE", "mcdonald": "MCD",
            "boeing": "BA", "ford": "F", "general motors": "GM",
            "exxon": "XOM", "chevron": "CVX", "stripe": None,
            "spacex": None, "openai": None
        }
        
        company_lower = company_name.lower()
        for key, symbol in symbol_map.items():
            if key in company_lower:
                return symbol
        
        # Try as-is
        try:
            ticker = yf.Ticker(company_name.upper())
            info = ticker.info
            if info and info.get('symbol'):
                return info['symbol']
        except:
            pass
        
        return None
    
    def _get_mock_analysis(self, company_name: str) -> Dict[str, Any]:
        """Return mock data for testing"""
        return {
            "success": True,
            "company": company_name,
            "category": "technology",
            "analysis": {
                "overview": f"{company_name} is a leading technology company operating in multiple markets. [MOCK DATA] This is placeholder data for testing. Configure API keys and set USE_MOCK_DATA=false to get real analysis.",
                "competitors": [
                    {"name": "Competitor A", "reason": "Direct competitor in same market segment"},
                    {"name": "Competitor B", "reason": "Competing on price and features"},
                    {"name": "Competitor C", "reason": "Alternative solution provider"}
                ],
                "watchouts": [
                    "Market saturation in key segments",
                    "Regulatory changes pending",
                    "New entrants disrupting pricing"
                ],
                "outreach": f"Hi [Name],\n\nI noticed {company_name} is expanding in [market]. We help companies like yours [value prop].\n\nWould you be open to a brief call?\n\nBest,\n[Your Name]"
            },
            "market_data": {
                "symbol": "MOCK",
                "price": 150.00,
                "market_cap": 1000000000,
                "pe_ratio": 25.5,
                "employees": 10000
            },
            "recent_news": [
                {
                    "title": f"{company_name} announces new product line",
                    "date": "2024-01-15",
                    "source": "Mock News"
                }
            ],
            "data_sources": {
                "llm": "mock",
                "news": "mock",
                "web": "mock",
                "market": "mock"
            },
            "timestamp": datetime.utcnow().isoformat(),
            "mock_mode": True
        }
    
    def _generate_fallback_analysis(
        self,
        company_name: str,
        context_data: Dict[str, Any],
        market_data: Optional[Dict[str, Any]],
        category: str
    ) -> Dict[str, Any]:
        """
        Generate rule-based analysis when LLM is unavailable
        Uses scraped data to create a basic analysis
        """
        # Build overview from available data
        overview_parts = [f"{company_name} is a company in the {category} sector."]
        
        if market_data:
            if market_data.get("market_cap"):
                market_cap_b = market_data["market_cap"] / 1e9
                overview_parts.append(f"The company has a market capitalization of ${market_cap_b:.1f}B.")
            
            if market_data.get("employees"):
                overview_parts.append(f"It employs approximately {market_data['employees']:,} people.")
            
            if market_data.get("industry"):
                overview_parts.append(f"Operating in the {market_data['industry']} industry.")
        
        # Add news context
        news = context_data.get("news", [])
        if news:
            overview_parts.append(f"Recent news coverage includes {len(news)} articles in the past 30 days.")
        
        # Add web info
        web_info = context_data.get("web_info", "")
        if web_info:
            # Take first 200 chars of web info
            overview_parts.append(web_info[:200] + "...")
        
        overview_parts.append("\n\n⚠️ Note: This is a rule-based analysis. Configure LLM API keys (OPENAI_API_KEY or GROQ_API_KEY) for AI-powered insights.")
        
        # Extract competitors from raw data
        competitors_raw = context_data.get("competitors_raw", [])
        competitors = [
            {"name": comp, "reason": f"Identified as competitor in {category} sector"}
            for comp in competitors_raw[:5]
        ]
        
        if not competitors:
            competitors = [
                {"name": "Competitor data unavailable", "reason": "Configure SERPAPI_KEY or SERPER_KEY for competitor discovery"}
            ]
        
        # Generate basic watchouts
        watchouts = [
            f"Market dynamics in {category} sector",
            "Competitive pressure from established players",
            "Technology and innovation trends",
            "Regulatory environment changes",
            "Economic conditions affecting the industry"
        ]
        
        # Generate basic outreach
        outreach = f"""Hi [Name],

I've been researching {company_name} and noticed your work in the {category} space.

{f"I saw your recent news about {news[0]['title'][:50]}..." if news else "Your company's growth trajectory is impressive."}

I'd love to discuss how we can help [specific value proposition for {category} companies].

Would you be open to a brief 15-minute call next week?

Best regards,
[Your Name]

---
⚠️ This is a template. Configure LLM API keys for personalized outreach."""
        
        return {
            "overview": " ".join(overview_parts),
            "competitors": competitors,
            "watchouts": watchouts,
            "outreach": outreach,
            "fallback_mode": True
        }


# Singleton instance
_service = None

def get_analysis_service() -> CompanyAnalysisService:
    """Get or create analysis service instance"""
    global _service
    if _service is None:
        _service = CompanyAnalysisService()
    return _service
