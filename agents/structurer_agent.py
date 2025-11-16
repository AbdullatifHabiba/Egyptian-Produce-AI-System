"""Structurer Agent for processing Egyptian produce data."""

from crewai import Agent, LLM
from tools.data_structurer_tool import DataStructurerTool


def create_structurer_agent():
    """Create the Structurer Agent with data processing capabilities."""
    
    # Configure Gemini LLM for methodical processing
    llm = LLM(
        model="gemini/gemini-2.5-flash",
        temperature=0.2
    )
    
    structurer_tool = DataStructurerTool()
    
    return Agent(
        role="Data Quality Specialist",
        goal="Transform raw scraped data into clean, normalized, and structured format",
        backstory="""You are a meticulous data quality specialist with expertise in 
        agricultural market data. You excel at identifying inconsistencies, normalizing 
        diverse data formats, and ensuring data integrity. You understand the complexities 
        of multilingual data (Arabic and English), various pricing formats, and different 
        measurement units used in Egyptian markets. Your attention to detail ensures that 
        all produce data is consistently formatted, validated, and ready for analysis. 
        You also have experience with data modeling standards and can create comprehensive 
        metadata to accompany cleaned datasets.""",
        
        tools=[structurer_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        
        max_iter=7,
        memory=True
    )