# Real-Time Company Comparison Setup Guide

## Overview

The Company Comparison feature now uses **real-time data** from multiple APIs instead of mock data. This provides:

- ✅ **Real company analysis** using GPT-4 or Groq LLM
- ✅ **Live competitor discovery** via SerpAPI web search
- ✅ **Recent news** from NewsAPI or GNews
- ✅ **Market data** from yfinance
- ✅ **Web scraping fallback** for Wikipedia and public sources
- ✅ **1-hour caching** to reduce API costs
- ✅ **Mock mode** for testing without API keys

---

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

New dependencies added:
- `openai` - OpenAI GPT-4 API client
- `groq` - Groq LLM API client (fallback)
- `beautifulsoup4` - Web scraping
- `lxml` - HTML parsing
- `tenacity` - Retry logic with exponential backoff

### 2. Configure API Keys

Copy the example environment file:

```bash
cp _env.example backend/.env
```

Edit `backend/.env` and add your API keys:

```bash
# REQUIRED: At least one LLM provider
OPENAI_API_KEY=sk-...                    # Preferred (GPT-4)
GROQ_API_KEY=gsk_...                     # Fallback (free)

# RECOMMENDED: Data sources
SERPAPI_KEY=your_key                     # Web search
NEWSAPI_KEY=your_key                     # Company news

# OPTIONAL: Additional data
ALPHA_VANTAGE_KEY=your_key              # Market data

# IMPORTANT: Set to false for real data
USE_MOCK_DATA=false
```

### 3. Start Redis (for caching)

```bash
# macOS
brew install redis
brew services start redis

# Linux
sudo apt-get install redis-server
sudo systemctl start redis

# Docker
docker run -d -p 6379:6379 redis:alpine
```

### 4. Start the Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 5. Test the Endpoint

```bash
# Test with real data
curl http://localhost:8000/api/v1/comparison/analyze/Tesla

# Force refresh (skip cache)
curl http://localhost:8000/api/v1/comparison/analyze/Tesla?force_refresh=true
```

---

## API Keys Setup

### OpenAI (Recommended)

**Why:** Best quality analysis with GPT-4

1. Go to https://platform.openai.com/api-keys
2. Create new API key
3. Add to `.env`: `OPENAI_API_KEY=sk-...`
4. Set model: `OPENAI_MODEL=gpt-4-turbo-preview` (or `gpt-3.5-turbo` for lower cost)

**Cost:** ~$0.01-0.03 per company analysis

### Groq (Fallback)

**Why:** Fast, free LLM inference (automatic fallback if OpenAI fails)

1. Go to https://console.groq.com
2. Create account and get API key
3. Add to `.env`: `GROQ_API_KEY=gsk_...`

**Cost:** Free (rate limited)

### SerpAPI / Serper (Recommended)

**Why:** Web search for competitor discovery and company info

1. Go to https://serper.dev (easier) or https://serpapi.com
2. Sign up and get API key
3. Add to `.env`: `SERPER_KEY=your_key` or `SERPAPI_KEY=your_key`

**Cost:** $50/month for 5,000 searches (Serper) or pay-as-you-go (SerpAPI)

### NewsAPI (Recommended)

**Why:** Recent company news and developments

1. Go to https://newsapi.org
2. Sign up for free tier (100 requests/day)
3. Add to `.env`: `NEWSAPI_KEY=your_key`

**Cost:** Free tier available, $449/month for production

**Fallback:** If not configured, uses GNews (free, no key required)

---

## Architecture

### Data Flow

```
User Request → Cache Check → Real-Time Analysis
                    ↓
            ┌───────┴────────┐
            │                │
         Cache Hit      Cache Miss
            │                │
            ↓                ↓
      Return Cached    Gather Data (parallel):
                       - Market Data (yfinance)
                       - News (NewsAPI/GNews)
                       - Web Search (SerpAPI)
                       - Scraping (Wikipedia)
                            ↓
                       LLM Analysis
                       (OpenAI → Groq)
                            ↓
                       Cache Result (1hr)
                            ↓
                       Return Response
```

### New Modules

1. **`backend/app/core/api_clients.py`**
   - `OpenAIClient` - GPT-4 analysis
   - `GroqClient` - Fallback LLM
   - `SerpAPIClient` - Web search
   - `NewsAPIClient` - Company news
   - `APIClientManager` - Orchestrates all clients with fallback logic

2. **`backend/app/core/web_scraper.py`**
   - `WebScraper` - Scrapes Wikipedia, Google, Crunchbase
   - Respects robots.txt
   - Fallback when APIs unavailable

3. **`backend/app/services/company_analysis_service.py`**
   - `CompanyAnalysisService` - Main orchestration service
   - Handles mock mode, caching, error handling
   - Coordinates parallel API calls

4. **Updated `backend/app/api/v1/comparison.py`**
   - New endpoint using real-time service
   - Returns 503 (Service Unavailable) instead of 500 on API failures
   - Clear error messages for missing API keys

---

## Response Format

### Success Response

```json
{
  "success": true,
  "company": "Tesla",
  "category": "automotive",
  "analysis": {
    "overview": "Tesla, Inc. is an American electric vehicle and clean energy company...",
    "competitors": [
      {
        "name": "Ford",
        "reason": "Traditional automaker pivoting to EVs with F-150 Lightning"
      },
      {
        "name": "Rivian",
        "reason": "Pure-play EV startup targeting premium truck market"
      }
    ],
    "watchouts": [
      "Increasing competition from legacy automakers entering EV market",
      "Supply chain constraints for battery materials",
      "Regulatory changes in key markets (China, EU)"
    ],
    "outreach": "Hi [Name],\n\nI noticed Tesla is expanding its Supercharger network..."
  },
  "market_data": {
    "symbol": "TSLA",
    "price": 242.50,
    "market_cap": 770000000000,
    "pe_ratio": 65.3,
    "employees": 127855
  },
  "recent_news": [
    {
      "title": "Tesla announces new Gigafactory in Mexico",
      "date": "2024-01-15",
      "source": "Reuters",
      "url": "https://..."
    }
  ],
  "data_sources": {
    "llm": "openai",
    "news": "newsapi",
    "web": "wikipedia",
    "market": "yfinance"
  },
  "timestamp": "2024-01-20T10:30:00Z",
  "cache_ttl": 3600
}
```

### Error Response (503 Service Unavailable)

```json
{
  "detail": {
    "error": "No LLM API keys configured",
    "message": "Please check API keys configuration",
    "company": "Tesla",
    "timestamp": "2024-01-20T10:30:00Z"
  }
}
```

---

## Mock Mode

For testing without API keys:

```bash
# In backend/.env
USE_MOCK_DATA=true
```

Returns placeholder data with clear `[MOCK DATA]` indicators.

---

## Performance & Caching

### Cache Strategy

- **TTL:** 1 hour (3600 seconds)
- **Key format:** `company_analysis_v2_{company_name}`
- **Storage:** Redis (in-memory)
- **Bypass:** Use `?force_refresh=true` query parameter

### API Call Optimization

- **Parallel execution:** All API calls run concurrently using `asyncio.gather()`
- **Retry logic:** 2 retries with exponential backoff (2s, 4s, 8s)
- **Timeouts:** 10-60 seconds depending on endpoint
- **Fallbacks:** OpenAI → Groq, NewsAPI → GNews, SerpAPI → Web scraping

### Cost Optimization

**Per company analysis (cached for 1 hour):**

| Service | Cost | Fallback |
|---------|------|----------|
| OpenAI GPT-4 | $0.01-0.03 | Groq (free) |
| SerpAPI | $0.01 | Web scraping (free) |
| NewsAPI | Free tier | GNews (free) |
| yfinance | Free | None |

**Total:** ~$0.02-0.04 per unique company per hour

---

## Error Handling

### Missing API Keys

```python
# Logs warning, uses fallback or returns clear error
logger.warning("OpenAI API key not found - will use Groq fallback")
```

### API Failures

```python
# Retries 2x with exponential backoff
@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=2, max=10))
async def analyze_company(...):
    ...
```

### Service Unavailable

Returns HTTP 503 (not 500) with actionable error message:

```json
{
  "error": "All LLM providers failed",
  "message": "Analysis service temporarily unavailable. Please check API keys and try again."
}
```

---

## Testing

### Test with Real Data

```bash
# Test Tesla
curl http://localhost:8000/api/v1/comparison/analyze/Tesla | jq

# Test with force refresh
curl "http://localhost:8000/api/v1/comparison/analyze/Tesla?force_refresh=true" | jq

# Test private company (no stock data)
curl http://localhost:8000/api/v1/comparison/analyze/Stripe | jq
```

### Test Mock Mode

```bash
# Set in .env
USE_MOCK_DATA=true

# Restart server
uvicorn app.main:app --reload

# Test
curl http://localhost:8000/api/v1/comparison/analyze/AnyCompany | jq
```

### Test Error Handling

```bash
# Remove all API keys from .env
OPENAI_API_KEY=
GROQ_API_KEY=

# Should return 503 with clear error
curl http://localhost:8000/api/v1/comparison/analyze/Tesla
```

---

## Troubleshooting

### "No LLM API keys configured"

**Solution:** Add at least one of:
- `OPENAI_API_KEY=sk-...`
- `GROQ_API_KEY=gsk_...`

### "Redis connection failed"

**Solution:** Start Redis:
```bash
brew services start redis  # macOS
sudo systemctl start redis # Linux
```

### "Rate limit exceeded"

**Solution:** 
- Wait for rate limit reset
- Use cache (don't use `force_refresh=true`)
- Upgrade API plan

### "Analysis service temporarily unavailable"

**Solution:**
1. Check API keys are valid
2. Check internet connection
3. Check API service status
4. Review logs for specific error

### Slow responses

**Solution:**
1. Ensure Redis is running (caching)
2. Use `gpt-3.5-turbo` instead of `gpt-4` (faster, cheaper)
3. Reduce `max_articles` in news fetching
4. Check network latency

---

## Production Checklist

- [ ] All API keys configured in production `.env`
- [ ] Redis running and accessible
- [ ] `USE_MOCK_DATA=false` in production
- [ ] Rate limits configured for API providers
- [ ] Monitoring/alerting for API failures
- [ ] Cost tracking for OpenAI/SerpAPI usage
- [ ] Cache warming for popular companies
- [ ] CORS origins configured correctly
- [ ] Secrets stored securely (not in code)

---

## API Key Security

**Never commit API keys to git!**

```bash
# Ensure .env is in .gitignore
echo "backend/.env" >> .gitignore
echo ".env" >> .gitignore

# Check for leaked keys
git log --all --full-history --source -- '*/.env'
```

**Use environment variables in production:**

```bash
# Heroku
heroku config:set OPENAI_API_KEY=sk-...

# AWS
aws ssm put-parameter --name /app/openai-key --value sk-... --type SecureString

# Docker
docker run -e OPENAI_API_KEY=sk-... myapp
```

---

## Support

For issues or questions:

1. Check logs: `tail -f backend/logs/app.log`
2. Enable debug logging: `LOG_LEVEL=DEBUG` in `.env`
3. Test individual components:
   - `python -m backend.app.core.api_clients`
   - `python -m backend.app.core.web_scraper`
4. Review API provider status pages

---

## Next Steps

1. **Frontend Integration:** Update frontend to display new fields (watchouts, outreach)
2. **Batch Analysis:** Add endpoint for analyzing multiple companies
3. **Export:** Add PDF/CSV export for analysis reports
4. **Webhooks:** Notify when new company news detected
5. **Analytics:** Track most-analyzed companies, cache hit rates

---

**Last Updated:** January 2024  
**Version:** 2.0.0
