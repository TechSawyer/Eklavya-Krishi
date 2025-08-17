import React, { useState } from 'react';
import { Cloud, MapPin, Thermometer, Droplets, Wind, Eye, Gauge } from 'lucide-react';

const WeatherDashboard: React.FC = () => {
  const [latitude, setLatitude] = useState('28.6139');
  const [longitude, setLongitude] = useState('77.2090');
  const [weatherData, setWeatherData] = useState<any>(null);

  // Mock weather data for demonstration
  const mockWeatherData = {
    current: {
      temperature: 28.5,
      humidity: 65,
      pressure: 1013,
      description: "scattered clouds",
      wind_speed: 12.3,
      wind_direction: 180,
      visibility: 10000,
      rainfall: 0
    },
    forecast: [
      { date: "2024-01-20", avg_temperature: 28, min_temperature: 22, max_temperature: 32, total_rainfall: 0 },
      { date: "2024-01-21", avg_temperature: 29, min_temperature: 23, max_temperature: 33, total_rainfall: 5 },
      { date: "2024-01-22", avg_temperature: 27, min_temperature: 21, max_temperature: 31, total_rainfall: 10 }
    ],
    agricultural_insights: {
      crop_risk_level: "low",
      irrigation_needs: "normal",
      pest_risk: "low",
      harvest_timing: "optimal",
      storage_conditions: "good"
    }
  };

  const handleLocationSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setWeatherData(mockWeatherData);
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          <Cloud className="inline h-10 w-10 text-blue-600 mr-3" />
          Weather Dashboard
        </h1>
        <p className="text-xl text-gray-600">
          Get real-time weather data and agricultural insights for your location
        </p>
      </div>

      {/* Location Input */}
      <div className="bg-white rounded-2xl shadow-lg p-8">
        <form onSubmit={handleLocationSubmit} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                <MapPin className="inline h-4 w-4 mr-2" />
                Latitude
              </label>
              <input
                type="number"
                step="any"
                value={latitude}
                onChange={(e) => setLatitude(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="28.6139"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                <MapPin className="inline h-4 w-4 mr-2" />
                Longitude
              </label>
              <input
                type="number"
                step="any"
                value={longitude}
                onChange={(e) => setLongitude(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="77.2090"
              />
            </div>
          </div>
          <button
            type="submit"
            className="w-full bg-blue-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-blue-700 transition-colors duration-200"
          >
            Get Weather Data
          </button>
        </form>
      </div>

      {/* Weather Display */}
      {weatherData && (
        <div className="space-y-6">
          {/* Current Weather */}
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Current Weather</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <Thermometer className="h-8 w-8 text-blue-600 mx-auto mb-2" />
                <div className="text-2xl font-bold text-gray-900">{weatherData.current.temperature}°C</div>
                <div className="text-gray-600">Temperature</div>
              </div>
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <Droplets className="h-8 w-8 text-green-600 mx-auto mb-2" />
                <div className="text-2xl font-bold text-gray-900">{weatherData.current.humidity}%</div>
                <div className="text-gray-600">Humidity</div>
              </div>
              <div className="text-center p-4 bg-purple-50 rounded-lg">
                <Wind className="h-8 w-8 text-purple-600 mx-auto mb-2" />
                <div className="text-2xl font-bold text-gray-900">{weatherData.current.wind_speed} km/h</div>
                <div className="text-gray-600">Wind Speed</div>
              </div>
              <div className="text-center p-4 bg-orange-50 rounded-lg">
                <Gauge className="h-8 w-8 text-orange-600 mx-auto mb-2" />
                <div className="text-2xl font-bold text-gray-900">{weatherData.current.pressure} hPa</div>
                <div className="text-gray-600">Pressure</div>
              </div>
            </div>
          </div>

          {/* Agricultural Insights */}
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Agricultural Insights</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
              {Object.entries(weatherData.agricultural_insights).map(([key, value]) => (
                <div key={key} className="text-center p-4 bg-green-50 rounded-lg">
                  <div className="text-lg font-semibold text-gray-900 capitalize">
                    {key.replace('_', ' ')}
                  </div>
                  <div className="text-2xl font-bold text-green-600 capitalize">
                    {value as string}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Forecast */}
          <div className="bg-white rounded-2xl shadow-lg p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">7-Day Forecast</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {weatherData.forecast.map((day: any, index: number) => (
                <div key={index} className="p-4 border border-gray-200 rounded-lg">
                  <div className="text-center">
                    <div className="font-semibold text-gray-900">{day.date}</div>
                    <div className="text-3xl font-bold text-blue-600">{day.avg_temperature}°C</div>
                    <div className="text-sm text-gray-600">
                      {day.min_temperature}°C - {day.max_temperature}°C
                    </div>
                    <div className="text-sm text-gray-600 mt-2">
                      Rainfall: {day.total_rainfall}mm
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default WeatherDashboard;
