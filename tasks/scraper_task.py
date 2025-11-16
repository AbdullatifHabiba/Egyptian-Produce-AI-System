"""Scraper task for extracting produce data from websites."""

from crewai import Task


def create_scraper_task(agent, context=None, websites_data=None):
    """Create the scraper task for extracting produce data."""
    
    # Default to Oboor Market if no websites provided
    primary_url = "http://www.oboormarket.org.eg/prices_today.aspx"
    
    return Task(
        description=f"""
        Extract comprehensive produce data from Egyptian websites, starting with the 
        primary source: {primary_url}
        
        Your scraping mission includes:
        
        1. **Primary Target - Oboor Market**: 
           - Extract all available fruits and vegetables data
           - Capture current prices (min, max, average)
           - Get product names in Arabic and English  
           - Extract package/unit information
           - Note availability status
           - Record data source and timestamp
        
        2. **Additional Websites** (if provided from search results):
           - Process discovered websites based on priority
           - Extract similar data structure from each source
           - Handle different website formats and layouts
           - Manage dynamic content and form submissions
        
        3. **Data Extraction Requirements**:
           - Product names (Arabic and English when available)
           - Price ranges (minimum, maximum, average)
           - Units of measurement (kg, ton, etc.)
           - Currency (should be EGP)
           - Date of price record
           - Source identification
           - Package/container information
           - Availability status
           - Origin/location if available
           - Quality grades if specified
        
        4. **Scraping Best Practices**:
           - Respect website terms of service
           - Use appropriate delays between requests
           - Handle errors gracefully
           - Validate extracted data
           - Log scraping activities
        
        Handle Arabic text properly and ensure all extracted data is clean and validated.
        If a website is inaccessible or has errors, continue with other sources.
        
        Expected Output: A comprehensive dataset of Egyptian produce prices and information
        from all successfully scraped sources.
        """,
        
        expected_output="""A structured dataset containing:
        - Complete list of produce items with Arabic and English names
        - Current price information (min, max, average prices)
        - Units, currency, and measurement details
        - Source attribution and timestamps
        - Availability and quality information
        - Package/container specifications
        - Data validation status and any scraping issues encountered
        - Summary statistics (total products, sources processed, success rate)""",
        
        agent=agent,
        
        tools=agent.tools,  # ScraperTool
        
        context=context or [],  # Can be populated with search results
        
        output_file="data/raw/scraped_produce_data.json"
    )