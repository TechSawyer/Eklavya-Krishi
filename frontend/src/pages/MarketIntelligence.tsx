import React from 'react';
import { TrendingUp, DollarSign, BarChart3, Calendar } from 'lucide-react';

const MarketIntelligence: React.FC = () => {
  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          <TrendingUp className="inline h-10 w-10 text-purple-600 mr-3" />
          Market Intelligence
        </h1>
        <p className="text-xl text-gray-600">
          Stay updated with crop prices, market trends, and selling advice
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <DollarSign className="h-12 w-12 text-green-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Current Prices</h3>
          <p className="text-gray-600">Get real-time crop prices from APMC markets</p>
        </div>
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <BarChart3 className="h-12 w-12 text-blue-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Price Trends</h3>
          <p className="text-gray-600">Analyze price patterns and market movements</p>
        </div>
        <div className="bg-white rounded-2xl shadow-lg p-6 text-center">
          <Calendar className="h-12 w-12 text-purple-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Selling Advice</h3>
          <p className="text-gray-600">Get recommendations on when to sell your crops</p>
        </div>
      </div>

      <div className="bg-white rounded-2xl shadow-lg p-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Market Overview</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="p-4 bg-green-50 rounded-lg text-center">
            <div className="text-2xl font-bold text-green-600">₹2,500</div>
            <div className="text-gray-600">Rice (per quintal)</div>
          </div>
          <div className="p-4 bg-blue-50 rounded-lg text-center">
            <div className="text-2xl font-bold text-blue-600">₹1,800</div>
            <div className="text-gray-600">Wheat (per quintal)</div>
          </div>
          <div className="p-4 bg-purple-50 rounded-lg text-center">
            <div className="text-2xl font-bold text-purple-600">₹6,500</div>
            <div className="text-gray-600">Cotton (per quintal)</div>
          </div>
          <div className="p-4 bg-orange-50 rounded-lg text-center">
            <div className="text-2xl font-bold text-orange-600">₹3,200</div>
            <div className="text-gray-600">Sugarcane (per quintal)</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MarketIntelligence;
