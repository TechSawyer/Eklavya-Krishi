import React from 'react';
import { Database, TestTube, Leaf, TrendingUp } from 'lucide-react';

const SoilHealth: React.FC = () => {
  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          <Database className="inline h-10 w-10 text-amber-600 mr-3" />
          Soil Health & Testing
        </h1>
        <p className="text-xl text-gray-600">
          Get soil testing recommendations and improvement strategies
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <TestTube className="h-12 w-12 text-blue-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Soil Testing</h3>
          <p className="text-gray-600">Get recommendations for soil testing and analysis</p>
        </div>
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <Leaf className="h-12 w-12 text-green-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Improvement Tips</h3>
          <p className="text-gray-600">Learn how to improve soil fertility naturally</p>
        </div>
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <TrendingUp className="h-12 w-12 text-purple-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Monitor Progress</h3>
          <p className="text-gray-600">Track soil health improvements over time</p>
        </div>
      </div>
    </div>
  );
};

export default SoilHealth;
