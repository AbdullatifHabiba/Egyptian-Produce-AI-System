"""Configuration settings for the Egyptian Produce AI System."""

import os
from pathlib import Path
from typing import Dict, Any


class Config:
    """Configuration class for the Egyptian Produce AI System."""
    
    # API Configuration
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    SERPER_API_KEY = os.getenv('SERPER_API_KEY')  # Optional for web search
    
    # LLM Configuration
    LLM_MODEL = "gemini-2.5-flash"
    LLM_TEMPERATURE = 0.3
    EMBEDDING_MODEL = "models/embedding-001"
    
    # Database Configuration
    DATABASE_PATH = "data/historical/produce_history.db"
    
    # Scraping Configuration
    PRIMARY_WEBSITE = "http://www.oboormarket.org.eg/prices_today.aspx"
    SCRAPING_DELAY = 2  # seconds between requests
    REQUEST_TIMEOUT = 15  # seconds
    MAX_RETRIES = 3
    
    # User Agent for web scraping
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    )
    
    # Data Processing Configuration
    MIN_PRICE_THRESHOLD = 0.01  # Minimum valid price
    MAX_PRICE_THRESHOLD = 10000  # Maximum reasonable price in EGP
    
    # Prediction Configuration
    MIN_HISTORICAL_POINTS = 3  # Minimum data points for prediction
    PREDICTION_HORIZONS = [1, 7, 30]  # Days ahead to predict
    CONFIDENCE_THRESHOLD = 0.3  # Minimum confidence for predictions
    
    # Directory Structure
    DATA_DIRS = {
        'raw': 'data/raw',
        'processed': 'data/processed',
        'predictions': 'data/predictions',
        'historical': 'data/historical',
        'results': 'data/results'
    }
    
    # File Output Configuration
    OUTPUT_FORMATS = ['json', 'csv']
    DATE_FORMAT = '%Y-%m-%d'
    DATETIME_FORMAT = '%Y-%m-%d %H:%M:%S'
    
    # CrewAI Configuration
    CREW_CONFIG = {
        'verbose': True,
        'memory': True,
        'max_rpm': 10,  # Requests per minute
        'process': 'sequential'
    }
    
    @classmethod
    def validate_config(cls) -> Dict[str, Any]:
        """Validate configuration settings."""
        issues = []
        
        if not cls.GOOGLE_API_KEY:
            issues.append("GOOGLE_API_KEY environment variable is required")
        
        # Check if data directories exist (create them if not)
        for dir_name, dir_path in cls.DATA_DIRS.items():
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "optional_missing": ["SERPER_API_KEY"] if not cls.SERPER_API_KEY else []
        }
    
    @classmethod
    def get_headers(cls) -> Dict[str, str]:
        """Get HTTP headers for web scraping."""
        return {
            'User-Agent': cls.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    @classmethod
    def get_serper_config(cls) -> Dict[str, Any]:
        """Get Serper API configuration."""
        if not cls.SERPER_API_KEY:
            return None
            
        return {
            'api_key': cls.SERPER_API_KEY,
            'base_url': 'https://google.serper.dev/search',
            'headers': {
                'X-API-KEY': cls.SERPER_API_KEY,
                'Content-Type': 'application/json'
            }
        }