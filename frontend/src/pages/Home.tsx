import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { 
  Leaf, 
  Cloud, 
  TrendingUp, 
  FileText, 
  Database, 
  MessageCircle, 
  Globe, 
  Smartphone,
  Shield,
  Zap,
  Users,
  Award
} from 'lucide-react';

const Home: React.FC = () => {
  const [selectedLanguage, setSelectedLanguage] = useState('en');

  const features = [
    {
      icon: MessageCircle,
      title: 'AI Agricultural Advisor',
      description: 'Ask questions in your preferred language and get intelligent, contextual advice for farming decisions.',
      color: 'text-green-600',
      bgColor: 'bg-green-50'
    },
    {
      icon: Cloud,
      title: 'Weather Intelligence',
      description: 'Real-time weather data with agricultural insights and crop-specific recommendations.',
      color: 'text-blue-600',
      bgColor: 'bg-blue-50'
    },
    {
      icon: Leaf,
      title: 'Crop Management',
      description: 'Disease detection, best practices, and yield estimation for optimal crop production.',
      color: 'text-emerald-600',
      bgColor: 'bg-emerald-50'
    },
    {
      icon: TrendingUp,
      title: 'Market Intelligence',
      description: 'Price trends, market analysis, and selling advice to maximize your profits.',
      color: 'text-purple-600',
      bgColor: 'bg-purple-50'
    },
    {
      icon: FileText,
      title: 'Policy Updates',
      description: 'Stay informed about government schemes, subsidies, and agricultural policies.',
      color: 'text-orange-600',
      bgColor: 'bg-orange-50'
    },
    {
      icon: Database,
      title: 'Soil Health',
      description: 'Soil testing recommendations and improvement strategies for better crop yields.',
      color: 'text-amber-600',
      bgColor: 'bg-amber-50'
    }
  ];

  const stats = [
    { label: 'Supported Languages', value: '10+', icon: Globe },
    { label: 'Crop Types', value: '50+', icon: Leaf },
    { label: 'Daily Users', value: '1000+', icon: Users },
    { label: 'Success Rate', value: '95%', icon: Award }
  ];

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

  return (
    <div className="space-y-16">
      {/* Hero Section */}
      <section className="text-center py-20 bg-gradient-to-br from-green-50 via-blue-50 to-purple-50 rounded-3xl">
        <div className="max-w-4xl mx-auto px-4">
          <div className="flex justify-center mb-6">
            <div className="p-4 bg-green-100 rounded-full">
              <Leaf className="h-16 w-16 text-green-600" />
            </div>
          </div>
          
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            <span className="text-green-600">Eklavya Krishi</span>
            <br />
            <span className="text-2xl md:text-3xl text-gray-700">
              AI-Powered Agricultural Advisor
            </span>
          </h1>
          
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
            Get intelligent agricultural advice in your language. Ask questions about crops, weather, 
            market prices, and government policies. Your personal AI farming companion.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              to="/queries"
              className="inline-flex items-center px-8 py-4 bg-green-600 text-white font-semibold rounded-lg hover:bg-green-700 transition-colors duration-200 shadow-lg hover:shadow-xl"
            >
              <MessageCircle className="h-5 w-5 mr-2" />
              Ask Your Question
            </Link>
            <Link
              to="/about"
              className="inline-flex items-center px-8 py-4 bg-white text-green-600 font-semibold rounded-lg border-2 border-green-600 hover:bg-green-50 transition-colors duration-200"
            >
              Learn More
            </Link>
          </div>
        </div>
      </section>

      {/* Language Support */}
      <section className="text-center">
        <h2 className="text-3xl font-bold text-gray-900 mb-8">
          Available in Your Language
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 max-w-4xl mx-auto">
          {languages.map((lang) => (
            <div
              key={lang.code}
              className={`p-4 rounded-lg border-2 cursor-pointer transition-all duration-200 ${
                selectedLanguage === lang.code
                  ? 'border-green-500 bg-green-50 text-green-700'
                  : 'border-gray-200 bg-white hover:border-green-300 hover:bg-green-50'
              }`}
              onClick={() => setSelectedLanguage(lang.code)}
            >
              <div className="text-lg font-medium">{lang.name}</div>
              <div className="text-sm text-gray-500">{lang.code.toUpperCase()}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Features Grid */}
      <section>
        <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
          Comprehensive Agricultural Solutions
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <div
                key={index}
                className={`p-6 rounded-xl border border-gray-200 hover:shadow-lg transition-all duration-300 ${feature.bgColor}`}
              >
                <div className={`p-3 rounded-lg bg-white w-fit mb-4`}>
                  <Icon className={`h-8 w-8 ${feature.color}`} />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-3">
                  {feature.title}
                </h3>
                <p className="text-gray-600">
                  {feature.description}
                </p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Stats Section */}
      <section className="bg-white rounded-2xl p-8 shadow-lg">
        <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
          Platform Statistics
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
          {stats.map((stat, index) => {
            const Icon = stat.icon;
            return (
              <div key={index} className="text-center">
                <div className="flex justify-center mb-4">
                  <div className="p-3 bg-green-100 rounded-full">
                    <Icon className="h-8 w-8 text-green-600" />
                  </div>
                </div>
                <div className="text-3xl font-bold text-gray-900 mb-2">
                  {stat.value}
                </div>
                <div className="text-gray-600">
                  {stat.label}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Key Benefits */}
      <section className="bg-gradient-to-r from-green-50 to-blue-50 rounded-2xl p-8">
        <h2 className="text-3xl font-bold text-gray-900 text-center mb-12">
          Why Choose Eklavya Krishi?
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="space-y-6">
            <div className="flex items-start space-x-4">
              <div className="p-2 bg-green-100 rounded-lg">
                <Zap className="h-6 w-6 text-green-600" />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Instant AI Responses</h3>
                <p className="text-gray-600">Get intelligent agricultural advice within seconds, powered by advanced AI technology.</p>
              </div>
            </div>
            
            <div className="flex items-start space-x-4">
              <div className="p-2 bg-blue-100 rounded-lg">
                <Globe className="h-6 w-6 text-blue-600" />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Multilingual Support</h3>
                <p className="text-gray-600">Ask questions in Hindi, English, or any regional language. We understand your dialect.</p>
              </div>
            </div>
            
            <div className="flex items-start space-x-4">
              <div className="p-2 bg-purple-100 rounded-lg">
                <Shield className="h-6 w-6 text-purple-600" />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Trusted Information</h3>
                <p className="text-gray-600">All recommendations are based on scientific research and local agricultural practices.</p>
              </div>
            </div>
          </div>
          
          <div className="space-y-6">
            <div className="flex items-start space-x-4">
              <div className="p-2 bg-orange-100 rounded-lg">
                <Smartphone className="h-6 w-6 text-orange-600" />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Accessible Anywhere</h3>
                <p className="text-gray-600">Use on your phone, tablet, or computer. Works even with limited internet connectivity.</p>
              </div>
            </div>
            
            <div className="flex items-start space-x-4">
              <div className="p-2 bg-emerald-100 rounded-lg">
                <Users className="h-6 w-6 text-emerald-600" />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Community Driven</h3>
                <p className="text-gray-600">Built with input from farmers, agricultural experts, and local communities.</p>
              </div>
            </div>
            
            <div className="flex items-start space-x-4">
              <div className="p-2 bg-amber-100 rounded-lg">
                <Award className="h-6 w-6 text-amber-600" />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Proven Results</h3>
                <p className="text-gray-600">Thousands of farmers have improved their yields and profits using our platform.</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="text-center bg-green-600 rounded-2xl p-12 text-white">
        <h2 className="text-3xl font-bold mb-4">
          Ready to Transform Your Farming?
        </h2>
        <p className="text-xl mb-8 text-green-100">
          Join thousands of farmers who are already using AI to make better decisions
        </p>
        <Link
          to="/queries"
          className="inline-flex items-center px-8 py-4 bg-white text-green-600 font-semibold rounded-lg hover:bg-gray-100 transition-colors duration-200 shadow-lg"
        >
          <MessageCircle className="h-5 w-5 mr-2" />
          Start Asking Questions Now
        </Link>
      </section>
    </div>
  );
};

export default Home;
