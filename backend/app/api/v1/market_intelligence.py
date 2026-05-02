"""
Market Intelligence API Endpoint
Uses the same real-time Groq + web-scraping pipeline as the Comparison endpoint.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from datetime import datetime

from ...core.api_clients import get_api_manager

router = APIRouter()

# ============================================================================
# MODELS
# ============================================================================

class MarketIntelligenceInput(BaseModel):
    company_name: str
    category: str


class CompetitorInfo(BaseModel):
    name: str
    reason: str


class MarketIntelligenceReport(BaseModel):
    company_name: str
    category: str
    overview: str
    competitors: List[CompetitorInfo]
    watchouts: List[str]
    outreach: str


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/market-intelligence", response_model=MarketIntelligenceReport)
async def generate_market_intelligence(request: MarketIntelligenceInput):
    """
    Generate a real-time market intelligence report powered by Groq LLM.

    Steps:
      1. Scrape Wikipedia, NewsAPI, and Serper in parallel via gather_context_data()
      2. Send enriched context to Groq via get_llm_analysis()
      3. Return structured report (overview, competitors, watchouts, outreach)

    Raises 503 if the LLM call fails – never falls back to mock/demo data.
    """
    company_name = request.company_name.strip()
    category = request.category.strip()

    if not company_name or not category:
        raise HTTPException(status_code=400, detail="company_name and category are required")

    api_manager = get_api_manager()

    try:
        # Step 1: gather real-time context (Wikipedia + news + web search)
        context_data = await api_manager.gather_context_data(company_name, category)
    except Exception as e:
        # Context gathering is best-effort; continue with empty context
        print(f"[market-intelligence] Context gathering failed for {company_name}: {e}")
        context_data = {"wikipedia": "", "news": [], "search": []}

    try:
        # Step 2: LLM analysis via Groq
        analysis = await api_manager.get_llm_analysis(company_name, context_data)
    except Exception as e:
        print(f"[market-intelligence] LLM analysis failed for {company_name}: {e}")
        raise HTTPException(
            status_code=503,
            detail={
                "error": str(e),
                "message": "LLM analysis failed. Check GROQ_API_KEY and try again.",
                "company": company_name,
                "timestamp": datetime.utcnow().isoformat(),
            }
        )

    # Step 3: normalise and return
    raw_competitors = analysis.get("competitors", [])
    competitors = []
    for comp in raw_competitors:
        if isinstance(comp, dict):
            competitors.append(CompetitorInfo(
                name=comp.get("name", "Unknown"),
                reason=comp.get("reason", ""),
            ))

    raw_watchouts = analysis.get("watchouts", [])
    watchouts = []
    for w in raw_watchouts:
        if isinstance(w, str):
            watchouts.append(w)
        elif isinstance(w, dict):
            watchouts.append(w.get("description", str(w)))

    return MarketIntelligenceReport(
        company_name=company_name,
        category=category,
        overview=analysis.get("overview", ""),
        competitors=competitors,
        watchouts=watchouts,
        outreach=analysis.get("outreach", ""),
    )


@router.get("/market-intelligence/health")
async def health_check():
    """Health check for market intelligence service"""
    from ...core.config import settings
    return {
        "status": "healthy",
        "service": "Market Intelligence",
        "groq_available": bool(settings.GROQ_API_KEY),
        "mock_mode": settings.USE_MOCK_DATA,
    }
