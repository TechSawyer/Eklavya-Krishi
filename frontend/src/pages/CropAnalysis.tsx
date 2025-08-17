import React, { useState } from 'react';
import { Leaf, Search, Upload, AlertTriangle, CheckCircle, Info } from 'lucide-react';

const CropAnalysis: React.FC = () => {
  const [selectedCrop, setSelectedCrop] = useState('');
  const [symptoms, setSymptoms] = useState('');

  const crops = ['Rice', 'Wheat', 'Cotton', 'Sugarcane', 'Maize', 'Pulses'];

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          <Leaf className="inline h-10 w-10 text-green-600 mr-3" />
          Crop Analysis & Management
        </h1>
        <p className="text-xl text-gray-600">
          Get crop recommendations, detect diseases, and learn best practices
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Crop Recommendations */}
        <div className="bg-white rounded-2xl shadow-lg p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Crop Recommendations</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Select Crop</label>
              <select
                value={selectedCrop}
                onChange={(e) => setSelectedCrop(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
              >
                <option value="">Choose a crop...</option>
                {crops.map((crop) => (
                  <option key={crop} value={crop}>{crop}</option>
                ))}
              </select>
            </div>
            {selectedCrop && (
              <div className="bg-green-50 rounded-lg p-4">
                <h3 className="font-semibold text-green-900 mb-2">Recommendations for {selectedCrop}</h3>
                <ul className="text-green-800 text-sm space-y-1">
                  <li>• Plant in optimal season</li>
                  <li>• Maintain proper soil pH</li>
                  <li>• Follow irrigation schedule</li>
                  <li>• Monitor for common pests</li>
                </ul>
              </div>
            )}
          </div>
        </div>

        {/* Disease Detection */}
        <div className="bg-white rounded-2xl shadow-lg p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Disease Detection</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Describe Symptoms</label>
              <textarea
                value={symptoms}
                onChange={(e) => setSymptoms(e.target.value)}
                placeholder="Describe the symptoms you're seeing..."
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent resize-none"
                rows={4}
              />
            </div>
            <button className="w-full bg-green-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-green-700 transition-colors duration-200">
              <Search className="inline h-5 w-5 mr-2" />
              Analyze Symptoms
            </button>
          </div>
        </div>
      </div>

      {/* Best Practices */}
      <div className="bg-white rounded-2xl shadow-lg p-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Best Practices</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-4 bg-blue-50 rounded-lg">
            <CheckCircle className="h-8 w-8 text-blue-600 mb-3" />
            <h3 className="font-semibold text-gray-900 mb-2">Soil Preparation</h3>
            <p className="text-gray-600 text-sm">Proper land preparation ensures optimal crop growth and yield.</p>
          </div>
          <div className="p-4 bg-green-50 rounded-lg">
            <Info className="h-8 w-8 text-green-600 mb-3" />
            <h3 className="font-semibold text-gray-900 mb-2">Irrigation</h3>
            <p className="text-gray-600 text-sm">Follow recommended irrigation schedules based on crop stage and weather.</p>
          </div>
          <div className="p-4 bg-yellow-50 rounded-lg">
            <AlertTriangle className="h-8 w-8 text-yellow-600 mb-3" />
            <h3 className="font-semibold text-gray-900 mb-2">Pest Management</h3>
            <p className="text-gray-600 text-sm">Implement integrated pest management for sustainable farming.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CropAnalysis;
