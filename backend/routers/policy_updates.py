from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime
from pydantic import BaseModel

from ..core.database import get_db, PolicyData, cache_get, cache_set

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/schemes")
async def get_government_schemes(
    state: Optional[str] = Query(None, description="State for filtering schemes"),
    scheme_type: Optional[str] = Query(None, description="Type of scheme")
):
    """Get government agricultural schemes and subsidies"""
    try:
        schemes = await _get_government_schemes(state, scheme_type)
        return schemes
    except Exception as e:
        logger.error(f"Error fetching schemes: {e}")
        raise HTTPException(status_code=500, detail="Unable to fetch schemes")

@router.get("/schemes/{scheme_id}")
async def get_scheme_details(scheme_id: int):
    """Get detailed information about a specific scheme"""
    try:
        scheme = await _get_scheme_details(scheme_id)
        return scheme
    except Exception as e:
        logger.error(f"Error fetching scheme details: {e}")
        raise HTTPException(status_code=500, detail="Unable to fetch scheme details")

async def _get_government_schemes(state: Optional[str], scheme_type: Optional[str]) -> List[Dict[str, Any]]:
    """Get government schemes from database or external sources"""
    
    # Mock data for demonstration
    schemes = [
        {
            "id": 1,
            "name": "PM-KISAN",
            "type": "direct_benefit",
            "description": "Direct income support of ₹6,000 per year to farmers",
            "eligibility": ["Small and marginal farmers", "Landholding up to 2 hectares"],
            "benefits": ["₹6,000 per year", "Paid in 3 installments"],
            "deadline": "2024-12-31",
            "state_specific": False
        },
        {
            "id": 2,
            "name": "Soil Health Card Scheme",
            "type": "testing_support",
            "description": "Free soil testing and recommendations for farmers",
            "eligibility": ["All farmers", "No landholding restrictions"],
            "benefits": ["Free soil testing", "Personalized recommendations"],
            "deadline": "Ongoing",
            "state_specific": False
        }
    ]
    
    if state:
        schemes = [s for s in schemes if not s["state_specific"] or s.get("state") == state]
    
    if scheme_type:
        schemes = [s for s in schemes if s["type"] == scheme_type]
    
    return schemes

async def _get_scheme_details(scheme_id: int) -> Dict[str, Any]:
    """Get detailed information about a specific scheme"""
    
    # Mock detailed scheme information
    scheme_details = {
        1: {
            "id": 1,
            "name": "PM-KISAN",
            "type": "direct_benefit",
            "description": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN) is a Central Sector scheme with 100% funding from Government of India.",
            "eligibility": [
                "Small and marginal farmers",
                "Landholding up to 2 hectares",
                "Family should consist of husband, wife and minor children"
            ],
            "benefits": [
                "₹6,000 per year",
                "Paid in 3 installments of ₹2,000 each",
                "Direct transfer to bank account"
            ],
            "application_process": [
                "Visit nearest Common Service Centre (CSC)",
                "Submit required documents",
                "Application verification by authorities",
                "Approval and fund transfer"
            ],
            "required_documents": [
                "Aadhaar card",
                "Land records",
                "Bank account details",
                "Income certificate"
            ],
            "contact_information": {
                "helpline": "1800-180-1551",
                "website": "https://pmkisan.gov.in",
                "email": "pmkisan@gov.in"
            },
            "deadline": "2024-12-31",
            "status": "active"
        }
    }
    
    return scheme_details.get(scheme_id, {"error": "Scheme not found"})
