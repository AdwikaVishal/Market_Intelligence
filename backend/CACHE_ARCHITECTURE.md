# Redis LLM Cache Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     MarketShield AI Backend                      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                        API Layer                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Intelligence│  │   Analysis   │  │ Cache Stats  │          │
│  │   Endpoints  │  │  Endpoints   │  │  Endpoints   │          │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
└─────────┼──────────────────┼──────────────────┼─────────────────┘
          │                  │                  │
          ▼                  ▼                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Intelligence Layer                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │           CachedGroqClient (llm_client.py)               │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐         │   │
│  │  │  Business  │  │   Brand    │  │  Outreach  │         │   │
│  │  │   Model    │  │ Perception │  │ Generator  │         │   │
│  │  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘         │   │
│  └────────┼───────────────┼───────────────┼────────────────┘   │
└───────────┼───────────────┼───────────────┼────────────────────┘
            │               │               │
            └───────────────┴───────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Cache Layer                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │           LLMCacheManager (llm_cache.py)                 │   │
│  │                                                           │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │   │
│  │  │   Key Gen   │  │  TTL Config │  │  Statistics │     │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘     │   │
│  │                                                           │   │
│  │  ┌─────────────────────────────────────────────────┐    │   │
│  │  │         Cache Operations                        │    │   │
│  │  │  • get_cached_response()                        │    │   │
│  │  │  • cache_response()                             │    │   │
│  │  │  • invalidate_cache()                           │    │   │
│  │  └─────────────────────────────────────────────────┘    │   │
│  └────────────────────────┬─────────────────────────────────┘   │
└───────────────────────────┼─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Redis Layer                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    Redis Server                          │   │
│  │                  (localhost:6379)                        │   │
│  │                                                           │   │
│  │  Cache Keys:                                             │   │
│  │  • llm:company_profile:hash123 (TTL: 7 days)            │   │
│  │  • llm:brand_perception:hash456 (TTL: 24 hours)         │   │
│  │  • llm:outreach_email:hash789 (TTL: 1 hour)             │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      External APIs                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    Groq API                              │   │
│  │              (llama-3.3-70b-versatile)                   │   │
│  │                                                           │   │
│  │  Only called on cache MISS                               │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Request Flow

### Cache HIT (Fast Path)

```
User Request
    │
    ▼
Intelligence Module
    │
    ▼
CachedGroqClient.chat_completion()
    │
    ▼
LLMCacheManager.get_cached_response()
    │
    ├─ Generate cache key from prompt
    │
    ▼
Redis.get(key)
    │
    ├─ Key exists? YES ✅
    │
    ▼
Return cached response (1-5ms)
    │
    ▼
User receives response
```

### Cache MISS (Slow Path)

```
User Request
    │
    ▼
Intelligence Module
    │
    ▼
CachedGroqClient.chat_completion()
    │
    ▼
LLMCacheManager.get_cached_response()
    │
    ├─ Generate cache key from prompt
    │
    ▼
Redis.get(key)
    │
    ├─ Key exists? NO ❌
    │
    ▼
Call Groq API (500-2000ms)
    │
    ▼
LLMCacheManager.cache_response()
    │
    ├─ Store in Redis with TTL
    │
    ▼
Return response to user
    │
    ▼
User receives response
```

## Cache Key Structure

```
Format: llm:{cache_type}:{hash}

Examples:
┌────────────────────────────────────────────────────────────┐
│ llm:company_profile:a3f5b2c1d4e6f7g8h9i0j1k2l3m4n5o6      │
│ ├─ Prefix: llm                                            │
│ ├─ Type: company_profile                                  │
│ └─ Hash: SHA-256 of (prompt + model + params)            │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│ llm:brand_perception:b4g6c3d5e7f8g9h0i1j2k3l4m5n6o7p8     │
│ ├─ Prefix: llm                                            │
│ ├─ Type: brand_perception                                 │
│ └─ Hash: SHA-256 of (prompt + model + params)            │
└────────────────────────────────────────────────────────────┘
```

## TTL Configuration

```
┌─────────────────────┬──────────┬────────────────────────┐
│ Cache Type          │ TTL      │ Rationale              │
├─────────────────────┼──────────┼────────────────────────┤
│ company_profile     │ 7 days   │ Stable data            │
│ business_model      │ 7 days   │ Rarely changes         │
│ positioning         │ 7 days   │ Evolves slowly         │
├─────────────────────┼──────────┼────────────────────────┤
│ brand_perception    │ 24 hours │ Daily updates          │
│ market_shifts       │ 24 hours │ Dynamic data           │
├─────────────────────┼──────────┼────────────────────────┤
│ watchouts           │ 12 hours │ Frequent updates       │
├─────────────────────┼──────────┼────────────────────────┤
│ competitors         │ 3 days   │ Semi-stable            │
├─────────────────────┼──────────┼────────────────────────┤
│ outreach_linkedin   │ 1 hour   │ Fresh personalization  │
│ outreach_email      │ 1 hour   │ Fresh personalization  │
├─────────────────────┼──────────┼────────────────────────┤
│ headline_analysis   │ 6 hours  │ News updates           │
│ explanation         │ 6 hours  │ Context changes        │
└─────────────────────┴──────────┴────────────────────────┘
```

## Component Responsibilities

### LLMCacheManager (`app/core/llm_cache.py`)

```
┌─────────────────────────────────────────────────────────┐
│              LLMCacheManager                            │
├─────────────────────────────────────────────────────────┤
│ Responsibilities:                                       │
│ • Generate deterministic cache keys                     │
│ • Manage TTLs per cache type                            │
│ • Track statistics (hits, misses, errors)               │
│ • Handle Redis connection failures                      │
│ • Provide decorator for easy integration                │
├─────────────────────────────────────────────────────────┤
│ Key Methods:                                            │
│ • _generate_cache_key()                                 │
│ • get_cached_response()                                 │
│ • cache_response()                                      │
│ • invalidate_cache()                                    │
│ • get_stats()                                           │
│ • cached_llm_call() [decorator]                         │
└─────────────────────────────────────────────────────────┘
```

### CachedGroqClient (`app/intelligence/llm_client.py`)

```
┌─────────────────────────────────────────────────────────┐
│              CachedGroqClient                           │
├─────────────────────────────────────────────────────────┤
│ Responsibilities:                                       │
│ • Wrap Groq SDK with caching                            │
│ • Provide high-level intelligence methods               │
│ • Automatic cache type selection                        │
│ • Error handling and fallbacks                          │
├─────────────────────────────────────────────────────────┤
│ Key Methods:                                            │
│ • chat_completion()                                     │
│ • analyze_business_model()                              │
│ • analyze_positioning()                                 │
│ • analyze_brand_perception()                            │
│ • detect_market_shifts()                                │
│ • identify_watchouts()                                  │
│ • generate_linkedin_message()                           │
│ • generate_email()                                      │
└─────────────────────────────────────────────────────────┘
```

### Cache Stats API (`app/api/v1/cache_stats.py`)

```
┌─────────────────────────────────────────────────────────┐
│              Cache Stats API                            │
├─────────────────────────────────────────────────────────┤
│ Endpoints:                                              │
│ • GET  /api/v1/cache/stats                              │
│ • POST /api/v1/cache/clear                              │
│ • POST /api/v1/cache/llm/invalidate/{type}              │
│ • GET  /api/v1/cache/health                             │
├─────────────────────────────────────────────────────────┤
│ Responsibilities:                                       │
│ • Expose cache metrics                                  │
│ • Allow cache management                                │
│ • Monitor Redis health                                  │
│ • Provide invalidation controls                         │
└─────────────────────────────────────────────────────────┘
```

## Data Flow Example

### Scenario: Analyze Stripe's Business Model

```
Step 1: User Request
┌────────────────────────────────────────────────────┐
│ POST /api/v1/intelligence/generate                 │
│ {                                                  │
│   "company_name": "Stripe",                        │
│   "category": "fintech"                            │
│ }                                                  │
└────────────────────────────────────────────────────┘
                    │
                    ▼
Step 2: Intelligence Orchestrator
┌────────────────────────────────────────────────────┐
│ orchestrator.generate_intelligence()               │
│ ├─ Calls: profiler.profile_company()               │
│ └─ Which calls: llm.analyze_business_model()       │
└────────────────────────────────────────────────────┘
                    │
                    ▼
Step 3: Cached LLM Client
┌────────────────────────────────────────────────────┐
│ llm.analyze_business_model(                        │
│   company_name="Stripe",                           │
│   category="fintech",                              │
│   context="Payment processing..."                  │
│ )                                                  │
└────────────────────────────────────────────────────┘
                    │
                    ▼
Step 4: Cache Check
┌────────────────────────────────────────────────────┐
│ cache_key = llm:business_model:abc123...           │
│ cached = redis.get(cache_key)                      │
│                                                    │
│ IF cached:                                         │
│   return cached (1-5ms) ✅                         │
│ ELSE:                                              │
│   call Groq API (500-2000ms) ❌                    │
│   redis.set(cache_key, result, ttl=7days)          │
│   return result                                    │
└────────────────────────────────────────────────────┘
                    │
                    ▼
Step 5: Response
┌────────────────────────────────────────────────────┐
│ {                                                  │
│   "business_model": "Stripe operates as a B2B...", │
│   "cached": true,                                  │
│   "response_time_ms": 3                            │
│ }                                                  │
└────────────────────────────────────────────────────┘
```

## Performance Metrics

### Cache Hit Scenario

```
┌─────────────────────────────────────────────────────────┐
│                    Cache HIT                            │
├─────────────────────────────────────────────────────────┤
│ Time:     1-5ms                                         │
│ Cost:     ~$0.000001                                    │
│ API Call: None                                          │
│ Redis:    1 GET operation                               │
├─────────────────────────────────────────────────────────┤
│ User Experience: ⚡ Instant response                    │
└─────────────────────────────────────────────────────────┘
```

### Cache Miss Scenario

```
┌─────────────────────────────────────────────────────────┐
│                    Cache MISS                           │
├─────────────────────────────────────────────────────────┤
│ Time:     500-2000ms                                    │
│ Cost:     ~$0.001                                       │
│ API Call: 1 Groq API call                               │
│ Redis:    1 GET + 1 SET operation                       │
├─────────────────────────────────────────────────────────┤
│ User Experience: ⏳ Normal LLM response time            │
│ Future Requests: ⚡ Will be cached                      │
└─────────────────────────────────────────────────────────┘
```

## Monitoring Dashboard (Conceptual)

```
┌─────────────────────────────────────────────────────────┐
│              LLM Cache Dashboard                        │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Hit Rate: ████████████████░░░░ 80%                    │
│                                                         │
│  Total Requests: 1,250                                  │
│  Cache Hits:     1,000                                  │
│  Cache Misses:   250                                    │
│                                                         │
│  Cost Savings:   $0.75 (75%)                            │
│  Time Saved:     1,000 seconds                          │
│                                                         │
│  Top Cache Types:                                       │
│  • company_profile:    450 hits                         │
│  • brand_perception:   300 hits                         │
│  • business_model:     250 hits                         │
│                                                         │
│  Redis Status: ✅ Connected                             │
│  Memory Usage: 45 MB / 1 GB                             │
│  Total Keys:   1,234                                    │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Error Handling

### Redis Connection Failure

```
┌────────────────────────────────────────────────────┐
│ Redis Connection Failed                            │
├────────────────────────────────────────────────────┤
│ 1. Log warning: "Redis not available"              │
│ 2. Set cache.enabled = False                       │
│ 3. Continue with direct API calls                  │
│ 4. No user-facing errors                           │
├────────────────────────────────────────────────────┤
│ Result: Graceful degradation ✅                    │
└────────────────────────────────────────────────────┘
```

### Cache Get Error

```
┌────────────────────────────────────────────────────┐
│ Cache Get Operation Failed                         │
├────────────────────────────────────────────────────┤
│ 1. Log error with details                          │
│ 2. Increment error counter                         │
│ 3. Return None (cache miss)                        │
│ 4. Proceed with API call                           │
├────────────────────────────────────────────────────┤
│ Result: Transparent fallback ✅                    │
└────────────────────────────────────────────────────┘
```

## Security Considerations

```
┌─────────────────────────────────────────────────────────┐
│                  Security Measures                      │
├─────────────────────────────────────────────────────────┤
│ ✅ No sensitive data in cache keys (hashed)             │
│ ✅ TTLs ensure data freshness                           │
│ ✅ Redis on localhost (not exposed)                     │
│ ✅ No authentication tokens cached                      │
│ ✅ Cache invalidation available                         │
│ ✅ Graceful failure handling                            │
└─────────────────────────────────────────────────────────┘
```

## Scalability Path

```
Current: Single Redis Instance
    │
    ▼
Future: Redis Cluster
    │
    ├─ Master-Slave Replication
    ├─ Automatic Failover
    ├─ Horizontal Scaling
    └─ Distributed Caching
```

---

This architecture provides a robust, performant, and maintainable caching solution for all LLM operations in MarketShield AI.
