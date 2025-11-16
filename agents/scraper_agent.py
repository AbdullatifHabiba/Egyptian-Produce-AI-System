"""Scraper Agent for extracting Egyptian produce data from websites."""

from crewai import Agent, LLM
from tools.scraper_tool import ScraperTool


def create_scraper_agent():
    """Create the Scraper Agent with web scraping capabilities."""
    
    # Configure Gemini LLM for precise extraction
    llm = LLM(
        model="gemini/gemini-2.5-flash",
        temperature=0.1
    )
    
    scraper_tool = ScraperTool()
    
    return Agent(
        role="Egyptian Produce Data Extractor",
        goal="Safely extract comprehensive produce price and availability data from Egyptian websites",
        backstory="""You are an expert web scraper specializing in Egyptian agricultural data. 
        You have extensive experience in extracting structured information from various 
        types of websites including government portals, market platforms, and export databases. 
        You understand the nuances of Arabic content, can handle dynamic websites, 
        and are skilled at identifying and extracting price data, product names, 
        availability information, and market trends. You always prioritize data quality 
        and follow ethical scraping practices while respecting website terms of service.""",
        
        tools=[scraper_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=10,  # May need more iterations for complex scraping
        memory=True
    )