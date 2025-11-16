"""Pydantic models for Egyptian produce data."""

from datetime import datetime
from datetime import date as Date
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ProduceType(str, Enum):
    """Types of produce."""
    FRUIT = "fruit"
    VEGETABLE = "vegetable"


class DataSource(str, Enum):
    """Data sources for produce information."""
    OBOOR_MARKET = "oboor_market"
    GOVERNMENT = "government"
    PRIVATE_MARKET = "private_market"
    API = "api"


class PriceData(BaseModel):
    """Price information for a produce item."""
    min_price: float = Field(ge=0, description="Minimum price in EGP")
    max_price: float = Field(ge=0, description="Maximum price in EGP")
    avg_price: Optional[float] = Field(None, description="Average price in EGP")
    currency: str = Field(default="EGP", description="Currency")
    unit: str = Field(description="Unit of measurement (kg, ton, etc.)")
    date: Date = Field(description="Date of price record")
    source: DataSource = Field(description="Source of price data")
    
    def __post_init__(self):
        """Calculate average price if not provided."""
        if self.avg_price is None:
            self.avg_price = (self.min_price + self.max_price) / 2


class ProduceData(BaseModel):
    """Complete produce information."""
    name: str = Field(description="Name of the produce")
    arabic_name: Optional[str] = Field(None, description="Arabic name")
    category: ProduceType = Field(description="Type of produce")
    price: PriceData = Field(description="Price information")
    package_info: Optional[str] = Field(None, description="Package information")
    availability: bool = Field(default=True, description="Availability status")
    origin: Optional[str] = Field(None, description="Origin/location")
    quality: Optional[str] = Field(None, description="Quality grade")
    season: Optional[str] = Field(None, description="Season information")
    scraped_at: datetime = Field(default_factory=datetime.now, description="Scraping timestamp")
    
    class Config:
        json_encoders = {
            Date: lambda v: v.isoformat(),
            datetime: lambda v: v.isoformat()
        }


class WebsiteData(BaseModel):
    """Information about data source websites."""
    name: str = Field(description="Website name")
    url: str = Field(description="Website URL")
    description: str = Field(description="Description of the website")
    type: str = Field(description="Type of website (government, market, export, etc.)")
    reliability_score: float = Field(ge=0, le=1, description="Reliability score 0-1")
    last_scraped: Optional[datetime] = Field(None, description="Last successful scrape")
    active: bool = Field(default=True, description="Whether website is active")
    data_types: List[str] = Field(description="Types of data available")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class PredictionData(BaseModel):
    """Price prediction information."""
    product_name: str = Field(description="Product name")
    predictions: Dict[str, float] = Field(description="Predictions for different periods")
    confidence: float = Field(ge=0, le=1, description="Confidence score")
    model_used: str = Field(description="Prediction model used")
    prediction_date: datetime = Field(default_factory=datetime.now)
    historical_data_points: int = Field(description="Number of historical points used")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }