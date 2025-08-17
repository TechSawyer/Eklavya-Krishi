import logging
import structlog
import time
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Callable
from functools import wraps
from contextlib import contextmanager
import traceback
import psutil
import os

from prometheus_client import Counter, Histogram, Gauge, Summary, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Request, Response
from fastapi.responses import PlainTextResponse

from .config import settings

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

# Prometheus metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status_code']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

REQUEST_SIZE = Histogram(
    'http_request_size_bytes',
    'HTTP request size in bytes',
    ['method', 'endpoint']
)

RESPONSE_SIZE = Histogram(
    'http_response_size_bytes',
    'HTTP response size in bytes',
    ['method', 'endpoint']
)

ACTIVE_CONNECTIONS = Gauge(
    'http_active_connections',
    'Number of active HTTP connections'
)

ERROR_COUNT = Counter(
    'http_errors_total',
    'Total HTTP errors',
    ['method', 'endpoint', 'error_type']
)

AI_QUERY_COUNT = Counter(
    'ai_queries_total',
    'Total AI queries processed',
    ['query_type', 'language', 'model_used']
)

AI_QUERY_DURATION = Histogram(
    'ai_query_duration_seconds',
    'AI query processing duration in seconds',
    ['query_type', 'model_used']
)

AI_QUERY_CONFIDENCE = Histogram(
    'ai_query_confidence_score',
    'AI query confidence scores',
    ['query_type', 'model_used']
)

DATABASE_OPERATIONS = Counter(
    'database_operations_total',
    'Total database operations',
    ['operation_type', 'table_name']
)

DATABASE_OPERATION_DURATION = Histogram(
    'database_operation_duration_seconds',
    'Database operation duration in seconds',
    ['operation_type', 'table_name']
)

CACHE_HIT_RATIO = Gauge(
    'cache_hit_ratio',
    'Cache hit ratio percentage'
)

SYSTEM_MEMORY_USAGE = Gauge(
    'system_memory_usage_bytes',
    'System memory usage in bytes'
)

SYSTEM_CPU_USAGE = Gauge(
    'system_cpu_usage_percent',
    'System CPU usage percentage'
)

class PerformanceMonitor:
    """Performance monitoring and metrics collection"""
    
    def __init__(self):
        self.start_time = time.time()
        self.request_times = []
        self.error_counts = {}
        self.cache_stats = {'hits': 0, 'misses': 0}
        
    def record_request(self, method: str, endpoint: str, duration: float, status_code: int):
        """Record HTTP request metrics"""
        REQUEST_COUNT.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
        REQUEST_DURATION.labels(method=method, endpoint=endpoint).observe(duration)
        
        # Store for internal statistics
        self.request_times.append(duration)
        if len(self.request_times) > 1000:  # Keep last 1000 requests
            self.request_times.pop(0)
    
    def record_error(self, method: str, endpoint: str, error_type: str):
        """Record error metrics"""
        ERROR_COUNT.labels(method=method, endpoint=endpoint, error_type=error_type).inc()
        
        # Update internal error counts
        key = f"{method}:{endpoint}:{error_type}"
        self.error_counts[key] = self.error_counts.get(key, 0) + 1
    
    def record_ai_query(self, query_type: str, language: str, model_used: str, duration: float, confidence: float):
        """Record AI query metrics"""
        AI_QUERY_COUNT.labels(query_type=query_type, language=language, model_used=model_used).inc()
        AI_QUERY_DURATION.labels(query_type=query_type, model_used=model_used).observe(duration)
        AI_QUERY_CONFIDENCE.labels(query_type=query_type, model_used=model_used).observe(confidence)
    
    def record_database_operation(self, operation_type: str, table_name: str, duration: float):
        """Record database operation metrics"""
        DATABASE_OPERATIONS.labels(operation_type=operation_type, table_name=table_name).inc()
        DATABASE_OPERATION_DURATION.labels(operation_type=operation_type, table_name=table_name).observe(duration)
    
    def record_cache_hit(self, hit: bool):
        """Record cache hit/miss"""
        if hit:
            self.cache_stats['hits'] += 1
        else:
            self.cache_stats['misses'] += 1
        
        # Calculate and update hit ratio
        total = self.cache_stats['hits'] + self.cache_stats['misses']
        if total > 0:
            hit_ratio = (self.cache_stats['hits'] / total) * 100
            CACHE_HIT_RATIO.set(hit_ratio)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current performance statistics"""
        uptime = time.time() - self.start_time
        
        # Calculate request statistics
        if self.request_times:
            avg_response_time = sum(self.request_times) / len(self.request_times)
            min_response_time = min(self.request_times)
            max_response_time = max(self.request_times)
        else:
            avg_response_time = min_response_time = max_response_time = 0
        
        # Calculate cache statistics
        total_cache_ops = self.cache_stats['hits'] + self.cache_stats['misses']
        cache_hit_ratio = (self.cache_stats['hits'] / total_cache_ops * 100) if total_cache_ops > 0 else 0
        
        return {
            "uptime_seconds": uptime,
            "total_requests": len(self.request_times),
            "average_response_time": avg_response_time,
            "min_response_time": min_response_time,
            "max_response_time": max_response_time,
            "error_counts": self.error_counts,
            "cache_hit_ratio": cache_hit_ratio,
            "cache_hits": self.cache_stats['hits'],
            "cache_misses": self.cache_stats['misses']
        }

class SystemMonitor:
    """System resource monitoring"""
    
    @staticmethod
    def get_system_metrics() -> Dict[str, Any]:
        """Get current system metrics"""
        try:
            # Memory usage
            memory = psutil.virtual_memory()
            SYSTEM_MEMORY_USAGE.set(memory.used)
            
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            SYSTEM_CPU_USAGE.set(cpu_percent)
            
            # Disk usage
            disk = psutil.disk_usage('/')
            
            # Network I/O
            network = psutil.net_io_counters()
            
            return {
                "memory": {
                    "total": memory.total,
                    "available": memory.available,
                    "used": memory.used,
                    "percent": memory.percent
                },
                "cpu": {
                    "percent": cpu_percent,
                    "count": psutil.cpu_count()
                },
                "disk": {
                    "total": disk.total,
                    "used": disk.used,
                    "free": disk.free,
                    "percent": (disk.used / disk.total) * 100
                },
                "network": {
                    "bytes_sent": network.bytes_sent,
                    "bytes_recv": network.bytes_recv,
                    "packets_sent": network.packets_sent,
                    "packets_recv": network.packets_recv
                }
            }
        except Exception as e:
            logging.error(f"Failed to get system metrics: {e}")
            return {}

class LoggingMiddleware:
    """FastAPI middleware for request logging and monitoring"""
    
    def __init__(self, app, monitor: PerformanceMonitor):
        self.app = app
        self.monitor = monitor
        self.logger = structlog.get_logger()
    
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        
        start_time = time.time()
        request = Request(scope)
        
        # Log request start
        self.logger.info(
            "Request started",
            method=request.method,
            url=str(request.url),
            client_ip=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent")
        )
        
        # Track active connections
        ACTIVE_CONNECTIONS.inc()
        
        try:
            # Process request
            await self.app(scope, receive, send)
            
            # Calculate duration
            duration = time.time() - start_time
            
            # Record metrics
            self.monitor.record_request(
                method=request.method,
                endpoint=request.url.path,
                duration=duration,
                status_code=200  # Default success
            )
            
            # Log successful request
            self.logger.info(
                "Request completed",
                method=request.method,
                url=str(request.url),
                duration=duration,
                status_code=200
            )
            
        except Exception as e:
            # Calculate duration
            duration = time.time() - start_time
            
            # Record error metrics
            self.monitor.record_error(
                method=request.method,
                endpoint=request.url.path,
                error_type=type(e).__name__
            )
            
            # Log error
            self.logger.error(
                "Request failed",
                method=request.method,
                url=str(request.url),
                duration=duration,
                error=str(e),
                traceback=traceback.format_exc()
            )
            
            raise
        finally:
            # Decrease active connections
            ACTIVE_CONNECTIONS.dec()

def performance_monitor(func: Callable) -> Callable:
    """Decorator to monitor function performance"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start_time
            
            # Log performance
            logger = structlog.get_logger()
            logger.info(
                "Function completed",
                function=func.__name__,
                duration=duration,
                success=True
            )
            
            return result
            
        except Exception as e:
            duration = time.time() - start_time
            
            # Log error
            logger = structlog.get_logger()
            logger.error(
                "Function failed",
                function=func.__name__,
                duration=duration,
                error=str(e),
                success=False
            )
            
            raise
    
    return wrapper

@contextmanager
def database_operation_monitor(operation_type: str, table_name: str):
    """Context manager to monitor database operations"""
    start_time = time.time()
    
    try:
        yield
        duration = time.time() - start_time
        
        # Record successful operation
        DATABASE_OPERATIONS.labels(operation_type=operation_type, table_name=table_name).inc()
        DATABASE_OPERATION_DURATION.labels(operation_type=operation_type, table_name=table_name).observe(duration)
        
    except Exception as e:
        duration = time.time() - start_time
        
        # Record failed operation
        DATABASE_OPERATIONS.labels(operation_type=operation_type, table_name=table_name).inc()
        DATABASE_OPERATION_DURATION.labels(operation_type=operation_type, table_name=table_name).observe(duration)
        
        # Log error
        logger = structlog.get_logger()
        logger.error(
            "Database operation failed",
            operation_type=operation_type,
            table_name=table_name,
            duration=duration,
            error=str(e)
        )
        
        raise

class HealthChecker:
    """Application health checking"""
    
    def __init__(self, monitor: PerformanceMonitor):
        self.monitor = monitor
        self.start_time = datetime.utcnow()
    
    def check_health(self) -> Dict[str, Any]:
        """Check overall application health"""
        try:
            # Get system metrics
            system_metrics = SystemMonitor.get_system_metrics()
            
            # Get performance statistics
            performance_stats = self.monitor.get_statistics()
            
            # Check critical thresholds
            health_status = "healthy"
            warnings = []
            
            # Memory usage check
            if system_metrics.get("memory", {}).get("percent", 0) > 90:
                health_status = "warning"
                warnings.append("High memory usage")
            
            # CPU usage check
            if system_metrics.get("cpu", {}).get("percent", 0) > 90:
                health_status = "warning"
                warnings.append("High CPU usage")
            
            # Response time check
            if performance_stats.get("average_response_time", 0) > 5.0:
                health_status = "warning"
                warnings.append("High average response time")
            
            # Cache hit ratio check
            if performance_stats.get("cache_hit_ratio", 0) < 50:
                health_status = "warning"
                warnings.append("Low cache hit ratio")
            
            return {
                "status": health_status,
                "timestamp": datetime.utcnow().isoformat(),
                "uptime": performance_stats.get("uptime_seconds", 0),
                "system": system_metrics,
                "performance": performance_stats,
                "warnings": warnings
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }

# Global instances
performance_monitor = PerformanceMonitor()
health_checker = HealthChecker(performance_monitor)

# Prometheus metrics endpoint
async def metrics_endpoint():
    """Prometheus metrics endpoint"""
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )

# Health check endpoint
async def health_endpoint():
    """Application health check endpoint"""
    health_data = health_checker.check_health()
    
    if health_data["status"] == "healthy":
        return {"status": "healthy", "data": health_data}
    elif health_data["status"] == "warning":
        return {"status": "warning", "data": health_data}
    else:
        return {"status": "unhealthy", "data": health_data}

# Structured logging setup
def setup_logging():
    """Setup structured logging configuration"""
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # Set specific logger levels
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("fastapi").setLevel(logging.INFO)
    
    # Create log directory if it doesn't exist
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # File handler for application logs
    file_handler = logging.FileHandler(f"{log_dir}/application.log")
    file_handler.setLevel(logging.INFO)
    
    # Console handler for development
    if settings.is_development():
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        logging.getLogger().addHandler(console_handler)
    
    logging.getLogger().addHandler(file_handler)
    
    logger = structlog.get_logger()
    logger.info("Logging system initialized", level=settings.log_level)

# Initialize logging
setup_logging()
