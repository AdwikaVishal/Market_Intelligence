"""
Cache Statistics API
Monitor Redis cache performance for LLM calls and intelligence data
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
import logging

from app.core.cache import cache
from app.core.llm_cache import llm_cache

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/stats")
async def get_cache_stats() -> Dict[str, Any]:
    """
    Get comprehensive cache statistics
    
    Returns:
        - General Redis cache stats
        - LLM-specific cache stats
        - Hit rates and performance metrics
    """
    try:
        general_stats = cache.get_stats()
        llm_stats = llm_cache.get_stats()
        
        return {
            "status": "success",
            "general_cache": general_stats,
            "llm_cache": llm_stats,
            "summary": {
                "redis_enabled": cache.enabled,
                "llm_cache_enabled": llm_cache.enabled,
                "total_keys": general_stats.get("total_keys", 0),
                "llm_hit_rate": llm_stats.get("hit_rate", "0.00%"),
                "llm_total_requests": llm_stats.get("total_requests", 0),
                "llm_hits": llm_stats.get("hits", 0),
                "llm_misses": llm_stats.get("misses", 0)
            }
        }
    except Exception as e:
        logger.error(f"Error getting cache stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear")
async def clear_cache(pattern: str = "*") -> Dict[str, str]:
    """
    Clear cache by pattern
    
    Args:
        pattern: Pattern to match (default: all)
        
    Examples:
        - /cache/clear?pattern=llm:* (clear all LLM cache)
        - /cache/clear?pattern=intelligence:* (clear intelligence reports)
        - /cache/clear (clear everything)
    """
    try:
        if not cache.enabled:
            return {
                "status": "warning",
                "message": "Cache is not enabled"
            }
        
        cache.clear_pattern(pattern)
        
        return {
            "status": "success",
            "message": f"Cleared cache with pattern: {pattern}"
        }
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/llm/invalidate/{cache_type}")
async def invalidate_llm_cache(cache_type: str) -> Dict[str, str]:
    """
    Invalidate specific LLM cache type
    
    Args:
        cache_type: Type of cache to invalidate
        
    Examples:
        - company_profile
        - brand_perception
        - watchouts
        - outreach_email
    """
    try:
        llm_cache.invalidate_cache(cache_type)
        
        return {
            "status": "success",
            "message": f"Invalidated LLM cache type: {cache_type}"
        }
    except Exception as e:
        logger.error(f"Error invalidating LLM cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def cache_health() -> Dict[str, Any]:
    """
    Check cache health and connectivity
    """
    try:
        redis_healthy = False
        redis_error = None
        
        if cache.enabled and cache.redis_client:
            try:
                cache.redis_client.ping()
                redis_healthy = True
            except Exception as e:
                redis_error = str(e)
        
        return {
            "status": "healthy" if redis_healthy else "degraded",
            "redis": {
                "enabled": cache.enabled,
                "connected": redis_healthy,
                "error": redis_error
            },
            "llm_cache": {
                "enabled": llm_cache.enabled
            }
        }
    except Exception as e:
        logger.error(f"Error checking cache health: {e}")
        return {
            "status": "error",
            "error": str(e)
        }
