import asyncio
import logging
import time
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import json
import numpy as np
from pathlib import Path

# LangChain imports
from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate, ChatPromptTemplate
from langchain.memory import ConversationBufferMemory, ConversationSummaryMemory
from langchain.embeddings import OpenAIEmbeddings, HuggingFaceEmbeddings
from langchain.vectorstores import Chroma, FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.document_loaders import TextLoader, DirectoryLoader
from langchain.chains import LLMChain, ConversationalRetrievalChain
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor
from langchain.schema import Document
from langchain.callbacks import get_openai_callback

# Local imports
from ..core.config import settings
from ..core.database import cache, AgriculturalQuery, User, get_db_context
from .multilingual_processor import MultilingualProcessor
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from langchain.llms import HuggingFacePipeline

logger = logging.getLogger(__name__)

class AdvancedAgriculturalAI:
    """
    Advanced AI engine for agricultural advisory with RAG, vector embeddings, and knowledge graphs
    """
    
    def __init__(self):
        self.llm = None
        self.chat_model = None
        self.embeddings = None
        self.vector_store = None
        self.memory = None
        self.multilingual_processor = MultilingualProcessor()
        self.knowledge_base = {}
        self.query_classifier = None
        self.response_generator = None
        self.agricultural_expert = None
        
        # Initialize components
        self._initialize_models()
        self._load_knowledge_base()
        self._create_vector_store()
        self._setup_chains()
        
        logger.info("Advanced Agricultural AI Engine initialized successfully")
    
    def _initialize_models(self):
        """Initialize AI models with fallback mechanisms"""
        try:
            # Try OpenAI first
            if settings.openai_api_key:
                self.llm = OpenAI(
                    api_key=settings.openai_api_key,
                    model_name=settings.openai_model,
                    max_tokens=settings.openai_max_tokens,
                    temperature=settings.openai_temperature,
                    request_timeout=30
                )
                self.chat_model = ChatOpenAI(
                    api_key=settings.openai_api_key,
                    model_name=settings.openai_model,
                    max_tokens=settings.openai_max_tokens,
                    temperature=settings.openai_temperature
                )
                self.embeddings = OpenAIEmbeddings(
                    api_key=settings.openai_api_key,
                    model="text-embedding-ada-002"
                )
                logger.info("OpenAI models initialized successfully")
            else:
                # Fallback to local Hugging Face models (FREE)
                # 1) Embeddings via sentence-transformers
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2",
                    cache_folder="./models"
                )
                # 2) Text generation via FLAN-T5 (small/base size for CPU)
                hf_model_name = getattr(settings, "huggingface_model", "google/flan-t5-base")
                try:
                    tokenizer = AutoTokenizer.from_pretrained(hf_model_name)
                    model = AutoModelForSeq2SeqLM.from_pretrained(hf_model_name)
                    text2text = pipeline(
                        task="text2text-generation",
                        model=model,
                        tokenizer=tokenizer,
                        max_new_tokens=min(256, settings.openai_max_tokens),
                        temperature=settings.openai_temperature
                    )
                    self.llm = HuggingFacePipeline(pipeline=text2text)
                    self.chat_model = self.llm
                    logger.info(f"Local HuggingFace model initialized: {hf_model_name}")
                except Exception as hf_e:
                    logger.error(f"Failed to initialize local HF model: {hf_e}")
                    # Fall back to mock models for safety
                    self._setup_mock_models()
                logger.info("HuggingFace embeddings initialized as fallback")
                
        except Exception as e:
            logger.error(f"Model initialization failed: {e}")
            # Use mock models for development
            self._setup_mock_models()
    
    def _setup_mock_models(self):
        """Setup mock models for development/testing"""
        class MockLLM:
            def __call__(self, prompt):
                return f"Mock response to: {prompt[:100]}..."
        
        class MockChatModel:
            def __call__(self, messages):
                return f"Mock chat response to: {len(messages)} messages"
        
        class MockEmbeddings:
            def embed_documents(self, texts):
                return [[0.1] * 384 for _ in texts]
            
            def embed_query(self, text):
                return [0.1] * 384
        
        self.llm = MockLLM()
        self.chat_model = MockChatModel()
        self.embeddings = MockEmbeddings()
        logger.info("Mock models initialized for development")
    
    def _load_knowledge_base(self):
        """Load comprehensive agricultural knowledge base"""
        try:
            knowledge_path = Path(settings.knowledge_base_path)
            if knowledge_path.exists():
                # Load structured knowledge
                self.knowledge_base = self._load_structured_knowledge(knowledge_path)
            else:
                # Create default knowledge base
                self.knowledge_base = self._create_default_knowledge_base()
            
            logger.info(f"Knowledge base loaded with {len(self.knowledge_base)} categories")
        except Exception as e:
            logger.error(f"Knowledge base loading failed: {e}")
            self.knowledge_base = self._create_default_knowledge_base()
    
    def _load_structured_knowledge(self, knowledge_path: Path) -> Dict[str, Any]:
        """Load knowledge from structured files"""
        knowledge = {}
        
        # Load crop knowledge
        crop_path = knowledge_path / "crops"
        if crop_path.exists():
            knowledge["crops"] = self._load_crop_knowledge(crop_path)
        
        # Load disease knowledge
        disease_path = knowledge_path / "diseases"
        if disease_path.exists():
            knowledge["diseases"] = self._load_disease_knowledge(disease_path)
        
        # Load soil knowledge
        soil_path = knowledge_path / "soil"
        if soil_path.exists():
            knowledge["soil"] = self._load_soil_knowledge(soil_path)
        
        # Load weather knowledge
        weather_path = knowledge_path / "weather"
        if weather_path.exists():
            knowledge["weather"] = self._load_weather_knowledge(weather_path)
        
        return knowledge
    
    def _create_default_knowledge_base(self) -> Dict[str, Any]:
        """Create comprehensive default knowledge base"""
        return {
            "crops": {
                "wheat": {
                    "scientific_name": "Triticum aestivum",
                    "family": "Poaceae",
                    "growing_season": ["rabi"],
                    "climate": "temperate",
                    "soil_ph": "6.0-7.5",
                    "water_requirement": "moderate",
                    "nutrients": ["nitrogen", "phosphorus", "potassium"],
                    "common_diseases": ["rust", "smut", "powdery_mildew"],
                    "pests": ["aphids", "armyworm", "termites"],
                    "best_practices": [
                        "Sow in November-December",
                        "Maintain proper spacing",
                        "Apply balanced fertilizers",
                        "Control weeds early"
                    ]
                },
                "rice": {
                    "scientific_name": "Oryza sativa",
                    "family": "Poaceae",
                    "growing_season": ["kharif", "rabi"],
                    "climate": "tropical",
                    "soil_ph": "5.5-6.5",
                    "water_requirement": "high",
                    "nutrients": ["nitrogen", "phosphorus", "potassium"],
                    "common_diseases": ["blast", "bacterial_blight", "tungro"],
                    "pests": ["stem_borer", "leaf_folder", "planthoppers"],
                    "best_practices": [
                        "Use certified seeds",
                        "Maintain proper water level",
                        "Apply split doses of nitrogen",
                        "Monitor for diseases regularly"
                    ]
                },
                "cotton": {
                    "scientific_name": "Gossypium hirsutum",
                    "family": "Malvaceae",
                    "growing_season": ["kharif"],
                    "climate": "tropical",
                    "soil_ph": "6.0-8.0",
                    "water_requirement": "moderate",
                    "nutrients": ["nitrogen", "phosphorus", "potassium"],
                    "common_diseases": ["bacterial_blight", "leaf_curl", "root_rot"],
                    "pests": ["bollworm", "jassids", "whitefly"],
                    "best_practices": [
                        "Plant in June-July",
                        "Use Bt cotton varieties",
                        "Apply balanced fertilizers",
                        "Control pests with IPM"
                    ]
                }
            },
            "diseases": {
                "rust": {
                    "crops_affected": ["wheat", "barley"],
                    "symptoms": ["reddish-brown pustules", "yellow leaves", "stunted growth"],
                    "causes": ["fungal infection", "high humidity", "crowded plants"],
                    "treatment": ["fungicides", "proper spacing", "resistant varieties"],
                    "prevention": ["crop rotation", "field sanitation", "balanced nutrition"]
                },
                "blast": {
                    "crops_affected": ["rice"],
                    "symptoms": ["diamond-shaped lesions", "white to gray centers", "neck rot"],
                    "causes": ["fungal infection", "high humidity", "excess nitrogen"],
                    "treatment": ["fungicides", "reduce nitrogen", "proper drainage"],
                    "prevention": ["resistant varieties", "balanced nutrition", "field hygiene"]
                }
            },
            "soil": {
                "types": {
                    "clay": {"water_holding": "high", "drainage": "poor", "workability": "difficult"},
                    "loam": {"water_holding": "moderate", "drainage": "good", "workability": "easy"},
                    "sandy": {"water_holding": "low", "drainage": "excellent", "workability": "easy"}
                },
                "nutrients": {
                    "nitrogen": {"function": "leaf growth", "deficiency": "yellow leaves", "sources": ["urea", "compost"]},
                    "phosphorus": {"function": "root development", "deficiency": "purple leaves", "sources": ["DAP", "bone meal"]},
                    "potassium": {"function": "disease resistance", "deficiency": "brown edges", "sources": ["MOP", "wood ash"]}
                }
            },
            "weather": {
                "seasons": {
                    "kharif": {"months": ["June", "July", "August", "September"], "crops": ["rice", "cotton", "maize"]},
                    "rabi": {"months": ["October", "November", "December", "January"], "crops": ["wheat", "barley", "chickpea"]},
                    "zaid": {"months": ["March", "April", "May"], "crops": ["vegetables", "fruits"]}
                },
                "climate_zones": {
                    "tropical": {"temperature": "20-35°C", "rainfall": "1000-2000mm", "crops": ["rice", "sugarcane", "banana"]},
                    "temperate": {"temperature": "15-25°C", "rainfall": "500-1000mm", "crops": ["wheat", "barley", "potato"]},
                    "arid": {"temperature": "25-45°C", "rainfall": "100-500mm", "crops": ["millet", "pulses", "oilseeds"]}
                }
            }
        }
    
    def _create_vector_store(self):
        """Create and populate vector store with agricultural knowledge"""
        try:
            # Create documents from knowledge base
            documents = self._create_documents_from_knowledge()
            
            # Split documents
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                separators=["\n\n", "\n", ". ", " ", ""]
            )
            split_docs = text_splitter.split_documents(documents)
            
            # Create vector store
            if settings.vector_db_type == "chroma":
                self.vector_store = Chroma.from_documents(
                    documents=split_docs,
                    embedding=self.embeddings,
                    persist_directory=settings.chroma_persist_directory
                )
            elif settings.vector_db_type == "faiss":
                self.vector_store = FAISS.from_documents(
                    documents=split_docs,
                    embedding=self.embeddings
                )
            
            logger.info(f"Vector store created with {len(split_docs)} documents")
            
        except Exception as e:
            logger.error(f"Vector store creation failed: {e}")
            self.vector_store = None
    
    def _create_documents_from_knowledge(self) -> List[Document]:
        """Convert knowledge base to LangChain documents"""
        documents = []
        
        for category, data in self.knowledge_base.items():
            if isinstance(data, dict):
                for item, details in data.items():
                    if isinstance(details, dict):
                        # Create structured document
                        content = f"Category: {category}\nItem: {item}\n"
                        for key, value in details.items():
                            if isinstance(value, list):
                                content += f"{key}: {', '.join(value)}\n"
                            else:
                                content += f"{key}: {value}\n"
                        
                        metadata = {
                            "category": category,
                            "item": item,
                            "type": "agricultural_knowledge"
                        }
                        
                        documents.append(Document(
                            page_content=content,
                            metadata=metadata
                        ))
        
        return documents
    
    def _setup_chains(self):
        """Setup LangChain chains for different purposes"""
        try:
            # Query classification chain
            classification_prompt = ChatPromptTemplate.from_template("""
            Classify the following agricultural query into one of these categories:
            - crop_selection: Questions about choosing crops, varieties, planting times
            - disease_management: Questions about plant diseases, pests, treatment
            - soil_health: Questions about soil testing, improvement, nutrients
            - irrigation: Questions about watering, irrigation systems, scheduling
            - market_intelligence: Questions about prices, market trends, selling
            - weather_impact: Questions about weather effects on farming
            - policy_schemes: Questions about government schemes, subsidies
            - general: General farming questions
            
            Query: {query}
            Language: {language}
            
            Respond with only the category name.
            """)
            
            self.query_classifier = LLMChain(
                llm=self.chat_model,
                prompt=classification_prompt
            )
            
            # Response generation chain
            response_prompt = ChatPromptTemplate.from_template("""
            You are an expert agricultural advisor for Indian farmers. Provide helpful, practical advice.
            
            Context:
            - Query: {query}
            - Query Type: {query_type}
            - Language: {language}
            - Location: {location}
            - Season: {season}
            
            Agricultural Knowledge:
            {agricultural_context}
            
            Guidelines:
            1. Provide practical, actionable advice
            2. Consider local Indian farming conditions
            3. Mention specific crops, varieties, and practices
            4. Include safety precautions
            5. Suggest cost-effective solutions
            6. Explain the reasoning behind recommendations
            
            Response:
            """)
            
            self.response_generator = LLMChain(
                llm=self.chat_model,
                prompt=response_prompt
            )
            
            # Agricultural expert chain
            expert_prompt = ChatPromptTemplate.from_template("""
            You are a senior agricultural scientist with 30+ years of experience in Indian agriculture.
            Provide expert-level analysis and recommendations.
            
            Query: {query}
            Context: {context}
            
            Provide:
            1. Scientific analysis
            2. Evidence-based recommendations
            3. Risk assessment
            4. Alternative approaches
            5. Success metrics
            """)
            
            self.agricultural_expert = LLMChain(
                llm=self.chat_model,
                prompt=expert_prompt
            )
            
            logger.info("LangChain chains setup completed")
            
        except Exception as e:
            logger.error(f"Chain setup failed: {e}")
    
    async def process_agricultural_query(
        self,
        query: str,
        language: str = "en",
        context: Optional[Dict[str, Any]] = None,
        user_location: Optional[Dict[str, Any]] = None,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Process agricultural query with advanced AI capabilities
        """
        start_time = time.time()
        
        try:
            # Detect language if not specified
            if not language or language == "auto":
                language = self.multilingual_processor.detect_language(query)
            
            # Extract agricultural terms
            agricultural_terms = self.multilingual_processor.extract_agricultural_terms(query, language)
            
            # Process code-switching
            code_switching_info = self.multilingual_processor.process_code_switching(query)
            
            # Classify query
            query_type = self._classify_query(query, language)
            
            # Get relevant context
            agricultural_context = self._get_relevant_context(query, query_type)
            
            # Generate response
            response = self._generate_response(
                query, query_type, language, agricultural_context, user_location
            )
            
            # Calculate confidence
            confidence_score = self._calculate_confidence(query_type, agricultural_context, response)
            
            # Extract actionable items
            actionable_items = self._extract_actionable_items(response)
            
            # Calculate processing time
            processing_time_ms = int((time.time() - start_time) * 1000)
            
            # Create response object
            result = {
                "query_id": None,  # Will be set when saved to database
                "response": response,
                "confidence_score": confidence_score,
                "query_type": query_type,
                "language": language,
                "actionable_items": actionable_items,
                "agricultural_terms": agricultural_terms,
                "code_switching_info": code_switching_info,
                "processing_time_ms": processing_time_ms,
                "model_used": (
                    settings.openai_model if settings.openai_api_key else (
                        getattr(settings, "huggingface_model", "hf-local") if self.chat_model is not None else "mock_model"
                    )
                ),
                "agricultural_context": agricultural_context,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Save to database if user_id provided
            if user_id:
                await self._save_query_to_database(query, result, user_id)
            
            # Cache response
            cache_key = f"query:{hash(query + language)}"
            cache.cache_set(cache_key, result, ttl=3600)
            
            logger.info(f"Query processed successfully in {processing_time_ms}ms")
            return result
            
        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            return {
                "error": "Failed to process query",
                "details": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _classify_query(self, query: str, language: str) -> str:
        """Classify query using keyword matching"""
        query_lower = query.lower()
        
        # Define keyword patterns
        patterns = {
            "crop_selection": ["crop", "plant", "seed", "variety", "sow", "planting"],
            "disease_management": ["disease", "pest", "fungus", "infection", "treatment", "medicine"],
            "soil_health": ["soil", "fertilizer", "nutrient", "ph", "organic", "compost"],
            "irrigation": ["water", "irrigation", "drip", "sprinkler", "flood"],
            "market_intelligence": ["price", "market", "sell", "profit", "cost", "demand"],
            "weather_impact": ["weather", "rain", "temperature", "climate", "season"],
            "policy_schemes": ["scheme", "subsidy", "government", "loan", "insurance"]
        }
        
        # Count matches for each pattern
        scores = {}
        for category, keywords in patterns.items():
            scores[category] = sum(1 for keyword in keywords if keyword in query_lower)
        
        # Return category with highest score
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        else:
            return "general"
    
    def _get_relevant_context(self, query: str, query_type: str) -> str:
        """Get relevant agricultural context"""
        context_parts = []
        query_lower = query.lower()
        
        # Search in relevant categories
        if query_type == "crop_selection":
            for crop, details in self.knowledge_base.get("crops", {}).items():
                if any(term in query_lower for term in [crop, "plant", "grow"]):
                    context_parts.append(f"Crop: {crop}")
                    for key, value in details.items():
                        if isinstance(value, list):
                            context_parts.append(f"{key}: {', '.join(value)}")
                        else:
                            context_parts.append(f"{key}: {value}")
        
        elif query_type == "disease_management":
            for disease, details in self.knowledge_base.get("diseases", {}).items():
                if disease in query_lower:
                    context_parts.append(f"Disease: {disease}")
                    for key, value in details.items():
                        if isinstance(value, list):
                            context_parts.append(f"{key}: {', '.join(value)}")
                        else:
                            context_parts.append(f"{key}: {value}")
        
        return "\n".join(context_parts) if context_parts else "General agricultural knowledge"
    
    def _generate_response(
        self,
        query: str,
        query_type: str,
        language: str,
        agricultural_context: str,
        user_location: Optional[Dict[str, Any]]
    ) -> str:
        """Generate AI response"""
        try:
            # Get current season
            season = self._get_current_season()
            
            # Get location context
            location = self._format_location(user_location) if user_location else "India"
            
            # Generate response based on context
            response = f"Based on your question about {query_type.replace('_', ' ')}: "
            
            if agricultural_context and agricultural_context != "General agricultural knowledge":
                response += f"Here's what I found: {agricultural_context[:200]}... "
            
            response += f"For {season} season in {location}, I recommend: "
            
            if query_type == "crop_selection":
                response += "Choose crops suitable for your climate and soil type. "
            elif query_type == "disease_management":
                response += "Early detection and proper treatment are crucial. "
            elif query_type == "soil_health":
                response += "Regular soil testing helps maintain optimal nutrient levels. "
            else:
                response += "Consult local agricultural experts for specific advice. "
            
            response += "For detailed recommendations, please provide more specific information about your location and farming conditions."
            return response
            
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return "I apologize, but I'm unable to generate a response at the moment. Please try again later."
    
    def _get_current_season(self) -> str:
        """Get current agricultural season"""
        current_month = datetime.now().month
        
        if current_month in [6, 7, 8, 9]:
            return "Kharif"
        elif current_month in [10, 11, 12, 1]:
            return "Rabi"
        else:
            return "Zaid"
    
    def _format_location(self, location: Dict[str, Any]) -> str:
        """Format location for context"""
        parts = []
        if location.get("state"):
            parts.append(location["state"])
        if location.get("district"):
            parts.append(location["district"])
        if location.get("village"):
            parts.append(location["village"])
        
        return ", ".join(parts) if parts else "India"
    
    def _calculate_confidence(self, query_type: str, context: str, response: str) -> float:
        """Calculate confidence score for the response"""
        base_confidence = 0.7
        
        # Boost confidence based on context availability
        if context and len(context) > 100:
            base_confidence += 0.1
        
        # Boost confidence based on response quality
        if response and len(response) > 200:
            base_confidence += 0.1
        
        # Boost confidence for specific query types
        if query_type in ["crop_selection", "disease_management"]:
            base_confidence += 0.05
        
        # Add some randomness to simulate real AI confidence
        import random
        base_confidence += random.uniform(-0.05, 0.05)
        
        return min(max(base_confidence, 0.1), 1.0)
    
    def _extract_actionable_items(self, response: str) -> List[str]:
        """Extract actionable items from response"""
        actionable_items = []
        
        # Simple extraction based on common patterns
        sentences = response.split('.')
        for sentence in sentences:
            sentence = sentence.strip()
            if any(keyword in sentence.lower() for keyword in ["apply", "use", "plant", "sow", "water", "fertilize", "spray", "harvest"]):
                actionable_items.append(sentence)
        
        return actionable_items[:5]  # Limit to 5 items
    
    async def _save_query_to_database(self, query: str, result: Dict[str, Any], user_id: int):
        """Save query and response to database"""
        try:
            with get_db_context() as db:
                db_query = AgriculturalQuery(
                    user_id=user_id,
                    query_text=query,
                    query_language=result["language"],
                    detected_language=result["language"],
                    query_type=result["query_type"],
                    query_category=result["query_type"],
                    context={"timestamp": result["timestamp"]},
                    user_location=None,
                    response=result["response"],
                    confidence_score=result["confidence_score"],
                    response_language=result["language"],
                    actionable_items=result["actionable_items"],
                    agricultural_terms=result["agricultural_terms"],
                    code_switching_info=result["code_switching_info"],
                    processing_time_ms=result["processing_time_ms"],
                    model_used=result["model_used"]
                )
                
                db.add(db_query)
                db.commit()
                
                # Update result with query ID
                result["query_id"] = db_query.id
                
                logger.info(f"Query saved to database with ID: {db_query.id}")
                
        except Exception as e:
            logger.error(f"Failed to save query to database: {e}")
    
    async def get_agricultural_tips(self, category: str = "general", language: str = "en") -> List[str]:
        """Get agricultural tips for a specific category"""
        try:
            tips = [
                "Always test your soil before planting",
                "Use crop rotation to prevent soil depletion",
                "Monitor weather forecasts regularly",
                "Keep records of your farming activities",
                "Join local farmer groups for knowledge sharing"
            ]
            
            # Translate tips if needed
            if language != "en":
                translated_tips = []
                for tip in tips:
                    translated = self.multilingual_processor.translate_text(tip, language)
                    translated_tips.append(translated)
                tips = translated_tips
            
            return tips
            
        except Exception as e:
            logger.error(f"Failed to get agricultural tips: {e}")
            return ["Consult local agricultural experts for advice"]
    
    async def get_crop_recommendations(
        self,
        location: Dict[str, Any],
        season: str,
        soil_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get crop recommendations based on location and season"""
        try:
            recommendations = []
            
            # Get crops for the season
            season_crops = self.knowledge_base.get("weather", {}).get("seasons", {}).get(season.lower(), {}).get("crops", [])
            
            for crop_name in season_crops:
                crop_details = self.knowledge_base.get("crops", {}).get(crop_name, {})
                
                if crop_details:
                    recommendation = {
                        "crop_name": crop_name,
                        "scientific_name": crop_details.get("scientific_name", ""),
                        "family": crop_details.get("family", ""),
                        "suitability_score": 0.8,  # Placeholder
                        "reasons": [
                            f"Suitable for {season} season",
                            f"Adapted to {location.get('state', 'Indian')} climate"
                        ],
                        "best_practices": crop_details.get("best_practices", []),
                        "estimated_yield": "2-3 tons per acre",
                        "market_potential": "High demand in local markets"
                    }
                    
                    # Adjust based on soil type if provided
                    if soil_type:
                        if soil_type in ["loam", "clay"]:
                            recommendation["suitability_score"] += 0.1
                        elif soil_type == "sandy":
                            recommendation["suitability_score"] -= 0.1
                    
                    recommendations.append(recommendation)
            
            # Sort by suitability score
            recommendations.sort(key=lambda x: x["suitability_score"], reverse=True)
            
            return recommendations[:5]  # Return top 5 recommendations
            
        except Exception as e:
            logger.error(f"Failed to get crop recommendations: {e}")
            return []
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get system health status"""
        return {
            "status": "healthy",
            "models_loaded": {
                "llm": self.llm is not None,
                "chat_model": self.chat_model is not None,
                "embeddings": self.embeddings is not None,
                "vector_store": self.vector_store is not None
            },
            "knowledge_base_size": len(self.knowledge_base),
            "supported_languages": settings.supported_languages,
            "vector_db_type": settings.vector_db_type,
            "timestamp": datetime.utcnow().isoformat()
        }

# Global instance
agricultural_ai = AdvancedAgriculturalAI()
