from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, List, Optional, Any
import logging

from ..ai_engine.multilingual_processor import MultilingualProcessor

logger = logging.getLogger(__name__)

router = APIRouter()

multilingual_processor = MultilingualProcessor()

@router.get("/detect")
async def detect_language(text: str = Query(..., description="Text to detect language for")):
    """Detect the language of input text"""
    try:
        detected_lang = multilingual_processor.detect_language(text)
        return {
            "text": text,
            "detected_language": detected_lang,
            "language_name": multilingual_processor.supported_languages.get(detected_lang, "Unknown")
        }
    except Exception as e:
        logger.error(f"Error detecting language: {e}")
        raise HTTPException(status_code=500, detail="Unable to detect language")

@router.get("/translate")
async def translate_text(
    text: str = Query(..., description="Text to translate"),
    target_language: str = Query(..., description="Target language code")
):
    """Translate text to target language"""
    try:
        if not multilingual_processor.validate_language_code(target_language):
            raise HTTPException(status_code=400, detail=f"Unsupported language: {target_language}")
        
        translated = multilingual_processor.translate_text(text, target_language)
        return {
            "original_text": text,
            "translated_text": translated,
            "target_language": target_language
        }
    except Exception as e:
        logger.error(f"Error translating text: {e}")
        raise HTTPException(status_code=500, detail="Unable to translate text")

@router.get("/languages")
async def get_supported_languages():
    """Get list of supported languages"""
    return multilingual_processor.get_supported_languages()

@router.get("/greeting/{language}")
async def get_greeting(language: str):
    """Get greeting in specific language"""
    if not multilingual_processor.validate_language_code(language):
        raise HTTPException(status_code=400, detail=f"Unsupported language: {language}")
    
    greeting = multilingual_processor.get_language_specific_greeting(language)
    return {"language": language, "greeting": greeting}
