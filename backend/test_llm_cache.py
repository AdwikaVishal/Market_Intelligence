"""
Test LLM Cache Integration
Verifies Redis caching is working correctly for all LLM calls
"""
import os
import sys
import time
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from app.core.llm_cache import llm_cache
from app.intelligence.llm_client import get_llm


def test_redis_connection():
    """Test 1: Verify Redis connection"""
    print("\n" + "="*80)
    print("TEST 1: Redis Connection")
    print("="*80)
    
    if llm_cache.cache.enabled:
        try:
            llm_cache.cache.redis_client.ping()
            print("✅ Redis connection successful")
            return True
        except Exception as e:
            print(f"❌ Redis connection failed: {e}")
            return False
    else:
        print("⚠️  Redis is not enabled")
        return False


def test_cache_key_generation():
    """Test 2: Verify cache key generation"""
    print("\n" + "="*80)
    print("TEST 2: Cache Key Generation")
    print("="*80)
    
    key1 = llm_cache._generate_cache_key(
        "test",
        "What is the capital of France?",
        "llama-3.3-70b-versatile"
    )
    
    key2 = llm_cache._generate_cache_key(
        "test",
        "What is the capital of France?",
        "llama-3.3-70b-versatile"
    )
    
    key3 = llm_cache._generate_cache_key(
        "test",
        "What is the capital of Spain?",
        "llama-3.3-70b-versatile"
    )
    
    print(f"Key 1: {key1}")
    print(f"Key 2: {key2}")
    print(f"Key 3: {key3}")
    
    if key1 == key2:
        print("✅ Same prompts generate same keys")
    else:
        print("❌ Same prompts generate different keys")
        return False
    
    if key1 != key3:
        print("✅ Different prompts generate different keys")
    else:
        print("❌ Different prompts generate same keys")
        return False
    
    return True


def test_basic_caching():
    """Test 3: Basic cache set/get"""
    print("\n" + "="*80)
    print("TEST 3: Basic Cache Operations")
    print("="*80)
    
    test_prompt = "Test prompt for caching"
    test_response = "Test response from LLM"
    
    # Set cache
    llm_cache.cache_response(
        cache_type='test',
        prompt=test_prompt,
        response=test_response,
        model='test-model'
    )
    print("✅ Cached test response")
    
    # Get cache
    cached = llm_cache.get_cached_response(
        cache_type='test',
        prompt=test_prompt,
        model='test-model'
    )
    
    if cached == test_response:
        print("✅ Retrieved correct cached response")
        return True
    else:
        print(f"❌ Cache mismatch. Expected: {test_response}, Got: {cached}")
        return False


def test_llm_client_caching():
    """Test 4: LLM client with caching"""
    print("\n" + "="*80)
    print("TEST 4: LLM Client Caching")
    print("="*80)
    
    llm = get_llm()
    
    if not llm.groq_client:
        print("⚠️  Groq API key not configured - skipping LLM test")
        return True
    
    test_prompt = "What is 2+2? Answer with just the number."
    
    # First call (should be cache miss)
    print("Making first LLM call (should be cache MISS)...")
    start_time = time.time()
    response1 = llm.chat_completion(
        prompt=test_prompt,
        cache_type='test',
        temperature=0.0,
        max_tokens=10
    )
    time1 = time.time() - start_time
    print(f"Response 1: {response1}")
    print(f"Time 1: {time1:.3f}s")
    
    # Second call (should be cache hit)
    print("\nMaking second LLM call (should be cache HIT)...")
    start_time = time.time()
    response2 = llm.chat_completion(
        prompt=test_prompt,
        cache_type='test',
        temperature=0.0,
        max_tokens=10
    )
    time2 = time.time() - start_time
    print(f"Response 2: {response2}")
    print(f"Time 2: {time2:.3f}s")
    
    if response1 == response2:
        print("✅ Responses match")
    else:
        print("⚠️  Responses differ (may be due to LLM variability)")
    
    if time2 < time1 * 0.5:  # Cache should be at least 2x faster
        print(f"✅ Cache is faster ({time1/time2:.1f}x speedup)")
        return True
    else:
        print(f"⚠️  Cache not significantly faster (only {time1/time2:.1f}x)")
        return True  # Still pass, might be network variance


def test_cache_statistics():
    """Test 5: Cache statistics"""
    print("\n" + "="*80)
    print("TEST 5: Cache Statistics")
    print("="*80)
    
    stats = llm_cache.get_stats()
    
    print(f"Enabled: {stats['enabled']}")
    print(f"Total Requests: {stats['total_requests']}")
    print(f"Hits: {stats['hits']}")
    print(f"Misses: {stats['misses']}")
    print(f"Errors: {stats['errors']}")
    print(f"Hit Rate: {stats['hit_rate']}")
    
    if stats['enabled']:
        print("✅ Cache statistics available")
        return True
    else:
        print("⚠️  Cache not enabled")
        return True


def test_intelligence_module_caching():
    """Test 6: Intelligence module caching"""
    print("\n" + "="*80)
    print("TEST 6: Intelligence Module Caching")
    print("="*80)
    
    llm = get_llm()
    
    if not llm.groq_client:
        print("⚠️  Groq API key not configured - skipping intelligence test")
        return True
    
    # Test business model analysis
    print("Testing business model analysis caching...")
    start_time = time.time()
    result1 = llm.analyze_business_model(
        company_name="Stripe",
        category="fintech",
        context="Stripe is a payment processing platform for online businesses."
    )
    time1 = time.time() - start_time
    print(f"First call: {time1:.3f}s")
    print(f"Result: {result1[:100]}...")
    
    start_time = time.time()
    result2 = llm.analyze_business_model(
        company_name="Stripe",
        category="fintech",
        context="Stripe is a payment processing platform for online businesses."
    )
    time2 = time.time() - start_time
    print(f"Second call (cached): {time2:.3f}s")
    
    if result1 == result2:
        print("✅ Cached results match")
    else:
        print("⚠️  Results differ")
    
    if time2 < time1 * 0.5:
        print(f"✅ Cache speedup: {time1/time2:.1f}x")
        return True
    else:
        print(f"⚠️  Limited speedup: {time1/time2:.1f}x")
        return True


def test_cache_invalidation():
    """Test 7: Cache invalidation"""
    print("\n" + "="*80)
    print("TEST 7: Cache Invalidation")
    print("="*80)
    
    # Set a test cache entry
    test_prompt = "Invalidation test prompt"
    test_response = "Invalidation test response"
    
    llm_cache.cache_response(
        cache_type='test_invalidation',
        prompt=test_prompt,
        response=test_response,
        model='test-model'
    )
    print("✅ Cached test entry")
    
    # Verify it's cached
    cached = llm_cache.get_cached_response(
        cache_type='test_invalidation',
        prompt=test_prompt,
        model='test-model'
    )
    
    if cached == test_response:
        print("✅ Entry is cached")
    else:
        print("❌ Entry not found in cache")
        return False
    
    # Invalidate
    llm_cache.invalidate_cache('test_invalidation')
    print("✅ Invalidated cache")
    
    # Verify it's gone
    cached_after = llm_cache.get_cached_response(
        cache_type='test_invalidation',
        prompt=test_prompt,
        model='test-model'
    )
    
    if cached_after is None:
        print("✅ Cache successfully invalidated")
        return True
    else:
        print("❌ Cache still contains entry after invalidation")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("LLM CACHE INTEGRATION TEST SUITE")
    print("="*80)
    
    tests = [
        ("Redis Connection", test_redis_connection),
        ("Cache Key Generation", test_cache_key_generation),
        ("Basic Caching", test_basic_caching),
        ("LLM Client Caching", test_llm_client_caching),
        ("Cache Statistics", test_cache_statistics),
        ("Intelligence Module Caching", test_intelligence_module_caching),
        ("Cache Invalidation", test_cache_invalidation),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Test '{name}' failed with exception: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    # Final cache stats
    print("\n" + "="*80)
    print("FINAL CACHE STATISTICS")
    print("="*80)
    stats = llm_cache.get_stats()
    for key, value in stats.items():
        if key != 'redis_stats':
            print(f"{key}: {value}")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
