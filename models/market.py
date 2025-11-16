"""Market analysis and trend data models."""

from datetime import datetime, date
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class TrendDirection(str, Enum):
    """Price trend directions."""
    INCREASING = "increasing"
    DECREASING = "decreasing"
    STABLE = "stable"
    VOLATILE = "volatile"


class SeasonalPattern(str, Enum):
    """Seasonal patterns."""
    PEAK_SEASON = "peak_season"
    OFF_SEASON = "off_season"
    TRANSITION = "transition"


class TrendData(BaseModel):
    """Trend analysis data."""
    product_name: str = Field(description="Product name")
    trend_direction: TrendDirection = Field(description="Overall trend direction")
    trend_strength: float = Field(ge=0, le=1, description="Strength of trend (0-1)")
    period_days: int = Field(description="Analysis period in days")
    price_change_percent: float = Field(description="Price change percentage")
    volatility: float = Field(ge=0, description="Price volatility measure")
    seasonal_pattern: Optional[SeasonalPattern] = Field(None, description="Seasonal pattern")
    analysis_date: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PredictionData(BaseModel):
    """Price prediction data model."""
    product_name: str = Field(description="Name of the produce item")
    current_price: float = Field(description="Current average price")
    predicted_prices: Dict[str, float] = Field(description="Predicted prices for different time periods")
    confidence_score: float = Field(ge=0, le=1, description="Prediction confidence (0-1)")
    trend: TrendDirection = Field(description="Predicted trend direction")
    factors: List[str] = Field(description="Factors affecting the prediction")
    prediction_date: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class MarketAnalysis(BaseModel):
    """Complete market analysis."""
    analysis_date: datetime = Field(default_factory=datetime.now)
    total_products_analyzed: int = Field(description="Number of products analyzed")
    market_summary: str = Field(description="Overall market summary")
    
    # Category analysis
    fruits_analysis: Dict[str, Any] = Field(description="Fruits market analysis")
    vegetables_analysis: Dict[str, Any] = Field(description="Vegetables market analysis")
    
    # Price movements
    price_increases: List[str] = Field(description="Products with price increases")
    price_decreases: List[str] = Field(description="Products with price decreases")
    stable_prices: List[str] = Field(description="Products with stable prices")
    
    # Trends
    top_trending_up: List[TrendData] = Field(description="Top trending up products")
    top_trending_down: List[TrendData] = Field(description="Top trending down products")
    
    # Seasonal factors
    seasonal_insights: Dict[str, Any] = Field(description="Seasonal market insights")
    
    # Predictions summary
    short_term_outlook: str = Field(description="1-7 day outlook")
    medium_term_outlook: str = Field(description="1-30 day outlook")
    
    # Recommendations
    buyer_recommendations: List[str] = Field(description="Recommendations for buyers")
    seller_recommendations: List[str] = Field(description="Recommendations for sellers")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }