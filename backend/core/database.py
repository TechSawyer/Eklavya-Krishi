from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON, Index, UniqueConstraint, CheckConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from sqlalchemy.sql import func, text
from sqlalchemy.pool import QueuePool
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
import redis
import json
import uuid
from datetime import datetime, timedelta
from typing import Optional, Any, Dict, List
import logging
from contextlib import contextmanager
from .config import settings

# Configure logging
logger = logging.getLogger(__name__)

# Database engine with connection pooling
engine = create_engine(
    settings.database_url,
    **settings.get_database_config(),
    poolclass=QueuePool,
    pool_pre_ping=True,
    pool_recycle=settings.database_pool_recycle,
    echo=settings.debug
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Redis client with connection pooling
redis_pool = redis.ConnectionPool.from_url(
    settings.redis_url,
    max_connections=settings.redis_max_connections,
    retry_on_timeout=True,
    socket_keepalive=True,
    socket_keepalive_options={},
    health_check_interval=30
)

redis_client = redis.Redis(connection_pool=redis_pool)

# Base class for models
Base = declarative_base()

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@contextmanager
def get_db_context():
    """Context manager for database sessions"""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# Enhanced User Model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    phone = Column(String(15), unique=True, index=True)
    full_name = Column(String(100), nullable=False)
    language_preference = Column(String(10), default="en")
    location_lat = Column(Float)
    location_lng = Column(Float)
    location_name = Column(String(100))
    farm_size = Column(Float)  # in acres
    primary_crops = Column(ARRAY(String))
    experience_years = Column(Integer)
    is_verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime(timezone=True))
    
    # Relationships
    queries = relationship("AgriculturalQuery", back_populates="user")
    farm_data = relationship("FarmData", back_populates="user")
    
    __table_args__ = (
        Index('idx_user_location', 'location_lat', 'location_lng'),
        Index('idx_user_crops', 'primary_crops'),
        CheckConstraint('farm_size >= 0', name='check_farm_size_positive'),
        CheckConstraint('experience_years >= 0', name='check_experience_positive'),
    )

# Enhanced Agricultural Query Model
class AgriculturalQuery(Base):
    __tablename__ = "agricultural_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    query_text = Column(Text, nullable=False)
    query_language = Column(String(10), nullable=False)
    detected_language = Column(String(10))
    query_type = Column(String(50), index=True)
    query_category = Column(String(50), index=True)
    context = Column(JSONB)
    user_location = Column(JSONB)
    response = Column(Text, nullable=False)
    confidence_score = Column(Float, index=True)
    response_language = Column(String(10))
    actionable_items = Column(ARRAY(String))
    agricultural_terms = Column(JSONB)
    code_switching_info = Column(JSONB)
    processing_time_ms = Column(Integer)
    tokens_used = Column(Integer)
    model_used = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="queries")
    
    __table_args__ = (
        Index('idx_query_type_category', 'query_type', 'query_category'),
        Index('idx_query_confidence', 'confidence_score'),
        Index('idx_query_created', 'created_at'),
        Index('idx_query_user_language', 'user_id', 'query_language'),
    )

# Enhanced Weather Data Model
class WeatherData(Base):
    __tablename__ = "weather_data"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    location_lat = Column(Float, nullable=False, index=True)
    location_lng = Column(Float, nullable=False, index=True)
    location_name = Column(String(100))
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    temperature = Column(Float)
    humidity = Column(Float)
    pressure = Column(Float)
    wind_speed = Column(Float)
    wind_direction = Column(Float)
    precipitation = Column(Float)
    visibility = Column(Float)
    uv_index = Column(Float)
    weather_condition = Column(String(100))
    weather_description = Column(String(200))
    agricultural_insights = Column(JSONB)
    recommendations = Column(ARRAY(String))
    source = Column(String(50))
    data_quality = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_weather_location_time', 'location_lat', 'location_lng', 'timestamp'),
        Index('idx_weather_timestamp', 'timestamp'),
        UniqueConstraint('location_lat', 'location_lng', 'timestamp', name='unique_location_time'),
    )

# Enhanced Crop Data Model
class CropData(Base):
    __tablename__ = "crop_data"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    crop_name = Column(String(100), nullable=False, index=True)
    scientific_name = Column(String(150))
    crop_family = Column(String(100), index=True)
    crop_type = Column(String(50), index=True)  # grain, vegetable, fruit, etc.
    growing_season = Column(ARRAY(String))
    climate_zones = Column(ARRAY(String))
    soil_requirements = Column(JSONB)
    water_requirements = Column(JSONB)
    nutrient_requirements = Column(JSONB)
    pest_susceptibility = Column(ARRAY(String))
    disease_susceptibility = Column(ARRAY(String))
    yield_potential = Column(Float)
    market_value = Column(Float)
    best_practices = Column(ARRAY(String))
    harvesting_guidelines = Column(JSONB)
    storage_conditions = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    __table_args__ = (
        Index('idx_crop_family_type', 'crop_family', 'crop_type'),
        Index('idx_crop_season', 'growing_season'),
        Index('idx_crop_climate', 'climate_zones'),
    )

# Enhanced Disease Detection Model
class DiseaseDetection(Base):
    __tablename__ = "disease_detections"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    crop_name = Column(String(100), nullable=False, index=True)
    disease_name = Column(String(150), nullable=False, index=True)
    confidence_score = Column(Float, index=True)
    symptoms = Column(ARRAY(String))
    image_path = Column(String(500))
    image_analysis = Column(JSONB)
    severity_level = Column(String(20), index=True)
    treatment_recommendations = Column(ARRAY(String))
    prevention_measures = Column(ARRAY(String))
    affected_area_percentage = Column(Float)
    detection_method = Column(String(50))
    model_used = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    user = relationship("User")
    
    __table_args__ = (
        Index('idx_disease_crop_severity', 'crop_name', 'severity_level'),
        Index('idx_disease_confidence', 'confidence_score'),
        Index('idx_disease_created', 'created_at'),
    )

# Enhanced Soil Health Data Model
class SoilHealthData(Base):
    __tablename__ = "soil_health_data"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    location_lat = Column(Float, nullable=False, index=True)
    location_lng = Column(Float, nullable=False, index=True)
    location_name = Column(String(100))
    test_date = Column(DateTime(timezone=True), nullable=False, index=True)
    soil_type = Column(String(100), index=True)
    ph_level = Column(Float, index=True)
    organic_matter = Column(Float)
    nitrogen = Column(Float)
    phosphorus = Column(Float)
    potassium = Column(Float)
    calcium = Column(Float)
    magnesium = Column(Float)
    sulfur = Column(Float)
    micronutrients = Column(JSONB)
    soil_texture = Column(String(50))
    water_holding_capacity = Column(Float)
    drainage_class = Column(String(50))
    salinity = Column(Float)
    recommendations = Column(ARRAY(String))
    improvement_strategies = Column(JSONB)
    next_test_recommended = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_soil_location_date', 'location_lat', 'location_lng', 'test_date'),
        Index('idx_soil_ph', 'ph_level'),
        Index('idx_soil_type', 'soil_type'),
        UniqueConstraint('location_lat', 'location_lng', 'test_date', name='unique_soil_location_date'),
    )

# Enhanced Market Data Model
class MarketData(Base):
    __tablename__ = "market_data"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    crop_name = Column(String(100), nullable=False, index=True)
    market_name = Column(String(150), nullable=False, index=True)
    state = Column(String(50), index=True)
    district = Column(String(50), index=True)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    min_price = Column(Float, index=True)
    max_price = Column(Float, index=True)
    modal_price = Column(Float, index=True)
    quantity_traded = Column(Float)
    unit = Column(String(20))
    price_trend = Column(String(20))  # increasing, decreasing, stable
    market_sentiment = Column(String(20))
    demand_supply_ratio = Column(Float)
    source = Column(String(100))
    data_quality = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        Index('idx_market_crop_date', 'crop_name', 'date'),
        Index('idx_market_location', 'state', 'district'),
        Index('idx_market_price_trend', 'price_trend'),
        UniqueConstraint('crop_name', 'market_name', 'date', name='unique_market_data'),
    )

# Enhanced Policy Data Model
class PolicyData(Base):
    __tablename__ = "policy_data"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    scheme_name = Column(String(200), nullable=False, index=True)
    scheme_id = Column(String(100), unique=True, index=True)
    scheme_type = Column(String(100), index=True)
    implementing_agency = Column(String(150))
    applicable_states = Column(ARRAY(String))
    applicable_districts = Column(ARRAY(String))
    target_beneficiaries = Column(ARRAY(String))
    eligibility_criteria = Column(JSONB)
    benefits = Column(ARRAY(String))
    financial_assistance = Column(JSONB)
    application_process = Column(JSONB)
    required_documents = Column(ARRAY(String))
    contact_information = Column(JSONB)
    website_url = Column(String(500))
    last_updated = Column(DateTime(timezone=True), index=True)
    validity_period = Column(JSONB)
    status = Column(String(20), index=True)  # active, inactive, expired
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    __table_args__ = (
        Index('idx_policy_type_status', 'scheme_type', 'status'),
        Index('idx_policy_states', 'applicable_states'),
        Index('idx_policy_updated', 'last_updated'),
    )

# Enhanced Farm Data Model
class FarmData(Base):
    __tablename__ = "farm_data"
    
    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    farm_name = Column(String(150))
    farm_type = Column(String(50), index=True)  # organic, conventional, mixed
    total_area = Column(Float)  # in acres
    irrigated_area = Column(Float)
    rainfed_area = Column(Float)
    soil_type = Column(String(100))
    crops_grown = Column(JSONB)
    livestock = Column(JSONB)
    equipment = Column(ARRAY(String))
    irrigation_system = Column(String(100))
    water_source = Column(String(100))
    farm_income = Column(Float)
    expenses = Column(JSONB)
    challenges = Column(ARRAY(String))
    goals = Column(ARRAY(String))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="farm_data")
    
    __table_args__ = (
        Index('idx_farm_type_area', 'farm_type', 'total_area'),
        Index('idx_farm_crops', 'crops_grown'),
        CheckConstraint('total_area >= 0', name='check_total_area_positive'),
    )

# Analytics and Insights Models
class UserAnalytics(Base):
    __tablename__ = "user_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    session_id = Column(String(100), index=True)
    page_visited = Column(String(100), index=True)
    action_performed = Column(String(100), index=True)
    query_type = Column(String(50), index=True)
    response_time = Column(Integer)
    satisfaction_score = Column(Integer)
    device_info = Column(JSONB)
    location_info = Column(JSONB)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    __table_args__ = (
        Index('idx_analytics_user_time', 'user_id', 'timestamp'),
        Index('idx_analytics_action', 'action_performed'),
        Index('idx_analytics_query_type', 'query_type'),
    )

# Enhanced Caching Functions
class CacheManager:
    """Advanced caching manager with TTL and compression"""
    
    @staticmethod
    def cache_set(key: str, value: Any, ttl: Optional[int] = None, compress: bool = False) -> bool:
        """Set cache with optional compression and TTL"""
        try:
            if compress and isinstance(value, str) and len(value) > 1000:
                # Simple compression for large strings
                import gzip
                compressed_value = gzip.compress(value.encode('utf-8'))
                redis_client.setex(f"{key}:compressed", ttl or settings.cache_ttl_default, compressed_value)
                redis_client.setex(f"{key}:compressed_flag", ttl or settings.cache_ttl_default, "1")
                return True
            
            serialized_value = json.dumps(value, default=str)
            redis_client.setex(key, ttl or settings.cache_ttl_default, serialized_value)
            return True
        except Exception as e:
            logger.error(f"Cache set error: {e}")
            return False
    
    @staticmethod
    def cache_get(key: str, decompress: bool = False) -> Any:
        """Get cache with optional decompression"""
        try:
            # Check if value is compressed
            if decompress and redis_client.exists(f"{key}:compressed_flag"):
                compressed_value = redis_client.get(f"{key}:compressed")
                if compressed_value:
                    import gzip
                    decompressed_value = gzip.decompress(compressed_value).decode('utf-8')
                    return json.loads(decompressed_value)
            
            value = redis_client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Cache get error: {e}")
            return None
    
    @staticmethod
    def cache_delete(key: str) -> bool:
        """Delete cache and related compressed data"""
        try:
            redis_client.delete(key)
            redis_client.delete(f"{key}:compressed")
            redis_client.delete(f"{key}:compressed_flag")
            return True
        except Exception as e:
            logger.error(f"Cache delete error: {e}")
            return False
    
    @staticmethod
    def cache_exists(key: str) -> bool:
        """Check if cache exists"""
        try:
            return bool(redis_client.exists(key))
        except Exception as e:
            logger.error(f"Cache exists error: {e}")
            return False
    
    @staticmethod
    def cache_ttl(key: str) -> int:
        """Get remaining TTL for a key"""
        try:
            return redis_client.ttl(key)
        except Exception as e:
            logger.error(f"Cache TTL error: {e}")
            return -1
    
    @staticmethod
    def cache_pattern_delete(pattern: str) -> int:
        """Delete all keys matching a pattern"""
        try:
            keys = redis_client.keys(pattern)
            if keys:
                return redis_client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Cache pattern delete error: {e}")
            return 0

# Initialize cache manager
cache = CacheManager()

# Legacy functions for backward compatibility
def cache_set(key: str, value: Any, ttl: int = None) -> bool:
    return cache.cache_set(key, value, ttl)

def cache_get(key: str) -> Any:
    return cache.cache_get(key)

def cache_delete(key: str) -> bool:
    return cache.cache_delete(key)

def cache_exists(key: str) -> bool:
    return cache.cache_exists(key)

# Database initialization
def init_db():
    """Initialize database tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        raise

# Database health check
def check_db_health() -> Dict[str, Any]:
    """Check database health and connection"""
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            result.fetchone()
        
        # Check Redis
        redis_client.ping()
        
        return {
            "status": "healthy",
            "database": "connected",
            "redis": "connected",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

# Cleanup old data
def cleanup_old_data():
    """Clean up old data based on retention policies"""
    try:
        with get_db_context() as db:
            # Clean up old weather data (keep 1 year)
            one_year_ago = datetime.utcnow() - timedelta(days=365)
            db.execute(
                text("DELETE FROM weather_data WHERE timestamp < :date"),
                {"date": one_year_ago}
            )
            
            # Clean up old analytics (keep 6 months)
            six_months_ago = datetime.utcnow() - timedelta(days=180)
            db.execute(
                text("DELETE FROM user_analytics WHERE timestamp < :date"),
                {"date": six_months_ago}
            )
            
            db.commit()
            logger.info("Old data cleanup completed")
    except Exception as e:
        logger.error(f"Data cleanup error: {e}")

# Initialize database on import
if __name__ == "__main__":
    init_db()
