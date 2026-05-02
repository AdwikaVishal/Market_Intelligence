# Redis LLM Cache - Quick Start Guide

## 🚀 Setup (5 minutes)

### 1. Start Redis

```bash
# Using Docker (recommended)
docker run -d --name redis -p 6379:6379 redis:7-alpine

# OR using Homebrew (macOS)
brew install redis && brew services start redis

# Verify Redis is running
redis-cli ping  # Should return: PONG
```

### 2. Configure Environment

Add to `backend/.env`:
```bash
REDIS_HOST=localhost
REDIS_PORT=6379
FEATURE_CACHE_LLM=true
```

### 3. Test Integration

```bash
cd backend
python test_llm_cache.py
```

## ✅ Verification

### Check Cache is Working

```bash
# Start the backend
cd backend
uvicorn app.main:app --reload

# In another terminal, check cache stats
curl http://localhost:8000/api/v1/cache/stats
```

Expected response:
```json
{
  "status": "success",
  "llm_cache": {
    "enabled": true,
    "hit_rate": "0.00%"
  }
}
```

## 📊 Monitor Performance

### View Cache Statistics

```bash
# Get detailed stats
curl http://localhost:8000/api/v1/cache/stats | jq

# Check health
curl http://localhost:8000/api/v1/cache/health | jq
```

### Watch Cache in Action

```bash
# Terminal 1: Watch Redis keys
watch -n 1 'redis-cli DBSIZE'

# Terminal 2: Make API calls
curl -X POST http://localhost:8000/api/v1/intelligence/generate \
  -H "Content-Type: application/json" \
  -d '{"company_name": "Stripe", "category": "fintech"}'
```

## 🎯 Usage Examples

### In Python Code

```python
from app.intelligence.llm_client import get_llm

llm = get_llm()

# Automatically cached for 7 days
result = llm.analyze_business_model(
    company_name="Stripe",
    category="fintech",
    context="Payment processing platform"
)
```

### Cache Management

```bash
# Clear all LLM cache
curl -X POST http://localhost:8000/api/v1/cache/clear?pattern=llm:*

# Invalidate specific type
curl -X POST http://localhost:8000/api/v1/cache/llm/invalidate/company_profile

# Clear everything
curl -X POST http://localhost:8000/api/v1/cache/clear
```

## 🔍 Troubleshooting

### Redis Not Connecting

```bash
# Check Redis is running
redis-cli ping

# Check port is open
netstat -an | grep 6379

# Check Docker container
docker ps | grep redis
```

### Cache Not Working

```bash
# Check environment
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(f'REDIS_HOST: {os.getenv(\"REDIS_HOST\")}'); print(f'FEATURE_CACHE_LLM: {os.getenv(\"FEATURE_CACHE_LLM\")}')"

# Test Redis connection
python -c "import redis; r = redis.Redis(host='localhost', port=6379); print(r.ping())"
```

### View Cache Keys

```bash
# List all LLM cache keys
redis-cli KEYS "llm:*"

# Count cache keys
redis-cli DBSIZE

# View a specific key
redis-cli GET "llm:company_profile:abc123..."

# Clear all keys (careful!)
redis-cli FLUSHDB
```

## 📈 Expected Performance

### First Request (Cache Miss)
- Time: 500-2000ms
- Cost: ~$0.001

### Cached Request (Cache Hit)
- Time: 1-5ms
- Cost: ~$0.000001
- **Speedup: 100-2000x faster**
- **Savings: 99.9% cost reduction**

### Target Metrics
- Hit Rate: >70%
- Response Time: <10ms for cached requests
- Cost Reduction: >80% overall

## 🎓 Cache Types & TTLs

| Cache Type | TTL | Use Case |
|------------|-----|----------|
| `company_profile` | 7 days | Company overviews |
| `business_model` | 7 days | Business model analysis |
| `positioning` | 7 days | Market positioning |
| `brand_perception` | 24 hours | Brand sentiment |
| `market_shifts` | 24 hours | Market changes |
| `watchouts` | 12 hours | Risk analysis |
| `competitors` | 3 days | Competitor mapping |
| `outreach_linkedin` | 1 hour | LinkedIn messages |
| `outreach_email` | 1 hour | Email drafts |
| `headline_analysis` | 6 hours | Financial news |

## 🛠️ Common Commands

```bash
# Start Redis
docker start redis

# Stop Redis
docker stop redis

# View Redis logs
docker logs redis -f

# Redis CLI
redis-cli

# Monitor Redis in real-time
redis-cli MONITOR

# Get Redis info
redis-cli INFO stats
```

## ✨ Next Steps

1. ✅ Verify Redis is running
2. ✅ Run test suite
3. ✅ Check cache stats API
4. ✅ Monitor hit rates
5. ✅ Adjust TTLs if needed

## 📚 Full Documentation

See `LLM_CACHE_INTEGRATION.md` for complete documentation.
