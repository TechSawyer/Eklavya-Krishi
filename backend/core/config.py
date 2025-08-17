from pydantic_settings import BaseSettings
from typing import Optional, List, Dict, Any
import os
from functools import lru_cache

class Settings(BaseSettings):
    # Application Settings
    app_name: str = "Eklavya Krishi AI"
    app_version: str = "2.0.0"
    app_description: str = "Advanced AI-Powered Agricultural Advisor for Indian Farmers"
    debug: bool = False
    environment: str = "development"
    
    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    reload: bool = True
    
    # Database Configuration
    database_url: str = "postgresql://eklavya_user:eklavya_password@localhost:5432/eklavya_krishi"
    database_pool_size: int = 20
    database_max_overflow: int = 30
    database_pool_timeout: int = 30
    database_pool_recycle: int = 3600
    
    # Redis Configuration
    redis_url: str = "redis://localhost:6379"
    redis_db: int = 0
    redis_password: Optional[str] = None
    redis_max_connections: int = 20
    
    # AI/ML Services
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-3.5-turbo"
    openai_max_tokens: int = 2000
    openai_temperature: float = 0.7
    huggingface_token: Optional[str] = None
    huggingface_model: str = "microsoft/DialoGPT-medium"
    
    # Vector Database
    vector_db_type: str = "chroma"  # chroma, faiss, pinecone
    chroma_persist_directory: str = "./chroma_db"
    pinecone_api_key: Optional[str] = None
    pinecone_environment: Optional[str] = None
    pinecone_index_name: str = "eklavya-krishi"
    
    # Weather & External APIs
    visualcrossing_api_key: Optional[str] = None
    imd_api_key: Optional[str] = None
    weather_cache_ttl: int = 1800  # 30 minutes
    
    # Multilingual Support
    supported_languages: List[str] = [
        "en", "hi", "bn", "te", "ta", "mr", "gu", "kn", "ml", "pa", "or", "as", "ne", "si"
    ]
    default_language: str = "en"
    language_detection_threshold: float = 0.8
    
    # Security Settings
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    password_min_length: int = 8
    max_login_attempts: int = 5
    lockout_duration_minutes: int = 15
    
    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_window: int = 3600  # 1 hour
    rate_limit_by_ip: bool = True
    rate_limit_by_user: bool = True
    
    # File Upload Settings
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_types: List[str] = ["image/jpeg", "image/png", "image/webp"]
    upload_directory: str = "./uploads"
    
    # Caching Settings
    cache_ttl_default: int = 3600  # 1 hour
    cache_ttl_weather: int = 1800  # 30 minutes
    cache_ttl_market: int = 7200   # 2 hours
    cache_ttl_policy: int = 86400  # 24 hours
    
    # Logging & Monitoring
    log_level: str = "INFO"
    log_format: str = "json"
    sentry_dsn: Optional[str] = None
    prometheus_enabled: bool = True
    health_check_interval: int = 30
    
    # Performance Settings
    max_concurrent_requests: int = 100
    request_timeout: int = 30
    background_task_timeout: int = 300
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    
    # Agricultural Knowledge Base
    knowledge_base_path: str = "./knowledge_base"
    crop_database_path: str = "./data/crops"
    disease_database_path: str = "./data/diseases"
    soil_database_path: str = "./data/soil"
    market_database_path: str = "./data/market"
    
    # Offline Mode
    offline_mode_enabled: bool = True
    offline_data_path: str = "./offline_data"
    sync_interval_hours: int = 24
    
    # Voice & SMS Integration
    voice_enabled: bool = False
    sms_enabled: bool = False
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_phone_number: Optional[str] = None
    
    # Analytics & Insights
    analytics_enabled: bool = True
    user_behavior_tracking: bool = True
    recommendation_engine: bool = True
    a_b_testing: bool = False
    
    # External Integrations
    google_maps_api_key: Optional[str] = None
    news_api_key: Optional[str] = None
    government_data_api: Optional[str] = None
    
    # Development Settings
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    enable_swagger: bool = True
    enable_redoc: bool = True
    enable_debug_toolbar: bool = False
    
    # Testing Settings
    test_database_url: str = "postgresql://test_user:test_password@localhost:5433/test_eklavya_krishi"
    test_redis_url: str = "redis://localhost:6380"
    test_mode: bool = False
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"

    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration for SQLAlchemy"""
        return {
            "pool_size": self.database_pool_size,
            "max_overflow": self.database_max_overflow,
            "pool_timeout": self.database_pool_timeout,
            "pool_recycle": self.database_pool_recycle,
            "echo": self.debug,
        }
    
    def get_redis_config(self) -> Dict[str, Any]:
        """Get Redis configuration"""
        return {
            "url": self.redis_url,
            "db": self.redis_db,
            "password": self.redis_password,
            "max_connections": self.redis_max_connections,
        }
    
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment.lower() in ["production", "prod"]
    
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment.lower() in ["development", "dev"]
    
    def is_testing(self) -> bool:
        """Check if running in testing mode"""
        return self.test_mode or self.environment.lower() == "testing"

@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

# Global settings instance
settings = get_settings()

# Environment-specific overrides
if settings.is_production():
    settings.debug = False
    settings.reload = False
    settings.cors_origins = ["https://yourdomain.com"]
    settings.enable_swagger = False
    settings.enable_debug_toolbar = False

if settings.is_testing():
    settings.database_url = settings.test_database_url
    settings.redis_url = settings.test_redis_url
    settings.debug = True
    settings.log_level = "DEBUG"
