import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load .env file from the backend root
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../../.env"))


class Settings(BaseSettings):
    # -------------------------------------------------------------------------
    # LLM Configuration
    # -------------------------------------------------------------------------
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4-turbo-preview"

    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # Primary LLM provider (auto-detected: openai > groq > none)
    @property
    def llm_provider(self) -> Optional[str]:
        if self.OPENAI_API_KEY:
            return "openai"
        elif self.GROQ_API_KEY:
            return "groq"
        return None

    # -------------------------------------------------------------------------
    # Data Source API Keys
    # -------------------------------------------------------------------------
    SERPAPI_KEY: Optional[str] = None
    SERPER_KEY: Optional[str] = None
    NEWSAPI_KEY: Optional[str] = None
    ALPHA_VANTAGE_KEY: Optional[str] = None
    GNEWS_API_KEY: Optional[str] = None
    HUNTER_API_KEY: Optional[str] = None
    PROSPEO_API_KEY: Optional[str] = None
    APIFY_API_KEY: Optional[str] = None

    # -------------------------------------------------------------------------
    # Feature Flags
    # -------------------------------------------------------------------------
    USE_MOCK_DATA: bool = False
    FEATURE_CACHE_ENABLED: bool = True
    FEATURE_CACHE_LLM: bool = True

    # -------------------------------------------------------------------------
    # Database / Redis
    # -------------------------------------------------------------------------
    DATABASE_URL: Optional[str] = None
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    # -------------------------------------------------------------------------
    # Security
    # -------------------------------------------------------------------------
    SECRET_KEY: str = "super-secret-key-change-me"
    JWT_ALGORITHM: str = "HS256"

    # -------------------------------------------------------------------------
    # API & Environment
    # -------------------------------------------------------------------------
    ENVIRONMENT: str = "development"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:8501"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra env variables

    # -------------------------------------------------------------------------
    # Additional properties expected by main.py
    # -------------------------------------------------------------------------
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS_ORIGINS string into list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    @property
    def use_mock_data(self) -> bool:
        """Alias for USE_MOCK_DATA"""
        return self.USE_MOCK_DATA

    @property
    def environment(self) -> str:
        """Alias for ENVIRONMENT"""
        return self.ENVIRONMENT

    def get_llm_provider(self) -> Optional[str]:
        """Get the primary LLM provider"""
        return self.llm_provider

    @property
    def has_search_key(self) -> bool:
        """Check if any search API key is configured"""
        return bool(self.SERPAPI_KEY or self.SERPER_KEY)

    @property
    def has_news_key(self) -> bool:
        """Check if any news API key is configured"""
        return bool(self.NEWSAPI_KEY or self.GNEWS_API_KEY)

    def get_missing_keys(self) -> List[str]:
        """Get list of missing required API keys"""
        missing = []
        if not self.OPENAI_API_KEY and not self.GROQ_API_KEY:
            missing.append("OPENAI_API_KEY or GROQ_API_KEY")
        if not self.SERPER_KEY and not self.SERPAPI_KEY:
            missing.append("SERPER_KEY or SERPAPI_KEY")
        if not self.GNEWS_API_KEY and not self.NEWSAPI_KEY:
            missing.append("GNEWS_API_KEY or NEWSAPI_KEY")
        return missing

    # -------------------------------------------------------------------------
    # Additional property aliases (snake_case for compatibility)
    # -------------------------------------------------------------------------
    @property
    def openai_api_key(self) -> Optional[str]:
        return self.OPENAI_API_KEY

    @property
    def groq_api_key(self) -> Optional[str]:
        return self.GROQ_API_KEY

    @property
    def serpapi_key(self) -> Optional[str]:
        return self.SERPAPI_KEY

    @property
    def serper_key(self) -> Optional[str]:
        return self.SERPER_KEY

    @property
    def newsapi_key(self) -> Optional[str]:
        return self.NEWSAPI_KEY

    @property
    def gnews_api_key(self) -> Optional[str]:
        return self.GNEWS_API_KEY


# Create a global instance
settings = Settings()


def get_settings() -> Settings:
    """Get settings singleton instance"""
    return settings


# Print configuration summary on startup (useful for debugging)
def print_config_summary():
    print("\n" + "="*80)
    print("CONFIGURATION LOADED")
    print(f"Environment: {settings.ENVIRONMENT}")
    print(f"Mock Data Mode: {settings.USE_MOCK_DATA}")
    print(f"LLM Provider: {settings.llm_provider or 'NONE - WILL FAIL'}")
    print(f"OpenAI Key: {'✓' if settings.OPENAI_API_KEY else '✗'}")
    print(f"Groq Key: {'✓' if settings.GROQ_API_KEY else '✗'}")
    print(f"Serper Key: {'✓' if settings.SERPER_KEY else '✗'}")
    print(f"NewsAPI Key: {'✓' if settings.NEWSAPI_KEY else '✗'}")
    if settings.llm_provider is None and not settings.USE_MOCK_DATA:
        print("⚠️  WARNING: No LLM API key and USE_MOCK_DATA=false → real analysis will fail")
    print("="*80 + "\n")
