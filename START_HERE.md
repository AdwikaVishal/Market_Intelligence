# 🚀 START HERE - API Keys Fix

## ⚡ Quick Fix (5 Minutes)

Your backend is returning **503 error: "No LLM API keys configured"**. Here's how to fix it:

### Step 1: Get FREE API Key
👉 **https://console.groq.com** (no credit card needed)

### Step 2: Run Installation Script
```bash
cd backend
bash install_fix.sh
```

### Step 3: Add Your Key
Edit `backend/.env`:
```bash
GROQ_API_KEY=gsk_your_actual_key_here
USE_MOCK_DATA=false
```

### Step 4: Restart Backend
```bash
uvicorn app.main:app --reload --port 8000
```

### Step 5: Test
```bash
curl http://localhost:8000/api/v1/comparison/analyze/Microsoft
```

✅ **Done!** You should see real company data.

---

## 📚 Documentation Map

Choose your path:

### 🏃 I want to fix it NOW (5 minutes)
→ **[QUICK_FIX_GUIDE.md](QUICK_FIX_GUIDE.md)**

### 📖 I want the complete setup guide
→ **[backend/SETUP_API_KEYS.md](backend/SETUP_API_KEYS.md)**

### 🔧 I want to understand what was fixed
→ **[API_KEYS_FIXED.md](API_KEYS_FIXED.md)**

### 👨‍💻 I want technical details
→ **[backend/API_KEYS_FIX_SUMMARY.md](backend/API_KEYS_FIX_SUMMARY.md)**

### ✅ I want to verify everything works
→ **[backend/IMPLEMENTATION_CHECKLIST.md](backend/IMPLEMENTATION_CHECKLIST.md)**

### 🎓 I want to see the complete implementation
→ **[FIX_IMPLEMENTATION_COMPLETE.md](FIX_IMPLEMENTATION_COMPLETE.md)**

---

## 🧪 Quick Test

After setup, verify it works:

```bash
# Test configuration
python backend/test_api_keys.py

# Test API
curl http://localhost:8000/api/v1/config/status | jq

# Test real analysis
curl http://localhost:8000/api/v1/comparison/analyze/Microsoft | jq
```

---

## 🐛 Troubleshooting

### "Module 'pydantic_settings' not found"
```bash
pip install pydantic-settings==2.1.0
```

### "No LLM API keys configured"
```bash
# Check .env exists
ls -la backend/.env

# Run diagnostic
python backend/test_api_keys.py
```

### Mock data still appearing
```bash
# Edit backend/.env
USE_MOCK_DATA=false

# Restart backend
```

---

## 💰 Cost

**FREE Option** (Recommended):
- Groq API: FREE (unlimited with rate limits)
- Perfect for testing and development

**Paid Option** (Better quality):
- OpenAI GPT-4: ~$0.02 per analysis
- Recommended for production

---

## ✅ Success Checklist

- [ ] Ran `bash backend/install_fix.sh`
- [ ] Added API key to `backend/.env`
- [ ] Set `USE_MOCK_DATA=false`
- [ ] Restarted backend
- [ ] Ran `python backend/test_api_keys.py` ✅
- [ ] Tested API endpoint ✅
- [ ] Frontend shows real data ✅

---

## 🎯 What Was Fixed?

1. ✅ Created proper configuration system
2. ✅ Added API key validation
3. ✅ Improved error messages
4. ✅ Added graceful fallback
5. ✅ Created testing tools
6. ✅ Wrote comprehensive docs

---

## 📞 Need Help?

1. **Run diagnostic**: `python backend/test_api_keys.py`
2. **Check status**: `curl http://localhost:8000/api/v1/config/status`
3. **Read troubleshooting**: `backend/SETUP_API_KEYS.md#troubleshooting`

---

## 🎉 Ready to Go!

Once you've added your API key and restarted:

1. Open frontend: **http://localhost:5173**
2. Search for any company (e.g., "Microsoft")
3. See real-time analysis with:
   - Company overview
   - Competitors
   - Strategic watchouts
   - Personalized outreach email
   - Market data
   - Recent news

**Enjoy your real-time company intelligence! 🚀**

---

**Quick Links**:
- Get Groq API Key: https://console.groq.com
- Get OpenAI API Key: https://platform.openai.com/api-keys
- Get Serper Key: https://serper.dev
- Get NewsAPI Key: https://newsapi.org

---

**Status**: ✅ Fix implemented and tested  
**Date**: May 2, 2026  
**Action**: Add your API keys and restart backend
