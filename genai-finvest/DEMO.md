# GenAI FinVest - Quick Start Demo

## Prerequisites
- Python 3.8 or higher
- pip package manager

## Quick Setup

### 1. Create Virtual Environment (Recommended)
```bash
cd genai-finvest
python -m venv venv

# On macOS/Linux
source venv/bin/activate

# On Windows
venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application

#### Option A: Use the startup script (macOS/Linux)
```bash
chmod +x start.sh
./start.sh
```

#### Option B: Manual startup

**Terminal 1 - Backend API:**
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
streamlit run app.py --server.port 8501
```

### 4. Access the Application

- **Frontend Dashboard**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Demo Features

### 📊 Dashboard
- Live Indian market indices (NIFTY 50, BSE SENSEX)
- Top performing stocks
- Market sentiment analysis with AI insights

### 🎯 Portfolio Optimizer
- Risk-based portfolio allocation
- Investment amount customization
- Time horizon planning
- AI-powered explanations

### 💡 Investment Strategy
- Market condition-based strategy generation
- Real-time sentiment integration
- Actionable recommendations
- Risk assessment

### 💰 SIP Calculator
- Income-based SIP recommendations
- Risk profile matching
- Expected returns calculation
- Investment horizon planning

## Sample Demo Flow

1. **Start on Dashboard**: View current market overview and sentiment
2. **Portfolio Optimizer**: 
   - Set risk tolerance: "medium"
   - Investment amount: ₹1,00,000
   - Time horizon: "long"
   - Click "Optimize Portfolio"
3. **Investment Strategy**: Generate AI-powered investment strategy
4. **SIP Calculator**:
   - Monthly income: ₹50,000
   - Monthly expenses: ₹30,000
   - Risk profile: "medium"

## API Testing

You can test the API directly using curl or the interactive docs at http://localhost:8000/docs

### Sample API Calls:

**Market Overview:**
```bash
curl http://localhost:8000/market-overview
```

**Portfolio Optimization:**
```bash
curl -X POST "http://localhost:8000/portfolio/optimize" \
  -H "Content-Type: application/json" \
  -d '{
    "risk_tolerance": "medium",
    "investment_amount": 100000,
    "time_horizon": "long",
    "preferred_sectors": ["Technology", "Banking"]
  }'
```

**Market Sentiment:**
```bash
curl http://localhost:8000/sentiment/market
```

## Architecture Overview

```
Frontend (Streamlit) ←→ Backend API (FastAPI)
                            ↓
                     ┌─────────────┐
                     │   Services  │
                     ├─────────────┤
                     │ Market Data │
                     │ Sentiment   │
                     │ Portfolio   │
                     │ AI Explain  │
                     └─────────────┘
                            ↓
                    External Data Sources
                    (Yahoo Finance, Mock APIs)
```

## Next Steps for Production

1. **Real AI Integration**: Connect to Google Gemini API
2. **Database**: Add PostgreSQL for user data persistence
3. **Authentication**: Implement user login/registration
4. **Real-time Data**: WebSocket connections for live updates
5. **Deployment**: Docker containers and cloud deployment
6. **Testing**: Unit tests and integration tests

## Troubleshooting

**Port Already in Use:**
```bash
# Kill processes on ports 8000 and 8501
lsof -ti:8000 | xargs kill -9
lsof -ti:8501 | xargs kill -9
```

**Import Errors:**
Make sure you've activated the virtual environment and installed all dependencies:
```bash
source venv/bin/activate  # On macOS/Linux
pip install -r requirements.txt
```

**API Connection Error:**
Ensure the backend is running on port 8000 before starting the frontend.