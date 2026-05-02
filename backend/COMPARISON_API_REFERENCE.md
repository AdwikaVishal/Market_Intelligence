# Company Comparison API Reference

## Endpoint

```
GET /api/v1/comparison/analyze/{company_name}
```

Analyzes a company and returns comprehensive intelligence including overview, competitors, market watchouts, and personalized outreach template.

---

## Parameters

### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `company_name` | string | Yes | Name of company to analyze (e.g., "Tesla", "Stripe") |

### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `force_refresh` | boolean | No | false | Skip cache and fetch fresh data |

---

## Request Examples

### Basic Request

```bash
curl http://localhost:8000/api/v1/comparison/analyze/Tesla
```

### Force Refresh (Skip Cache)

```bash
curl "http://localhost:8000/api/v1/comparison/analyze/Tesla?force_refresh=true"
```

### With Authentication (if enabled)

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/api/v1/comparison/analyze/Tesla
```

---

## Response Format

### Success Response (200 OK)

```json
{
  "success": true,
  "company": "Tesla",
  "category": "automotive",
  "analysis": {
    "overview": "Tesla, Inc. is an American electric vehicle and clean energy company founded by Elon Musk in 2003. The company has revolutionized the automotive industry by making electric vehicles mainstream and desirable. Tesla's business model combines direct-to-consumer sales, vertical integration, and continuous software updates. Recent developments include the Cybertruck launch and expansion of the Supercharger network to other EV brands.",
    
    "competitors": [
      {
        "name": "Ford Motor Company",
        "reason": "Traditional automaker aggressively entering EV market with F-150 Lightning and Mustang Mach-E"
      },
      {
        "name": "Rivian",
        "reason": "Pure-play EV startup targeting premium truck and SUV segments with R1T and R1S"
      },
      {
        "name": "BYD",
        "reason": "Chinese EV leader with strong battery technology and growing global presence"
      },
      {
        "name": "General Motors",
        "reason": "Legacy automaker investing heavily in EVs with Ultium platform and multiple brands"
      },
      {
        "name": "Lucid Motors",
        "reason": "Luxury EV manufacturer competing in premium sedan market with superior range"
      }
    ],
    
    "watchouts": [
      "Increasing competition from legacy automakers with established manufacturing and dealer networks",
      "Supply chain constraints for lithium, cobalt, and other critical battery materials",
      "Regulatory changes in key markets including China's EV subsidy reductions and EU emissions standards",
      "Quality control issues and recalls affecting brand reputation",
      "Dependence on CEO Elon Musk and his public persona impacting stock volatility",
      "Autonomous driving technology development lagging behind promised timelines",
      "Price competition intensifying as more affordable EVs enter market"
    ],
    
    "outreach": "Hi [Name],\n\nI noticed Tesla recently opened its Supercharger network to other EV manufacturers and is expanding production capacity with new Gigafactories. As the EV market becomes increasingly competitive, companies like yours need strategic partners who understand the unique challenges of scaling in this space.\n\nWe help automotive companies optimize their supply chain, improve manufacturing efficiency, and navigate regulatory compliance across multiple markets. Our clients have reduced production costs by 15-20% while maintaining quality standards.\n\nWould you be open to a 15-minute call next week to discuss how we can support Tesla's continued growth?\n\nBest regards,\n[Your Name]"
  },
  
  "market_data": {
    "symbol": "TSLA",
    "price": 242.50,
    "market_cap": 770000000000,
    "pe_ratio": 65.3,
    "revenue": 96773000000,
    "employees": 127855,
    "currency": "USD",
    "industry": "Auto Manufacturers",
    "sector": "Consumer Cyclical"
  },
  
  "recent_news": [
    {
      "title": "Tesla announces new Gigafactory in Mexico",
      "date": "2024-01-15",
      "source": "Reuters",
      "url": "https://reuters.com/...",
      "summary": "Tesla plans to invest $5 billion in new manufacturing facility"
    },
    {
      "title": "Cybertruck production ramps up ahead of schedule",
      "date": "2024-01-12",
      "source": "Bloomberg",
      "url": "https://bloomberg.com/...",
      "summary": "Tesla exceeds production targets for new electric pickup truck"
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

### Mock Mode Response

When `USE_MOCK_DATA=true`:

```json
{
  "success": true,
  "company": "Tesla",
  "category": "technology",
  "analysis": {
    "overview": "Tesla is a leading technology company operating in multiple markets. [MOCK DATA] This is placeholder data for testing. Configure API keys and set USE_MOCK_DATA=false to get real analysis.",
    "competitors": [
      {"name": "Competitor A", "reason": "Direct competitor in same market segment"},
      {"name": "Competitor B", "reason": "Competing on price and features"}
    ],
    "watchouts": [
      "Market saturation in key segments",
      "Regulatory changes pending"
    ],
    "outreach": "Hi [Name],\n\nI noticed Tesla is expanding in [market]..."
  },
  "mock_mode": true,
  "timestamp": "2024-01-20T10:30:00Z"
}
```

---

## Response Fields

### Root Level

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether analysis completed successfully |
| `company` | string | Company name analyzed |
| `category` | string | Detected industry category |
| `analysis` | object | Main analysis results |
| `market_data` | object | Stock market data (null for private companies) |
| `recent_news` | array | Recent news articles (up to 5) |
| `data_sources` | object | Which APIs were used |
| `timestamp` | string | ISO 8601 timestamp |
| `cache_ttl` | integer | Cache duration in seconds |
| `mock_mode` | boolean | Present only in mock mode |

### Analysis Object

| Field | Type | Description |
|-------|------|-------------|
| `overview` | string | 2-3 paragraph company summary |
| `competitors` | array | List of competitor objects |
| `watchouts` | array | List of risk/challenge strings |
| `outreach` | string | Personalized cold email template |

### Competitor Object

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Competitor company name |
| `reason` | string | Why they compete (1 sentence) |

### Market Data Object

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | string | Stock ticker symbol |
| `price` | number | Current stock price |
| `market_cap` | number | Market capitalization |
| `pe_ratio` | number | Price-to-earnings ratio |
| `revenue` | number | Annual revenue |
| `employees` | number | Employee count |
| `currency` | string | Currency code (e.g., "USD") |
| `industry` | string | Industry classification |
| `sector` | string | Sector classification |

### News Article Object

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | Article headline |
| `date` | string | Publication date (YYYY-MM-DD) |
| `source` | string | News source name |
| `url` | string | Article URL |
| `summary` | string | Article summary/description |

---

## Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Analysis completed successfully |
| 400 | Bad Request | Invalid company name or parameters |
| 503 | Service Unavailable | API keys missing or all providers failed |
| 500 | Internal Server Error | Unexpected server error |

---

## Rate Limiting

### Cache-Based Rate Limiting

- **Default:** Results cached for 1 hour
- **Bypass:** Use `?force_refresh=true` (not recommended for production)
- **Cost:** ~$0.02-0.04 per unique company analysis

### API Provider Limits

| Provider | Free Tier | Paid Tier |
|----------|-----------|-----------|
| OpenAI | N/A | Pay per token |
| Groq | 30 req/min | Higher limits |
| NewsAPI | 100 req/day | 1000+ req/day |
| SerpAPI | N/A | 5000 searches/month |

---

## Data Freshness

| Data Type | Update Frequency | Source |
|-----------|------------------|--------|
| Company overview | 1 hour (cached) | LLM analysis |
| Competitors | 1 hour (cached) | Web search |
| Market data | Real-time | yfinance |
| News | Real-time | NewsAPI/GNews |
| Watchouts | 1 hour (cached) | LLM analysis |

---

## Integration Examples

### Python

```python
import requests

response = requests.get(
    "http://localhost:8000/api/v1/comparison/analyze/Tesla"
)

if response.status_code == 200:
    data = response.json()
    print(f"Overview: {data['analysis']['overview']}")
    print(f"Competitors: {len(data['analysis']['competitors'])}")
else:
    print(f"Error: {response.json()}")
```

### JavaScript

```javascript
fetch('http://localhost:8000/api/v1/comparison/analyze/Tesla')
  .then(response => response.json())
  .then(data => {
    console.log('Overview:', data.analysis.overview);
    console.log('Competitors:', data.analysis.competitors);
  })
  .catch(error => console.error('Error:', error));
```

### cURL with jq

```bash
curl -s http://localhost:8000/api/v1/comparison/analyze/Tesla | \
  jq '.analysis.competitors[] | "\(.name): \(.reason)"'
```

---

## Best Practices

### 1. Use Caching

```bash
# Good: Use cached data
curl http://localhost:8000/api/v1/comparison/analyze/Tesla

# Avoid: Forcing refresh on every request
curl "http://localhost:8000/api/v1/comparison/analyze/Tesla?force_refresh=true"
```

### 2. Handle Errors Gracefully

```python
try:
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    data = response.json()
except requests.exceptions.Timeout:
    print("Request timed out - try again")
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 503:
        print("Service unavailable - check API keys")
    else:
        print(f"HTTP error: {e}")
```

### 3. Validate Company Names

```python
# Clean company name before sending
company_name = user_input.strip().title()
if len(company_name) < 2:
    raise ValueError("Company name too short")
```

### 4. Monitor API Costs

```python
# Track API usage
if data.get('data_sources', {}).get('llm') == 'openai':
    log_api_usage('openai', company_name)
```

---

## Troubleshooting

### Empty or Generic Analysis

**Cause:** No API keys configured or all providers failed

**Solution:** 
1. Check `.env` file has valid API keys
2. Verify API keys are not expired
3. Check API provider status pages

### Missing Market Data

**Cause:** Company is private or stock symbol not found

**Solution:** This is expected for private companies (Stripe, SpaceX, etc.)

### Slow Response Times

**Cause:** Multiple API calls, LLM processing

**Solution:**
1. Ensure Redis is running (caching)
2. Use `gpt-3.5-turbo` instead of `gpt-4`
3. Reduce news article count
4. Check network latency

### 503 Service Unavailable

**Cause:** Missing API keys or all providers failed

**Solution:**
1. Add at least one LLM key (OpenAI or Groq)
2. Check API key validity
3. Review server logs for specific errors

---

## Changelog

### Version 2.0.0 (January 2024)
- ✅ Real-time data from OpenAI, SerpAPI, NewsAPI
- ✅ Web scraping fallback for Wikipedia
- ✅ 1-hour caching with Redis
- ✅ Mock mode for testing
- ✅ Retry logic with exponential backoff
- ✅ 503 errors instead of 500 for service issues
- ✅ Parallel API calls for performance

### Version 1.0.0 (December 2023)
- Mock data only
- Basic competitor discovery
- Simple company profiles

---

## Support

For issues or questions:

- **Documentation:** See `REAL_TIME_COMPARISON_SETUP.md`
- **Test Script:** Run `python test_real_time_comparison.py`
- **Logs:** Check `backend/logs/app.log`
- **Debug Mode:** Set `LOG_LEVEL=DEBUG` in `.env`
