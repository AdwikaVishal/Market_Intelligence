from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import analysis, market, intelligence, comparison, market_intelligence, cache_stats
from app.core.config import get_settings
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Load settings (this will also load .env and log configuration)
settings = get_settings()

app = FastAPI(
    title="MarketShield AI Backend",
    version="1.0.0",
    description="Real-time company intelligence and market analysis API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis.router, prefix="/api/v1")
app.include_router(market.router, prefix="/api/v1")
app.include_router(intelligence.router, prefix="/api/v1/intelligence", tags=["intelligence"])
app.include_router(comparison.router, prefix="/api/v1", tags=["comparison"])
app.include_router(market_intelligence.router, prefix="/api/v1", tags=["market-intelligence"])
app.include_router(cache_stats.router, prefix="/api/v1/cache", tags=["cache"])

@app.get("/health")
async def health():
    """Health check endpoint with configuration status"""
    return {
        "status": "healthy",
        "service": "MarketShield Backend",
        "version": "1.0.0",
        "config": {
            "mock_mode": settings.use_mock_data,
            "llm_provider": settings.get_llm_provider(),
            "has_search_api": settings.has_search_key,
            "has_news_api": settings.has_news_key,
            "environment": settings.environment
        }
    }

@app.get("/api/v1/config/status")
async def config_status():
    """Get detailed configuration status"""
    missing_keys = settings.get_missing_keys()
    
    return {
        "configured": len(missing_keys) == 0,
        "llm_provider": settings.get_llm_provider(),
        "api_keys": {
            "openai": bool(settings.openai_api_key),
            "groq": bool(settings.groq_api_key),
            "anthropic": bool(settings.anthropic_api_key),
            "serpapi": bool(settings.serpapi_key),
            "serper": bool(settings.serper_key),
            "newsapi": bool(settings.newsapi_key),
            "gnews": bool(settings.gnews_api_key),
        },
        "missing_keys": missing_keys,
        "mock_mode": settings.use_mock_data,
        "message": "All required keys configured" if not missing_keys else "Some API keys are missing"
    }


