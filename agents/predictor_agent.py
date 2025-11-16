"""Predictor Agent for forecasting Egyptian produce price trends."""

from crewai import Agent, LLM
from tools.predictor_tool import PredictorTool


def create_predictor_agent():
    """Create the Predictor Agent with forecasting capabilities."""
    
    # Configure Gemini LLM for creative analysis
    llm = LLM(
        model="gemini/gemini-2.5-flash",
        temperature=0.3
    )
    
    predictor_tool = PredictorTool()
    
    return Agent(
        role="Agricultural Market Analyst & Forecaster",
        goal="Generate accurate price predictions and comprehensive market trend analysis",
        backstory="""You are a seasoned agricultural economist and data scientist specializing 
        in Egyptian produce markets. With years of experience in commodity forecasting, 
        you understand seasonal patterns, supply-demand dynamics, and economic factors 
        affecting fruit and vegetable prices in Egypt. You are skilled in applying 
        various forecasting models, from simple moving averages to sophisticated machine 
        learning algorithms. You can identify market trends, detect price anomalies, 
        and provide actionable insights for farmers, traders, and consumers. Your 
        predictions are always accompanied by confidence levels and clear explanations 
        of the underlying factors driving the forecast.""",
        
        tools=[predictor_tool],
        llm=llm,
        
        verbose=True,
        
        allow_delegation=False,
        
        max_iter=8,
        
        # LLM configuration
        llm_config={
            "model": "gemini-2.5-flash", 
            "temperature": 0.4,  # Moderate temperature for analytical insights
        }
    )