import React, { useState } from 'react';
import { useMutation } from 'react-query';
import { MessageCircle, Send, Bot, User, Globe, Lightbulb, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';

interface QueryResponse {
  query_id: number;
  response: string;
  confidence_score: number;
  query_type: string;
  language: string;
  actionable_items: string[];
  multilingual_response?: Record<string, string>;
  agricultural_terms: Array<{ term: string; category: string; language: string }>;
  code_switching_info?: any;
}

const AgriculturalQueries: React.FC = () => {
  const [query, setQuery] = useState('');
  const [language, setLanguage] = useState('en');
  const [responses, setResponses] = useState<QueryResponse[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const languages = [
    { code: 'en', name: 'English' },
    { code: 'hi', name: 'हिंदी' },
    { code: 'bn', name: 'বাংলা' },
    { code: 'te', name: 'తెలుగు' },
    { code: 'ta', name: 'தமிழ்' },
    { code: 'mr', name: 'मराठी' },
    { code: 'gu', name: 'ગુજરાતી' },
    { code: 'kn', name: 'ಕನ್ನಡ' },
    { code: 'ml', name: 'മലയാളം' },
    { code: 'pa', name: 'ਪੰਜਾਬੀ' }
  ];

  const sampleQuestions = [
    "When should I irrigate my wheat crop?",
    "What are the symptoms of rice blast disease?",
    "How to improve soil fertility naturally?",
    "Best time to plant cotton seeds?",
    "Current market prices for sugarcane?",
    "Government schemes for small farmers?",
    "मेरी गेहूं की फसल में पीले पत्ते क्यों आ रहे हैं?",
    "धान की फसल में सिंचाई कब करें?",
    "मिट्टी की उर्वरता कैसे बढ़ाएं?"
  ];

  const askQuestion = async (questionData: {
    query_text: string;
    language: string;
    context?: any;
    user_location?: any;
  }) => {
    const response = await fetch('/api/v1/queries/ask', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(questionData),
    });

    if (!response.ok) {
      throw new Error('Failed to get response');
    }

    return response.json();
  };

  const mutation = useMutation(askQuestion, {
    onSuccess: (data: QueryResponse) => {
      setResponses(prev => [data, ...prev]);
      setIsLoading(false);
      toast.success('Got your answer!');
    },
    onError: (error: Error) => {
      setIsLoading(false);
      toast.error('Failed to get response. Please try again.');
      console.error('Error:', error);
    },
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setIsLoading(true);
    mutation.mutate({
      query_text: query,
      language,
      context: {
        timestamp: new Date().toISOString(),
        user_agent: navigator.userAgent
      }
    });
  };

  const handleSampleQuestion = (question: string) => {
    setQuery(question);
    // Auto-detect language
    const detectedLang = question.match(/[\u0900-\u0DFF\u0E00-\u0E7F\u0E80-\u0EFF\u0F00-\u0FFF\u1000-\u109F\u1100-\u11FF\u1200-\u137F\u1380-\u139F\u13A0-\u13FF\u1400-\u167F\u1680-\u169F\u16A0-\u16FF\u1700-\u171F\u1720-\u173F\u1740-\u175F\u1760-\u177F\u1780-\u17FF\u1800-\u18AF\u1900-\u194F\u1950-\u197F\u1980-\u19DF\u19E0-\u19FF\u1A00-\u1A1F\u1A20-\u1AAF\u1AB0-\u1AFF\u1B00-\u1B7F\u1B80-\u1BBF\u1BC0-\u1BFF\u1C00-\u1C4F\u1C50-\u1C7F\u1C80-\u1C8F\u1C90-\u1CBF\u1CD0-\u1CFF\u1D00-\u1D7F\u1D80-\u1DBF\u1DC0-\u1DFF\u1E00-\u1EFF\u1F00-\u1FFF]/) ? 'hi' : 'en';
    setLanguage(detectedLang);
  };

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600 bg-green-100';
    if (score >= 0.6) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  const getQueryTypeColor = (type: string) => {
    const colors: Record<string, string> = {
      irrigation: 'bg-blue-100 text-blue-800',
      crop_selection: 'bg-green-100 text-green-800',
      disease_management: 'bg-red-100 text-red-800',
      market_advice: 'bg-purple-100 text-purple-800',
      general: 'bg-gray-100 text-gray-800'
    };
    return colors[type] || colors.general;
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Ask Your Agricultural Questions
        </h1>
        <p className="text-xl text-gray-600 max-w-3xl mx-auto">
          Get intelligent, AI-powered advice for all your farming questions. Ask in any language - 
          Hindi, English, or regional dialects. Our system understands code-switching and provides 
          contextual recommendations.
        </p>
      </div>

      {/* Query Form */}
      <div className="bg-white rounded-2xl shadow-lg p-8">
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Language Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <Globe className="inline h-4 w-4 mr-2" />
              Choose Language
            </label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
            >
              {languages.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.name}
                </option>
              ))}
            </select>
          </div>

          {/* Query Input */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <MessageCircle className="inline h-4 w-4 mr-2" />
              Your Question
            </label>
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask about crops, weather, diseases, market prices, government schemes, or any agricultural topic..."
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent resize-none"
              rows={4}
              required
            />
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isLoading || !query.trim()}
            className="w-full bg-green-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors duration-200 flex items-center justify-center"
          >
            {isLoading ? (
              <>
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                Processing...
              </>
            ) : (
              <>
                <Send className="h-5 w-5 mr-2" />
                Ask Question
              </>
            )}
          </button>
        </form>
      </div>

      {/* Sample Questions */}
      <div className="bg-gradient-to-r from-green-50 to-blue-50 rounded-2xl p-8">
        <h3 className="text-2xl font-semibold text-gray-900 mb-6 text-center">
          <Lightbulb className="inline h-6 w-6 mr-2 text-yellow-600" />
          Sample Questions to Get Started
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {sampleQuestions.map((question, index) => (
            <button
              key={index}
              onClick={() => handleSampleQuestion(question)}
              className="p-4 bg-white rounded-lg border border-gray-200 hover:border-green-300 hover:bg-green-50 transition-all duration-200 text-left text-sm"
            >
              {question}
            </button>
          ))}
        </div>
      </div>

      {/* Responses */}
      {responses.length > 0 && (
        <div className="space-y-6">
          <h2 className="text-2xl font-bold text-gray-900 text-center">
            AI Responses
          </h2>
          {responses.map((response, index) => (
            <div key={index} className="bg-white rounded-2xl shadow-lg p-6 space-y-4">
              {/* Query Display */}
              <div className="flex items-start space-x-3">
                <div className="p-2 bg-blue-100 rounded-full">
                  <User className="h-5 w-5 text-blue-600" />
                </div>
                <div className="flex-1">
                  <div className="text-sm text-gray-500 mb-1">Your Question</div>
                  <div className="text-gray-900 font-medium">
                    {response.query_text || "Question about agriculture"}
                  </div>
                </div>
              </div>

              {/* AI Response */}
              <div className="flex items-start space-x-3">
                <div className="p-2 bg-green-100 rounded-full">
                  <Bot className="h-5 w-5 text-green-600" />
                </div>
                <div className="flex-1 space-y-4">
                  <div className="text-sm text-gray-500">AI Response</div>
                  
                  {/* Response Text */}
                  <div className="text-gray-900 leading-relaxed">
                    {response.response}
                  </div>

                  {/* Metadata */}
                  <div className="flex flex-wrap gap-3">
                    <span className={`px-3 py-1 rounded-full text-xs font-medium ${getQueryTypeColor(response.query_type)}`}>
                      {response.query_type.replace('_', ' ').toUpperCase()}
                    </span>
                    <span className={`px-3 py-1 rounded-full text-xs font-medium ${getConfidenceColor(response.confidence_score)}`}>
                      Confidence: {Math.round(response.confidence_score * 100)}%
                    </span>
                    <span className="px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                      {languages.find(l => l.code === response.language)?.name || response.language}
                    </span>
                  </div>

                  {/* Actionable Items */}
                  {response.actionable_items && response.actionable_items.length > 0 && (
                    <div className="bg-blue-50 rounded-lg p-4">
                      <h4 className="font-semibold text-blue-900 mb-2">Actionable Recommendations:</h4>
                      <ul className="space-y-1">
                        {response.actionable_items.map((item, idx) => (
                          <li key={idx} className="text-blue-800 text-sm flex items-start">
                            <span className="text-blue-600 mr-2">•</span>
                            {item}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Agricultural Terms */}
                  {response.agricultural_terms && response.agricultural_terms.length > 0 && (
                    <div className="bg-green-50 rounded-lg p-4">
                      <h4 className="font-semibold text-green-900 mb-2">Agricultural Terms Detected:</h4>
                      <div className="flex flex-wrap gap-2">
                        {response.agricultural_terms.map((term, idx) => (
                          <span key={idx} className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">
                            {term.term} ({term.category})
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Code Switching Info */}
                  {response.code_switching_info && (
                    <div className="bg-purple-50 rounded-lg p-4">
                      <h4 className="font-semibold text-purple-900 mb-2">Multilingual Analysis:</h4>
                      <div className="text-purple-800 text-sm">
                        <p>Detected languages: {response.code_switching_info.detected_languages?.join(', ')}</p>
                        {response.code_switching_info.code_switching_detected && (
                          <p className="mt-1">
                            <AlertCircle className="inline h-4 w-4 mr-1" />
                            Code-switching detected and processed
                          </p>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Multilingual Response */}
                  {response.multilingual_response && Object.keys(response.multilingual_response).length > 1 && (
                    <div className="bg-yellow-50 rounded-lg p-4">
                      <h4 className="font-semibold text-yellow-900 mb-2">Available in Multiple Languages:</h4>
                      <div className="space-y-2">
                        {Object.entries(response.multilingual_response).map(([lang, text]) => (
                          <div key={lang} className="text-yellow-800 text-sm">
                            <span className="font-medium">
                              {languages.find(l => l.code === lang)?.name || lang}:
                            </span>
                            <p className="mt-1">{text}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Tips */}
      <div className="bg-gradient-to-r from-yellow-50 to-orange-50 rounded-2xl p-8">
        <h3 className="text-2xl font-semibold text-gray-900 mb-6 text-center">
          Tips for Better Responses
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-3">
            <div className="flex items-start space-x-3">
              <div className="p-2 bg-yellow-100 rounded-lg">
                <Lightbulb className="h-5 w-5 text-yellow-600" />
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Be Specific</h4>
                <p className="text-gray-600 text-sm">Include crop name, location, and specific symptoms for better advice.</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <div className="p-2 bg-yellow-100 rounded-lg">
                <Globe className="h-5 w-5 text-yellow-600" />
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Use Your Language</h4>
                <p className="text-gray-600 text-sm">Ask in Hindi, English, or any regional language you're comfortable with.</p>
              </div>
            </div>
          </div>
          <div className="space-y-3">
            <div className="flex items-start space-x-3">
              <div className="p-2 bg-yellow-100 rounded-lg">
                <AlertCircle className="h-5 w-5 text-yellow-600" />
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Provide Context</h4>
                <p className="text-gray-600 text-sm">Mention weather conditions, soil type, or current season for relevant advice.</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <div className="p-2 bg-yellow-100 rounded-lg">
                <MessageCircle className="h-5 w-5 text-yellow-600" />
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Ask Follow-ups</h4>
                <p className="text-gray-600 text-sm">Don't hesitate to ask clarifying questions based on the AI's response.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AgriculturalQueries;
