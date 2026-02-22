import asyncio
import logging
import random
from typing import Optional, List, Dict, Any
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from bs4 import BeautifulSoup
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BaseScraper:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None

    async def __aenter__(self):
        self.pw = await async_playwright().start()
        self.browser = await self.pw.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            await self.browser.close()
        if self.pw:
            await self.pw.stop()

    async def get_page_content(self, url: str, wait_for_selector: Optional[str] = None, timeout: int = 30000) -> str:
        page = await self.context.new_page()
        try:
            logger.info(f"Navigating to {url}")
            # Add random delay to be ethical/human-like
            await asyncio.sleep(random.uniform(1, 3))
            
            await page.goto(url, wait_until="networkidle", timeout=timeout)
            
            if wait_for_selector:
                await page.wait_for_selector(wait_for_selector, timeout=timeout)
                
            content = await page.content()
            return content
        except Exception as e:
            logger.error(f"Error scraping {url}: {str(e)}")
            return ""
        finally:
            await page.close()

    def parse_html(self, content: str) -> BeautifulSoup:
        return BeautifulSoup(content, "html.parser")

class JobExtractor:
    @staticmethod
    def clean_text(text: str) -> str:
        if not text:
            return ""
        return " ".join(text.split())

    @staticmethod
    def normalize_job_data(raw_data: Dict[str, Any]) -> Dict[str, Any]:
        # Implementation of normalization logic
        return {
            "role": raw_data.get("role", "N/A"),
            "company": raw_data.get("company", "N/A"),
            "location": raw_data.get("location", "N/A"),
            "apply_link": raw_data.get("apply_link", ""),
            "description": raw_data.get("description", ""),
            "posting_date": raw_data.get("posting_date"),
        }
