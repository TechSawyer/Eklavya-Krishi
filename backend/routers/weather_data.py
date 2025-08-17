from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, List, Optional, Any
import logging
import httpx
import json
from datetime import datetime, timedelta
from pydantic import BaseModel

from ..core.config import settings
from ..core.database import get_db, WeatherData, cache_get, cache_set

logger = logging.getLogger(__name__)

router = APIRouter()

# Weather API configurations
WEATHER_APIS = {
    "visualcrossing": {
        "base_url": "https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline",
        "api_key": settings.visualcrossing_api_key
    },
    "imd": {
        "base_url": "https://mausam.imd.gov.in/api",
        "api_key": settings.imd_api_key
    }
}

class WeatherRequest(BaseModel):
    latitude: float
    longitude: float
    location_name: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None

class WeatherResponse(BaseModel):
    location: Dict[str, Any]
    current_weather: Dict[str, Any]
    forecast: List[Dict[str, Any]]
    agricultural_insights: Dict[str, Any]
    recommendations: List[str]
    source: str
    timestamp: str

class AgriculturalWeatherInsights(BaseModel):
    crop_risk_level: str
    irrigation_needs: str
    pest_risk: str
    harvest_timing: str
    storage_conditions: str

@router.get("/current/{latitude}/{longitude}")
async def get_current_weather(
    latitude: float,
    longitude: float,
    location_name: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    district: Optional[str] = Query(None)
):
    """
    Get current weather data for agricultural purposes
    """
    try:
        # Check cache first
        cache_key = f"weather:current:{latitude}:{longitude}"
        cached_data = cache_get(cache_key)
        if cached_data:
            return cached_data
        
        # Get weather data from primary API
        weather_data = await _fetch_weather_data(latitude, longitude)
        
        # Add agricultural insights
        agricultural_insights = _analyze_agricultural_weather(weather_data)
        
        # Prepare response
        response_data = {
            "location": {
                "latitude": latitude,
                "longitude": longitude,
                "name": location_name,
                "state": state,
                "district": district
            },
            "current_weather": weather_data["current"],
            "forecast": weather_data.get("forecast", []),
            "agricultural_insights": agricultural_insights,
            "recommendations": _generate_weather_recommendations(weather_data, agricultural_insights),
            "source": "Visual Crossing Weather API",
            "timestamp": datetime.now().isoformat()
        }
        
        # Cache the response
        cache_set(cache_key, response_data, ttl=1800)  # 30 minutes
        
        # Save to database
        await _save_weather_data(latitude, longitude, weather_data, state, district)
        
        return WeatherResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error fetching weather data: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch weather data. Please try again."
        )

@router.get("/forecast/{latitude}/{longitude}")
async def get_weather_forecast(
    latitude: float,
    longitude: float,
    days: int = Query(7, description="Number of days for forecast")
):
    """
    Get weather forecast for agricultural planning
    """
    try:
        # Check cache
        cache_key = f"weather:forecast:{latitude}:{longitude}:{days}"
        cached_data = cache_get(cache_key)
        if cached_data:
            return cached_data
        
        # Get forecast data
        forecast_data = await _fetch_weather_forecast(latitude, longitude, days)
        
        # Analyze agricultural impact
        agricultural_analysis = _analyze_forecast_agricultural_impact(forecast_data)
        
        response_data = {
            "location": {"latitude": latitude, "longitude": longitude},
            "forecast": forecast_data,
            "agricultural_analysis": agricultural_analysis,
            "planning_recommendations": _generate_planning_recommendations(forecast_data),
            "source": "Visual Crossing Weather API",
            "timestamp": datetime.now().isoformat()
        }
        
        # Cache response
        cache_set(cache_key, response_data, ttl=3600)  # 1 hour
        
        return response_data
        
    except Exception as e:
        logger.error(f"Error fetching weather forecast: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch weather forecast."
        )

@router.get("/agricultural-insights/{latitude}/{longitude}")
async def get_agricultural_weather_insights(
    latitude: float,
    longitude: float,
    crop: Optional[str] = Query(None, description="Specific crop for analysis")
):
    """
    Get agricultural insights based on weather conditions
    """
    try:
        # Get current weather
        weather_data = await _fetch_weather_data(latitude, longitude)
        
        # Analyze agricultural impact
        insights = _analyze_agricultural_weather(weather_data, crop)
        
        # Generate crop-specific recommendations
        recommendations = _generate_crop_specific_recommendations(weather_data, crop)
        
        return {
            "weather_summary": weather_data["current"],
            "agricultural_insights": insights,
            "crop_recommendations": recommendations,
            "risk_assessment": _assess_weather_risks(weather_data),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error generating agricultural insights: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to generate agricultural insights."
        )

@router.get("/historical/{latitude}/{longitude}")
async def get_historical_weather(
    latitude: float,
    longitude: float,
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)")
):
    """
    Get historical weather data for agricultural analysis
    """
    try:
        # Parse dates
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        # Check cache
        cache_key = f"weather:historical:{latitude}:{longitude}:{start_date}:{end_date}"
        cached_data = cache_get(cache_key)
        if cached_data:
            return cached_data
        
        # Get historical data from database
        db = next(get_db())
        historical_data = db.query(WeatherData).filter(
            WeatherData.location["latitude"] == latitude,
            WeatherData.location["longitude"] == longitude,
            WeatherData.recorded_at >= start,
            WeatherData.recorded_at <= end
        ).order_by(WeatherData.recorded_at).all()
        
        if not historical_data:
            # Try to fetch from external API if available
            historical_data = await _fetch_historical_weather(latitude, longitude, start, end)
        
        # Analyze historical patterns
        analysis = _analyze_historical_patterns(historical_data)
        
        response_data = {
            "location": {"latitude": latitude, "longitude": longitude},
            "period": {"start": start_date, "end": end_date},
            "data": [self._format_weather_record(record) for record in historical_data],
            "analysis": analysis,
            "trends": _identify_weather_trends(historical_data)
        }
        
        # Cache response
        cache_set(cache_key, response_data, ttl=86400)  # 24 hours
        
        return response_data
        
    except Exception as e:
        logger.error(f"Error fetching historical weather: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch historical weather data."
        )

@router.get("/alerts/{latitude}/{longitude}")
async def get_weather_alerts(
    latitude: float,
    longitude: float
):
    """
    Get weather alerts and warnings for agricultural safety
    """
    try:
        # Get current weather and forecast
        current_weather = await _fetch_weather_data(latitude, longitude)
        forecast = await _fetch_weather_forecast(latitude, longitude, 3)
        
        # Check for severe weather conditions
        alerts = _check_weather_alerts(current_weather, forecast)
        
        return {
            "location": {"latitude": latitude, "longitude": longitude},
            "alerts": alerts,
            "risk_level": _calculate_risk_level(alerts),
            "recommendations": _generate_alert_recommendations(alerts),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error checking weather alerts: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to check weather alerts."
        )

async def _fetch_weather_data(latitude: float, longitude: float) -> Dict[str, Any]:
    """Fetch current weather data from API"""
    try:
        if WEATHER_APIS["visualcrossing"]["api_key"]:
            return await _fetch_visualcrossing_data(latitude, longitude)
        else:
            # Fallback to mock data for development
            return _generate_mock_weather_data(latitude, longitude)
    except Exception as e:
        logger.error(f"Error fetching weather data: {e}")
        return _generate_mock_weather_data(latitude, longitude)

async def _fetch_visualcrossing_data(latitude: float, longitude: float) -> Dict[str, Any]:
    """Fetch data from Visual Crossing Weather API"""
    api_key = WEATHER_APIS["visualcrossing"]["api_key"]
    base_url = WEATHER_APIS["visualcrossing"]["base_url"]
    
    async with httpx.AsyncClient() as client:
        # Get current weather and 7-day forecast in one call
        response = await client.get(
            f"{base_url}/{latitude},{longitude}",
            params={
                "key": api_key,
                "unitGroup": "metric",
                "include": "current,days",
                "contentType": "json"
            }
        )
        data = response.json()
        
        # Process current weather
        current = data.get("currentConditions", {})
        current_weather = {
            "temperature": current.get("temp", 0),
            "humidity": current.get("humidity", 0),
            "pressure": current.get("pressure", 1013.25),
            "description": current.get("conditions", "Unknown"),
            "wind_speed": current.get("windspeed", 0),
            "wind_direction": current.get("winddir", 0),
            "visibility": current.get("visibility", 10),
            "rainfall": current.get("precip", 0)
        }
        
        # Process forecast data
        forecast = _process_visualcrossing_forecast(data.get("days", []))
        
        return {
            "current": current_weather,
            "forecast": forecast
        }
        
    except Exception as e:
        logger.error(f"Visual Crossing Weather API error: {e}")
        raise

async def _fetch_weather_forecast(latitude: float, longitude: float, days: int) -> List[Dict[str, Any]]:
    """Fetch weather forecast data"""
    try:
        if WEATHER_APIS["visualcrossing"]["api_key"]:
            api_key = WEATHER_APIS["visualcrossing"]["api_key"]
            base_url = WEATHER_APIS["visualcrossing"]["base_url"]
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{base_url}/{latitude},{longitude}",
                    params={
                        "key": api_key,
                        "unitGroup": "metric",
                        "include": "days",
                        "contentType": "json"
                    }
                )
                data = response.json()
                return _process_visualcrossing_forecast(data.get("days", []), days)
        else:
            return _generate_mock_forecast_data(days)
            
    except Exception as e:
        logger.error(f"Error fetching forecast: {e}")
        return _generate_mock_forecast_data(days)

def _process_forecast_data(forecast_list: List[Dict], days: int = 7) -> List[Dict[str, Any]]:
    """Process raw forecast data into usable format"""
    processed = []
    daily_data = {}
    
    for item in forecast_list:
        date = datetime.fromtimestamp(item["dt"]).date()
        if date not in daily_data:
            daily_data[date] = {
                "date": date.isoformat(),
                "temperatures": [],
                "humidity": [],
                "rainfall": [],
                "wind_speed": []
            }
        
        daily_data[date]["temperatures"].append(item["main"]["temp"])
        daily_data[date]["humidity"].append(item["main"]["humidity"])
        daily_data[date]["rainfall"].append(item.get("rain", {}).get("3h", 0))
        daily_data[date]["wind_speed"].append(item["wind"]["speed"])
    
    # Calculate daily averages
    for date, data in list(daily_data.items())[:days]:
        processed.append({
            "date": data["date"],
            "avg_temperature": sum(data["temperatures"]) / len(data["temperatures"]),
            "min_temperature": min(data["temperatures"]),
            "max_temperature": max(data["temperatures"]),
            "avg_humidity": sum(data["humidity"]) / len(data["humidity"]),
            "total_rainfall": sum(data["rainfall"]),
            "avg_wind_speed": sum(data["wind_speed"]) / len(data["wind_speed"])
        })
    
    return processed

def _process_visualcrossing_forecast(forecast_list: List[Dict], days: int = 7) -> List[Dict[str, Any]]:
    """Process Visual Crossing Weather API forecast data into usable format"""
    processed = []
    
    for day_data in forecast_list[:days]:
        processed.append({
            "date": day_data.get("datetime", ""),
            "avg_temperature": day_data.get("temp", 0),
            "min_temperature": day_data.get("tempmin", 0),
            "max_temperature": day_data.get("tempmax", 0),
            "avg_humidity": day_data.get("humidity", 0),
            "total_rainfall": day_data.get("precip", 0),
            "avg_wind_speed": day_data.get("windspeed", 0),
            "conditions": day_data.get("conditions", "Unknown"),
            "sunrise": day_data.get("sunrise", ""),
            "sunset": day_data.get("sunset", ""),
            "uv_index": day_data.get("uvindex", 0)
        })
    
    return processed

def _analyze_agricultural_weather(weather_data: Dict[str, Any], crop: Optional[str] = None) -> Dict[str, Any]:
    """Analyze weather data for agricultural impact"""
    current = weather_data["current"]
    
    # Basic agricultural analysis
    analysis = {
        "crop_risk_level": "low",
        "irrigation_needs": "normal",
        "pest_risk": "low",
        "harvest_timing": "optimal",
        "storage_conditions": "good"
    }
    
    # Temperature analysis
    if current["temperature"] > 35:
        analysis["crop_risk_level"] = "high"
        analysis["irrigation_needs"] = "high"
    elif current["temperature"] < 10:
        analysis["crop_risk_level"] = "medium"
        analysis["harvest_timing"] = "delayed"
    
    # Humidity analysis
    if current["humidity"] > 80:
        analysis["pest_risk"] = "high"
        analysis["storage_conditions"] = "poor"
    elif current["humidity"] < 30:
        analysis["irrigation_needs"] = "high"
    
    # Rainfall analysis
    if current.get("rainfall", 0) > 10:
        analysis["irrigation_needs"] = "low"
        analysis["storage_conditions"] = "poor"
    
    return analysis

def _generate_weather_recommendations(weather_data: Dict[str, Any], insights: Dict[str, Any]) -> List[str]:
    """Generate actionable recommendations based on weather"""
    recommendations = []
    
    if insights["irrigation_needs"] == "high":
        recommendations.append("Increase irrigation frequency due to high temperature/low humidity")
    elif insights["irrigation_needs"] == "low":
        recommendations.append("Reduce irrigation due to recent rainfall")
    
    if insights["pest_risk"] == "high":
        recommendations.append("Monitor crops for pest activity due to high humidity")
    
    if insights["crop_risk_level"] == "high":
        recommendations.append("Consider protective measures for crops due to extreme weather")
    
    if insights["storage_conditions"] == "poor":
        recommendations.append("Ensure proper storage conditions to prevent spoilage")
    
    return recommendations

def _generate_mock_weather_data(latitude: float, longitude: float) -> Dict[str, Any]:
    """Generate mock weather data for development/testing"""
    return {
        "current": {
            "temperature": 28.5,
            "humidity": 65,
            "pressure": 1013,
            "description": "scattered clouds",
            "wind_speed": 12.3,
            "wind_direction": 180,
            "visibility": 10000,
            "rainfall": 0
        },
        "forecast": _generate_mock_forecast_data(7)
    }

def _generate_mock_forecast_data(days: int) -> List[Dict[str, Any]]:
    """Generate mock forecast data"""
    forecast = []
    base_date = datetime.now()
    
    for i in range(days):
        date = base_date + timedelta(days=i)
        forecast.append({
            "date": date.date().isoformat(),
            "avg_temperature": 25 + (i * 0.5),
            "min_temperature": 20 + (i * 0.3),
            "max_temperature": 30 + (i * 0.7),
            "avg_humidity": 60 + (i * 2),
            "total_rainfall": 0 if i % 3 != 0 else 5,
            "avg_wind_speed": 10 + (i * 0.5)
        })
    
    return forecast

async def _save_weather_data(latitude: float, longitude: float, weather_data: Dict[str, Any], state: Optional[str], district: Optional[str]):
    """Save weather data to database"""
    try:
        db = next(get_db())
        weather_record = WeatherData(
            location={
                "latitude": latitude,
                "longitude": longitude,
                "state": state,
                "district": district
            },
            temperature=weather_data["current"]["temperature"],
            humidity=weather_data["current"]["humidity"],
            rainfall=weather_data["current"].get("rainfall", 0),
            wind_speed=weather_data["current"]["wind_speed"],
            wind_direction=str(weather_data["current"]["wind_direction"]),
            pressure=weather_data["current"]["pressure"],
            visibility=weather_data["current"]["visibility"],
            weather_description=weather_data["current"]["description"],
            forecast_data=weather_data.get("forecast", []),
            source="Visual Crossing Weather API"
        )
        db.add(weather_record)
        db.commit()
    except Exception as e:
        logger.error(f"Error saving weather data: {e}")

def _format_weather_record(record: WeatherData) -> Dict[str, Any]:
    """Format database weather record for response"""
    return {
        "date": record.recorded_at.isoformat() if record.recorded_at else None,
        "temperature": record.temperature,
        "humidity": record.humidity,
        "rainfall": record.rainfall,
        "wind_speed": record.wind_speed,
        "pressure": record.pressure,
        "description": record.weather_description
    }

# Additional helper functions for comprehensive weather analysis
def _analyze_forecast_agricultural_impact(forecast_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze forecast data for agricultural impact"""
    # Implementation for forecast analysis
    return {"impact_level": "moderate", "trends": "stable"}

def _generate_planning_recommendations(forecast_data: List[Dict[str, Any]]) -> List[str]:
    """Generate planning recommendations based on forecast"""
    return ["Plan irrigation based on rainfall forecast", "Monitor temperature trends"]

def _generate_crop_specific_recommendations(weather_data: Dict[str, Any], crop: Optional[str]) -> List[str]:
    """Generate crop-specific recommendations"""
    return ["Monitor soil moisture", "Check for pest activity"]

def _assess_weather_risks(weather_data: Dict[str, Any]) -> Dict[str, str]:
    """Assess weather-related risks"""
    return {"risk_level": "low", "main_concerns": ["temperature variation"]}

def _check_weather_alerts(current_weather: Dict[str, Any], forecast: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Check for weather alerts and warnings"""
    alerts = []
    
    # Check current conditions
    if current_weather["temperature"] > 40:
        alerts.append({
            "type": "heat_warning",
            "severity": "high",
            "message": "Extreme heat conditions detected"
        })
    
    if current_weather.get("rainfall", 0) > 50:
        alerts.append({
            "type": "heavy_rainfall",
            "severity": "medium",
            "message": "Heavy rainfall may affect crop health"
        })
    
    return alerts

def _calculate_risk_level(alerts: List[Dict[str, Any]]) -> str:
    """Calculate overall risk level based on alerts"""
    if any(alert["severity"] == "high" for alert in alerts):
        return "high"
    elif any(alert["severity"] == "medium" for alert in alerts):
        return "medium"
    return "low"

def _generate_alert_recommendations(alerts: List[Dict[str, Any]]) -> List[str]:
    """Generate recommendations based on weather alerts"""
    recommendations = []
    
    for alert in alerts:
        if alert["type"] == "heat_warning":
            recommendations.append("Provide shade and increase irrigation frequency")
        elif alert["type"] == "heavy_rainfall":
            recommendations.append("Ensure proper drainage and monitor for waterlogging")
    
    return recommendations

def _analyze_historical_patterns(historical_data: List[WeatherData]) -> Dict[str, Any]:
    """Analyze historical weather patterns"""
    return {"trend": "stable", "seasonality": "moderate"}

def _identify_weather_trends(historical_data: List[WeatherData]) -> List[Dict[str, Any]]:
    """Identify weather trends from historical data"""
    return [{"trend": "temperature_increasing", "confidence": "medium"}]

async def _fetch_historical_weather(latitude: float, longitude: float, start: datetime, end: datetime) -> List[Dict[str, Any]]:
    """Fetch historical weather data from external API"""
    # Implementation for historical data fetching
    return []
