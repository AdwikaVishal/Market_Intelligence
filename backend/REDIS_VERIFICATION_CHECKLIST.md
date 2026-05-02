# Redis LLM Cache - Verification Checklist ✅

## Pre-Deployment Checklist

### 1. Redis Setup ✅
- [ ] Redis server is running
  ```bash
  redis-cli ping  # Should return: PONG
  ```
- [ ] Redis is accessible on configured port (default: 6379)
  ```bash
  netstat -an | grep 6379
  ```

### 2. Environment Configuration ✅
- [ ] `REDIS_HOST` is set in `.env` (default: localhost)
- [ ] `REDIS_PORT` is set in `.env` (default: 6379)
- [ ] `FEATURE_CACHE_LLM=true` is set in `.env`
- [ ] `GROQ_API_KEY` is configured for LLM calls

### 3. Code Integration ✅
- [ ] `app/core/llm_cache.py` exists and imports successfully
- [ ] `app/intelligence/llm_client.py` exists and imports successfully
- [ ] `app/api/v1/cache_stats.py` exists and is registered
- [ ] `app/main.py` includes cache_stats router

### 4. Module Imports ✅
Test all imports work:
```bash
python -c "from app.core.llm_cache import llm_cache; print('✅ llm_cache')"
python -c "from app.intelligence.llm_client import get_llm; print('✅ llm_client')"
python -c "from app.api.v1 import cache_stats; print('✅ cache_stats')"
```

### 5. Cache Functionality ✅
- [ ] Cache manager initializes correctly
- [ ] Redis connection is established
- [ ] Cache keys are generated deterministically
- [ ] Cache set/get operations work
- [ ] TTLs are configured correctly

### 6. API Endpoints ✅
Verify endpoints are registered:
- [ ] `GET /api/v1/cache/stats` - Cache statistics
- [ ] `POST /api/v1/cache/clear` - Clear cache
- [ ] `POST /api/v1/cache/llm/invalidate/{type}` - Invalidate cache
- [ ] `GET /api/v1/cache/health` - Health check

### 7. Test Suite ✅
Run the comprehensive test suite:
```bash
cd backend
python test_llm_cache.py
```

Expected: All 7 tests pass
- [ ] Redis Connection
- [ ] Cache Key Generation
- [ ] Basic Caching
- [ ] LLM Client Caching
- [ ] Cache Statistics
- [ ] Intelligence Module Caching
- [ ] Cache Invalidation

### 8. Documentation ✅
- [ ] `LLM_CACHE_INTEGRATION.md` - Complete technical docs
- [ ] `REDIS_LLM_QUICK_START.md` - Quick setup guide
- [ ] `REDIS_INTEGRATION_SUMMARY.md` - Implementation summary
- [ ] `REDIS_VERIFICATION_CHECKLIST.md` - This checklist
- [ ] `README.md` updated with Redis information

## Runtime Verification

### Start the Backend
```bash
cd backend
uvicorn app.main:app --reload
```

### Check Startup Logs
Look for these messages:
```
✅ Redis cache enabled
REDIS_HOST: localhost
REDIS_PORT: 6379
FEATURE_CACHE_LLM: true
```

### Test API Endpoints

#### 1. Health Check
```bash
curl http://localhost:8000/api/v1/cache/health
```
Expected:
```json
{
  "status": "healthy",
  "redis": {
    "enabled": true,
    "connected": true,
    "error": null
  },
  "llm_cache": {
    "enabled": true
  }
}
```

#### 2. Cache Statistics
```bash
curl http://localhost:8000/api/v1/cache/stats
```
Expected:
```json
{
  "status": "success",
  "general_cache": {
    "enabled": true,
    "total_keys": 0
  },
  "llm_cache": {
    "enabled": true,
    "hits": 0,
    "misses": 0,
    "total_requests": 0,
    "hit_rate": "0.00%"
  }
}
```

#### 3. Make an LLM Call
```bash
curl -X POST http://localhost:8000/api/v1/intelligence/generate \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Stripe", "category": "fintech"}'
```

#### 4. Check Cache Stats Again
```bash
curl http://localhost:8000/api/v1/cache/stats
```
Should show increased requests and cache activity.

### Monitor Redis

#### Watch Keys Being Created
```bash
# Terminal 1: Monitor Redis
redis-cli MONITOR

# Terminal 2: Make API calls
curl -X POST http://localhost:8000/api/v1/intelligence/generate \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Stripe", "category": "fintech"}'
```

#### Check Cache Keys
```bash
# List all LLM cache keys
redis-cli KEYS "llm:*"

# Count total keys
redis-cli DBSIZE

# Get info about a specific key
redis-cli TTL "llm:company_profile:abc123..."
```

## Performance Verification

### Test Cache Hit Performance

#### First Request (Cache Miss)
```bash
time curl -X POST http://localhost:8000/api/v1/intelligence/generate \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Stripe", "category": "fintech"}'
```
Expected: 1-3 seconds (LLM API call)

#### Second Request (Cache Hit)
```bash
time curl -X POST http://localhost:8000/api/v1/intelligence/generate \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Stripe", "category": "fintech"}'
```
Expected: <100ms (Redis lookup)

### Verify Speedup
Cache hit should be 10-100x faster than cache miss.

## Troubleshooting Checklist

### Redis Not Connecting
- [ ] Check Redis is running: `redis-cli ping`
- [ ] Check port is open: `netstat -an | grep 6379`
- [ ] Check Docker container: `docker ps | grep redis`
- [ ] Check environment variables: `echo $REDIS_HOST`

### Cache Not Working
- [ ] Verify `FEATURE_CACHE_LLM=true` in `.env`
- [ ] Check Redis connection in Python:
  ```python
  import redis
  r = redis.Redis(host='localhost', port=6379)
  print(r.ping())  # Should print True
  ```
- [ ] Check logs for cache-related messages
- [ ] Verify cache is enabled:
  ```python
  from app.core.llm_cache import llm_cache
  print(llm_cache.enabled)  # Should be True
  ```

### Low Hit Rate
- [ ] Check if prompts are consistent
- [ ] Verify TTLs are appropriate
- [ ] Monitor cache invalidation frequency
- [ ] Check for prompt variations

### API Errors
- [ ] Check FastAPI logs for errors
- [ ] Verify all routes are registered
- [ ] Test endpoints individually
- [ ] Check CORS configuration

## Production Readiness

### Before Going Live
- [ ] Redis is running in production environment
- [ ] Environment variables are configured
- [ ] Test suite passes in production environment
- [ ] Monitoring is set up for cache hit rates
- [ ] Alerts configured for Redis downtime
- [ ] Backup strategy for Redis data (if needed)
- [ ] Cache invalidation strategy documented

### Monitoring in Production
- [ ] Track cache hit rate (target: >70%)
- [ ] Monitor Redis memory usage
- [ ] Track API response times
- [ ] Monitor LLM API costs
- [ ] Set up alerts for cache failures

### Performance Targets
- [ ] Cache hit rate: >70%
- [ ] Cached response time: <10ms
- [ ] Cost reduction: >80%
- [ ] Redis uptime: >99.9%

## Success Criteria ✅

All of the following should be true:

1. ✅ Redis is running and accessible
2. ✅ All modules import without errors
3. ✅ Test suite passes (7/7 tests)
4. ✅ API endpoints respond correctly
5. ✅ Cache keys are created in Redis
6. ✅ Cache hits are faster than cache misses
7. ✅ Statistics are tracked correctly
8. ✅ Documentation is complete

## Sign-Off

- [ ] Development: Tested locally
- [ ] Staging: Tested in staging environment
- [ ] Production: Ready for deployment

---

**Date:** _____________
**Verified By:** _____________
**Notes:** _____________
