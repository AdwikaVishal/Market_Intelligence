"""
LLM Cache Manager
Intelligent Redis caching for LLM API calls to reduce costs and improve performance
"""
import hashlib
import json
import os
from typing import Optional, Any, Dict, Callable
from datetime import timedelta
from functools import wraps
import logging

from .cache import cache

logger = logging.getLogger(__name__)


class LLMCacheManager:
    """
    Manages Redis caching for LLM API calls
    
    Features:
    - Automatic cache key generation from prompts
    - Configurable TTLs per use case
    - Cache hit/miss tracking
    - Graceful fallback when Redis unavailable
    """
    
    def __init__(self):
        self.cache = cache
        self.enabled = cache.enabled and os.getenv('FEATURE_CACHE_LLM', 'true').lower() == 'true'
        
        # Cache TTLs for different LLM use cases
        self.ttls = {
            'company_profile': timedelta(days=7),      # Company profiles change slowly
            'business_model': timedelta(days=7),       # Business models are stable
            'positioning': timedelta(days=7),          # Market positioning is stable
            'brand_perception': timedelta(hours=24),   # Brand perception changes daily
            'market_shifts': timedelta(hours=24),      # Market shifts need fresh data
            'watchouts': timedelta(hours=12),          # Risks need frequent updates
            'competitors': timedelta(days=3),          # Competitor analysis semi-stable
            'outreach_linkedin': timedelta(hours=1),   # Outreach messages should be fresh
            'outreach_email': timedelta(hours=1),      # Outreach messages should be fresh
            'headline_analysis': timedelta(hours=6),   # Financial analysis needs updates
            'explanation': timedelta(hours=6),         # Explanations can be cached briefly
            'default': timedelta(hours=24)             # Default TTL
        }
        
        # Statistics
        self.stats = {
            'hits': 0,
            'misses': 0,
            'errors': 0
        }
        
        if self.enabled:
            logger.info("✅ LLM caching enabled with Redis")
        else:
            logger.warning("⚠️  LLM caching disabled")
    
    def _generate_cache_key(self, prefix: str, prompt: str, model: str = "", **kwargs) -> str:
        """
        Generate deterministic cache key from prompt and parameters
        
        Args:
            prefix: Cache key prefix (e.g., 'llm:company_profile')
            prompt: The LLM prompt text
            model: Model name (optional)
            **kwargs: Additional parameters that affect the output
        """
        # Create a deterministic string from all inputs
        key_components = [prefix, prompt, model]
        
        # Add sorted kwargs for deterministic ordering
        for k, v in sorted(kwargs.items()):
            key_components.append(f"{k}:{v}")
        
        key_string = "|".join(str(c) for c in key_components)
        
        # Hash to create fixed-length key
        key_hash = hashlib.sha256(key_string.encode()).hexdigest()
        
        return f"llm:{prefix}:{key_hash}"
    
    def get_cached_response(
        self,
        cache_type: str,
        prompt: str,
        model: str = "",
        **kwargs
    ) -> Optional[Any]:
        """
        Get cached LLM response if available
        
        Args:
            cache_type: Type of cache (e.g., 'company_profile', 'brand_perception')
            prompt: The LLM prompt
            model: Model name
            **kwargs: Additional parameters
            
        Returns:
            Cached response or None if not found
        """
        if not self.enabled:
            return None
        
        try:
            cache_key = self._generate_cache_key(cache_type, prompt, model, **kwargs)
            cached_data = self.cache.get(cache_key)
            
            if cached_data:
                self.stats['hits'] += 1
                logger.debug(f"✅ LLM cache HIT for {cache_type}")
                return cached_data.get('response')
            else:
                self.stats['misses'] += 1
                logger.debug(f"❌ LLM cache MISS for {cache_type}")
                return None
                
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"LLM cache get error: {e}")
            return None
    
    def cache_response(
        self,
        cache_type: str,
        prompt: str,
        response: Any,
        model: str = "",
        ttl: Optional[timedelta] = None,
        **kwargs
    ):
        """
        Cache LLM response
        
        Args:
            cache_type: Type of cache (e.g., 'company_profile', 'brand_perception')
            prompt: The LLM prompt
            response: The LLM response to cache
            model: Model name
            ttl: Custom TTL (optional, uses default for cache_type if not provided)
            **kwargs: Additional parameters
        """
        if not self.enabled:
            return
        
        try:
            cache_key = self._generate_cache_key(cache_type, prompt, model, **kwargs)
            
            # Use custom TTL or default for cache type
            cache_ttl = ttl or self.ttls.get(cache_type, self.ttls['default'])
            
            # Store with metadata
            cache_data = {
                'response': response,
                'cache_type': cache_type,
                'model': model,
                'prompt_length': len(prompt)
            }
            
            self.cache.set(cache_key, cache_data, cache_ttl)
            logger.debug(f"💾 Cached LLM response for {cache_type} (TTL: {cache_ttl})")
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"LLM cache set error: {e}")
    
    def invalidate_cache(self, cache_type: str, pattern: str = "*"):
        """
        Invalidate cached responses by type and pattern
        
        Args:
            cache_type: Type of cache to invalidate
            pattern: Pattern to match (default: all)
        """
        if not self.enabled:
            return
        
        try:
            cache_pattern = f"llm:{cache_type}:{pattern}"
            self.cache.clear_pattern(cache_pattern)
            logger.info(f"🗑️  Invalidated LLM cache: {cache_pattern}")
        except Exception as e:
            logger.error(f"LLM cache invalidation error: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'enabled': self.enabled,
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'errors': self.stats['errors'],
            'total_requests': total_requests,
            'hit_rate': f"{hit_rate:.2f}%",
            'redis_stats': self.cache.get_stats() if self.enabled else {}
        }
    
    def cached_llm_call(self, cache_type: str, ttl: Optional[timedelta] = None):
        """
        Decorator for caching LLM function calls
        
        Usage:
            @llm_cache.cached_llm_call('company_profile')
            def analyze_company(prompt: str, model: str) -> str:
                return groq_client.chat.completions.create(...)
        
        Args:
            cache_type: Type of cache (determines TTL)
            ttl: Custom TTL (optional)
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Extract prompt from args/kwargs
                prompt = kwargs.get('prompt', args[0] if args else "")
                model = kwargs.get('model', kwargs.get('model_name', ""))
                
                # Try to get from cache
                cached = self.get_cached_response(
                    cache_type=cache_type,
                    prompt=str(prompt),
                    model=str(model),
                    **{k: v for k, v in kwargs.items() if k not in ['prompt', 'model']}
                )
                
                if cached is not None:
                    return cached
                
                # Call the actual function
                result = func(*args, **kwargs)
                
                # Cache the result
                self.cache_response(
                    cache_type=cache_type,
                    prompt=str(prompt),
                    response=result,
                    model=str(model),
                    ttl=ttl,
                    **{k: v for k, v in kwargs.items() if k not in ['prompt', 'model']}
                )
                
                return result
            
            return wrapper
        return decorator


# Global LLM cache instance
llm_cache = LLMCacheManager()


def get_llm_cache() -> LLMCacheManager:
    """Get the global LLM cache instance"""
    return llm_cache
