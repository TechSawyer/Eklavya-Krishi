from fastapi import FastAPI, HTTPException, Depends, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from typing import Optional, List
import json
import logging

from .routers import (
    agricultural_queries,
    weather_data,
    crop_analysis,
    market_intelligence,
    policy_updates,
    soil_health,
    multilingual_support
)
from .core.config import settings
from .core.database import engine, Base
from .core.security import get_current_user

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="🌾 Eklavya Krishi - AI Agricultural Advisor",
    description="Intelligent agricultural advisory system for Indian farmers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(
    agricultural_queries.router,
    prefix="/api/v1/queries",
    tags=["Agricultural Queries"]
)

app.include_router(
    weather_data.router,
    prefix="/api/v1/weather",
    tags=["Weather Data"]
)

app.include_router(
    crop_analysis.router,
    prefix="/api/v1/crops",
    tags=["Crop Analysis"]
)

app.include_router(
    market_intelligence.router,
    prefix="/api/v1/market",
    tags=["Market Intelligence"]
)

app.include_router(
    policy_updates.router,
    prefix="/api/v1/policies",
    tags=["Policy Updates"]
)

app.include_router(
    soil_health.router,
    prefix="/api/v1/soil",
    tags=["Soil Health"]
)

app.include_router(
    multilingual_support.router,
    prefix="/api/v1/language",
    tags=["Multilingual Support"]
)

@app.get("/", response_class=HTMLResponse)
async def root():
    """Welcome page for Eklavya Krishi"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>🌾 Eklavya Krishi - AI Agricultural Advisor</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
            .container { max-width: 800px; margin: 0 auto; text-align: center; }
            h1 { font-size: 3em; margin-bottom: 20px; }
            .features { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin: 40px 0; }
            .feature { background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; backdrop-filter: blur(10px); }
            .api-links { margin: 40px 0; }
            .api-links a { color: #ffd700; text-decoration: none; margin: 0 10px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🌾 Eklavya Krishi</h1>
            <p><strong>AI-Powered Agricultural Advisor for Indian Farmers</strong></p>
            
            <div class="features">
                <div class="feature">
                    <h3>🌍 Multilingual Support</h3>
                    <p>Hindi, English, and regional dialects</p>
                </div>
                <div class="feature">
                    <h3>📊 Multi-Modal Data</h3>
                    <p>Weather, soil, crops, market, and policy data</p>
                </div>
                <div class="feature">
                    <h3>🤖 AI Intelligence</h3>
                    <p>Context-aware recommendations and risk analysis</p>
                </div>
                <div class="feature">
                    <h3>📱 Accessibility</h3>
                    <p>Offline-first design for rural areas</p>
                </div>
            </div>
            
            <div class="api-links">
                <a href="/docs">📚 API Documentation</a>
                <a href="/redoc">📖 ReDoc</a>
            </div>
            
            <p><em>Empowering farmers with intelligent agricultural decisions</em></p>
        </div>
    </body>
    </html>
    """

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Eklavya Krishi AI",
        "version": "1.0.0"
    }

@app.get("/api/v1/features")
async def get_features():
    """Get available features of the system"""
    return {
        "multilingual_support": ["Hindi", "English", "Regional Dialects"],
        "data_sources": [
            "Weather Data",
            "Soil Health",
            "Crop Information",
            "Market Prices",
            "Government Policies"
        ],
        "ai_capabilities": [
            "Natural Language Processing",
            "Image Analysis",
            "Risk Assessment",
            "Recommendation Engine"
        ],
        "accessibility": [
            "Web Interface",
            "Mobile App",
            "Voice Interface",
            "SMS Support",
            "Offline Mode"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
