"""Search task for finding Egyptian produce websites."""

from crewai import Task


def create_search_task(agent):
    """Create the search task for finding Egyptian produce websites."""
    
    return Task(
        description="""
        Find and evaluate Egyptian websites that contain comprehensive fruits and vegetables data.
        Your task includes:
        
        1. Search for Egyptian government agricultural websites (.eg domains)
        2. Find official market price websites and trading platforms
        3. Discover export/import data sources
        4. Identify agricultural statistics and research portals
        5. Locate private market platforms and price aggregators
        
        Focus specifically on sources that provide:
        - Current produce prices (fruits and vegetables)
        - Market availability information
        - Export/import statistics
        - Agricultural production data
        - Regional market information
        
        For each website found, evaluate:
        - Data comprehensiveness and quality
        - Update frequency
        - Reliability and authority
        - Accessibility and scraping feasibility
        - Types of data available
        
        Prioritize official government sources, established market platforms,
        and sites with historical data availability.
        
        Expected Output: A ranked list of 15-20 websites with detailed information including
        name, URL, description, website type, reliability score, and data types available.
        """,
        
        expected_output="""A comprehensive JSON list of Egyptian produce websites with:
        - Website name and URL
        - Detailed description of content and data types
        - Classification (government, market, export, statistics, etc.)
        - Reliability/relevance score (0-1)
        - Assessment of data quality and update frequency
        - Scraping feasibility assessment
        - Specific data types available (prices, availability, trends, etc.)""",
        
        agent=agent,
        
        tools=[agent.tools[0]],  # WebSearchTool
        
        output_file="data/raw/discovered_websites.json"
    )