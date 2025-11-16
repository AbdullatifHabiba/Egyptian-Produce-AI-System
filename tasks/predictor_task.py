"""Predictor task for forecasting prices and analyzing market trends."""

from crewai import Task


def create_predictor_task(agent, context=None):
    """Create the predictor task for price forecasting and trend analysis."""
    
    return Task(
        description="""
        Generate comprehensive price predictions and market trend analysis for Egyptian 
        fruits and vegetables using historical and current data.
        
        Your prediction and analysis mission includes:
        
        1. **Price Forecasting**:
           - Generate predictions for 1-day, 7-day, and 30-day horizons
           - Use appropriate forecasting models (linear regression, moving averages)
           - Calculate confidence levels for each prediction
           - Consider seasonal patterns and trends
           - Account for market volatility and stability
        
        2. **Trend Analysis**:
           - Identify price trend directions (increasing, decreasing, stable, volatile)
           - Measure trend strength and persistence
           - Calculate price change percentages over different periods
           - Analyze volatility patterns
           - Detect seasonal patterns and cycles
        
        3. **Market Intelligence**:
           - Generate overall market outlook (bullish, bearish, neutral)
           - Identify products with significant price movements
           - Spot high-volatility products (risk indicators)
           - Find potential buying opportunities
           - Analyze category performance (fruits vs vegetables)
        
        4. **Risk Assessment**:
           - Identify products with high price volatility
           - Assess prediction confidence levels
           - Flag unusual price patterns or anomalies
           - Evaluate data quality impact on predictions
        
        5. **Actionable Insights**:
           - Generate recommendations for buyers and sellers
           - Identify optimal timing for purchases
           - Highlight products with stable pricing
           - Suggest products to monitor closely
           - Provide seasonal buying guidance
        
        6. **Model Performance**:
           - Report model accuracy metrics
           - Explain prediction methodology
           - Provide confidence intervals
           - Document assumptions and limitations
        
        Focus on providing practical, actionable insights that can help farmers, 
        traders, retailers, and consumers make informed decisions.
        """,
        
        expected_output="""Comprehensive prediction and analysis report containing:
        
        **Price Predictions**:
        - Product-level forecasts for 1d, 7d, 30d horizons
        - Confidence scores for each prediction
        - Model performance metrics and methodology
        
        **Trend Analysis**:
        - Trend direction and strength for each product
        - Price change percentages and volatility measures
        - Seasonal pattern identification
        
        **Market Intelligence**:
        - Overall market outlook and sentiment
        - Top trending products (up and down)
        - High-risk products (high volatility)
        - Opportunity identification
        
        **Recommendations**:
        - Buyer recommendations (when to buy, what to avoid)
        - Seller recommendations (optimal timing, pricing strategies)
        - Risk management suggestions
        - Seasonal buying guidance
        
        **Summary Reports**:
        - Executive summary of market conditions
        - Key insights and findings
        - Data quality assessment
        - Forecast reliability indicators""",
        
        agent=agent,
        
        tools=agent.tools,  # PredictorTool
        
        context=context or [],  # Will receive structured data and historical data
        
        output_file="data/predictions/market_analysis_and_forecasts.json"
    )