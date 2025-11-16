"""Web search tool for finding Egyptian produce data sources."""

import os
import requests
from typing import Dict, Any, Optional, List
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class WebSearchTool(BaseTool):
    """Tool for searching Egyptian produce websites using Serper API."""
    
    name: str = "web_search_tool"
    description: str = "Search for Egyptian produce websites and data sources using Serper API"
    api_key: Optional[str] = Field(default=None, description="Serper API key")
    base_url: str = Field(default="https://google.serper.dev/search", description="Serper API URL")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.api_key:
            self.api_key = os.getenv('SERPER_API_KEY')
        
    @property
    def headers(self) -> Dict[str, str]:
        """Get headers for API requests."""
        return {
            'X-API-KEY': self.api_key,
            'Content-Type': 'application/json'
        }
    
    def _run(self, query: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """
        Search for websites related to Egyptian fruits and vegetables.
        
        Args:
            query: Search query string
            num_results: Number of results to return
            
        Returns:
            List of website information dictionaries
        """
        try:
            # If no API key available, return predefined Egyptian produce sources
            if not self.api_key:
                print("⚠️ Serper API key not found. Using predefined Egyptian produce sources.")
                return self.search_egyptian_produce_sites()
            
            payload = {
                "q": query,
                "num": num_results,
                "gl": "eg",  # Egypt geo-location
                "hl": "ar"   # Arabic language preference
            }
            
            response = requests.post(self.base_url, headers=self.headers, json=payload)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            if 'organic' in data:
                for item in data['organic']:
                    website_info = {
                        "title": item.get('title', ''),
                        "url": item.get('link', ''),
                        "description": item.get('snippet', ''),
                        "type": self._classify_website(item.get('title', ''), item.get('snippet', '')),
                        "relevance_score": self._calculate_relevance(item),
                        "domain": self._extract_domain(item.get('link', ''))
                    }
                    results.append(website_info)
            
            # Sort by relevance score
            results.sort(key=lambda x: x['relevance_score'], reverse=True)
            return results
            
        except requests.RequestException as e:
            print(f"Error searching with Serper API: {e}")
            return []
        except Exception as e:
            print(f"Unexpected error during web search: {e}")
            return []
    
    def _classify_website(self, title: str, snippet: str) -> str:
        """Classify website type based on title and snippet."""
        content = f"{title} {snippet}".lower()
        
        if any(keyword in content for keyword in ['وزارة', 'ministry', 'government', 'حكوم']):
            return "government"
        elif any(keyword in content for keyword in ['تصدير', 'export', 'trade']):
            return "export"
        elif any(keyword in content for keyword in ['سوق', 'market', 'أسعار', 'prices']):
            return "market"
        elif any(keyword in content for keyword in ['إحصاء', 'statistics', 'data']):
            return "statistics" 
        elif any(keyword in content for keyword in ['زراعة', 'agriculture', 'farm']):
            return "agriculture"
        else:
            return "general"
    
    def _calculate_relevance(self, item: Dict[str, Any]) -> float:
        """Calculate relevance score for a search result."""
        score = 0.0
        title = item.get('title', '').lower()
        snippet = item.get('snippet', '').lower()
        link = item.get('link', '').lower()
        
        # Egyptian domain bonus
        if '.eg' in link:
            score += 0.3
        
        # Relevant keywords
        produce_keywords = ['فواكه', 'خضروات', 'fruits', 'vegetables', 'produce', 'أسعار', 'prices']
        for keyword in produce_keywords:
            if keyword in title:
                score += 0.2
            if keyword in snippet:
                score += 0.1
        
        # Authority indicators
        authority_keywords = ['وزارة', 'ministry', 'government', 'official', 'رسمي']
        for keyword in authority_keywords:
            if keyword in title or keyword in snippet:
                score += 0.25
        
        # Market data indicators
        market_keywords = ['سوق', 'market', 'تجارة', 'trade', 'بيانات', 'data']
        for keyword in market_keywords:
            if keyword in title:
                score += 0.15
            if keyword in snippet:
                score += 0.1
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return url
    
    def search_egyptian_produce_sites(self) -> List[Dict[str, Any]]:
        """Search for Egyptian produce-related websites."""
        queries = [
            "أسعار الفواكه والخضروات في مصر site:.eg",
            "Egyptian fruits vegetables prices government site:.eg", 
            "وزارة الزراعة المصرية أسعار site:.eg",
            "مصر تصدير الفواكه والخضروات site:.eg",
            "Egyptian agricultural statistics site:.eg"
        ]
        
        all_results = []
        seen_domains = set()
        
        for query in queries:
            results = self._run(query, 5)
            for result in results:
                domain = result['domain']
                if domain not in seen_domains:
                    seen_domains.add(domain)
                    all_results.append(result)
        
        return all_results[:15]  # Return top 15 unique results