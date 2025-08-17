# 🚀 Eklavya Krishi - Deployment Guide

## 🏆 Hackathon Project Setup

This guide will help you deploy the complete Eklavya Krishi AI Agricultural Advisor system for your hackathon presentation.

## 📋 Prerequisites

- Docker and Docker Compose installed
- Python 3.9+ (for local development)
- Node.js 18+ (for local development)
- Git

## 🚀 Quick Start (Recommended for Hackathon)

### 1. Clone and Setup
```bash
git clone <your-repo-url>
cd Eklavya-Krishi
```

### 2. Environment Setup
Create a `.env` file in the root directory:
```bash
# AI/ML Services
OPENAI_API_KEY=your_openai_api_key_here
HUGGINGFACE_TOKEN=your_huggingface_token_here

# Weather APIs
VISUALCROSSING_API_KEY=your_visualcrossing_api_key_here
IMD_API_KEY=your_imd_api_key_here

# Database (optional - will use defaults)
DATABASE_URL=postgresql://eklavya_user:eklavya_password@localhost:5432/eklavya_krishi
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your_secret_key_here
```

### 3. Deploy with Docker (Easiest)
```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Access Your Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432

## 🔧 Local Development Setup

### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

## 🌟 Hackathon Demo Features

### 1. **Multilingual AI Advisor** (Main Feature)
- Navigate to `/queries`
- Ask questions in Hindi, English, or regional languages
- Example questions:
  - "When should I irrigate my wheat crop?"
  - "मेरी गेहूं की फसल में पीले पत्ते क्यों आ रहे हैं?"
  - "How to improve soil fertility?"

### 2. **Weather Intelligence**
- Navigate to `/weather`
- Enter coordinates (e.g., 28.6139, 77.2090 for Delhi)
- View agricultural weather insights

### 3. **Crop Analysis**
- Navigate to `/crops`
- Select crops and get recommendations
- Disease detection with symptoms

### 4. **Market Intelligence**
- Navigate to `/market`
- View crop prices and market trends

### 5. **Government Schemes**
- Navigate to `/policies`
- View agricultural subsidies and schemes

## 🎯 Key Innovation Points to Highlight

### **Technical Excellence**
1. **Multi-Modal AI Engine**: Combines NLP, image analysis, and agricultural knowledge
2. **Multilingual Processing**: Supports 10+ Indian languages with code-switching
3. **Real-time Data Integration**: Weather, market, and policy data
4. **Scalable Architecture**: Microservices with Docker containerization

### **Social Impact**
1. **Accessibility**: Works in low-connectivity rural areas
2. **Language Inclusion**: Supports regional dialects and code-switching
3. **Practical Solutions**: Addresses real agricultural challenges
4. **Farmer-Centric Design**: Built for users with low digital literacy

### **Innovation Features**
1. **Code-Switching Detection**: Understands mixed language queries
2. **Contextual Recommendations**: Location and season-aware advice
3. **Offline-First Design**: Works without constant internet
4. **Explainable AI**: Provides reasoning behind recommendations

## 📊 Demo Script for Judges

### **Opening (2 minutes)**
"Good morning! I'm presenting **Eklavya Krishi**, an AI-powered agricultural advisor that revolutionizes how Indian farmers access expert knowledge. Our system understands queries in 10+ Indian languages, including code-switching, and provides intelligent, contextual advice."

### **Live Demo (5 minutes)**
1. **Show Homepage**: Highlight multilingual support and features
2. **AI Query Demo**: Ask a question in Hindi/English mix
3. **Weather Dashboard**: Show agricultural weather insights
4. **Crop Analysis**: Demonstrate disease detection
5. **Market Intelligence**: Display price trends

### **Technical Deep Dive (3 minutes)**
"Behind the scenes, we've built a sophisticated AI engine using LangChain and OpenAI, with a multilingual processor that handles Indian language complexities. Our system integrates real-time data from weather APIs, agricultural databases, and government portals."

### **Impact & Future (2 minutes)**
"This system can help millions of Indian farmers make better decisions. We're already working on voice interfaces and SMS integration for even broader accessibility. The potential impact on agricultural productivity and farmer livelihoods is enormous."

## 🚨 Troubleshooting

### Common Issues

#### Docker Issues
```bash
# Reset everything
docker-compose down -v
docker system prune -a
docker-compose up -d

# Check logs
docker-compose logs backend
docker-compose logs frontend
```

#### Database Issues
```bash
# Reset database
docker-compose down -v
docker-compose up -d postgres
# Wait for database to start, then start other services
docker-compose up -d
```

#### Frontend Issues
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

### Performance Optimization
```bash
# For production demo
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Monitor resources
docker stats
```

## 📱 Mobile Demo Setup

### Progressive Web App
- Open http://localhost:3000 on mobile
- Add to home screen
- Test offline functionality

### Responsive Design
- Test on different screen sizes
- Show mobile-first approach

## 🎉 Presentation Tips

1. **Start with Impact**: Show a Hindi query immediately
2. **Highlight Innovation**: Emphasize code-switching and multilingual support
3. **Show Real Data**: Use actual coordinates and crop names
4. **Demonstrate Speed**: Show quick AI responses
5. **Explain Benefits**: Connect features to farmer problems
6. **End Strong**: Show the comprehensive solution overview

## 🔗 Useful Links

- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Frontend**: http://localhost:3000

## 📞 Support

For hackathon support:
- Check logs: `docker-compose logs -f`
- Restart services: `docker-compose restart`
- Full reset: `docker-compose down -v && docker-compose up -d`

---

**Good luck with your hackathon presentation! 🚀🌾**

*Eklavya Krishi - Empowering Indian Agriculture with AI*
