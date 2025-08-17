from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, List, Optional, Any
import logging
from pydantic import BaseModel

from ..core.database import get_db, SoilHealthData, cache_get, cache_set

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/test/{latitude}/{longitude}")
async def get_soil_health(
    latitude: float,
    longitude: float,
    depth: Optional[str] = Query("0-15cm", description="Soil depth for testing")
):
    """Get soil health data for a location"""
    try:
        soil_data = await _get_soil_health_data(latitude, longitude, depth)
        return soil_data
    except Exception as e:
        logger.error(f"Error fetching soil health: {e}")
        raise HTTPException(status_code=500, detail="Unable to fetch soil health data")

@router.get("/recommendations/{latitude}/{longitude}")
async def get_soil_recommendations(
    latitude: float,
    longitude: float,
    crop_name: Optional[str] = Query(None, description="Crop for specific recommendations")
):
    """Get soil improvement recommendations"""
    try:
        recommendations = await _generate_soil_recommendations(latitude, longitude, crop_name)
        return recommendations
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail="Unable to generate soil recommendations")

async def _get_soil_health_data(latitude: float, longitude: float, depth: str) -> Dict[str, Any]:
    """Get soil health data for a location"""
    
    # Mock soil health data
    soil_data = {
        "location": {"latitude": latitude, "longitude": longitude},
        "depth": depth,
        "ph_level": 6.8,
        "nitrogen": 280,
        "phosphorus": 45,
        "potassium": 320,
        "organic_carbon": 0.8,
        "soil_type": "loam",
        "moisture_content": 18.5,
        "recommendations": [
            "Soil pH is optimal for most crops",
            "Nitrogen levels are adequate",
            "Consider adding phosphorus for better crop growth",
            "Potassium levels are good"
        ],
        "last_tested": "2024-01-15",
        "next_test_recommended": "2024-07-15"
    }
    
    return soil_data

async def _generate_soil_recommendations(
    latitude: float,
    longitude: float,
    crop_name: Optional[str]
) -> Dict[str, Any]:
    """Generate soil improvement recommendations"""
    
    # Mock recommendations
    recommendations = {
        "general_recommendations": [
            "Maintain soil pH between 6.0-7.0",
            "Add organic matter regularly",
            "Practice crop rotation",
            "Use balanced fertilizers"
        ],
        "crop_specific": {
            "rice": ["Maintain water level", "Add nitrogen fertilizers"],
            "wheat": ["Ensure good drainage", "Add phosphorus fertilizers"],
            "cotton": ["Maintain soil moisture", "Add potassium fertilizers"]
        } if crop_name else {},
        "improvement_measures": [
            "Add lime if pH is below 6.0",
            "Add sulfur if pH is above 7.5",
            "Use green manure crops",
            "Implement conservation tillage"
        ]
    }
    
    return recommendations
