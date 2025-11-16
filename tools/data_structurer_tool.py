"""Data structuring tool for Egyptian produce price data."""

from typing import List, Dict, Any
from crewai.tools import BaseTool
from pydantic import Field
import pandas as pd
from datetime import datetime


class DataStructurerTool(BaseTool):
    """Tool for structuring and cleaning raw produce data."""
    
    name: str = Field(default="Data Structurer Tool")
    description: str = Field(
        default="Structures and cleans raw produce market data into standardized format"
    )
    
    def _run(self, raw_data: List[Dict[str, Any]], output_format: str = "json") -> Dict[str, Any]:
        """Structure and clean raw produce data."""
        try:
            # Handle different input formats
            processed_items = []
            
            if raw_data and isinstance(raw_data, list) and len(raw_data) > 0:
                if isinstance(raw_data[0], dict) and 'produce_data' in raw_data[0]:
                    processed_items = raw_data[0]['produce_data']
                else:
                    processed_items = raw_data
            elif isinstance(raw_data, dict) and 'produce_data' in raw_data:
                processed_items = raw_data['produce_data']
            else:
                processed_items = raw_data if raw_data else []
            
            if not processed_items:
                return {
                    "structured_data": [],
                    "metadata": {"total_products": 0, "processing_errors": 0}
                }
            
            # Clean and validate data
            cleaned_data = []
            for item in processed_items:
                if self._validate_item(item):
                    cleaned_item = self._clean_item(item)
                    cleaned_data.append(cleaned_item)
            
            metadata = {
                "total_products": len(cleaned_data),
                "original_count": len(processed_items),
                "processing_errors": len(processed_items) - len(cleaned_data),
                "processing_success_rate": len(cleaned_data) / len(processed_items) if processed_items else 0.0
            }
            
            return {
                "structured_data": cleaned_data,
                "metadata": metadata,
                "processing_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error in data structuring: {e}")
            return {
                "structured_data": [],
                "metadata": {"total_products": 0, "processing_errors": 1, "error_message": str(e)},
                "processing_timestamp": datetime.now().isoformat()
            }
    
    def _validate_item(self, item: Dict[str, Any]) -> bool:
        """Validate that an item has required fields and valid data."""
        try:
            # Check for required fields based on the actual scraped data structure
            if 'name' not in item or not item['name']:
                return False
            
            if 'price' not in item or not item['price']:
                return False
            
            # Handle both simple price strings and complex price objects
            price = item['price']
            if isinstance(price, dict):
                # Complex price object - validate required fields
                required_price_fields = ['min_price', 'max_price', 'avg_price']
                for field in required_price_fields:
                    if field not in price:
                        return False
                    try:
                        float(price[field])
                    except (ValueError, TypeError):
                        return False
            elif isinstance(price, (str, int, float)):
                # Simple price value
                try:
                    float(price)
                except (ValueError, TypeError):
                    return False
            else:
                return False
            
            return True
            
        except Exception as e:
            print(f"Validation error for item {item}: {e}")
            return False
    
    def _clean_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and normalize a single item."""
        # Start with the original item structure
        cleaned = {
            'name': str(item.get('name', '')).strip(),
            'arabic_name': item.get('arabic_name', ''),
            'category': item.get('category', 'other'),
            'price': item.get('price', {}),
            'package_info': item.get('package_info', ''),
            'availability': item.get('availability', True),
            'origin': item.get('origin', 'Egypt'),
            'scraped_at': item.get('scraped_at', datetime.now().isoformat())
        }
        
        # Handle price data - preserve if already structured, parse if simple
        price = item.get('price', {})
        if isinstance(price, dict):
            # Price is already structured - keep as is
            cleaned['price'] = price
        elif isinstance(price, str) and '-' in price:
            # Parse price range like "3-8"
            try:
                parts = price.split('-')
                if len(parts) == 2:
                    min_price = float(parts[0].strip())
                    max_price = float(parts[1].strip())
                    cleaned['price'] = {
                        'min_price': min_price,
                        'max_price': max_price,
                        'avg_price': (min_price + max_price) / 2,
                        'unit': 'EGP',
                        'currency': 'EGP',
                        'date': datetime.now().strftime('%Y-%m-%d'),
                        'source': 'manual_input'
                    }
            except ValueError:
                # Keep original if parsing fails
                cleaned['price'] = price
        elif isinstance(price, (str, int, float)):
            # Single price value
            try:
                price_value = float(price)
                cleaned['price'] = {
                    'min_price': price_value,
                    'max_price': price_value,
                    'avg_price': price_value,
                    'unit': 'EGP',
                    'currency': 'EGP',
                    'date': datetime.now().strftime('%Y-%m-%d'),
                    'source': 'manual_input'
                }
            except ValueError:
                cleaned['price'] = price
        
        # Ensure date field exists
        if 'date' not in cleaned:
            cleaned['date'] = datetime.now().isoformat()
        
        return cleaned
