"""History task for managing data persistence and historical analysis."""

from crewai import Task


def create_history_task(agent, context=None):
    """Create the history task for data storage and historical analysis."""
    
    return Task(
        description="""
        Efficiently store all processed data and analysis results in the historical database,
        and provide comprehensive historical insights and reporting.
        
        Your data management and historical analysis mission includes:
        
        1. **Data Storage Operations**:
           - Store structured produce price data in the database
           - Save prediction results and model outputs
           - Archive market analysis reports
           - Log website information and scraping activities
           - Maintain data integrity and relationships
        
        2. **Historical Data Retrieval**:
           - Extract relevant historical data for analysis
           - Query price trends over different time periods
           - Retrieve prediction accuracy history
           - Generate historical performance reports
        
        3. **Database Management**:
           - Ensure data quality and consistency
           - Manage database schema and indexes
           - Handle data deduplication
           - Monitor database performance and size
           - Backup and maintain data integrity
        
        4. **Historical Analysis**:
           - Compare current prices with historical averages
           - Identify long-term trends and patterns
           - Analyze seasonal variations over multiple years
           - Track prediction accuracy over time
           - Generate historical volatility reports
        
        5. **Reporting and Insights**:
           - Create summary reports of stored data
           - Generate database statistics and health reports
           - Provide data coverage and completeness metrics
           - Identify gaps in historical data
           - Track system performance metrics
        
        6. **Data Archiving**:
           - Implement proper data retention policies
           - Compress and archive old data
           - Maintain accessible historical records
           - Ensure data backup and recovery
        
        Maintain comprehensive historical records that enable accurate trend analysis
        and support future prediction improvements.
        """,
        
        expected_output="""Complete data management report containing:
        
        **Storage Summary**:
        - Number of produce records stored
        - Prediction results archived
        - Market analysis reports saved
        - Website information updated
        - Database operation success rates
        
        **Historical Analysis**:
        - Price trend summaries over time
        - Seasonal pattern identification
        - Historical volatility reports
        - Long-term market evolution insights
        
        **Database Statistics**:
        - Total records per table
        - Data coverage by date range
        - Unique products tracked
        - Data quality metrics
        - Storage utilization
        
        **Data Quality Report**:
        - Completeness assessments
        - Data integrity validation
        - Duplicate detection results
        - Error logs and resolution
        
        **System Performance**:
        - Database query performance
        - Storage efficiency metrics
        - Backup status and health
        - Maintenance recommendations
        
        **Historical Insights**:
        - Key findings from historical analysis
        - Trend evolution over time
        - Prediction accuracy tracking
        - Market behavior patterns""",
        
        agent=agent,
        
        tools=agent.tools,  # HistoryTool
        
        context=context or [],  # Will receive all previous task outputs
        
        output_file="data/historical/storage_and_analysis_report.json"
    )