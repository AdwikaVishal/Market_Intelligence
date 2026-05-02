"""
Web Scraper for Fallback Data Collection
Scrapes public data when APIs are unavailable
"""

import asyncio
import logging
from typing import Dict, List, Optional
from urllib.parse import quote_plus
import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class WebScraper:
    """Web scraper for public company data"""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
    
    async def scrape_wikipedia(self, company_name: str) -> Optional[str]:
        """
        Scrape Wikipedia for company overview
        
        Args:
            company_name: Company to search
            
        Returns:
            Company overview text or None
        """
        try:
            # Search Wikipedia
            search_url = f"https://en.wikipedia.org/wiki/{quote_plus(company_name)}"
            
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                response = await client.get(search_url, headers=self.headers)
                
                if response.status_code != 200:
                    logger.warning(f"Wikipedia returned {response.status_code} for {company_name}")
                    return None
                
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Get first few paragraphs
                content = soup.find("div", {"id": "mw-content-text"})
                if not content:
                    return None
                
                paragraphs = content.find_all("p", limit=3)
                text = " ".join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                
                return text[:1000] if text else None
                
        except Exception as e:
            logger.error(f"Wikipedia scraping error for {company_name}: {e}")
            return None
    
    async def scrape_google_search(self, query: str, num_results: int = 5) -> List[Dict[str, str]]:
        """
        Scrape Google search results (fallback when SerpAPI unavailable)
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results with title, snippet, url
        """
        try:
            search_url = f"https://www.google.com/search?q={quote_plus(query)}&num={num_results}"
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(search_url, headers=self.headers)
                
                if response.status_code != 200:
                    logger.warning(f"Google search returned {response.status_code}")
                    return []
                
                soup = BeautifulSoup(response.text, "html.parser")
                
                results = []
                for g in soup.find_all("div", class_="g", limit=num_results):
                    title_elem = g.find("h3")
                    snippet_elem = g.find("div", class_="VwiC3b")
                    link_elem = g.find("a")
                    
                    if title_elem and link_elem:
                        results.append({
                            "title": title_elem.get_text(),
                            "snippet": snippet_elem.get_text() if snippet_elem else "",
                            "url": link_elem.get("href", "")
                        })
                
                return results
                
        except Exception as e:
            logger.error(f"Google search scraping error: {e}")
            return []
    
    async def scrape_company_info(self, company_name: str) -> Dict[str, str]:
        """
        Scrape comprehensive company information from multiple sources
        
        Args:
            company_name: Company to research
            
        Returns:
            Dict with overview, industry, and other info
        """
        # Try multiple sources in parallel
        results = await asyncio.gather(
            self.scrape_wikipedia(company_name),
            self.scrape_google_search(f"{company_name} company overview"),
            return_exceptions=True
        )
        
        wikipedia_text = results[0] if not isinstance(results[0], Exception) else None
        google_results = results[1] if not isinstance(results[1], Exception) else []
        
        # Combine information
        overview = ""
        
        if wikipedia_text:
            overview = wikipedia_text
        elif google_results:
            # Combine snippets from Google results
            overview = " ".join([r.get("snippet", "") for r in google_results[:3]])
        
        return {
            "overview": overview or f"Limited information available for {company_name}",
            "source": "wikipedia" if wikipedia_text else "google_search" if google_results else "none"
        }
    
    async def check_robots_txt(self, domain: str) -> bool:
        """
        Check if scraping is allowed by robots.txt
        
        Args:
            domain: Domain to check (e.g., "crunchbase.com")
            
        Returns:
            True if scraping is allowed, False otherwise
        """
        try:
            robots_url = f"https://{domain}/robots.txt"
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(robots_url, headers=self.headers)
                
                if response.status_code == 200:
                    robots_txt = response.text.lower()
                    
                    # Simple check - look for "disallow: /"
                    if "disallow: /" in robots_txt and "user-agent: *" in robots_txt:
                        return False
                    
                    return True
                
                # If no robots.txt, assume allowed
                return True
                
        except Exception as e:
            logger.warning(f"Could not check robots.txt for {domain}: {e}")
            # Default to allowed if we can't check
            return True
    
    async def scrape_crunchbase_preview(self, company_name: str) -> Optional[Dict[str, str]]:
        """
        Scrape Crunchbase preview data (public info only)
        
        Args:
            company_name: Company to search
            
        Returns:
            Dict with company info or None
        """
        # Check robots.txt first
        if not await self.check_robots_txt("crunchbase.com"):
            logger.info("Crunchbase scraping not allowed by robots.txt")
            return None
        
        try:
            search_url = f"https://www.crunchbase.com/organization/{company_name.lower().replace(' ', '-')}"
            
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                response = await client.get(search_url, headers=self.headers)
                
                if response.status_code != 200:
                    return None
                
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Extract basic info (only what's publicly visible)
                info = {}
                
                # Try to find description
                desc_elem = soup.find("span", {"class": "description"})
                if desc_elem:
                    info["description"] = desc_elem.get_text().strip()
                
                return info if info else None
                
        except Exception as e:
            logger.error(f"Crunchbase scraping error: {e}")
            return None


# Singleton instance
_scraper = None

def get_scraper() -> WebScraper:
    """Get or create web scraper instance"""
    global _scraper
    if _scraper is None:
        _scraper = WebScraper()
    return _scraper
