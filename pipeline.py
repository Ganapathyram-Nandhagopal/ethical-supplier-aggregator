import yaml
import logging
from typing import Dict, Any
import datetime
import os

from modules.compliance_gate import check_robots_txt
from modules.category_navigator import CategoryNavigator
from modules.page_fetcher import PageFetcher
from modules.html_parser import HtmlParser
from modules.data_store import DataStore
from modules.reporter import Reporter
from config.settings import MAX_PAGES_PER_RUN

logger = logging.getLogger(__name__)

def load_config(portal_name: str) -> Dict[str, Any]:
    config_path = f"config/portals/{portal_name}.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)

def run_pipeline(portal_id: str, category: str, max_pages: int = MAX_PAGES_PER_RUN):
    print(f"Starting generic pipeline for {portal_id}...")
    
    # Load config
    try:
        config = load_config(portal_id)
    except FileNotFoundError:
        print(f"Config for portal '{portal_id}' not found.")
        return

    base_url = config.get("base_url")
    portal_name = config.get("portal_name")
    
    # Init reporter
    reporter = Reporter(portal_name)
    
    # Phase 0: Compliance
    print("Phase 0: Checking compliance...")
    compliance = check_robots_txt(base_url, f"/{category}")
    reporter.robots_allowed = compliance.allowed
    reporter.crawl_delay = compliance.crawl_delay
    
    if not compliance.allowed:
        print("Pipeline aborted due to robots.txt restrictions.")
        return
        
    print(f"Compliance check passed. Crawl delay: {compliance.crawl_delay}s")

    # Phase 1: Category Navigator
    print("Phase 1: Navigating category...")
    # Basic URL build (varies heavily by portal - simplifying for this generic pipeline)
    seed_url = f"{base_url}/{category}"
    navigator = CategoryNavigator(config.get("pagination", {}))
    urls = navigator.get_urls(seed_url, max_pages)
    print(f"Found {len(urls)} pages to process.")

    # Instantiate modules
    # In a real scenario, use mode="dynamic" for Playwright if needed
    fetcher = PageFetcher(mode="static")
    parser = HtmlParser(config)
    store = DataStore()
    
    for url in urls:
        print(f"Phase 2: Fetching {url}...")
        html = fetcher.fetch(url)
        
        if html:
            print("Phase 3: Parsing HTML...")
            records = parser.parse_listing_page(html, url)
            
            print(f"Phase 4: Storing {len(records)} records...")
            saved = store.save_records(records)
            
            reporter.add_records(records, saved)
        else:
            print(f"Skipping {url} due to fetch error.")
            
    # Phase 5 & Export
    timestamp = datetime.datetime.utcnow().strftime("%Y-%m-%d")
    out_dir = "output"
    os.makedirs(out_dir, exist_ok=True)
    out_file = f"{out_dir}/suppliers_{timestamp}.csv"
    
    store.export_to_csv(out_file)
    reporter.generate_report(out_file)
    print("Pipeline finished.")

