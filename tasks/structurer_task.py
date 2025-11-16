"""Structurer task for normalizing and cleaning scraped data."""

from crewai import Task


def create_structurer_task(agent, context=None):
    """Create the structurer task for data processing and normalization."""
    
    return Task(
        description="""
        Transform raw scraped produce data into a clean, normalized, and structured format
        suitable for analysis and storage.
        
        Your data structuring mission includes:
        
        1. **Data Validation and Cleaning**:
           - Validate required fields (product name, prices)
           - Remove invalid or incomplete records
           - Clean product names (remove extra whitespace, special characters)
           - Standardize Arabic and English text formatting
           - Validate price ranges (ensure min <= max, positive values)
           - Check currency and unit consistency
        
        2. **Data Normalization**:
           - Standardize product names and categories
           - Normalize units of measurement (kg, ton, g, etc.)
           - Convert price formats to consistent decimal format
           - Standardize date formats (ISO format)
           - Classify products into fruits vs vegetables
           - Normalize source identifiers
        
        3. **Data Enrichment**:
           - Calculate average prices where missing
           - Add product categorization (fruit/vegetable)
           - Assign data quality scores
           - Add processing timestamps
           - Generate unique identifiers
        
        4. **Duplicate Removal**:
           - Identify and remove duplicate records
           - Handle variations in product naming
           - Merge similar products with different spellings
           - Preserve the most complete/recent data
        
        5. **Quality Assurance**:
           - Generate data quality reports
           - Identify outliers and anomalies
           - Validate price reasonableness
           - Check completeness of required fields
           - Generate processing statistics
        
        6. **Output Formatting**:
           - Structure data according to ProduceData model
           - Generate both JSON and CSV formats
           - Create comprehensive metadata
           - Include processing logs and quality metrics
        
        Ensure all output data follows the established schema and is ready for 
        analysis and historical storage.
        """,
        
        expected_output="""Clean, structured produce data containing:
        - Validated and normalized product records
        - Consistent price, unit, and date formatting  
        - Proper categorization (fruits vs vegetables)
        - Quality-assured data with completeness scores
        - Duplicate-free dataset
        - Comprehensive metadata including:
          * Processing statistics (success rates, errors)
          * Data quality metrics
          * Source attribution
          * Date ranges covered
          * Product categories found
        - Both JSON and CSV formatted outputs
        - Data quality report with recommendations""",
        
        agent=agent,
        
        tools=agent.tools,  # DataStructurerTool
        
        context=context or [],  # Will receive scraped data
        
        output_file="data/processed/structured_produce_data.json"
    )