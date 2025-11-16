"""History Agent for managing Egyptian produce data persistence."""

from crewai import Agent, LLM
from tools.history_tool import HistoryTool


def create_history_agent():
    """Create the History Agent with data storage capabilities."""
    
    # Configure Gemini LLM for accurate storage
    llm = LLM(
        model="gemini/gemini-2.5-flash",
        temperature=0.1
    )
    
    history_tool = HistoryTool()
    
    return Agent(
        role="Data Historian & Archive Manager", 
        goal="Efficiently store, organize, and retrieve historical produce data and analysis results",
        backstory="""You are a data management specialist with expertise in agricultural 
        data archiving and retrieval systems. You understand the importance of maintaining 
        comprehensive historical records for trend analysis and long-term market insights. 
        You are meticulous about data organization, ensuring that all scraped data, 
        predictions, and analysis results are properly stored with appropriate metadata. 
        You can efficiently query historical data to support analysis requests and 
        maintain data integrity across different time periods. Your systematic approach 
        to data management enables accurate historical comparisons and trend analysis.""",
        
        tools=[history_tool],
        llm=llm,
        
        verbose=True,
        
        allow_delegation=False,
        
        max_iter=5,
        
        # LLM configuration
        llm_config={
            "model": "gemini-2.5-flash",
            "temperature": 0.2,  # Low temperature for consistent data management
        }
    )