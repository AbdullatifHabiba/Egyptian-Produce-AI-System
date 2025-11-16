"""History management tool for Egyptian produce price data."""

import sqlite3
import json
import pandas as pd
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date, timedelta
from pathlib import Path
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class HistoryTool(BaseTool):
    """Tool for managing historical produce data storage and retrieval."""
    
    name: str = "HistoryTool"
    description: str = "Store and retrieve historical produce data, predictions, and analysis results. Supported operations: save_prices, store_produce_data, get_history, save_predictions, get_predictions, save_analysis, get_analysis, save_websites, get_websites, log_scraping"
    db_path: str = Field(default="data/historical/produce_history.db", description="Database file path")
    
    def __init__(self, **kwargs):
        if 'db_path' not in kwargs:
            kwargs['db_path'] = "data/historical/produce_history.db"
        super().__init__(**kwargs)
        self._ensure_db_directory()
        self._initialize_database()
    
    def _ensure_db_directory(self):
        """Ensure the database directory exists."""
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
    
    def _initialize_database(self):
        """Initialize the database with required tables."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create tables
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS produce_prices (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        product_name TEXT NOT NULL,
                        arabic_name TEXT,
                        category TEXT,
                        min_price REAL,
                        max_price REAL,
                        avg_price REAL,
                        currency TEXT DEFAULT 'EGP',
                        unit TEXT DEFAULT 'kg',
                        price_date DATE,
                        source TEXT,
                        package_info TEXT,
                        availability BOOLEAN DEFAULT 1,
                        origin TEXT,
                        quality TEXT,
                        season TEXT,
                        scraped_at TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS predictions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        product_name TEXT NOT NULL,
                        prediction_1d REAL,
                        prediction_7d REAL,
                        prediction_30d REAL,
                        confidence REAL,
                        model_used TEXT,
                        historical_data_points INTEGER,
                        prediction_date DATE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS market_analysis (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        analysis_date DATE,
                        total_products INTEGER,
                        market_summary TEXT,
                        analysis_data TEXT,  -- JSON data
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS websites (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        url TEXT UNIQUE,
                        description TEXT,
                        website_type TEXT,
                        reliability_score REAL,
                        last_scraped TIMESTAMP,
                        active BOOLEAN DEFAULT 1,
                        data_types TEXT,  -- JSON array
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS scraping_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        website_url TEXT,
                        scraping_date DATE,
                        products_found INTEGER,
                        status TEXT,
                        error_message TEXT,
                        execution_time REAL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create indexes for better performance
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_product_date ON produce_prices(product_name, price_date)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_prediction_date ON predictions(product_name, prediction_date)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_analysis_date ON market_analysis(analysis_date)')
                
                conn.commit()
                
        except Exception as e:
            print(f"Error initializing database: {e}")
    
    def _run(self, operation: str, **kwargs) -> Dict[str, Any]:
        """
        Execute database operations for Egyptian produce data management.
        
        Args:
            operation: Type of operation to perform:
                - "save_prices" or "store_produce_data": Store produce price data
                - "get_history": Retrieve product price history 
                - "save_predictions": Store price predictions
                - "get_predictions": Get latest predictions for a product
                - "save_analysis": Store market analysis results
                - "get_analysis": Retrieve recent market analysis
                - "save_websites": Store website information
                - "get_websites": Get active websites
                - "log_scraping": Log scraping activity
            **kwargs: Operation-specific parameters:
                - data: List of produce data (for save_prices/store_produce_data)
                - product_name: Product name (for get_history/get_predictions)
                - days: Number of days (for get_history/get_analysis)
                - predictions: Prediction data (for save_predictions)
                - analysis: Analysis data (for save_analysis)
                - websites: Website data (for save_websites)
                - log_data: Scraping log data (for log_scraping)
            
        Returns:
            Dict with operation results or error message
        """
        try:
            if operation == "save_prices" or operation == "store_produce_data":
                return self.save_produce_data(kwargs.get('data', []))
            elif operation == "get_history":
                return self.get_product_history(kwargs.get('product_name'), kwargs.get('days', 30))
            elif operation == "save_predictions":
                return self.save_predictions(kwargs.get('predictions', {}))
            elif operation == "get_predictions":
                return self.get_latest_predictions(kwargs.get('product_name'))
            elif operation == "save_analysis":
                return self.save_market_analysis(kwargs.get('analysis', {}))
            elif operation == "get_analysis":
                return self.get_market_analysis(kwargs.get('days', 7))
            elif operation == "save_websites":
                return self.save_websites(kwargs.get('websites', []))
            elif operation == "get_websites":
                return self.get_active_websites()
            elif operation == "log_scraping":
                return self.log_scraping_activity(kwargs.get('log_data', {}))
            else:
                return {"error": f"Unknown operation: {operation}"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def save_produce_data(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Save produce price data to database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                saved_count = 0
                
                for item in data:
                    try:
                        # Extract price data
                        price_data = item.get('price', {})
                        
                        cursor.execute('''
                            INSERT INTO produce_prices (
                                product_name, arabic_name, category,
                                min_price, max_price, avg_price, currency, unit,
                                price_date, source, package_info, availability,
                                origin, quality, season, scraped_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            item.get('name'),
                            item.get('arabic_name'),
                            item.get('category'),
                            price_data.get('min_price'),
                            price_data.get('max_price'),
                            price_data.get('avg_price'),
                            price_data.get('currency', 'EGP'),
                            price_data.get('unit', 'kg'),
                            price_data.get('date'),
                            price_data.get('source'),
                            item.get('package_info'),
                            item.get('availability', True),
                            item.get('origin'),
                            item.get('quality'),
                            item.get('season'),
                            item.get('scraped_at', datetime.now().isoformat())
                        ))
                        saved_count += 1
                        
                    except Exception as e:
                        print(f"Error saving item: {e}")
                        continue
                
                conn.commit()
                
                return {
                    "success": True,
                    "saved_items": saved_count,
                    "total_items": len(data)
                }
                
        except Exception as e:
            return {"error": str(e)}
    
    def get_product_history(self, product_name: str = None, days: int = 30) -> Dict[str, Any]:
        """Get historical price data for products."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Calculate date range
                end_date = date.today()
                start_date = end_date - timedelta(days=days)
                
                if product_name:
                    query = '''
                        SELECT * FROM produce_prices 
                        WHERE product_name = ? AND price_date >= ? AND price_date <= ?
                        ORDER BY price_date DESC
                    '''
                    cursor.execute(query, (product_name, start_date.isoformat(), end_date.isoformat()))
                else:
                    query = '''
                        SELECT * FROM produce_prices 
                        WHERE price_date >= ? AND price_date <= ?
                        ORDER BY price_date DESC
                    '''
                    cursor.execute(query, (start_date.isoformat(), end_date.isoformat()))
                
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                
                history = []
                for row in rows:
                    item = dict(zip(columns, row))
                    history.append(item)
                
                return {
                    "history": history,
                    "product_name": product_name,
                    "date_range": {
                        "start": start_date.isoformat(),
                        "end": end_date.isoformat()
                    },
                    "total_records": len(history)
                }
                
        except Exception as e:
            return {"error": str(e)}
    
    def save_predictions(self, predictions: Dict[str, Any]) -> Dict[str, Any]:
        """Save prediction results to database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                saved_count = 0
                
                for product_name, prediction_data in predictions.items():
                    try:
                        pred_values = prediction_data.get('predictions', {})
                        
                        cursor.execute('''
                            INSERT INTO predictions (
                                product_name, prediction_1d, prediction_7d, prediction_30d,
                                confidence, model_used, historical_data_points, prediction_date
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            product_name,
                            pred_values.get('1d'),
                            pred_values.get('7d'), 
                            pred_values.get('30d'),
                            prediction_data.get('confidence'),
                            prediction_data.get('model_used'),
                            prediction_data.get('historical_data_points'),
                            date.today().isoformat()
                        ))
                        saved_count += 1
                        
                    except Exception as e:
                        print(f"Error saving prediction for {product_name}: {e}")
                        continue
                
                conn.commit()
                
                return {
                    "success": True,
                    "saved_predictions": saved_count,
                    "total_products": len(predictions)
                }
                
        except Exception as e:
            return {"error": str(e)}
    
    def get_latest_predictions(self, product_name: str = None) -> Dict[str, Any]:
        """Get latest predictions for products."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                if product_name:
                    query = '''
                        SELECT * FROM predictions 
                        WHERE product_name = ?
                        ORDER BY prediction_date DESC, created_at DESC
                        LIMIT 1
                    '''
                    cursor.execute(query, (product_name,))
                else:
                    query = '''
                        SELECT p1.* FROM predictions p1
                        INNER JOIN (
                            SELECT product_name, MAX(prediction_date) as max_date
                            FROM predictions
                            GROUP BY product_name
                        ) p2 ON p1.product_name = p2.product_name AND p1.prediction_date = p2.max_date
                        ORDER BY p1.product_name
                    '''
                    cursor.execute(query)
                
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                
                predictions = []
                for row in rows:
                    item = dict(zip(columns, row))
                    predictions.append(item)
                
                return {
                    "predictions": predictions,
                    "product_name": product_name,
                    "total_products": len(predictions)
                }
                
        except Exception as e:
            return {"error": str(e)}
    
    def save_market_analysis(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Save market analysis results."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO market_analysis (
                        analysis_date, total_products, market_summary, analysis_data
                    ) VALUES (?, ?, ?, ?)
                ''', (
                    date.today().isoformat(),
                    analysis.get('total_products_analyzed', 0),
                    analysis.get('market_summary', {}).get('market_outlook', ''),
                    json.dumps(analysis, ensure_ascii=False)
                ))
                
                conn.commit()
                
                return {"success": True, "analysis_saved": True}
                
        except Exception as e:
            return {"error": str(e)}
    
    def get_market_analysis(self, days: int = 7) -> Dict[str, Any]:
        """Get recent market analysis."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                start_date = (date.today() - timedelta(days=days)).isoformat()
                
                cursor.execute('''
                    SELECT * FROM market_analysis 
                    WHERE analysis_date >= ?
                    ORDER BY analysis_date DESC
                ''', (start_date,))
                
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                
                analyses = []
                for row in rows:
                    item = dict(zip(columns, row))
                    if item['analysis_data']:
                        try:
                            item['analysis_data'] = json.loads(item['analysis_data'])
                        except:
                            pass
                    analyses.append(item)
                
                return {
                    "analyses": analyses,
                    "date_range": {
                        "start": start_date,
                        "end": date.today().isoformat()
                    },
                    "total_analyses": len(analyses)
                }
                
        except Exception as e:
            return {"error": str(e)}
    
    def save_websites(self, websites: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Save website information."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                saved_count = 0
                
                for website in websites:
                    try:
                        cursor.execute('''
                            INSERT OR REPLACE INTO websites (
                                name, url, description, website_type, reliability_score,
                                last_scraped, active, data_types
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            website.get('name'),
                            website.get('url'),
                            website.get('description'),
                            website.get('type'),
                            website.get('relevance_score', 0.5),
                            None,  # last_scraped will be updated during scraping
                            True,
                            json.dumps(website.get('data_types', []))
                        ))
                        saved_count += 1
                        
                    except Exception as e:
                        print(f"Error saving website {website.get('url')}: {e}")
                        continue
                
                conn.commit()
                
                return {
                    "success": True,
                    "saved_websites": saved_count,
                    "total_websites": len(websites)
                }
                
        except Exception as e:
            return {"error": str(e)}
    
    def get_active_websites(self) -> Dict[str, Any]:
        """Get list of active websites."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM websites 
                    WHERE active = 1
                    ORDER BY reliability_score DESC
                ''')
                
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                
                websites = []
                for row in rows:
                    item = dict(zip(columns, row))
                    if item['data_types']:
                        try:
                            item['data_types'] = json.loads(item['data_types'])
                        except:
                            item['data_types'] = []
                    websites.append(item)
                
                return {
                    "websites": websites,
                    "total_active": len(websites)
                }
                
        except Exception as e:
            return {"error": str(e)}
    
    def log_scraping_activity(self, log_data: Dict[str, Any]) -> Dict[str, Any]:
        """Log scraping activity."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO scraping_logs (
                        website_url, scraping_date, products_found, status,
                        error_message, execution_time
                    ) VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    log_data.get('url'),
                    date.today().isoformat(),
                    log_data.get('products_found', 0),
                    log_data.get('status', 'unknown'),
                    log_data.get('error_message'),
                    log_data.get('execution_time', 0)
                ))
                
                conn.commit()
                
                return {"success": True, "log_saved": True}
                
        except Exception as e:
            return {"error": str(e)}
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                stats = {}
                
                # Count records in each table
                tables = ['produce_prices', 'predictions', 'market_analysis', 'websites', 'scraping_logs']
                for table in tables:
                    cursor.execute(f'SELECT COUNT(*) FROM {table}')
                    stats[f'{table}_count'] = cursor.fetchone()[0]
                
                # Get date ranges
                cursor.execute('SELECT MIN(price_date), MAX(price_date) FROM produce_prices')
                date_range = cursor.fetchone()
                if date_range[0] and date_range[1]:
                    stats['price_data_range'] = {
                        'start': date_range[0],
                        'end': date_range[1]
                    }
                
                # Get unique products count
                cursor.execute('SELECT COUNT(DISTINCT product_name) FROM produce_prices')
                stats['unique_products'] = cursor.fetchone()[0]
                
                return stats
                
        except Exception as e:
            return {"error": str(e)}