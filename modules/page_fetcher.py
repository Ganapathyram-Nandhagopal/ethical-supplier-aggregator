import time
import random
import requests
from requests.exceptions import RequestException
import logging

from config.settings import USER_AGENT, MIN_CRAWL_DELAY, MAX_CRAWL_DELAY, MAX_RETRIES, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)

class PageFetcher:
    def __init__(self, mode: str = "static"):
        self.mode = mode
        self.headers = {
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-IN,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml",
        }

    def fetch(self, url: str) -> str | None:
        if self.mode == "static":
            return self._fetch_static(url)
        elif self.mode == "dynamic":
            return self._fetch_dynamic(url)
        else:
            raise ValueError(f"Unknown fetch mode: {self.mode}")

    def _fetch_static(self, url: str) -> str | None:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                # Mandatory rate limiting
                time.sleep(random.uniform(MIN_CRAWL_DELAY, MAX_CRAWL_DELAY))
                
                response = requests.get(url, headers=self.headers, timeout=REQUEST_TIMEOUT)
                
                if response.status_code == 200:
                    return response.text
                elif response.status_code == 429:
                    logger.warning(f"Rate limited (429) on {url}. Retrying attempt {attempt}...")
                    time.sleep(30 * attempt)
                    continue
                elif response.status_code in [403, 406]:
                    logger.warning(f"Access denied on {url} - check ToS.")
                    return None
                elif response.status_code == 404:
                    logger.warning(f"Page missing (404) at {url}.")
                    return None
                else:
                    logger.warning(f"Failed to fetch {url} (status={response.status_code}).")
                    time.sleep(5 * attempt)
                    
            except RequestException as e:
                logger.error(f"Error fetching {url}: {e}")
                time.sleep(5 * attempt)
                
        return None

    def _fetch_dynamic(self, url: str) -> str | None:
        try:
            from playwright.sync_api import sync_playwright
            
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page(user_agent=USER_AGENT)
                page.set_extra_http_headers({
                    "Accept-Language": "en-IN,en;q=0.9",
                    "Accept": "text/html,application/xhtml+xml"
                })
                
                # Mandatory rate limiting
                time.sleep(random.uniform(MIN_CRAWL_DELAY, MAX_CRAWL_DELAY))
                
                response = page.goto(url, wait_until="networkidle", timeout=REQUEST_TIMEOUT * 1000)
                
                if response:
                    if response.status == 200:
                        content = page.content()
                        browser.close()
                        return content
                    elif response.status in [403, 406]:
                        logger.warning(f"Access denied on {url} - check ToS.")
                    elif response.status == 429:
                        logger.warning(f"Rate limited (429) on {url}.")
                
                browser.close()
                return None
        except Exception as e:
            logger.error(f"Dynamic fetch failed for {url}: {e}")
            return None
