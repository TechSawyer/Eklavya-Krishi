import React from 'react';
import { FileText, Award, Calendar, Users } from 'lucide-react';

const PolicyUpdates: React.FC = () => {
  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          <FileText className="inline h-10 w-10 text-orange-600 mr-3" />
          Government Schemes & Policies
        </h1>
        <p className="text-xl text-gray-600">
          Stay informed about agricultural subsidies, loans, and government support programs
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl shadow-lg p-6">
          <Award className="h-12 w-12 text-green-600 mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">PM-KISAN</h3>
          <p className="text-gray-600 mb-4">Direct income support of ₹6,000 per year to farmers</p>
          <div className="text-sm text-gray-500">Deadline: 2024-12-31</div>
        </div>
        <div className="bg-white rounded-2xl shadow-lg p-6">
          <Users className="h-12 w-12 text-blue-600 mb-4" />
          <h3 className="text-xl font-semibold text-gray-900 mb-2">Soil Health Card</h3>
          <p className="text-gray-600 mb-4">Free soil testing and recommendations</p>
          <div className="text-sm text-gray-500">Status: Ongoing</div>
        </div>
      </div>
    </div>
  );
};

export default PolicyUpdates;
