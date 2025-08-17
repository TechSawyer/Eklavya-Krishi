import json
import logging
from typing import Dict, List, Optional, Any
from googletrans import Translator
import re

logger = logging.getLogger(__name__)

class MultilingualProcessor:
    """Handles multilingual processing for agricultural queries"""
    
    def __init__(self):
        self.translator = Translator()
        self.supported_languages = {
            "en": "English",
            "hi": "Hindi",
            "bn": "Bengali",
            "te": "Telugu",
            "ta": "Tamil",
            "mr": "Marathi",
            "gu": "Gujarati",
            "kn": "Kannada",
            "ml": "Malayalam",
            "pa": "Punjabi"
        }
        
        # Agricultural terms in different languages
        self.agricultural_terms = self._load_agricultural_terms()
        
        # Common code-switching patterns
        self.code_switching_patterns = self._load_code_switching_patterns()
    
    def _load_agricultural_terms(self) -> Dict[str, Dict[str, str]]:
        """Load agricultural terms in different languages"""
        return {
            "crops": {
                "en": ["rice", "wheat", "cotton", "sugarcane", "maize", "pulses"],
                "hi": ["चावल", "गेहूं", "कपास", "गन्ना", "मक्का", "दालें"],
                "bn": ["চাল", "গম", "কাপাস", "আখ", "ভুট্টা", "ডাল"],
                "te": ["వరి", "గోధుమ", "పత్తి", "చెరకు", "మొక్కజొన్న", "పప్పులు"],
                "ta": ["அரிசி", "கோதுமை", "பருத்தி", "கரும்பு", "மக்காச்சோளம்", "பருப்பு"],
                "mr": ["भात", "गहू", "कापूस", "ऊस", "मका", "डाळ"],
                "gu": ["ચોખા", "ઘઉં", "કપાસ", "શેરડી", "મકાઈ", "દાળ"],
                "kn": ["ಅಕ್ಕಿ", "ಗೋಧಿ", "ಹತ್ತಿ", "ಕಬ್ಬು", "ಮೆಕ್ಕೆಜೋಳ", "ಬೇಳೆಕಾಳು"],
                "ml": ["അരി", "ഗോതമ്പ്", "പഞ്ഞി", "കരിമ്പ്", "ചോളം", "പയർ"],
                "pa": ["ਚਾਵਲ", "ਕਣਕ", "ਕਪਾਹ", "ਗੰਨਾ", "ਮੱਕੀ", "ਦਾਲਾਂ"]
            },
            "irrigation": {
                "en": ["water", "irrigate", "moisture", "drought", "flood"],
                "hi": ["पानी", "सिंचाई", "नमी", "सूखा", "बाढ़"],
                "bn": ["জল", "সেচ", "আর্দ্রতা", "খরা", "বন্যা"],
                "te": ["నీరు", "నీటి సరఫరా", "తేమ", "వరద", "వరద"],
                "ta": ["தண்ணீர்", "நீர்ப்பாசனம்", "ஈரப்பதம்", "வறட்சி", "வெள்ளம்"],
                "mr": ["पाणी", "सिंचन", "ओलावा", "दुष्काळ", "पूर"],
                "gu": ["પાણી", "સિંચાઈ", "ભેજ", "દુકાળ", "પૂર"],
                "kn": ["ನೀರು", "ನೀರಾವರಿ", "ಆರ್ದ್ರತೆ", "ಬರ", "ವೃಷ್ಟಿ"],
                "ml": ["വെള്ളം", "നീരാവരി", "ഈർപ്പം", "ക്ഷാമം", "വെള്ളപ്പൊക്കം"],
                "pa": ["ਪਾਣੀ", "ਸਿੰਚਾਈ", "ਨਮੀ", "ਸੋਕਾ", "ਹੜ੍ਹ"]
            },
            "diseases": {
                "en": ["disease", "pest", "fungus", "virus", "infection"],
                "hi": ["रोग", "कीट", "फंगस", "वायरस", "संक्रमण"],
                "bn": ["রোগ", "পোকা", "ছত্রাক", "ভাইরাস", "সংক্রমণ"],
                "te": ["వ్యాధి", "కీటకం", "పుట్టగొడ్డు", "వైరస్", "అంటు"],
                "ta": ["நோய்", "பூச்சி", "பூஞ்சை", "வைரஸ்", "தொற்று"],
                "mr": ["रोग", "कीड", "बुरशी", "व्हायरस", "संसर्ग"],
                "gu": ["રોગ", "કીડા", "ફૂગ", "વાયરસ", "ચેપ"],
                "kn": ["ರೋಗ", "ಕೀಟ", "ಶಿಲೀಂಧ್ರ", "ವೈರಸ್", "ಸೋಂಕು"],
                "ml": ["രോഗം", "കീടം", "പൂപ്പൽ", "വൈറസ്", "അണുബാധ"],
                "pa": ["ਰੋਗ", "ਕੀੜਾ", "ਫੰਗਸ", "ਵਾਇਰਸ", "ਸੰਕਰਮਣ"]
            }
        }
    
    def _load_code_switching_patterns(self) -> List[Dict[str, str]]:
        """Load common code-switching patterns in Indian languages"""
        return [
            {
                "pattern": r"(\w+)\s+(की|के|का|से|में|पर)\s+(\w+)",
                "description": "Hindi postpositions with English words",
                "example": "crop की disease"
            },
            {
                "pattern": r"(\w+)\s+(is|are|was|were)\s+(\w+)",
                "description": "English verbs with Hindi/regional words",
                "example": "फसल is good"
            },
            {
                "pattern": r"(\w+)\s+(price|market|weather)\s+(\w+)",
                "description": "English agricultural terms with regional words",
                "example": "गेहूं price क्या है"
            }
        ]
    
    def detect_language(self, text: str) -> str:
        """Detect the primary language of the text"""
        try:
            # Simple heuristic-based detection
            if self._is_hindi(text):
                return "hi"
            elif self._is_bengali(text):
                return "bn"
            elif self._is_telugu(text):
                return "te"
            elif self._is_tamil(text):
                return "ta"
            elif self._is_marathi(text):
                return "mr"
            elif self._is_gujarati(text):
                return "gu"
            elif self._is_kannada(text):
                return "kn"
            elif self._is_malayalam(text):
                return "ml"
            elif self._is_punjabi(text):
                return "pa"
            else:
                return "en"
        except Exception as e:
            logger.error(f"Error detecting language: {e}")
            return "en"
    
    def _is_hindi(self, text: str) -> bool:
        """Check if text contains Hindi characters"""
        hindi_chars = re.findall(r'[\u0900-\u097F]', text)
        return len(hindi_chars) > len(text) * 0.3
    
    def _is_bengali(self, text: str) -> bool:
        """Check if text contains Bengali characters"""
        bengali_chars = re.findall(r'[\u0980-\u09FF]', text)
        return len(bengali_chars) > len(text) * 0.3
    
    def _is_telugu(self, text: str) -> bool:
        """Check if text contains Telugu characters"""
        telugu_chars = re.findall(r'[\u0C00-\u0C7F]', text)
        return len(telugu_chars) > len(text) * 0.3
    
    def _is_tamil(self, text: str) -> bool:
        """Check if text contains Tamil characters"""
        tamil_chars = re.findall(r'[\u0B80-\u0BFF]', text)
        return len(tamil_chars) > len(text) * 0.3
    
    def _is_marathi(self, text: str) -> bool:
        """Check if text contains Marathi characters (same as Hindi)"""
        return self._is_hindi(text)
    
    def _is_gujarati(self, text: str) -> bool:
        """Check if text contains Gujarati characters"""
        gujarati_chars = re.findall(r'[\u0A80-\u0AFF]', text)
        return len(gujarati_chars) > len(text) * 0.3
    
    def _is_kannada(self, text: str) -> bool:
        """Check if text contains Kannada characters"""
        kannada_chars = re.findall(r'[\u0C80-\u0CFF]', text)
        return len(kannada_chars) > len(text) * 0.3
    
    def _is_malayalam(self, text: str) -> bool:
        """Check if text contains Malayalam characters"""
        malayalam_chars = re.findall(r'[\u0D00-\u0D7F]', text)
        return len(malayalam_chars) > len(text) * 0.3
    
    def _is_punjabi(self, text: str) -> bool:
        """Check if text contains Punjabi characters"""
        punjabi_chars = re.findall(r'[\u0A00-\u0A7F]', text)
        return len(punjabi_chars) > len(text) * 0.3
    
    def translate_text(self, text: str, target_language: str = "en") -> str:
        """Translate text to target language"""
        try:
            if target_language == "en":
                result = self.translator.translate(text, dest="en")
                return result.text
            else:
                result = self.translator.translate(text, dest=target_language)
                return result.text
        except Exception as e:
            logger.error(f"Translation error: {e}")
            return text
    
    def process_code_switching(self, text: str) -> Dict[str, Any]:
        """Process code-switched text and extract components"""
        result = {
            "original_text": text,
            "detected_languages": [],
            "translated_components": {},
            "normalized_text": text,
            "code_switching_detected": False
        }
        
        # Detect primary language
        primary_lang = self.detect_language(text)
        result["detected_languages"].append(primary_lang)
        
        # Check for code switching patterns
        for pattern_info in self.code_switching_patterns:
            matches = re.findall(pattern_info["pattern"], text, re.IGNORECASE)
            if matches:
                result["code_switching_detected"] = True
                result["code_switching_patterns"] = pattern_info["description"]
        
        # Extract and translate components
        words = text.split()
        for word in words:
            word_lang = self.detect_language(word)
            if word_lang != primary_lang and word_lang not in result["detected_languages"]:
                result["detected_languages"].append(word_lang)
                
                # Translate to primary language for processing
                if primary_lang == "en":
                    translated = self.translate_text(word, "en")
                    result["translated_components"][word] = translated
        
        # Create normalized text for AI processing
        if result["code_switching_detected"]:
            normalized = text
            for original, translated in result["translated_components"].items():
                normalized = normalized.replace(original, translated)
            result["normalized_text"] = normalized
        
        return result
    
    def extract_agricultural_terms(self, text: str, language: str = "en") -> List[str]:
        """Extract agricultural terms from text"""
        extracted_terms = []
        text_lower = text.lower()
        
        # Get terms for the specified language
        if language in self.agricultural_terms:
            for category, terms in self.agricultural_terms[language].items():
                for term in terms:
                    if term.lower() in text_lower:
                        extracted_terms.append({
                            "term": term,
                            "category": category,
                            "language": language
                        })
        
        # Also check English terms for cross-language matching
        if language != "en":
            for category, terms in self.agricultural_terms["en"].items():
                for term in terms:
                    if term.lower() in text_lower:
                        extracted_terms.append({
                            "term": term,
                            "category": category,
                            "language": "en"
                        })
        
        return extracted_terms
    
    def create_multilingual_response(
        self,
        response: str,
        target_language: str,
        include_english: bool = True
    ) -> Dict[str, str]:
        """Create multilingual response"""
        result = {}
        
        if target_language == "en":
            result["en"] = response
        else:
            # Translate to target language
            translated = self.translate_text(response, target_language)
            result[target_language] = translated
            
            if include_english:
                result["en"] = response
        
        return result
    
    def get_language_specific_greeting(self, language: str) -> str:
        """Get greeting in specific language"""
        greetings = {
            "en": "Hello! How can I help you with your agricultural questions?",
            "hi": "नमस्ते! मैं आपकी कृषि संबंधी समस्याओं में कैसे मदद कर सकता हूं?",
            "bn": "নমস্কার! আমি কীভাবে আপনার কৃষি সম্পর্কিত প্রশ্নে সাহায্য করতে পারি?",
            "te": "నమస్కారం! మీ వ్యవసాయ సమస్యలలో నేను ఎలా సహాయం చేయగలను?",
            "ta": "வணக்கம்! உங்கள் வேளாண்மை கேள்விகளுக்கு நான் எப்படி உதவ முடியும்?",
            "mr": "नमस्कार! मी तुमच्या शेतीशी संबंधित प्रश्नांमध्ये कशी मदत करू शकतो?",
            "gu": "નમસ્તે! હું તમારા કૃષિ સંબંધિત પ્રશ્નોમાં કેવી રીતે મદદ કરી શકું?",
            "kn": "ನಮಸ್ಕಾರ! ನಿಮ್ಮ ಕೃಷಿ ಸಂಬಂಧಿತ ಪ್ರಶ್ನೆಗಳಲ್ಲಿ ನಾನು ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?",
            "ml": "നമസ്കാരം! നിങ്ങളുടെ കാർഷിക ചോദ്യങ്ങളിൽ ഞാൻ എങ്ങനെ സഹായിക്കാം?",
            "pa": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਤੁਹਾਡੇ ਖੇਤੀਬਾੜੀ ਸਬੰਧੀ ਸਵਾਲਾਂ ਵਿੱਚ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?"
        }
        
        return greetings.get(language, greetings["en"])
    
    def get_language_specific_farewell(self, language: str) -> str:
        """Get farewell message in specific language"""
        farewells = {
            "en": "Thank you! Feel free to ask more questions about agriculture.",
            "hi": "धन्यवाद! कृषि के बारे में और प्रश्न पूछने में संकोच न करें।",
            "bn": "ধন্যবাদ! কৃষি সম্পর্কে আরও প্রশ্ন জিজ্ঞাসা করতে দ্বিধা করবেন না।",
            "te": "ధన్యవాదాలు! వ్యవసాయం గురించి మరిన్ని ప్రశ్నలు అడగడానికి సంకోచించకండి।",
            "ta": "நன்றி! வேளாண்மை பற்றி மேலும் கேள்விகள் கேட்பதில் தயங்க வேண்டாம்.",
            "mr": "धन्यवाद! शेतीबद्दल अधिक प्रश्न विचारण्यास मागेल तयार व्हा.",
            "gu": "આભાર! કૃષિ વિશે વધુ પ્રશ્નો પૂછવામાં મુક્ત અનુભવો.",
            "kn": "ಧನ್ಯವಾದಗಳು! ಕೃಷಿಯ ಬಗ್ಗೆ ಹೆಚ್ಚಿನ ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಲು ಹಿಂಜರಿಯಬೇಡಿ.",
            "ml": "നന്ദി! കാർഷികരംഗത്തെക്കുറിച്ച് കൂടുതൽ ചോദ്യങ്ങൾ ചോദിക്കാൻ മടിക്കരുത്.",
            "pa": "ਧੰਨਵਾਦ! ਖੇਤੀਬਾੜੀ ਬਾਰੇ ਹੋਰ ਸਵਾਲ ਪੁੱਛਣ ਵਿੱਚ ਸੰਕੋਚ ਨਾ ਕਰੋ।"
        }
        
        return farewells.get(language, farewells["en"])
    
    def validate_language_code(self, language_code: str) -> bool:
        """Validate if language code is supported"""
        return language_code in self.supported_languages
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return self.supported_languages.copy()
