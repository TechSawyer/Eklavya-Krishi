from fastapi import APIRouter, HTTPException, Depends, Query, File, UploadFile
from typing import Dict, List, Optional, Any
import logging
from pydantic import BaseModel
import cv2
import numpy as np
from PIL import Image
import io
from datetime import datetime

from ..core.database import get_db, CropData, DiseaseDetection, cache_get, cache_set
from ..core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

class CropRecommendationRequest(BaseModel):
    location: Dict[str, Any]
    soil_type: Optional[str] = None
    season: Optional[str] = None
    water_availability: Optional[str] = None
    farm_size: Optional[float] = None
    experience_level: Optional[str] = None

class CropRecommendationResponse(BaseModel):
    recommended_crops: List[Dict[str, Any]]
    alternative_crops: List[Dict[str, Any]]
    risk_assessment: Dict[str, Any]
    investment_requirements: Dict[str, Any]
    expected_yield: Dict[str, Any]

class DiseaseDetectionRequest(BaseModel):
    crop_name: str
    symptoms: List[str]
    image_description: Optional[str] = None
    location: Optional[Dict[str, Any]] = None

class DiseaseDetectionResponse(BaseModel):
    detected_disease: str
    confidence_score: float
    symptoms: List[str]
    treatment_recommendations: List[str]
    prevention_measures: List[str]
    severity_level: str
    expected_recovery_time: str

@router.get("/recommendations")
async def get_crop_recommendations(
    latitude: float = Query(..., description="Location latitude"),
    longitude: float = Query(..., description="Location longitude"),
    soil_type: Optional[str] = Query(None, description="Soil type"),
    season: Optional[str] = Query(None, description="Current season"),
    water_availability: Optional[str] = Query(None, description="Water availability"),
    farm_size: Optional[float] = Query(None, description="Farm size in hectares"),
    experience_level: Optional[str] = Query(None, description="Farmer experience level")
):
    """
    Get crop recommendations based on location and conditions
    """
    try:
        # Check cache
        cache_key = f"crop_recommendations:{latitude}:{longitude}:{soil_type}:{season}"
        cached_data = cache_get(cache_key)
        if cached_data:
            return cached_data
        
        # Get recommendations based on parameters
        recommendations = await _generate_crop_recommendations(
            latitude, longitude, soil_type, season, water_availability, farm_size, experience_level
        )
        
        # Cache the response
        cache_set(cache_key, recommendations, ttl=86400)  # 24 hours
        
        return recommendations
        
    except Exception as e:
        logger.error(f"Error generating crop recommendations: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to generate crop recommendations."
        )

@router.post("/disease-detection")
async def detect_crop_disease(
    crop_name: str = Query(..., description="Name of the crop"),
    symptoms: str = Query(..., description="Comma-separated symptoms"),
    image: Optional[UploadFile] = File(None, description="Image of the affected crop"),
    user_id: Optional[int] = Query(None, description="User ID for tracking")
):
    """
    Detect crop diseases based on symptoms and/or image
    """
    try:
        # Parse symptoms
        symptom_list = [s.strip() for s in symptoms.split(",")]
        
        # Process image if provided
        image_analysis = None
        if image:
            image_analysis = await _analyze_crop_image(image, crop_name)
        
        # Detect disease based on symptoms and image
        detection_result = await _detect_disease_from_symptoms(
            crop_name, symptom_list, image_analysis
        )
        
        # Save detection record if user_id provided
        if user_id:
            await _save_disease_detection(user_id, crop_name, detection_result, image)
        
        return detection_result
        
    except Exception as e:
        logger.error(f"Error detecting crop disease: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to detect crop disease."
        )

@router.get("/crops/{crop_name}")
async def get_crop_information(crop_name: str):
    """
    Get detailed information about a specific crop
    """
    try:
        # Check cache
        cache_key = f"crop_info:{crop_name.lower()}"
        cached_data = cache_get(cache_key)
        if cached_data:
            return cached_data
        
        # Get crop information from database
        db = next(get_db())
        crop_data = db.query(CropData).filter(
            CropData.crop_name.ilike(f"%{crop_name}%")
        ).first()
        
        if not crop_data:
            # Generate basic crop information
            crop_info = _generate_basic_crop_info(crop_name)
        else:
            crop_info = {
                "crop_name": crop_data.crop_name,
                "scientific_name": crop_data.scientific_name,
                "crop_type": crop_data.crop_type,
                "growing_season": crop_data.growing_season,
                "climate_requirements": crop_data.climate_requirements,
                "soil_requirements": crop_data.soil_requirements,
                "water_requirements": crop_data.water_requirements,
                "pest_diseases": crop_data.pest_diseases,
                "yield_per_hectare": crop_data.yield_per_hectare,
                "market_price_range": crop_data.market_price_range,
                "government_support": crop_data.government_support
            }
        
        # Cache the response
        cache_set(cache_key, crop_info, ttl=86400)  # 24 hours
        
        return crop_info
        
    except Exception as e:
        logger.error(f"Error retrieving crop information: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve crop information."
        )

@router.get("/crops")
async def get_all_crops(
    crop_type: Optional[str] = Query(None, description="Filter by crop type"),
    season: Optional[str] = Query(None, description="Filter by growing season")
):
    """
    Get list of all available crops with optional filtering
    """
    try:
        db = next(get_db())
        query = db.query(CropData)
        
        if crop_type:
            query = query.filter(CropData.crop_type == crop_type)
        if season:
            query = query.filter(CropData.growing_season.contains({"start_month": 1}))
        
        crops = query.all()
        
        return [
            {
                "crop_name": crop.crop_name,
                "crop_type": crop.crop_type,
                "growing_season": crop.growing_season,
                "water_requirements": crop.water_requirements
            }
            for crop in crops
        ]
        
    except Exception as e:
        logger.error(f"Error retrieving crops list: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve crops list."
        )

@router.get("/best-practices/{crop_name}")
async def get_crop_best_practices(
    crop_name: str,
    growth_stage: Optional[str] = Query(None, description="Growth stage")
):
    """
    Get best practices for cultivating a specific crop
    """
    try:
        best_practices = await _get_crop_best_practices(crop_name, growth_stage)
        return {
            "crop_name": crop_name,
            "growth_stage": growth_stage,
            "best_practices": best_practices,
            "seasonal_tips": _get_seasonal_tips(crop_name),
            "common_mistakes": _get_common_mistakes(crop_name)
        }
        
    except Exception as e:
        logger.error(f"Error retrieving best practices: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve best practices."
        )

@router.get("/yield-estimator")
async def estimate_crop_yield(
    crop_name: str = Query(..., description="Name of the crop"),
    area_planted: float = Query(..., description="Area planted in hectares"),
    soil_quality: str = Query(..., description="Soil quality rating"),
    weather_conditions: str = Query(..., description="Weather conditions rating"),
    management_practices: str = Query(..., description="Management practices rating")
):
    """
    Estimate crop yield based on various factors
    """
    try:
        yield_estimate = await _estimate_crop_yield(
            crop_name, area_planted, soil_quality, weather_conditions, management_practices
        )
        
        return {
            "crop_name": crop_name,
            "area_planted": area_planted,
            "estimated_yield": yield_estimate["estimated_yield"],
            "yield_range": yield_estimate["yield_range"],
            "confidence_level": yield_estimate["confidence_level"],
            "factors_affecting_yield": yield_estimate["factors"],
            "recommendations": yield_estimate["recommendations"]
        }
        
    except Exception as e:
        logger.error(f"Error estimating crop yield: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to estimate crop yield."
        )

async def _generate_crop_recommendations(
    latitude: float,
    longitude: float,
    soil_type: Optional[str],
    season: Optional[str],
    water_availability: Optional[str],
    farm_size: Optional[float],
    experience_level: Optional[str]
) -> Dict[str, Any]:
    """Generate crop recommendations based on parameters"""
    
    # This would integrate with external agricultural databases
    # For now, return mock recommendations
    
    recommended_crops = [
        {
            "crop_name": "Rice",
            "scientific_name": "Oryza sativa",
            "suitability_score": 0.85,
            "expected_yield": "4-6 tons/hectare",
            "investment_required": "₹25,000-35,000/hectare",
            "risk_level": "low",
            "reasoning": "Suitable for your soil type and water availability"
        },
        {
            "crop_name": "Wheat",
            "scientific_name": "Triticum aestivum",
            "suitability_score": 0.78,
            "expected_yield": "3-4 tons/hectare",
            "investment_required": "₹20,000-30,000/hectare",
            "risk_level": "low",
            "reasoning": "Good for current season and soil conditions"
        }
    ]
    
    alternative_crops = [
        {
            "crop_name": "Pulses",
            "scientific_name": "Various",
            "suitability_score": 0.72,
            "expected_yield": "1-2 tons/hectare",
            "investment_required": "₹15,000-25,000/hectare",
            "risk_level": "medium",
            "reasoning": "Good for crop rotation and soil health"
        }
    ]
    
    return {
        "recommended_crops": recommended_crops,
        "alternative_crops": alternative_crops,
        "risk_assessment": {
            "overall_risk": "low",
            "weather_risk": "medium",
            "market_risk": "low",
            "pest_risk": "low"
        },
        "investment_requirements": {
            "total_investment": "₹45,000-65,000",
            "breakdown": {
                "seeds": "₹8,000-12,000",
                "fertilizers": "₹15,000-20,000",
                "pesticides": "₹5,000-8,000",
                "labor": "₹12,000-20,000",
                "other": "₹5,000-5,000"
            }
        },
        "expected_yield": {
            "total_yield": "7-10 tons",
            "market_value": "₹1,40,000-2,00,000",
            "profit_margin": "60-70%"
        }
    }

async def _detect_disease_from_symptoms(
    crop_name: str,
    symptoms: List[str],
    image_analysis: Optional[Dict[str, Any]]
) -> Dict[str, Any]:
    """Detect disease based on symptoms and image analysis"""
    
    # This would integrate with ML models for disease detection
    # For now, return mock detection results
    
    # Simple symptom-based detection
    disease_keywords = {
        "yellow leaves": ["nutrient deficiency", "viral infection"],
        "brown spots": ["fungal infection", "bacterial blight"],
        "wilting": ["root rot", "drought stress"],
        "stunted growth": ["nutrient deficiency", "pest damage"]
    }
    
    detected_diseases = []
    for symptom in symptoms:
        for keyword, diseases in disease_keywords.items():
            if keyword.lower() in symptom.lower():
                detected_diseases.extend(diseases)
    
    if not detected_diseases:
        detected_diseases = ["general crop stress"]
    
    # Remove duplicates
    detected_diseases = list(set(detected_diseases))
    
    return {
        "detected_disease": detected_diseases[0],
        "confidence_score": 0.75,
        "symptoms": symptoms,
        "treatment_recommendations": [
            "Apply appropriate fungicide/pesticide",
            "Improve soil drainage",
            "Maintain proper irrigation",
            "Remove affected plant parts"
        ],
        "prevention_measures": [
            "Practice crop rotation",
            "Use disease-resistant varieties",
            "Maintain field hygiene",
            "Monitor regularly for early detection"
        ],
        "severity_level": "medium",
        "expected_recovery_time": "2-4 weeks"
    }

async def _analyze_crop_image(image: UploadFile, crop_name: str) -> Dict[str, Any]:
    """Analyze uploaded crop image for disease detection"""
    try:
        # Read image
        image_data = await image.read()
        pil_image = Image.open(io.BytesIO(image_data))
        
        # Convert to OpenCV format
        cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        
        # Basic image analysis (this would be replaced with ML model)
        analysis = {
            "image_size": pil_image.size,
            "color_analysis": _analyze_image_colors(cv_image),
            "texture_analysis": _analyze_image_texture(cv_image),
            "potential_issues": _identify_potential_issues(cv_image)
        }
        
        return analysis
        
    except Exception as e:
        logger.error(f"Error analyzing crop image: {e}")
        return {"error": "Unable to analyze image"}

def _analyze_image_colors(cv_image) -> Dict[str, Any]:
    """Analyze image colors for disease detection"""
    # Convert to HSV for better color analysis
    hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
    
    # Calculate color statistics
    h_mean = np.mean(hsv[:, :, 0])
    s_mean = np.mean(hsv[:, :, 1])
    v_mean = np.mean(hsv[:, :, 2])
    
    return {
        "hue_mean": float(h_mean),
        "saturation_mean": float(s_mean),
        "value_mean": float(v_mean),
        "color_anomalies": _detect_color_anomalies(hsv)
    }

def _analyze_image_texture(cv_image) -> Dict[str, Any]:
    """Analyze image texture for disease patterns"""
    # Convert to grayscale
    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
    
    # Calculate texture features
    texture_features = {
        "smoothness": _calculate_smoothness(gray),
        "uniformity": _calculate_uniformity(gray),
        "entropy": _calculate_entropy(gray)
    }
    
    return texture_features

def _identify_potential_issues(cv_image) -> List[str]:
    """Identify potential issues from image analysis"""
    issues = []
    
    # Check for color variations (potential disease)
    hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
    color_std = np.std(hsv[:, :, 1])  # Saturation standard deviation
    
    if color_std > 50:
        issues.append("Color variation detected - possible disease")
    
    # Check for dark spots
    gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
    dark_pixels = np.sum(gray < 100)
    total_pixels = gray.size
    
    if dark_pixels / total_pixels > 0.1:
        issues.append("Dark spots detected - possible fungal infection")
    
    return issues

def _detect_color_anomalies(hsv_image) -> List[str]:
    """Detect color anomalies in the image"""
    anomalies = []
    
    # Check for yellowing (low saturation, high value)
    yellow_mask = cv2.inRange(hsv_image, (20, 50, 100), (30, 255, 255))
    yellow_ratio = np.sum(yellow_mask > 0) / yellow_mask.size
    
    if yellow_ratio > 0.3:
        anomalies.append("Yellowing detected")
    
    # Check for browning (low saturation, low value)
    brown_mask = cv2.inRange(hsv_image, (10, 50, 20), (20, 255, 100))
    brown_ratio = np.sum(brown_mask > 0) / brown_mask.size
    
    if brown_ratio > 0.2:
        anomalies.append("Browning detected")
    
    return anomalies

def _calculate_smoothness(gray_image) -> float:
    """Calculate image smoothness"""
    # Use Laplacian variance as smoothness measure
    laplacian = cv2.Laplacian(gray_image, cv2.CV_64F)
    return float(np.var(laplacian))

def _calculate_uniformity(gray_image) -> float:
    """Calculate image uniformity"""
    hist = cv2.calcHist([gray_image], [0], None, [256], [0, 256])
    hist_norm = hist.ravel() / hist.sum()
    return float(np.sum(hist_norm ** 2))

def _calculate_entropy(gray_image) -> float:
    """Calculate image entropy"""
    hist = cv2.calcHist([gray_image], [0], None, [256], [0, 256])
    hist_norm = hist.ravel() / hist.sum()
    hist_norm = hist_norm[hist_norm > 0]
    return float(-np.sum(hist_norm * np.log2(hist_norm)))

def _generate_basic_crop_info(crop_name: str) -> Dict[str, Any]:
    """Generate basic crop information if not in database"""
    basic_info = {
        "rice": {
            "scientific_name": "Oryza sativa",
            "crop_type": "kharif",
            "growing_season": {"start_month": 6, "end_month": 10},
            "water_requirements": "high",
            "soil_requirements": {"ph_min": 5.5, "ph_max": 6.5, "soil_type": "clay loam"}
        },
        "wheat": {
            "scientific_name": "Triticum aestivum",
            "crop_type": "rabi",
            "growing_season": {"start_month": 11, "end_month": 3},
            "water_requirements": "moderate",
            "soil_requirements": {"ph_min": 6.0, "ph_max": 7.5, "soil_type": "loam"}
        }
    }
    
    return basic_info.get(crop_name.lower(), {
        "scientific_name": "Unknown",
        "crop_type": "Unknown",
        "growing_season": {"start_month": 1, "end_month": 12},
        "water_requirements": "Unknown",
        "soil_requirements": {"ph_min": 6.0, "ph_max": 7.0, "soil_type": "Unknown"}
    })

async def _get_crop_best_practices(crop_name: str, growth_stage: Optional[str]) -> Dict[str, Any]:
    """Get best practices for crop cultivation"""
    # This would integrate with agricultural knowledge base
    return {
        "land_preparation": "Prepare land 2-3 weeks before sowing",
        "seed_treatment": "Treat seeds with fungicide before sowing",
        "spacing": "Maintain proper row spacing for good air circulation",
        "irrigation": "Provide adequate irrigation based on growth stage",
        "fertilization": "Apply fertilizers in split doses",
        "pest_management": "Monitor regularly and use IPM practices"
    }

def _get_seasonal_tips(crop_name: str) -> List[str]:
    """Get seasonal tips for crop cultivation"""
    return [
        "Start sowing at the beginning of the season",
        "Monitor weather forecasts for optimal timing",
        "Adjust irrigation based on rainfall",
        "Protect crops from extreme weather conditions"
    ]

def _get_common_mistakes(crop_name: str) -> List[str]:
    """Get common mistakes to avoid in crop cultivation"""
    return [
        "Over-irrigation leading to waterlogging",
        "Late sowing affecting yield",
        "Improper spacing reducing air circulation",
        "Excessive use of chemical fertilizers"
    ]

async def _estimate_crop_yield(
    crop_name: str,
    area_planted: float,
    soil_quality: str,
    weather_conditions: str,
    management_practices: str
) -> Dict[str, Any]:
    """Estimate crop yield based on various factors"""
    
    # Base yield per hectare (tons)
    base_yields = {
        "rice": 4.5,
        "wheat": 3.5,
        "cotton": 2.0,
        "sugarcane": 70.0
    }
    
    base_yield = base_yields.get(crop_name.lower(), 3.0)
    
    # Factor multipliers
    soil_multipliers = {"excellent": 1.2, "good": 1.0, "fair": 0.8, "poor": 0.6}
    weather_multipliers = {"excellent": 1.1, "good": 1.0, "fair": 0.9, "poor": 0.7}
    management_multipliers = {"excellent": 1.15, "good": 1.0, "fair": 0.85, "poor": 0.7}
    
    # Calculate estimated yield
    estimated_yield = base_yield * area_planted * \
                     soil_multipliers.get(soil_quality.lower(), 1.0) * \
                     weather_multipliers.get(weather_conditions.lower(), 1.0) * \
                     management_multipliers.get(management_practices.lower(), 1.0)
    
    # Calculate yield range (±15%)
    yield_range = {
        "min": estimated_yield * 0.85,
        "max": estimated_yield * 1.15
    }
    
    # Calculate confidence level
    confidence_level = _calculate_confidence_level(
        soil_quality, weather_conditions, management_practices
    )
    
    return {
        "estimated_yield": round(estimated_yield, 2),
        "yield_range": {k: round(v, 2) for k, v in yield_range.items()},
        "confidence_level": confidence_level,
        "factors": {
            "soil_quality": soil_quality,
            "weather_conditions": weather_conditions,
            "management_practices": management_practices
        },
        "recommendations": _generate_yield_improvement_recommendations(
            soil_quality, weather_conditions, management_practices
        )
    }

def _calculate_confidence_level(
    soil_quality: str,
    weather_conditions: str,
    management_practices: str
) -> str:
    """Calculate confidence level for yield estimation"""
    quality_scores = {
        "excellent": 0.9,
        "good": 0.8,
        "fair": 0.6,
        "poor": 0.4
    }
    
    avg_score = (
        quality_scores.get(soil_quality.lower(), 0.5) +
        quality_scores.get(weather_conditions.lower(), 0.5) +
        quality_scores.get(management_practices.lower(), 0.5)
    ) / 3
    
    if avg_score >= 0.8:
        return "high"
    elif avg_score >= 0.6:
        return "medium"
    else:
        return "low"

def _generate_yield_improvement_recommendations(
    soil_quality: str,
    weather_conditions: str,
    management_practices: str
) -> List[str]:
    """Generate recommendations to improve yield"""
    recommendations = []
    
    if soil_quality.lower() in ["fair", "poor"]:
        recommendations.append("Improve soil health through organic matter addition")
        recommendations.append("Conduct soil testing and apply balanced fertilizers")
    
    if weather_conditions.lower() in ["fair", "poor"]:
        recommendations.append("Implement protective measures for extreme weather")
        recommendations.append("Use weather-resistant crop varieties")
    
    if management_practices.lower() in ["fair", "poor"]:
        recommendations.append("Follow recommended agricultural practices")
        recommendations.append("Attend training programs for better management")
    
    return recommendations

async def _save_disease_detection(
    user_id: int,
    crop_name: str,
    detection_result: Dict[str, Any],
    image: Optional[UploadFile]
):
    """Save disease detection record to database"""
    try:
        db = next(get_db())
        
        # Save image if provided
        image_path = None
        if image:
            image_path = f"uploads/disease_detection/{user_id}_{crop_name}_{datetime.now().timestamp()}.jpg"
            # Save image file logic here
        
        detection_record = DiseaseDetection(
            user_id=user_id,
            image_path=image_path,
            crop_name=crop_name,
            detected_disease=detection_result["detected_disease"],
            confidence_score=detection_result["confidence_score"],
            symptoms=detection_result["symptoms"],
            treatment_recommendations=detection_result["treatment_recommendations"],
            prevention_measures=detection_result["prevention_measures"]
        )
        
        db.add(detection_record)
        db.commit()
        
    except Exception as e:
        logger.error(f"Error saving disease detection: {e}")
