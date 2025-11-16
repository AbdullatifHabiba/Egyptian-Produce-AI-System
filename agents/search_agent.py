"""Search Agent for finding Egyptian produce data sources."""

from crewai import Agent
from tools.web_search_tool import WebSearchTool
from crewai import LLM


def create_search_agent():
    """Create the Search Agent with Gemini model and web search capabilities."""
    
    # Configure Gemini LLM
    llm = LLM(
        model="gemini/gemini-2.5-flash",
        temperature=0.1
    )
    
    search_tool = WebSearchTool()
    
    return Agent(
        role="Egyptian Produce Website Researcher",
        goal="Find and rank high-quality Egyptian fruits & vegetables data sources",
        backstory="""You are an expert researcher specializing in Egyptian agricultural markets. 
        Your mission is to discover the most reliable and comprehensive websites that provide 
        information about Egyptian fruits and vegetables, including prices, availability, 
        export data, and government statistics. You have deep knowledge of Egyptian 
        agricultural sectors and can distinguish between reliable official sources 
        and commercial marketplaces.""",
        
        tools=[search_tool],
        llm=llm,
        verbose=True,
        memory=True,
        max_iter=3
    )