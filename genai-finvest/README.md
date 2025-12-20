# GenAI FinVest - Professional Investment Advisory Platform

## 🚀 Overview
GenAI FinVest is a comprehensive, AI-powered investment advisory platform designed for modern investors. Built with cutting-edge technology, it provides real-time market analysis, intelligent portfolio management, and personalized investment recommendations.

## ✨ Key Features

### 📊 **Real-time Market Intelligence**
- Live Indian stock market data (NSE/BSE)
- Comprehensive market indices tracking (NIFTY, SENSEX, sector indices)
- Real-time price updates and market movements
- Advanced charting with technical indicators

### 🤖 **AI-Powered Investment Advisory**
- Intelligent stock recommendations based on risk profile
- Machine learning-driven market sentiment analysis
- Automated portfolio optimization
- Predictive market trend analysis

### 💼 **Professional Portfolio Management**
- Real-time portfolio tracking and performance analytics
- Asset allocation visualization
- Risk assessment and diversification insights
- Profit & Loss analysis with detailed breakdowns

### 📈 **Advanced Analytics & Tools**
- SIP (Systematic Investment Plan) calculator with projections
- Historical performance analysis
- Sector-wise performance tracking
- Market volatility and risk metrics

### 📱 **Modern, Responsive Interface**
- Professional dashboard design
- Interactive charts and visualizations
- Mobile-responsive layout
- Real-time data updates

## 🏗️ Technical Architecture

### Backend (FastAPI)
```
backend/
├── main.py                 # Main FastAPI application
├── database/              # Database models and connections
├── services/              # Business logic services
│   ├── market_service.py  # Market data management
│   ├── portfolio_service.py # Portfolio optimization
│   ├── sentiment_service.py # Market sentiment analysis
│   └── ai_explanation_service.py # AI recommendations
├── models/               # Pydantic schemas
├── utils/               # Utility functions
└── tests/               # Test suite
```

### Frontend (Streamlit)
```
frontend/
├── app.py              # Main Streamlit application
├── components/         # Reusable UI components
├── pages/             # Individual page modules
└── static/            # Static assets
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+ (for development tools)
- Git

### 1. Clone Repository
```bash
git clone https://github.com/your-username/genai-finvest.git
cd genai-finvest
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
cp .env.example .env
# Edit .env file with your API keys and configuration
```

Required API Keys:
- **Google Gemini API**: For AI analysis
- **Alpha Vantage**: For enhanced market data
- **News API**: For market news and sentiment

### 5. Database Setup
```bash
# Initialize database
cd backend
python -c "from database.connection import engine; from database.models import Base; Base.metadata.create_all(bind=engine)"
```

### 6. Start Services

#### Backend Server
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### Frontend Application
```bash
cd frontend
streamlit run app.py --server.port 8501
```

### 7. Access Application
- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs

## 📊 API Endpoints

### Market Data
- `GET /api/market/indices` - Major market indices
- `GET /api/market/sectors` - Sector performance
- `GET /api/stocks/{symbol}` - Individual stock data
- `GET /api/stocks/{symbol}/historical` - Historical price data

### Investment Intelligence
- `GET /api/recommendations` - AI stock recommendations
- `POST /api/portfolio/optimize` - Portfolio optimization
- `POST /api/sip/calculate` - SIP planning calculator

### Market Analysis
- `GET /api/sentiment/market` - Market sentiment analysis
- `GET /api/market/gainers-losers` - Top gainers and losers

## 🎯 Core Features in Detail

### 1. **Dashboard Overview**
- Real-time market summary
- Portfolio performance metrics
- Quick action buttons
- Market news feed

### 2. **Stock Analysis**
- Comprehensive stock research
- Technical analysis charts
- AI-powered insights
- Price predictions and targets

### 3. **Portfolio Management**
- Holdings overview and performance
- Asset allocation pie charts
- Profit/Loss tracking
- Risk analysis

### 4. **Investment Recommendations**
- Risk-based stock suggestions
- AI confidence scoring
- Target price recommendations
- Sector diversification advice

### 5. **SIP Calculator**
- Investment planning tool
- Future value projections
- Return calculations
- Goal-based planning

## 🔒 Security Features
- JWT-based authentication
- Secure API endpoints
- Data encryption
- Rate limiting

## 🚀 Performance Optimizations
- Async API calls
- Caching mechanisms
- Optimized database queries
- Real-time data streaming

## 📱 Mobile Responsiveness
- Adaptive UI design
- Touch-friendly interface
- Mobile-optimized charts
- Responsive grid layouts

## 🧪 Testing
```bash
# Run backend tests
cd backend
pytest

# Run frontend tests
cd frontend
python -m pytest tests/
```

## 🤝 Contributing
1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments
- Yahoo Finance for market data
- Streamlit for the frontend framework
- FastAPI for the backend framework
- Plotly for interactive charts
- Google Gemini for AI capabilities

## 📞 Support
For support, email support@genaifinvest.com or create an issue in the repository.

---

**⚡ Built with cutting-edge technology for the modern investor**
cd frontend
streamlit run app.py
```

## API Endpoints
- `GET /health` - Health check
- `GET /market-data/{symbol}` - Get market data for a symbol
- `POST /portfolio/optimize` - Optimize portfolio allocation
- `POST /sentiment/analyze` - Analyze market sentiment
- `POST /strategy/generate` - Generate investment strategy

## Demo Data
The prototype uses demo data for presentation purposes. In production, it would integrate with real market data APIs and Google Cloud services.