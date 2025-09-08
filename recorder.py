# Enhanced GA Lottery Scraper
import asyncio
import json
import os
import re
from pathlib import Path
from playwright.async_api import async_playwright
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

TARGET_PAGES = [
    "https://www.galottery.com/en-us/games/scratchers.html",
    "https://www.galottery.com/en-us/games/scratchers/active-games.html",
    "https://www.galottery.com/en-us/games/scratchers/scratchers-top-prizes-claimed.html",
    "https://www.galottery.com/en-us/games/scratchers/scratchers-remaining-prizes.html",
    "https://www.galottery.com/en-us/games/scratchers/scratchers-odds.html",
]

SAVE_DIR = Path("network_dumps")
SAVE_DIR.mkdir(exist_ok=True)

# Enhanced patterns to catch more lottery-related data
INTERESTING_PATTERNS = [
    re.compile(r"(game|scratch|instant|prize|tier|remaining|odds|lottery)", re.I),
    re.compile(r"(api|data|json|ajax)", re.I),
    re.compile(r"(ticket|number|winner|claim)", re.I),
]

# Additional patterns for potential hidden endpoints
HIDDEN_PATTERNS = [
    re.compile(r"(hidden|secret|admin|internal)", re.I),
    re.compile(r"(v\d+|version|latest)", re.I),
    re.compile(r"(backup|archive|old)", re.I),
]

class GALotteryScraper:
    def __init__(self):
        self.captured_responses = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
    def is_interesting_response(self, url, content_type, body):
        """Enhanced filtering to catch more relevant responses"""
        url_lower = url.lower()
        ct_lower = content_type.lower()
        
        # Check if it's JSON or contains lottery-related keywords
        if "json" in ct_lower or any(pattern.search(url) for pattern in INTERESTING_PATTERNS):
            return True
            
        # Check for potential hidden data patterns
        if any(pattern.search(url) for pattern in HIDDEN_PATTERNS):
            return True
            
        # Check if body contains lottery-related data
        if body and (b"{" in body or b"[" in body):
            try:
                # Try to parse as JSON and check for lottery keywords
                text_content = body.decode('utf-8', errors='ignore').lower()
                if any(keyword in text_content for keyword in ['game', 'prize', 'ticket', 'lottery', 'scratch']):
                    return True
            except:
                pass
                
        return False
    
    async def save_response(self, response):
        """Enhanced response saving with better organization"""
        try:
            url = response.url
            content_type = response.headers.get("content-type", "")
            status = response.status
            
            if status != 200:
                return
                
            body = await response.body()
            
            if not self.is_interesting_response(url, content_type, body):
                return
                
            # Create a safe filename
            safe_name = re.sub(r"[^a-zA-Z0-9._-]+", "_", url)[:200]
            timestamp = datetime.now().strftime("%H%M%S")
            filename = f"{timestamp}_{safe_name}.json"
            
            # Save the raw response
            filepath = SAVE_DIR / filename
            filepath.write_bytes(body)
            
            # Also save metadata
            metadata = {
                "url": url,
                "content_type": content_type,
                "status": status,
                "timestamp": datetime.now().isoformat(),
                "size": len(body),
                "filename": filename
            }
            
            metadata_file = SAVE_DIR / f"{timestamp}_{safe_name}_meta.json"
            metadata_file.write_text(json.dumps(metadata, indent=2))
            
            self.captured_responses.append(metadata)
            logger.info(f"Saved: {url} ({len(body)} bytes)")
            
        except Exception as e:
            logger.error(f"Error saving response from {url}: {e}")
    
    async def run(self):
        """Main scraping function with enhanced capabilities"""
        logger.info("Starting GA Lottery scraper...")
        
        async with async_playwright() as p:
            # Launch browser with more realistic settings
            browser = await p.chromium.launch(
                headless=False,  # Keep visible to see what's happening
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            
            # Create context with realistic user agent
            context = await browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080}
            )
            
            page = await context.new_page()
            page.set_default_timeout(60000)
            
            # Set up response handler
            page.on("response", self.save_response)
            
            # Add request interceptor to catch more data
            async def handle_request(request):
                # Log all requests to see what's being made
                if any(pattern.search(request.url) for pattern in INTERESTING_PATTERNS):
                    logger.info(f"Request: {request.method} {request.url}")
            
            page.on("request", handle_request)
            
            # Visit each target page
            for i, url in enumerate(TARGET_PAGES, 1):
                logger.info(f"Visiting page {i}/{len(TARGET_PAGES)}: {url}")
                try:
                    await page.goto(url, wait_until='networkidle')
                    
                    # Wait for dynamic content to load
                    await page.wait_for_timeout(8000)
                    
                    # Try to trigger any lazy-loaded content
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await page.wait_for_timeout(3000)
                    
                    # Look for any buttons or links that might trigger more data
                    try:
                        # Try clicking on common elements that might load more data
                        load_more_selectors = [
                            'button[class*="load"]',
                            'button[class*="more"]',
                            'a[class*="show"]',
                            'button:has-text("More")',
                            'button:has-text("Load")'
                        ]
                        
                        for selector in load_more_selectors:
                            try:
                                element = await page.query_selector(selector)
                                if element:
                                    await element.click()
                                    await page.wait_for_timeout(2000)
                                    logger.info(f"Clicked element: {selector}")
                            except:
                                continue
                                
                    except Exception as e:
                        logger.debug(f"Error clicking elements: {e}")
                        
                except Exception as e:
                    logger.error(f"Error visiting {url}: {e}")
                    continue
            
            # Generate summary report
            await self.generate_summary()
            
            logger.info(f"Scraping complete. Check {SAVE_DIR.resolve()} for results.")
            await browser.close()
    
    async def generate_summary(self):
        """Generate a summary of captured data"""
        summary = {
            "session_id": self.session_id,
            "total_responses": len(self.captured_responses),
            "timestamp": datetime.now().isoformat(),
            "responses": self.captured_responses
        }
        
        summary_file = SAVE_DIR / f"scraping_summary_{self.session_id}.json"
        summary_file.write_text(json.dumps(summary, indent=2))
        
        logger.info(f"Captured {len(self.captured_responses)} interesting responses")
        logger.info(f"Summary saved to: {summary_file}")

async def main():
    scraper = GALotteryScraper()
    await scraper.run()

if __name__ == "__main__":
    asyncio.run(main())
