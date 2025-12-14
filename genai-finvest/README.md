# GenAI FinVest - Autonomous Investment Advisor

## Overview
GenAI FinVest is an autonomous generative investment advisor designed for retail investors in India. It leverages AI to provide dynamic, risk-adjusted investment strategies with real-time market analysis.

## Features
- Real-time market data analysis
- Sentiment analysis from news and social media
- Portfolio optimization with risk assessment
- AI-powered explanations for investment decisions
- Interactive dashboard for portfolio visualization

## Project Structure
```
genai-finvest/
├── backend/          # FastAPI backend
│   ├── services/     # Business logic services
│   ├── models/       # Data models
│   └── utils/        # Utility functions
├── frontend/         # Streamlit frontend
└── requirements.txt  # Python dependencies
```

## Setup Instructions

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Run Backend
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Run Frontend
```bash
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