from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime, timedelta
from pydantic import BaseModel

from ..core.database import get_db, MarketData, cache_get, cache_set

logger = logging.getLogger(__name__)

router = APIRouter()

class MarketPriceRequest(BaseModel):
    crop_name: str
    location: Optional[Dict[str, Any]] = None
    date_range: Optional[Dict[str, str]] = None

class MarketAnalysisResponse(BaseModel):
    crop_name: str
    current_prices: Dict[str, Any]
    price_trends: Dict[str, Any]
    market_insights: List[str]
    selling_recommendations: List[str]
    risk_assessment: Dict[str, Any]

@router.get("/prices/{crop_name}")
async def get_crop_prices(
    crop_name: str,
    market_name: Optional[str] = Query(None, description="Specific market name"),
    state: Optional[str] = Query(None, description="State for filtering"),
    days: int = Query(30, description="Number of days for price history")
):
    """
    Get current and historical crop prices
    """
    try:
        # Check cache
        cache_key = f"market_prices:{crop_name}:{market_name}:{state}:{days}"
        cached_data = cache_get(cache_key)
        if cached_data:
            return cached_data
        
        # Get price data
        price_data = await _get_crop_price_data(crop_name, market_name, state, days)
        
        # Cache response
        cache_set(cache_key, price_data, ttl=3600)  # 1 hour
        
        return price_data
        
    except Exception as e:
        logger.error(f"Error fetching crop prices: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch crop prices."
        )

@router.get("/trends/{crop_name}")
async def get_price_trends(
    crop_name: str,
    period: str = Query("3months", description="Analysis period")
):
    """
    Get price trends and analysis for a crop
    """
    try:
        trends = await _analyze_price_trends(crop_name, period)
        return trends
        
    except Exception as e:
        logger.error(f"Error analyzing price trends: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to analyze price trends."
        )

@router.get("/selling-advice/{crop_name}")
async def get_selling_advice(
    crop_name: str,
    current_price: float = Query(..., description="Current market price"),
    harvest_quantity: float = Query(..., description="Expected harvest quantity"),
    storage_capacity: Optional[float] = Query(None, description="Storage capacity available")
):
    """
    Get advice on when and how to sell crops
    """
    try:
        advice = await _generate_selling_advice(crop_name, current_price, harvest_quantity, storage_capacity)
        return advice
        
    except Exception as e:
        logger.error(f"Error generating selling advice: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to generate selling advice."
        )

@router.get("/market-overview")
async def get_market_overview(
    state: Optional[str] = Query(None, description="State for market overview"),
    crop_category: Optional[str] = Query(None, description="Crop category filter")
):
    """
    Get overall market overview and trends
    """
    try:
        overview = await _generate_market_overview(state, crop_category)
        return overview
        
    except Exception as e:
        logger.error(f"Error generating market overview: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to generate market overview."
        )

async def _get_crop_price_data(
    crop_name: str,
    market_name: Optional[str],
    state: Optional[str],
    days: int
) -> Dict[str, Any]:
    """Get crop price data from database or external sources"""
    
    # Mock data for demonstration
    # In production, this would fetch from APMC APIs or database
    
    base_price = 2500  # Base price per quintal
    price_variation = 0.1  # 10% variation
    
    # Generate mock price history
    price_history = []
    base_date = datetime.now() - timedelta(days=days)
    
    for i in range(days):
        date = base_date + timedelta(days=i)
        # Add some realistic price variation
        variation = (i % 7) * 0.02 - 0.07  # Weekly pattern
        price = base_price * (1 + variation + (i % 3) * 0.01)
        
        price_history.append({
            "date": date.date().isoformat(),
            "min_price": round(price * 0.95, 2),
            "max_price": round(price * 1.05, 2),
            "modal_price": round(price, 2),
            "quantity_traded": round(100 + (i % 5) * 20, 2)
        })
    
    current_price = price_history[-1]["modal_price"]
    
    return {
        "crop_name": crop_name,
        "current_price": current_price,
        "price_history": price_history,
        "market_summary": {
            "trend": "stable" if days < 7 else "increasing",
            "volatility": "low",
            "demand": "stable"
        },
        "last_updated": datetime.now().isoformat()
    }

async def _analyze_price_trends(crop_name: str, period: str) -> Dict[str, Any]:
    """Analyze price trends for a crop"""
    
    # Mock trend analysis
    trends = {
        "short_term": "increasing",
        "medium_term": "stable",
        "long_term": "decreasing",
        "seasonality": "high",
        "factors": [
            "Seasonal demand patterns",
            "Supply fluctuations",
            "Government policies",
            "Export demand"
        ],
        "forecast": {
            "next_week": "stable to slightly increasing",
            "next_month": "moderate increase expected",
            "next_quarter": "potential decrease due to harvest"
        }
    }
    
    return {
        "crop_name": crop_name,
        "analysis_period": period,
        "trends": trends,
        "recommendations": [
            "Monitor prices closely in the next 2 weeks",
            "Consider selling if prices increase by 10%",
            "Prepare for seasonal price fluctuations"
        ]
    }

async def _generate_selling_advice(
    crop_name: str,
    current_price: float,
    harvest_quantity: float,
    storage_capacity: Optional[float]
) -> Dict[str, Any]:
    """Generate selling advice based on current market conditions"""
    
    # Calculate potential returns
    potential_return = current_price * harvest_quantity
    
    # Generate advice based on price and quantity
    if current_price > 3000:  # High price
        selling_strategy = "immediate"
        reasoning = "Current prices are favorable for immediate sale"
    elif current_price > 2500:  # Moderate price
        selling_strategy = "gradual"
        reasoning = "Consider selling in batches to maximize returns"
    else:  # Low price
        selling_strategy = "hold"
        reasoning = "Prices are low, consider holding for better rates"
    
    # Storage recommendations
    storage_advice = []
    if storage_capacity and storage_capacity < harvest_quantity:
        storage_advice.append("Increase storage capacity or sell excess immediately")
    elif storage_capacity and storage_capacity >= harvest_quantity:
        storage_advice.append("Adequate storage available for holding crops")
    
    return {
        "crop_name": crop_name,
        "current_price": current_price,
        "harvest_quantity": harvest_quantity,
        "potential_return": potential_return,
        "selling_strategy": selling_strategy,
        "reasoning": reasoning,
        "recommendations": [
            f"Current market price: ₹{current_price}/quintal",
            f"Expected return: ₹{potential_return:,.2f}",
            "Monitor price trends daily",
            "Consider multiple market options"
        ] + storage_advice,
        "risk_factors": [
            "Price volatility",
            "Storage costs",
            "Quality deterioration",
            "Market demand fluctuations"
        ]
    }

async def _generate_market_overview(
    state: Optional[str],
    crop_category: Optional[str]
) -> Dict[str, Any]:
    """Generate overall market overview"""
    
    # Mock market overview data
    overview = {
        "market_status": "active",
        "overall_trend": "stable",
        "top_performing_crops": [
            {"crop": "Rice", "price_change": "+15%", "demand": "high"},
            {"crop": "Wheat", "price_change": "+8%", "demand": "stable"},
            {"crop": "Pulses", "price_change": "+12%", "demand": "increasing"}
        ],
        "market_insights": [
            "Rice prices showing strong upward trend",
            "Pulse demand increasing due to health awareness",
            "Wheat market stable with moderate demand"
        ],
        "upcoming_events": [
            "Harvest season approaching for major crops",
            "Government procurement programs starting",
            "Export demand expected to increase"
        ]
    }
    
    if state:
        overview["state_specific"] = f"Market conditions for {state}"
    
    if crop_category:
        overview["category_focus"] = f"Focus on {crop_category} category"
    
    return overview
