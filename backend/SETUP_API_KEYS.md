# API Keys Setup Guide

This guide will help you configure API keys to enable real-time company analysis.

## 🚀 Quick Start (5 minutes)

### Step 1: Copy the environment file
```bash
cd backend
cp .env.example .env
```

### Step 2: Get a FREE Groq API key (recommended for testing)

1. Go to https://console.groq.com
2. Sign up (free, no credit card required)
3. Create an API key
4. Copy the key (starts with `gsk_...`)

### Step 3: Add the key to `.env`

Open `backend/.env` and add your key:
```bash
GROQ_API_KEY=gsk_your_actual_key_here
USE_MOCK_DATA=false
```

### Step 4: Install dependencies and restart

```bash
# Install new dependencies
pip install -r requirements.txt

# Restart the backend
# Press Ctrl+C to stop the current server, then:
uvicorn app.main:app --reload --port 8000
```

### Step 5: Verify it works

```bash
# Check configuration status
curl http://localhost:8000/api/v1/config/status

# Test real analysis
curl http://localhost:8000/api/v1/comparison/analyze/Microsoft
```

✅ You should see real analysis data, not mock data!

---

## 🎯 Recommended Setup (Better Results)

For production-quality results, add these additional keys:

### 1. LLM Provider (Choose one or both)

**Option A: OpenAI (Best Quality)**
- Cost: ~$0.01-0.03 per analysis
- Get key: https://platform.openai.com/api-keys
- Add to `.env`:
  ```bash
  OPENAI_API_KEY=sk-your_key_here
  ```

**Option B: Groq (FREE)**
- Cost: FREE (with rate limits)
- Get key: https://console.groq.com
- Add to `.env`:
  ```bash
  GROQ_API_KEY=gsk_your_key_here
  ```

### 2. Web Search (Highly Recommended)

**Option A: Serper.dev (Recommended)**
- Free tier: 100 searches/month
- Get key: https://serper.dev
- Add to `.env`:
  ```bash
  SERPER_KEY=your_key_here
  ```

**Option B: SerpAPI**
- Free tier: 100 searches/month
- Get key: https://serpapi.com
- Add to `.env`:
  ```bash
  SERPAPI_KEY=your_key_here
  ```

### 3. News API (Highly Recommended)

**Option A: NewsAPI (Recommended)**
- Free tier: 100 requests/day
- Get key: https://newsapi.org
- Add to `.env`:
  ```bash
  NEWSAPI_KEY=your_key_here
  ```

**Option B: GNews**
- Free tier: 100 requests/day
- Get key: https://gnews.io
- Add to `.env`:
  ```bash
  GNEWS_API_KEY=your_key_here
  ```

---

## 📋 Complete Configuration Example

Here's a complete `.env` file with all recommended keys:

```bash
# LLM (at least one required)
OPENAI_API_KEY=sk-proj-abc123...
GROQ_API_KEY=gsk_xyz789...

# Web Search (recommended)
SERPER_KEY=cb6cf90ab5244cb0878fa0383761ff9fe64589c5

# News (recommended)
NEWSAPI_KEY=df146d81dc56455daa74f5362b138fe0

# Application Settings
USE_MOCK_DATA=false
ENVIRONMENT=development
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:5173,http://localhost:8501

# Redis (for caching)
REDIS_HOST=localhost
REDIS_PORT=6379

# Feature Flags
FEATURE_CACHE_ENABLED=true
FEATURE_CACHE_LLM=true
FEATURE_DETAILED_LOGGING=true

# Logging
LOG_LEVEL=INFO
```

---

## 🔍 Verification Steps

### 1. Check Configuration Status

```bash
curl http://localhost:8000/api/v1/config/status | jq
```

Expected output:
```json
{
  "configured": true,
  "llm_provider": "openai",
  "api_keys": {
    "openai": true,
    "groq": true,
    "serpapi": false,
    "serper": true,
    "newsapi": true,
    "gnews": false
  },
  "missing_keys": [],
  "mock_mode": false,
  "message": "All required keys configured"
}
```

### 2. Test Health Endpoint

```bash
curl http://localhost:8000/health | jq
```

Expected output:
```json
{
  "status": "healthy",
  "service": "MarketShield Backend",
  "version": "1.0.0",
  "config": {
    "mock_mode": false,
    "llm_provider": "openai",
    "has_search_api": true,
    "has_news_api": true,
    "environment": "development"
  }
}
```

### 3. Test Real Company Analysis

```bash
curl http://localhost:8000/api/v1/comparison/analyze/Microsoft | jq
```

Expected output (should take 5-10 seconds):
```json
{
  "success": true,
  "company": "Microsoft",
  "category": "technology",
  "analysis": {
    "overview": "Microsoft Corporation is a leading...",
    "competitors": [
      {
        "name": "Google",
        "reason": "Competes in cloud computing with Google Cloud Platform"
      },
      ...
    ],
    "watchouts": [
      "Increasing competition in cloud services",
      ...
    ],
    "outreach": "Hi [Name],\n\nI noticed Microsoft recently..."
  },
  "market_data": {
    "symbol": "MSFT",
    "price": 420.50,
    "market_cap": 3120000000000,
    ...
  },
  "recent_news": [...],
  "data_sources": {
    "llm": "openai",
    "news": "newsapi",
    "web": "wikipedia",
    "market": "yfinance"
  },
  "timestamp": "2026-05-02T13:54:10.123456"
}
```

---

## 🐛 Troubleshooting

### Issue: "No LLM API keys configured"

**Cause**: API keys not loaded or invalid

**Solutions**:
1. Check `.env` file exists in `backend/` directory
2. Verify keys don't contain placeholders like `your_key_here`
3. Restart the backend server after adding keys
4. Check logs for validation errors

```bash
# Verify .env file
cat backend/.env | grep API_KEY

# Check if keys are loaded
curl http://localhost:8000/api/v1/config/status
```

### Issue: "All LLM providers failed"

**Cause**: API keys are invalid or rate limited

**Solutions**:
1. Verify your API key is active on the provider's dashboard
2. Check if you've exceeded rate limits
3. Try the fallback provider (Groq if OpenAI fails)
4. Check backend logs for detailed error messages

```bash
# Check backend logs
tail -f backend/logs/app.log
```

### Issue: Mock data still appearing

**Cause**: `USE_MOCK_DATA=true` in `.env`

**Solution**:
```bash
# Edit .env
USE_MOCK_DATA=false

# Restart backend
```

### Issue: "Module 'pydantic_settings' not found"

**Cause**: New dependency not installed

**Solution**:
```bash
pip install pydantic-settings==2.1.0
# or
pip install -r requirements.txt
```

### Issue: Empty competitors or news

**Cause**: Missing search/news API keys

**Solution**:
- Add `SERPER_KEY` or `SERPAPI_KEY` for competitor discovery
- Add `NEWSAPI_KEY` or `GNEWS_API_KEY` for news articles
- System will still work but with limited data

---

## 💰 Cost Estimates

### Free Tier (Recommended for Testing)
- **Groq**: FREE (unlimited with rate limits)
- **Serper**: 100 searches/month FREE
- **NewsAPI**: 100 requests/day FREE
- **yfinance**: FREE (no key needed)
- **Total**: $0/month for ~100 analyses

### Production Tier
- **OpenAI GPT-4**: ~$0.02 per analysis
- **Serper**: $50/month for 5,000 searches
- **NewsAPI**: $449/month for unlimited
- **Total**: ~$500/month for 25,000 analyses

### Hybrid Tier (Recommended)
- **Groq**: FREE (primary)
- **OpenAI**: $20/month (fallback for complex cases)
- **Serper**: $50/month
- **NewsAPI**: FREE tier (100/day)
- **Total**: ~$70/month for 3,000 analyses

---

## 🔐 Security Best Practices

1. **Never commit `.env` file**
   ```bash
   # Already in .gitignore
   echo "backend/.env" >> .gitignore
   ```

2. **Use environment-specific keys**
   - Development: Use free tier keys
   - Production: Use paid tier with rate limits

3. **Rotate keys regularly**
   - Rotate every 90 days
   - Use different keys per environment

4. **Monitor usage**
   - Set up billing alerts on provider dashboards
   - Monitor rate limits in application logs

---

## 📚 Additional Resources

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Groq API Documentation](https://console.groq.com/docs)
- [Serper.dev Documentation](https://serper.dev/docs)
- [NewsAPI Documentation](https://newsapi.org/docs)

---

## ✅ Success Checklist

- [ ] `.env` file created from `.env.example`
- [ ] At least one LLM API key added (OpenAI or Groq)
- [ ] `USE_MOCK_DATA=false` set in `.env`
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Backend restarted
- [ ] `/api/v1/config/status` returns `configured: true`
- [ ] `/api/v1/comparison/analyze/Microsoft` returns real data
- [ ] Frontend displays real analysis (not mock data)

---

## 🎉 Next Steps

Once your API keys are configured:

1. **Test the frontend**: Open http://localhost:5173 and search for companies
2. **Monitor logs**: Watch backend logs for API usage and errors
3. **Optimize caching**: Enable Redis for faster responses
4. **Add more keys**: Add optional keys for better data quality

Need help? Check the logs or create an issue!
