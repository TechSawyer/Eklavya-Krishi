import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from ..ai_engine.agricultural_ai import AdvancedAgriculturalAI
from ..core.config import settings

class TestAdvancedAgriculturalAI:
    """Test cases for AdvancedAgriculturalAI"""
    
    @pytest.fixture
    def ai_engine(self):
        """Create AI engine instance for testing"""
        return AdvancedAgriculturalAI()
    
    @pytest.fixture
    def sample_query(self):
        """Sample agricultural query"""
        return "When should I plant wheat in my field?"
    
    @pytest.fixture
    def sample_location(self):
        """Sample user location"""
        return {
            "state": "Punjab",
            "district": "Amritsar",
            "village": "Test Village"
        }
    
    def test_initialization(self, ai_engine):
        """Test AI engine initialization"""
        assert ai_engine is not None
        assert hasattr(ai_engine, 'knowledge_base')
        assert hasattr(ai_engine, 'multilingual_processor')
    
    def test_knowledge_base_loading(self, ai_engine):
        """Test knowledge base loading"""
        assert 'crops' in ai_engine.knowledge_base
        assert 'diseases' in ai_engine.knowledge_base
        assert 'wheat' in ai_engine.knowledge_base['crops']
        assert 'rust' in ai_engine.knowledge_base['diseases']
    
    def test_query_classification(self, ai_engine):
        """Test query classification"""
        # Test crop selection
        crop_query = "Which crop should I plant?"
        classification = ai_engine._classify_query(crop_query, "en")
        assert classification == "crop_selection"
        
        # Test disease management
        disease_query = "My plants have yellow leaves, what disease is this?"
        classification = ai_engine._classify_query(disease_query, "en")
        assert classification == "disease_management"
        
        # Test general query
        general_query = "How is the weather today?"
        classification = ai_engine._classify_query(general_query, "en")
        assert classification == "weather_impact"
    
    def test_context_retrieval(self, ai_engine):
        """Test agricultural context retrieval"""
        # Test crop context
        crop_context = ai_engine._get_relevant_context("wheat planting", "crop_selection")
        assert "wheat" in crop_context
        assert "Triticum aestivum" in crop_context
        
        # Test disease context
        disease_context = ai_engine._get_relevant_context("rust disease", "disease_management")
        assert "rust" in disease_context
        assert "reddish-brown pustules" in disease_context
    
    def test_response_generation(self, ai_engine):
        """Test response generation"""
        response = ai_engine._generate_response(
            "wheat planting",
            "crop_selection",
            "en",
            "Crop: wheat\nfamily: Poaceae",
            {"state": "Punjab"}
        )
        
        assert "wheat" in response.lower()
        assert "punjab" in response.lower()
        assert "season" in response.lower()
    
    def test_confidence_calculation(self, ai_engine):
        """Test confidence score calculation"""
        confidence = ai_engine._calculate_confidence(
            "crop_selection",
            "Detailed context about wheat",
            "Comprehensive response about wheat planting"
        )
        
        assert 0.1 <= confidence <= 1.0
        assert confidence > 0.7  # Should be high for good context and response
    
    def test_actionable_items_extraction(self, ai_engine):
        """Test actionable items extraction"""
        response = "Apply fertilizer. Plant seeds. Water regularly. Monitor growth."
        actionable_items = ai_engine._extract_actionable_items(response)
        
        assert len(actionable_items) > 0
        assert any("apply" in item.lower() for item in actionable_items)
        assert any("plant" in item.lower() for item in actionable_items)
    
    def test_current_season_detection(self, ai_engine):
        """Test current season detection"""
        season = ai_engine._get_current_season()
        assert season in ["Kharif", "Rabi", "Zaid"]
    
    def test_location_formatting(self, ai_engine):
        """Test location formatting"""
        location = {"state": "Karnataka", "district": "Bangalore"}
        formatted = ai_engine._format_location(location)
        assert "Karnataka" in formatted
        assert "Bangalore" in formatted
        
        # Test empty location
        empty_formatted = ai_engine._format_location({})
        assert empty_formatted == "India"
    
    def test_agricultural_tips(self, ai_engine):
        """Test agricultural tips retrieval"""
        tips = asyncio.run(ai_engine.get_agricultural_tips("general", "en"))
        assert len(tips) > 0
        assert "soil" in tips[0].lower()
    
    def test_system_health(self, ai_engine):
        """Test system health check"""
        health = ai_engine.get_system_health()
        assert health["status"] == "healthy"
        assert "models_loaded" in health
        assert "knowledge_base_size" in health
        assert "timestamp" in health
    
    @pytest.mark.asyncio
    async def test_query_processing_integration(self, ai_engine, sample_query, sample_location):
        """Test complete query processing workflow"""
        result = await ai_engine.process_agricultural_query(
            query=sample_query,
            language="en",
            context={"test": True},
            user_location=sample_location
        )
        
        assert "response" in result
        assert "confidence_score" in result
        assert "query_type" in result
        assert "language" in result
        assert "actionable_items" in result
        assert "agricultural_terms" in result
        assert "processing_time_ms" in result
        assert result["language"] == "en"
        assert result["query_type"] == "crop_selection"
    
    def test_mock_models_fallback(self):
        """Test fallback to mock models when OpenAI is unavailable"""
        with patch.dict('os.environ', {}, clear=True):
            # Clear OpenAI key
            settings.openai_api_key = None
            
            ai_engine = AdvancedAgriculturalAI()
            
            # Should fall back to mock models
            assert ai_engine.llm is not None
            assert ai_engine.chat_model is not None
            assert ai_engine.embeddings is not None
    
    def test_error_handling(self, ai_engine):
        """Test error handling in various scenarios"""
        # Test with invalid query
        with pytest.raises(Exception):
            ai_engine._generate_response("", "", "", "", None)
        
        # Test with None values
        response = ai_engine._generate_response(
            "test", "general", "en", "", None
        )
        assert "apologize" in response.lower() or "unable" in response.lower()

class TestAgriculturalAIEdgeCases:
    """Test edge cases and error scenarios"""
    
    def test_empty_query(self):
        """Test handling of empty queries"""
        ai_engine = AdvancedAgriculturalAI()
        
        # Should handle empty query gracefully
        response = ai_engine._generate_response("", "general", "en", "", None)
        assert response is not None
    
    def test_very_long_query(self):
        """Test handling of very long queries"""
        ai_engine = AdvancedAgriculturalAI()
        
        long_query = "a" * 10000  # Very long query
        classification = ai_engine._classify_query(long_query, "en")
        assert classification == "general"  # Should default to general
    
    def test_special_characters(self):
        """Test handling of special characters in queries"""
        ai_engine = AdvancedAgriculturalAI()
        
        special_query = "What about wheat? @#$%^&*()_+"
        classification = ai_engine._classify_query(special_query, "en")
        assert classification == "crop_selection"
    
    def test_multilingual_queries(self):
        """Test handling of multilingual queries"""
        ai_engine = AdvancedAgriculturalAI()
        
        # Hindi query
        hindi_query = "मेरी गेहूं की फसल में क्या समस्या है?"
        classification = ai_engine._classify_query(hindi_query, "hi")
        assert classification in ["disease_management", "general"]
    
    def test_numeric_queries(self):
        """Test handling of numeric queries"""
        ai_engine = AdvancedAgriculturalAI()
        
        numeric_query = "How much fertilizer for 5 acres of wheat?"
        classification = ai_engine._classify_query(numeric_query, "en")
        assert classification in ["crop_selection", "soil_health"]

if __name__ == "__main__":
    pytest.main([__file__])
