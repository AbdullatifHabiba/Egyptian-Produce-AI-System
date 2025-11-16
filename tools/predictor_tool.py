"""Prediction tool for forecasting Egyptian produce price trends."""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
from typing import Dict, Any, List, Optional, Union, Tuple
from datetime import datetime, timedelta, date
from enum import Enum
import json
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from models.market import PredictionData, TrendData


class TrendDirection(Enum):
    """Enum for trend directions."""
    INCREASING = "increasing"
    DECREASING = "decreasing"
    STABLE = "stable"
    VOLATILE = "volatile"


class SeasonalPattern(Enum):
    """Enum for seasonal patterns."""
    SPRING_HIGH = "spring_high"
    SUMMER_HIGH = "summer_high"
    AUTUMN_HIGH = "autumn_high"
    WINTER_HIGH = "winter_high"
    NO_PATTERN = "no_pattern"


class PredictorTool(BaseTool):
    """Tool for predicting produce prices and analyzing market trends."""
    
    name: str = "PredictorTool"
    description: str = "Predict future produce prices and analyze market trends using machine learning"
    models: Dict[str, Any] = Field(default_factory=dict, description="Trained models for each product")
    scalers: Dict[str, Any] = Field(default_factory=dict, description="Scalers for each product")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.models:
            self.models = {}
        if not self.scalers:
            self.scalers = {}
    
    def _run(self, historical_data: List[Dict[str, Any]], prediction_days: List[int] = [1, 7, 30]) -> Dict[str, Any]:
        """
        Generate price predictions for produce items.
        
        Args:
            historical_data: List of historical price data
            prediction_days: List of days ahead to predict
            
        Returns:
            Dictionary with predictions and analysis
        """
        try:
            if not historical_data:
                return {"error": "No historical data provided"}
            
            # Group data by product
            products_data = self._group_by_product(historical_data)
            
            predictions = {}
            trend_analysis = {}
            
            for product_name, product_data in products_data.items():
                if len(product_data) < 3:  # Need at least 3 data points
                    continue
                
                # Generate predictions
                product_predictions = self._predict_product_prices(product_name, product_data, prediction_days)
                if product_predictions:
                    predictions[product_name] = product_predictions
                
                # Analyze trends
                trend_data = self._analyze_trends(product_name, product_data)
                if trend_data:
                    trend_analysis[product_name] = trend_data
            
            # Generate market summary
            market_summary = self._generate_market_summary(predictions, trend_analysis)
            
            return {
                "predictions": predictions,
                "trend_analysis": trend_analysis,
                "market_summary": market_summary,
                "prediction_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            return {"error": str(e)}
    
    def _group_by_product(self, data: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """Group historical data by product name."""
        grouped = {}
        
        for item in data:
            product_name = item.get('name') or item.get('product')
            if not product_name:
                continue
            
            if product_name not in grouped:
                grouped[product_name] = []
            
            # Standardize price data
            if 'price' in item and isinstance(item['price'], dict):
                price_data = item['price']
                avg_price = price_data.get('avg_price') or (
                    (price_data.get('min_price', 0) + price_data.get('max_price', 0)) / 2
                )
                price_date = price_data.get('date') or item.get('date')
            else:
                avg_price = item.get('avg_price') or (
                    (item.get('min_price', 0) + item.get('max_price', 0)) / 2
                )
                price_date = item.get('date')
            
            if avg_price and price_date:
                grouped[product_name].append({
                    'date': price_date,
                    'price': float(avg_price),
                    'min_price': item.get('price', {}).get('min_price') or item.get('min_price', avg_price),
                    'max_price': item.get('price', {}).get('max_price') or item.get('max_price', avg_price)
                })
        
        # Sort by date for each product
        for product_name in grouped:
            grouped[product_name].sort(key=lambda x: x['date'])
        
        return grouped
    
    def _predict_product_prices(self, product_name: str, historical_data: List[Dict[str, Any]], 
                               prediction_days: List[int]) -> Optional[Dict[str, Any]]:
        """Predict prices for a specific product."""
        try:
            # Prepare data
            df = pd.DataFrame(historical_data)
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            if len(df) < 3:
                return None
            
            # Create features
            X, y = self._create_features(df)
            
            if len(X) == 0:
                return None
            
            # Train model
            model, scaler, metrics = self._train_model(X, y)
            
            # Generate predictions
            predictions = {}
            confidence = self._calculate_confidence(df['price'].values, metrics)
            
            for days in prediction_days:
                predicted_price = self._predict_future_price(df, model, scaler, days)
                if predicted_price is not None:
                    predictions[f'{days}d'] = round(float(predicted_price), 2)
            
            return {
                "predictions": predictions,
                "confidence": round(confidence, 3),
                "model_used": "linear_regression",
                "historical_data_points": len(df),
                "prediction_date": datetime.now().isoformat(),
                "model_metrics": metrics
            }
            
        except Exception as e:
            print(f"Error predicting prices for {product_name}: {e}")
            return None
    
    def _create_features(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Create features for machine learning model."""
        try:
            features = []
            targets = []
            
            # Use time-based features
            for i in range(len(df)):
                if i == 0:
                    continue
                
                # Features: previous prices, moving averages, trends
                feature_vector = []
                
                # Previous price
                feature_vector.append(df.iloc[i-1]['price'])
                
                # Moving averages (if enough data)
                if i >= 2:
                    ma_3 = df.iloc[i-2:i]['price'].mean()
                    feature_vector.append(ma_3)
                else:
                    feature_vector.append(df.iloc[i-1]['price'])
                
                if i >= 4:
                    ma_5 = df.iloc[i-4:i]['price'].mean()
                    feature_vector.append(ma_5)
                else:
                    feature_vector.append(df.iloc[i-1]['price'])
                
                # Price volatility (standard deviation of recent prices)
                if i >= 3:
                    volatility = df.iloc[i-3:i]['price'].std()
                    feature_vector.append(volatility)
                else:
                    feature_vector.append(0)
                
                # Day of week (cyclical encoding)
                day_of_week = df.iloc[i]['date'].dayofweek
                feature_vector.extend([np.sin(2 * np.pi * day_of_week / 7), 
                                     np.cos(2 * np.pi * day_of_week / 7)])
                
                features.append(feature_vector)
                targets.append(df.iloc[i]['price'])
            
            return np.array(features), np.array(targets)
            
        except Exception as e:
            print(f"Error creating features: {e}")
            return np.array([]), np.array([])
    
    def _train_model(self, X: np.ndarray, y: np.ndarray) -> Tuple[LinearRegression, StandardScaler, Dict[str, float]]:
        """Train prediction model."""
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Train model
        model = LinearRegression()
        model.fit(X_scaled, y)
        
        # Calculate metrics
        y_pred = model.predict(X_scaled)
        metrics = {
            "mae": mean_absolute_error(y, y_pred),
            "r2_score": r2_score(y, y_pred),
            "rmse": np.sqrt(np.mean((y - y_pred) ** 2))
        }
        
        return model, scaler, metrics
    
    def _predict_future_price(self, df: pd.DataFrame, model: LinearRegression, 
                             scaler: StandardScaler, days_ahead: int) -> Optional[float]:
        """Predict price for specific days ahead."""
        try:
            # Get the most recent features
            latest_idx = len(df) - 1
            
            # Create feature vector for prediction
            feature_vector = []
            
            # Previous price
            feature_vector.append(df.iloc[latest_idx]['price'])
            
            # Moving averages
            if len(df) >= 3:
                ma_3 = df.iloc[-3:]['price'].mean()
                feature_vector.append(ma_3)
            else:
                feature_vector.append(df.iloc[latest_idx]['price'])
            
            if len(df) >= 5:
                ma_5 = df.iloc[-5:]['price'].mean()
                feature_vector.append(ma_5)
            else:
                feature_vector.append(df.iloc[latest_idx]['price'])
            
            # Volatility
            if len(df) >= 3:
                volatility = df.iloc[-3:]['price'].std()
                feature_vector.append(volatility)
            else:
                feature_vector.append(0)
            
            # Future day of week
            future_date = df.iloc[latest_idx]['date'] + timedelta(days=days_ahead)
            day_of_week = future_date.dayofweek
            feature_vector.extend([np.sin(2 * np.pi * day_of_week / 7),
                                 np.cos(2 * np.pi * day_of_week / 7)])
            
            # Scale and predict
            X_future = scaler.transform([feature_vector])
            predicted_price = model.predict(X_future)[0]
            
            return max(predicted_price, 0)  # Ensure non-negative price
            
        except Exception as e:
            print(f"Error predicting future price: {e}")
            return None
    
    def _calculate_confidence(self, prices: np.ndarray, metrics: Dict[str, float]) -> float:
        """Calculate confidence score based on model performance and data stability."""
        try:
            # Base confidence on R² score
            base_confidence = max(0, metrics.get('r2_score', 0))
            
            # Adjust for price stability (lower volatility = higher confidence)
            price_cv = np.std(prices) / np.mean(prices) if np.mean(prices) > 0 else 1
            stability_factor = max(0, 1 - price_cv)
            
            # Adjust for data amount
            data_factor = min(1, len(prices) / 30)  # Optimal at 30+ data points
            
            # Combined confidence
            confidence = (base_confidence * 0.5 + stability_factor * 0.3 + data_factor * 0.2)
            
            return max(0, min(1, confidence))
            
        except Exception:
            return 0.5  # Default moderate confidence
    
    def _analyze_trends(self, product_name: str, historical_data: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Analyze price trends for a product."""
        try:
            if len(historical_data) < 3:
                return None
            
            df = pd.DataFrame(historical_data)
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            prices = df['price'].values
            dates = df['date'].values
            
            # Calculate trend direction and strength
            trend_direction, trend_strength = self._calculate_trend(prices)
            
            # Calculate price change percentage
            if len(prices) >= 2:
                price_change = ((prices[-1] - prices[0]) / prices[0]) * 100
            else:
                price_change = 0
            
            # Calculate volatility
            volatility = np.std(prices) / np.mean(prices) if np.mean(prices) > 0 else 0
            
            # Determine seasonal pattern (simplified)
            seasonal_pattern = self._detect_seasonal_pattern(df)
            
            return {
                "product_name": product_name,
                "trend_direction": trend_direction.value,
                "trend_strength": round(trend_strength, 3),
                "period_days": (dates[-1] - dates[0]).days,
                "price_change_percent": round(price_change, 2),
                "volatility": round(volatility, 3),
                "seasonal_pattern": seasonal_pattern.value if seasonal_pattern else None,
                "analysis_date": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error analyzing trends for {product_name}: {e}")
            return None
    
    def _calculate_trend(self, prices: np.ndarray) -> Tuple[TrendDirection, float]:
        """Calculate trend direction and strength using linear regression."""
        try:
            if len(prices) < 2:
                return TrendDirection.STABLE, 0
            
            X = np.arange(len(prices)).reshape(-1, 1)
            y = prices
            
            model = LinearRegression()
            model.fit(X, y)
            
            slope = model.coef_[0]
            r2 = model.score(X, y)
            
            # Determine direction
            if abs(slope) < 0.01:  # Very small slope
                direction = TrendDirection.STABLE
            elif slope > 0:
                direction = TrendDirection.INCREASING
            else:
                direction = TrendDirection.DECREASING
            
            # High volatility indicates volatile trend
            volatility = np.std(prices) / np.mean(prices) if np.mean(prices) > 0 else 0
            if volatility > 0.2:  # 20% coefficient of variation
                direction = TrendDirection.VOLATILE
            
            # Strength is based on R² and normalized slope
            strength = min(1.0, r2 * (abs(slope) / np.mean(prices)) * 10)
            
            return direction, strength
            
        except Exception:
            return TrendDirection.STABLE, 0
    
    def _detect_seasonal_pattern(self, df: pd.DataFrame) -> Optional[SeasonalPattern]:
        """Detect seasonal patterns (simplified version)."""
        try:
            if len(df) < 7:
                return None
            
            # Group by month and calculate average prices
            df['month'] = df['date'].dt.month
            monthly_avg = df.groupby('month')['price'].mean()
            
            if len(monthly_avg) < 3:
                return SeasonalPattern.TRANSITION
            
            # Simple pattern detection
            price_range = monthly_avg.max() - monthly_avg.min()
            avg_price = monthly_avg.mean()
            
            if price_range / avg_price > 0.3:  # 30% variation suggests seasonality
                current_month = datetime.now().month
                if current_month in monthly_avg.index:
                    current_price = monthly_avg[current_month]
                    if current_price > avg_price * 1.1:
                        return SeasonalPattern.PEAK_SEASON
                    elif current_price < avg_price * 0.9:
                        return SeasonalPattern.OFF_SEASON
            
            return SeasonalPattern.TRANSITION
            
        except Exception:
            return None
    
    def _generate_market_summary(self, predictions: Dict[str, Any], trends: Dict[str, Any]) -> Dict[str, Any]:
        """Generate overall market summary."""
        try:
            summary = {
                "total_products_analyzed": len(predictions),
                "prediction_coverage": len(predictions),
                "market_outlook": "neutral",
                "key_insights": [],
                "risk_products": [],
                "opportunity_products": []
            }
            
            if not trends:
                return summary
            
            # Analyze overall trends
            increasing_count = sum(1 for t in trends.values() 
                                 if t.get('trend_direction') == 'increasing')
            decreasing_count = sum(1 for t in trends.values() 
                                 if t.get('trend_direction') == 'decreasing')
            
            total_trends = len(trends)
            
            if increasing_count > total_trends * 0.6:
                summary["market_outlook"] = "bullish"
                summary["key_insights"].append("Majority of products showing price increases")
            elif decreasing_count > total_trends * 0.6:
                summary["market_outlook"] = "bearish"
                summary["key_insights"].append("Majority of products showing price decreases")
            
            # Identify high volatility products (risks)
            for product, trend_data in trends.items():
                volatility = trend_data.get('volatility', 0)
                if volatility > 0.3:  # High volatility
                    summary["risk_products"].append(product)
                elif (trend_data.get('trend_direction') == 'decreasing' and 
                      trend_data.get('trend_strength', 0) > 0.7):
                    summary["opportunity_products"].append(product)
            
            return summary
            
        except Exception as e:
            print(f"Error generating market summary: {e}")
            return {"error": str(e)}
    
    def predict_single_product(self, product_name: str, historical_prices: List[float], 
                              dates: List[str], days_ahead: int = 7) -> Dict[str, Any]:
        """Simplified prediction for a single product."""
        try:
            if len(historical_prices) < 3:
                return {"error": "Insufficient historical data"}
            
            # Simple moving average prediction
            recent_prices = historical_prices[-min(7, len(historical_prices)):]
            prediction = sum(recent_prices) / len(recent_prices)
            
            # Calculate confidence based on price stability
            volatility = np.std(recent_prices) / np.mean(recent_prices) if np.mean(recent_prices) > 0 else 1
            confidence = max(0, min(1, 1 - volatility))
            
            return {
                "product": product_name,
                "prediction": round(prediction, 2),
                "confidence": round(confidence, 3),
                "method": "moving_average",
                "data_points_used": len(recent_prices)
            }
            
        except Exception as e:
            return {"error": str(e)}