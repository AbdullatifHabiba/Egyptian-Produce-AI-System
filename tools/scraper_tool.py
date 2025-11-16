"""Web scraping tool for extracting Egyptian produce price data."""

import asyncio
import time
import re
from datetime import datetime, date
from typing import Dict, Any, List, Optional
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from bs4 import BeautifulSoup
import requests
from playwright.async_api import async_playwright
from models.produce import ProduceData, PriceData, ProduceType, DataSource


class ScraperTool(BaseTool):
    """Tool for scraping Egyptian produce data from various websites."""
    
    name: str = "ScraperTool"
    description: str = "Scrape produce price and availability data from Egyptian websites"
    session: Optional[requests.Session] = Field(default=None, description="HTTP session for requests")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.session:
            self.session = requests.Session()
            self.session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Content-Type': 'application/x-www-form-urlencoded',
            })
    
    def _run(self, url: str, website_type: str = "general") -> List[Dict[str, Any]]:
        """
        Scrape produce data from a given URL.
        
        Args:
            url: URL to scrape
            website_type: Type of website (market, government, export, etc.)
            
        Returns:
            List of produce data dictionaries
        """
        if "oboormarket.org.eg" in url:
            return self._scrape_oboor_market()
        else:
            return self._scrape_generic_website(url, website_type)
    
    def _scrape_oboor_market(self) -> List[Dict[str, Any]]:
        """Scrape data from Oboor Market website."""
        url = "http://www.oboormarket.org.eg/prices_today.aspx"
        
        try:
            # First get the page to get the viewstate
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            # Use BeautifulSoup for better HTML parsing
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Get the form values
            viewstate = soup.find('input', {'id': '__VIEWSTATE'})
            viewstategenerator = soup.find('input', {'id': '__VIEWSTATEGENERATOR'})
            eventvalidation = soup.find('input', {'id': '__EVENTVALIDATION'})
            
            if not all([viewstate, viewstategenerator, eventvalidation]):
                print("Could not find required form fields")
                return []
            
            # Submit form to get all items
            data = {
                '__VIEWSTATE': viewstate['value'],
                '__VIEWSTATEGENERATOR': viewstategenerator['value'],
                '__EVENTVALIDATION': eventvalidation['value'],
                'ctl00$ContentPlaceHolder1$Button1': 'عرض جميع الاصناف'
            }
            
            response = self.session.post(url, data=data, timeout=15)
            response.raise_for_status()
            
            # Parse the response
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all product cards
            cards = soup.find_all('div', class_='card')
            
            if not cards:
                print("No product cards found on the page")
                return []
            
            products = []
            today = date.today()
            
            for card in cards:
                try:
                    product_data = self._parse_oboor_card(card, today)
                    if product_data:
                        products.append(product_data)
                except Exception as e:
                    print(f"Error processing card: {e}")
                    continue
            
            print(f"Successfully scraped {len(products)} products from Oboor Market")
            return products
            
        except requests.RequestException as e:
            print(f"Error scraping Oboor Market: {e}")
            return []
        except Exception as e:
            print(f"Unexpected error during Oboor Market scraping: {e}")
            return []
    
    def _parse_oboor_card(self, card, date_scraped: date) -> Optional[Dict[str, Any]]:
        """Parse individual product card from Oboor Market."""
        try:
            # Extract product name
            product_name_elem = card.find('h5')
            if not product_name_elem:
                return None
            product_name = product_name_elem.get_text(strip=True)
            
            # Extract price range
            price_elem = card.find('h6', class_='card-title')
            if not price_elem:
                return None
            
            price_text = price_elem.get_text(strip=True).replace(' ', '')
            price_match = re.search(r'منسعر:(\d+(?:\.\d+)?)الىسعر:(\d+(?:\.\d+)?)', price_text)
            
            if not price_match:
                print(f"Could not parse price text: {price_text}")
                return None
            
            min_price = float(price_match.group(1))
            max_price = float(price_match.group(2))
            
            # Skip items with max price of 0 (indicates unavailable)
            if max_price == 0:
                return None
            
            # Extract unit info
            unit_elem = card.find('span', class_='status')
            unit = unit_elem.get_text(strip=True) if unit_elem else "kg"
            
            # Extract package info
            package_elem = card.find('p')
            package_info = ""
            if package_elem:
                package_info = package_elem.get_text(strip=True).replace('العبوة:', '').strip()
            
            # Determine produce type (basic classification)
            category = self._classify_produce_type(product_name)
            
            return {
                "name": product_name,
                "arabic_name": product_name,
                "category": category.value,
                "price": {
                    "min_price": min_price,
                    "max_price": max_price,
                    "avg_price": (min_price + max_price) / 2,
                    "currency": "EGP",
                    "unit": unit,
                    "date": date_scraped.isoformat(),
                    "source": DataSource.OBOOR_MARKET.value
                },
                "package_info": package_info,
                "availability": True,
                "origin": "Egypt",
                "scraped_at": datetime.now().isoformat()
            }
            
        except (AttributeError, ValueError, IndexError) as e:
            print(f"Error parsing card: {e}")
            return None
    
    def _classify_produce_type(self, name: str) -> ProduceType:
        """Classify produce as fruit or vegetable based on name."""
        fruits = [
            'برتقال', 'مانجو', 'عنب', 'تفاح', 'موز', 'جوافة', 'رمان', 'تين',
            'orange', 'mango', 'grape', 'apple', 'banana', 'guava', 'pomegranate', 'fig'
        ]
        
        name_lower = name.lower()
        for fruit in fruits:
            if fruit in name_lower:
                return ProduceType.FRUIT
        
        return ProduceType.VEGETABLE  # Default to vegetable
    
    def _scrape_generic_website(self, url: str, website_type: str) -> List[Dict[str, Any]]:
        """Scrape data from generic websites using basic patterns."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for common price patterns in text
            text_content = soup.get_text()
            products = self._extract_produce_from_text(text_content, website_type)
            
            print(f"Extracted {len(products)} products from {url}")
            return products
            
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return []
    
    def _extract_produce_from_text(self, text: str, website_type: str) -> List[Dict[str, Any]]:
        """Extract produce information from free text."""
        products = []
        
        # Arabic produce names pattern
        arabic_pattern = r'([\u0600-\u06FF\s]+)\s*[:\-]\s*(\d+(?:\.\d+)?)\s*[إلى]*\s*(\d+(?:\.\d+)?)\s*(جنيه|ج\.م|EGP)'
        
        matches = re.findall(arabic_pattern, text)
        today = date.today()
        
        for match in matches:
            try:
                name = match[0].strip()
                price1 = float(match[1])
                price2 = float(match[2]) if match[2] else price1
                
                min_price = min(price1, price2)
                max_price = max(price1, price2)
                
                if min_price > 0:  # Valid price
                    product = {
                        "name": name,
                        "arabic_name": name,
                        "category": self._classify_produce_type(name).value,
                        "price": {
                            "min_price": min_price,
                            "max_price": max_price,
                            "avg_price": (min_price + max_price) / 2,
                            "currency": "EGP",
                            "unit": "kg",
                            "date": today.isoformat(),
                            "source": website_type
                        },
                        "availability": True,
                        "origin": "Egypt",
                        "scraped_at": datetime.now().isoformat()
                    }
                    products.append(product)
                    
            except (ValueError, IndexError):
                continue
        
        return products
    
    async def scrape_with_playwright(self, url: str) -> List[Dict[str, Any]]:
        """Scrape JavaScript-heavy websites using Playwright."""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Set user agent
                await page.set_extra_http_headers({
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                
                await page.goto(url, wait_until='networkidle')
                
                # Wait for content to load
                await page.wait_for_timeout(3000)
                
                # Get page content
                content = await page.content()
                await browser.close()
                
                # Parse with BeautifulSoup
                soup = BeautifulSoup(content, 'html.parser')
                text_content = soup.get_text()
                
                return self._extract_produce_from_text(text_content, "dynamic_site")
                
        except Exception as e:
            print(f"Error scraping with Playwright: {e}")
            return []