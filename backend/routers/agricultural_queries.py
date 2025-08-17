from fastapi import APIRouter, HTTPException, Depends, Query, Body
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional, Any
import logging
from pydantic import BaseModel

from ..ai_engine.agricultural_ai import AgriculturalAI
from ..ai_engine.multilingual_processor import MultilingualProcessor
from ..core.database import get_db, AgriculturalQuery, User
from ..core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize AI components
ai_engine = AgriculturalAI()
multilingual_processor = MultilingualProcessor()

# Pydantic models for request/response
class QueryRequest(BaseModel):
    query_text: str
    language: str = "en"
    context: Optional[Dict[str, Any]] = None
    user_location: Optional[Dict[str, Any]] = None
    user_id: Optional[int] = None

class QueryResponse(BaseModel):
    query_id: int
    response: str
    confidence_score: float
    query_type: str
    language: str
    actionable_items: List[str]
    multilingual_response: Optional[Dict[str, str]] = None
    agricultural_terms: List[Dict[str, str]]
    code_switching_info: Optional[Dict[str, Any]] = None

class BatchQueryRequest(BaseModel):
    queries: List[QueryRequest]

class AgriculturalTipRequest(BaseModel):
    crop: Optional[str] = None
    season: Optional[str] = None
    language: str = "en"

@router.post("/ask", response_model=QueryResponse)
async def ask_agricultural_question(
    request: QueryRequest,
    db = Depends(get_db)
):
    """
    Ask an agricultural question and get AI-powered response
    """
    try:
        # Process code switching if detected
        code_switching_info = multilingual_processor.process_code_switching(request.query_text)
        
        # Extract agricultural terms
        agricultural_terms = multilingual_processor.extract_agricultural_terms(
            request.query_text, 
            request.language
        )
        
        # Process the query with AI engine
        ai_response = await ai_engine.process_agricultural_query(
            query=request.query_text,
            language=request.language,
            context=request.context,
            user_location=request.user_location
        )
        
        # Create multilingual response
        multilingual_response = multilingual_processor.create_multilingual_response(
            response=ai_response["response"],
            target_language=request.language,
            include_english=True
        )
        
        # Save query to database if user_id provided
        query_id = None
        if request.user_id:
            db_query = AgriculturalQuery(
                user_id=request.user_id,
                query_text=request.query_text,
                language=request.language,
                query_type=ai_response.get("query_type", "general"),
                context=request.context,
                ai_response=ai_response["response"],
                confidence_score=ai_response.get("confidence_score", 0.0)
            )
            db.add(db_query)
            db.commit()
            db.refresh(db_query)
            query_id = db_query.id
        
        # Prepare response
        response_data = {
            "query_id": query_id,
            "response": ai_response["response"],
            "confidence_score": ai_response.get("confidence_score", 0.0),
            "query_type": ai_response.get("query_type", "general"),
            "language": request.language,
            "actionable_items": ai_response.get("actionable_items", []),
            "multilingual_response": multilingual_response,
            "agricultural_terms": agricultural_terms,
            "code_switching_info": code_switching_info if code_switching_info["code_switching_detected"] else None
        }
        
        return QueryResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error processing agricultural query: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question. Please try again."
        )

@router.post("/batch", response_model=List[QueryResponse])
async def process_batch_queries(
    request: BatchQueryRequest,
    db = Depends(get_db)
):
    """
    Process multiple agricultural queries in batch
    """
    try:
        responses = []
        
        for query_request in request.queries:
            # Process each query individually
            ai_response = await ai_engine.process_agricultural_query(
                query=query_request.query_text,
                language=query_request.language,
                context=query_request.context,
                user_location=query_request.user_location
            )
            
            # Create multilingual response
            multilingual_response = multilingual_processor.create_multilingual_response(
                response=ai_response["response"],
                target_language=query_request.language,
                include_english=True
            )
            
            # Extract agricultural terms
            agricultural_terms = multilingual_processor.extract_agricultural_terms(
                query_request.query_text, 
                query_request.language
            )
            
            # Process code switching
            code_switching_info = multilingual_processor.process_code_switching(
                query_request.query_text
            )
            
            response_data = {
                "query_id": None,  # No individual query ID for batch
                "response": ai_response["response"],
                "confidence_score": ai_response.get("confidence_score", 0.0),
                "query_type": ai_response.get("query_type", "general"),
                "language": query_request.language,
                "actionable_items": ai_response.get("actionable_items", []),
                "multilingual_response": multilingual_response,
                "agricultural_terms": agricultural_terms,
                "code_switching_info": code_switching_info if code_switching_info["code_switching_detected"] else None
            }
            
            responses.append(QueryResponse(**response_data))
        
        return responses
        
    except Exception as e:
        logger.error(f"Error processing batch queries: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to process batch queries. Please try again."
        )

@router.get("/tips", response_model=Dict[str, Any])
async def get_agricultural_tips(
    crop: Optional[str] = Query(None, description="Crop name for specific tips"),
    season: Optional[str] = Query(None, description="Season for seasonal tips"),
    language: str = Query("en", description="Language for tips")
):
    """
    Get agricultural tips and best practices
    """
    try:
        # Get tips from AI engine
        tips = ai_engine.get_agricultural_tips(crop, season)
        
        # Create multilingual response
        multilingual_tips = multilingual_processor.create_multilingual_response(
            response="\n".join(tips),
            target_language=language,
            include_english=True
        )
        
        return {
            "tips": tips,
            "multilingual_tips": multilingual_tips,
            "crop": crop,
            "season": season,
            "language": language
        }
        
    except Exception as e:
        logger.error(f"Error getting agricultural tips: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve agricultural tips."
        )

@router.get("/languages", response_model=Dict[str, str])
async def get_supported_languages():
    """
    Get list of supported languages
    """
    return multilingual_processor.get_supported_languages()

@router.get("/greeting/{language}", response_model=Dict[str, str])
async def get_language_greeting(language: str):
    """
    Get greeting message in specific language
    """
    if not multilingual_processor.validate_language_code(language):
        raise HTTPException(
            status_code=400,
            detail=f"Language '{language}' is not supported"
        )
    
    greeting = multilingual_processor.get_language_specific_greeting(language)
    return {"greeting": greeting, "language": language}

@router.get("/farewell/{language}", response_model=Dict[str, str])
async def get_language_farewell(language: str):
    """
    Get farewell message in specific language
    """
    if not multilingual_processor.validate_language_code(language):
        raise HTTPException(
            status_code=400,
            detail=f"Language '{language}' is not supported"
        )
    
    farewell = multilingual_processor.get_language_specific_farewell(language)
    return {"farewell": farewell, "language": language}

@router.post("/translate")
async def translate_text(
    text: str = Body(..., embed=True),
    target_language: str = Body("en", embed=True)
):
    """
    Translate text to target language
    """
    try:
        if not multilingual_processor.validate_language_code(target_language):
            raise HTTPException(
                status_code=400,
                detail=f"Language '{target_language}' is not supported"
            )
        
        translated = multilingual_processor.translate_text(text, target_language)
        
        return {
            "original_text": text,
            "translated_text": translated,
            "target_language": target_language
        }
        
    except Exception as e:
        logger.error(f"Translation error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to translate text."
        )

@router.get("/query-history/{user_id}", response_model=List[Dict[str, Any]])
async def get_user_query_history(
    user_id: int,
    limit: int = Query(50, description="Number of queries to return"),
    db = Depends(get_db)
):
    """
    Get query history for a specific user
    """
    try:
        queries = db.query(AgriculturalQuery).filter(
            AgriculturalQuery.user_id == user_id
        ).order_by(
            AgriculturalQuery.created_at.desc()
        ).limit(limit).all()
        
        return [
            {
                "id": query.id,
                "query_text": query.query_text,
                "language": query.language,
                "query_type": query.query_type,
                "ai_response": query.ai_response,
                "confidence_score": query.confidence_score,
                "created_at": query.created_at.isoformat() if query.created_at else None
            }
            for query in queries
        ]
        
    except Exception as e:
        logger.error(f"Error retrieving query history: {e}")
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve query history."
        )

@router.get("/query-types", response_model=List[str])
async def get_supported_query_types():
    """
    Get list of supported query types
    """
    return [
        "irrigation",
        "crop_selection", 
        "disease_management",
        "market_advice",
        "general"
    ]

@router.get("/health")
async def health_check():
    """
    Health check for the agricultural queries service
    """
    return {
        "status": "healthy",
        "service": "Agricultural Queries",
        "ai_engine": "operational" if ai_engine else "not_available",
        "multilingual_processor": "operational" if multilingual_processor else "not_available"
    }
