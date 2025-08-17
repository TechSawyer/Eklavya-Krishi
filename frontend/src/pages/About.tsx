import React from 'react';
import { Leaf, Users, Target, Award, Globe, Code, Database } from 'lucide-react';

const About: React.FC = () => {
  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          <Leaf className="inline h-10 w-10 text-green-600 mr-3" />
          About Eklavya Krishi
        </h1>
        <p className="text-xl text-gray-600">
          Revolutionizing agriculture through AI-powered intelligence and multilingual support
        </p>
      </div>

      <div className="bg-white rounded-2xl shadow-lg p-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Our Mission</h2>
        <p className="text-gray-600 leading-relaxed mb-6">
          Eklavya Krishi is an innovative AI-powered agricultural advisory system designed specifically 
          for Indian farmers. Our mission is to democratize agricultural knowledge and provide 
          intelligent, contextual advice to farmers in their preferred language.
        </p>
        <p className="text-gray-600 leading-relaxed">
          We believe that every farmer deserves access to expert agricultural guidance, regardless of 
          their location, language, or digital literacy level. By combining cutting-edge AI technology 
          with deep agricultural expertise, we're building a bridge between traditional farming wisdom 
          and modern scientific knowledge.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <Target className="h-12 w-12 text-blue-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Our Vision</h3>
          <p className="text-gray-600">To become the most trusted AI agricultural advisor for Indian farmers</p>
        </div>
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <Users className="h-12 w-12 text-green-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Target Users</h3>
          <p className="text-gray-600">Farmers, agricultural workers, and rural communities across India</p>
        </div>
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <Award className="h-12 w-12 text-purple-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Impact Goal</h3>
          <p className="text-gray-600">Improve agricultural productivity and farmer livelihoods</p>
        </div>
      </div>

      <div className="bg-gradient-to-r from-green-50 to-blue-50 rounded-2xl p-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">Key Features</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-4">
            <div className="flex items-start space-x-3">
              <Globe className="h-6 w-6 text-green-600 mt-1" />
              <div>
                <h4 className="font-semibold text-gray-900">Multilingual Support</h4>
                <p className="text-gray-600 text-sm">Available in 10+ Indian languages with code-switching support</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <Code className="h-6 w-6 text-blue-600 mt-1" />
              <div>
                <h4 className="font-semibold text-gray-900">AI-Powered Intelligence</h4>
                <p className="text-gray-600 text-sm">Advanced language models for contextual agricultural advice</p>
              </div>
            </div>
          </div>
          <div className="space-y-4">
            <div className="flex items-start space-x-3">
              <Database className="h-6 w-6 text-purple-600 mt-1" />
              <div>
                <h4 className="font-semibold text-gray-900">Comprehensive Data</h4>
                <p className="text-gray-600 text-sm">Weather, soil, crop, market, and policy information</p>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <Leaf className="h-6 w-6 text-green-600 mt-1" />
              <div>
                <h4 className="font-semibold text-gray-900">Agricultural Expertise</h4>
                <p className="text-gray-600 text-sm">Domain-specific knowledge for Indian farming conditions</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-2xl shadow-lg p-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Technology Stack</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-3">Backend</h3>
            <ul className="space-y-2 text-gray-600">
              <li>• Python FastAPI for robust API development</li>
              <li>• LangChain for AI/ML processing</li>
              <li>• PostgreSQL for data storage</li>
              <li>• Redis for caching and performance</li>
            </ul>
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-3">Frontend</h3>
            <ul className="space-y-2 text-gray-600">
              <li>• React with TypeScript for modern UI</li>
              <li>• Tailwind CSS for responsive design</li>
              <li>• React Query for data management</li>
              <li>• Progressive Web App capabilities</li>
            </ul>
          </div>
        </div>
      </div>

      <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-2xl p-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">Hackathon Project</h2>
        <p className="text-gray-600 text-center mb-6">
          This project was developed for the agricultural AI hackathon, focusing on creating 
          innovative solutions for Indian agriculture. Our goal is to demonstrate the potential 
          of AI technology in addressing real-world agricultural challenges.
        </p>
        <div className="text-center">
          <div className="inline-flex items-center px-6 py-3 bg-green-600 text-white rounded-lg font-semibold">
            <Leaf className="h-5 w-5 mr-2" />
            Built for Indian Agriculture
          </div>
        </div>
      </div>
    </div>
  );
};

export default About;
