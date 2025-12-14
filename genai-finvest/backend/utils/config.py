"""
Configuration utilities for GenAI FinVest
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration"""
    
    # API Configuration
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8000))
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    # External APIs
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    
    # Frontend
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:8501")
    
    # Data sources
    YAHOO_FINANCE_ENABLED = True
    
    @classmethod
    def validate(cls):
        """Validate configuration"""
        if not cls.GEMINI_API_KEY and cls.DEBUG:
            print("Warning: GEMINI_API_KEY not set. AI features may not work properly.")
        return True

# Initialize configuration
config = Config()
config.validate()