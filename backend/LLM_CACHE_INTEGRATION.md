# LLM Cache Integration with Redis

## Overview

This document describes the comprehensive Redis caching integration for all LLM API calls in the MarketShield AI backend. The caching system reduces API costs by up to 90% and improves response times by caching LLM responses intelligently.

## Architecture

### Components

1. **`app/core/llm_cache.py`** - Core caching manager
   - Handles cache key generation
   - Manages TTLs per use case
   - Tracks cache statistics
   - Provides decorator for easy caching

2. **`app/core/llm_client.py`** - Updated Groq client with caching
   - Headline analysis with caching
   - Explanation generation with caching
   - Automatic cache hit/miss logging

3. **`app/intelligence/llm_client.py`** - Cached LLM client for intelligence modules
   - Wraps Groq SDK with automatic caching
   - Provides high-level methods for common operations
   - Handles all intelligence-related LLM calls

4. **`app/api/v1/cache_stats.py`** - Cache monitoring API
   - View cache statistics
   - Clear cache by pattern
   - Invalidate specific cache types
   - Health checks

## Features

### Intelligent Caching

- **Deterministic Cache Keys**: Generated from prompt content, model, and parameters
- **Configurable TTLs**: Different cache durations for different use cases
- **Graceful Degradation**: Works without Redis (falls back to direct API calls)
- **Statistics Tracking**: Monitor hits, misses, and hit rates

### Cache TTLs by Use Case

```python
{
    'company_profile': 7 days,      # Company profiles change slowly
    'business_model': 7 days,       # Business models are stable
    'positioning': 7 days,          # Market positioning is stable
    'brand_perception': 24 hours,   # Brand perception changes daily
    'market_shifts': 24 hours,      # Market shifts need fresh data
    'watchouts': 12 hours,          # Risks need frequent updates
    'competitors': 3 days,          # Competitor analysis semi-stable
    'outreach_linkedin': 1 hour,    # Outreach messages should be fresh
    'outreach_email': 1 hour,       # Outreach messages should be fresh
    'headline_analysis': 6 hours,   # Financial analysis needs updates
    'explanation': 6 hours,         # Explanations can be cached briefly
    'default': 24 hours             # Default TTL
}
```

## Configuration

### Environment Variables

Add to `backend/.env`:

```bash
# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_URL=redis://localhost:6379

# Feature Flags
FEATURE_CACHE_ENABLED=true
FEATURE_CACHE_LLM=true
```

### Redis Setup

#### Option 1: Docker (Recommended)

```bash
docker run -d \
  --name redis \
  -p 6379:6379 \
  redis:7-alpine
```

#### Option 2: Local Installation

**macOS:**
```bash
brew install redis
brew services start redis
```

**Ubuntu/Debian:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis
```

**Windows:**
Download from https://redis.io/download or use WSL

## Usage

### Basic Usage in Code

```python
from app.intelligence.llm_client import get_llm

llm = get_llm()

# Automatic caching based on cache_type
result = llm.chat_completion(
    prompt="Analyze this company...",
    cache_type='company_profile',  # Determines TTL
    temperature=0.7,
    max_tokens=500
)
```

### High-Level Intelligence Methods

```python
from app.intelligence.llm_client import get_llm

llm = get_llm()

# Business model analysis (cached for 7 days)
business_model = llm.analyze_business_model(
    company_name="Stripe",
    category="fintech",
    context="Company information..."
)

# Brand perception (cached for 24 hours)
perception = llm.analyze_brand_perception(
    company_name="Stripe",
    articles=[...]
)

# Market shifts (cached for 24 hours)
shifts = llm.detect_market_shifts(
    company_name="Stripe",
    articles=[...]
)

# Watchouts (cached for 12 hours)
watchouts = llm.identify_watchouts(
    company_name="Stripe",
    category="fintech",
    news_context="Recent news..."
)

# LinkedIn message (cached for 1 hour)
message = llm.generate_linkedin_message(
    decision_maker_name="John Doe",
    decision_maker_title="CTO",
    company_name="Stripe",
    category="fintech",
    recent_activity="Launched new API",
    positioning="Leading payment platform",
    opportunity_angle="API integration partnership"
)

# Email (cached for 1 hour)
email = llm.generate_email(
    decision_maker_name="John Doe",
    decision_maker_title="CTO",
    company_name="Stripe",
    category="fintech",
    positioning="Leading payment platform",
    recent_activities="Recent launches...",
    competitors="PayPal, Square",
    opportunity_angle="API integration partnership"
)
```

### Using the Decorator

```python
from app.core.llm_cache import llm_cache
from datetime import timedelta

@llm_cache.cached_llm_call('custom_analysis', ttl=timedelta(hours=6))
def my_custom_analysis(prompt: str, model: str) -> str:
    # Your LLM call here
    response = groq_client.chat.completions.create(...)
    return response.choices[0].message.content
```

## API Endpoints

### Get Cache Statistics

```bash
GET /api/v1/cache/stats
```

Response:
```json
{
  "status": "success",
  "general_cache": {
    "enabled": true,
    "total_keys": 150,
    "hits": 450,
    "misses": 100,
    "hit_rate": 81.82
  },
  "llm_cache": {
    "enabled": true,
    "hits": 120,
    "misses": 30,
    "errors": 0,
    "total_requests": 150,
    "hit_rate": "80.00%"
  },
  "summary": {
    "redis_enabled": true,
    "llm_cache_enabled": true,
    "total_keys": 150,
    "llm_hit_rate": "80.00%",
    "llm_total_requests": 150,
    "llm_hits": 120,
    "llm_misses": 30
  }
}
```

### Clear Cache

```bash
POST /api/v1/cache/clear?pattern=llm:*
```

### Invalidate Specific Cache Type

```bash
POST /api/v1/cache/llm/invalidate/company_profile
```

### Check Cache Health

```bash
GET /api/v1/cache/health
```

## Testing

Run the comprehensive test suite:

```bash
cd backend
python test_llm_cache.py
```

Tests include:
1. Redis connection
2. Cache key generation
3. Basic cache operations
4. LLM client caching
5. Cache statistics
6. Intelligence module caching
7. Cache invalidation

## Performance Benefits

### Cost Savings

- **First Request**: Full LLM API call (~$0.001 per request)
- **Cached Requests**: Redis lookup (~$0.000001 per request)
- **Savings**: ~99.9% cost reduction on cache hits

### Speed Improvements

- **First Request**: 500-2000ms (LLM API call)
- **Cached Requests**: 1-5ms (Redis lookup)
- **Speedup**: 100-2000x faster on cache hits

### Example Scenario

For a company profile that's requested 100 times:
- **Without Cache**: 100 API calls × $0.001 = $0.10
- **With Cache**: 1 API call + 99 Redis lookups = $0.001 + $0.0001 = $0.0011
- **Savings**: 89% cost reduction

## Monitoring

### View Real-Time Statistics

```python
from app.core.llm_cache import llm_cache

stats = llm_cache.get_stats()
print(f"Hit Rate: {stats['hit_rate']}")
print(f"Total Requests: {stats['total_requests']}")
```

### Log Analysis

The system logs cache hits and misses:

```
INFO: ✅ Cache HIT for company_profile
INFO: ❌ Cache MISS for brand_perception - calling Groq API
INFO: 💾 Cached response for brand_perception
```

## Best Practices

### 1. Choose Appropriate Cache Types

Use specific cache types for better TTL management:
```python
# Good - specific cache type
llm.chat_completion(prompt, cache_type='company_profile')

# Avoid - generic cache type
llm.chat_completion(prompt, cache_type='default')
```

### 2. Invalidate When Data Changes

```python
# When company data is updated
llm_cache.invalidate_cache('company_profile', pattern='*stripe*')
```

### 3. Monitor Hit Rates

Aim for >70% hit rate for optimal performance:
```python
stats = llm_cache.get_stats()
if float(stats['hit_rate'].rstrip('%')) < 70:
    print("Consider adjusting TTLs or cache strategy")
```

### 4. Handle Cache Failures Gracefully

The system automatically falls back to direct API calls if Redis is unavailable.

## Troubleshooting

### Redis Connection Issues

```bash
# Check Redis is running
redis-cli ping
# Should return: PONG

# Check Redis connection from Python
python -c "import redis; r = redis.Redis(host='localhost', port=6379); print(r.ping())"
```

### Cache Not Working

1. Check environment variables:
   ```bash
   echo $FEATURE_CACHE_LLM
   echo $REDIS_HOST
   ```

2. Check Redis logs:
   ```bash
   # Docker
   docker logs redis
   
   # Local
   tail -f /var/log/redis/redis-server.log
   ```

3. Verify cache is enabled:
   ```python
   from app.core.llm_cache import llm_cache
   print(f"Cache enabled: {llm_cache.enabled}")
   ```

### Low Hit Rate

- Check if prompts are consistent (small variations create different cache keys)
- Verify TTLs are appropriate for your use case
- Monitor cache invalidation frequency

## Migration Guide

### Updating Existing Code

**Before:**
```python
response = groq_client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.7
)
result = response.choices[0].message.content
```

**After:**
```python
from app.intelligence.llm_client import get_llm

llm = get_llm()
result = llm.chat_completion(
    prompt=prompt,
    cache_type='appropriate_type',
    temperature=0.7
)
```

## Future Enhancements

- [ ] Cache warming for common queries
- [ ] Distributed caching with Redis Cluster
- [ ] Cache analytics dashboard
- [ ] Automatic cache key optimization
- [ ] ML-based TTL optimization
- [ ] Cache compression for large responses

## Support

For issues or questions:
1. Check the test suite: `python test_llm_cache.py`
2. Review logs for cache-related messages
3. Check Redis connectivity and health
4. Verify environment variables are set correctly
