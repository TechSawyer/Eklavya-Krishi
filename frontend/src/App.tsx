import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from 'react-query';
import { Toaster } from 'react-hot-toast';

// Components
import Navbar from './components/Navbar';
import Footer from './components/Footer';

// Pages
import Home from './pages/Home';
import AgriculturalQueries from './pages/AgriculturalQueries';
import WeatherDashboard from './pages/WeatherDashboard';
import CropAnalysis from './pages/CropAnalysis';
import MarketIntelligence from './pages/MarketIntelligence';
import PolicyUpdates from './pages/PolicyUpdates';
import SoilHealth from './pages/SoilHealth';
import About from './pages/About';

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50">
          <Navbar />
          <main className="container mx-auto px-4 py-8">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/queries" element={<AgriculturalQueries />} />
              <Route path="/weather" element={<WeatherDashboard />} />
              <Route path="/crops" element={<CropAnalysis />} />
              <Route path="/market" element={<MarketIntelligence />} />
              <Route path="/policies" element={<PolicyUpdates />} />
              <Route path="/soil" element={<SoilHealth />} />
              <Route path="/about" element={<About />} />
            </Routes>
          </main>
          <Footer />
          <Toaster 
            position="top-right"
            toastOptions={{
              duration: 4000,
              style: {
                background: '#363636',
                color: '#fff',
              },
            }}
          />
        </div>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
