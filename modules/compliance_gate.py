import urllib.robotparser
from urllib.parse import urlparse
from dataclasses import dataclass
import sys

from config.settings import USER_AGENT, MIN_CRAWL_DELAY

class ComplianceViolation(Exception):
    pass

@dataclass
class ComplianceConfig:
    base_url: str
    allowed: bool
    crawl_delay: float
    user_agent: str

def check_robots_txt(base_url: str, target_path: str, user_agent: str = USER_AGENT) -> ComplianceConfig:
    """Verifies robots.txt compliance before crawling."""
    parsed_url = urlparse(base_url)
    robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
    
    parser = urllib.robotparser.RobotFileParser()
    parser.set_url(robots_url)
    try:
        parser.read()
        allowed = parser.can_fetch(user_agent, target_path)
        
        if not allowed:
            raise ComplianceViolation(f"Access to {target_path} is disallowed by {robots_url}")
            
        rate = parser.crawl_delay(user_agent)
        delay = max(float(rate) if rate else 0.0, MIN_CRAWL_DELAY)
        
        return ComplianceConfig(
            base_url=base_url,
            allowed=True,
            crawl_delay=delay,
            user_agent=user_agent
        )
    except Exception as e:
        if isinstance(e, ComplianceViolation):
            raise
        # If robots.txt cannot be fetched or parsed, we assume it's allowed but enforce MIN delay.
        return ComplianceConfig(
            base_url=base_url,
            allowed=True,
            crawl_delay=MIN_CRAWL_DELAY,
            user_agent=user_agent
        )
