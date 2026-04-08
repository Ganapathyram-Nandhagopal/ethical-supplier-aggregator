import argparse
import logging
from pipeline import run_pipeline
from modules.compliance_gate import check_robots_txt
from modules.data_store import DataStore
import sys

# Configure basic logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Ethical Supplier Data Aggregator")
    
    parser.add_argument("--portal", type=str, help="Portal ID from config (e.g. gem_gov)")
    parser.add_argument("--category", type=str, help="Category path on the portal", default="some-category")
    parser.add_argument("--max-pages", type=int, help="Max pages to crawl", default=100)
    
    parser.add_argument("--export-only", action="store_true", help="Export existing DB to CSV")
    parser.add_argument("--output", type=str, help="Output CSV path for export-only")
    
    parser.add_argument("--check-compliance", action="store_true", help="Check compliance of a URL")
    parser.add_argument("--url", type=str, help="URL to check compliance for")
    
    args = parser.parse_args()
    
    if args.check_compliance:
        if not args.url:
            print("Error: --url required for --check-compliance")
            sys.exit(1)
        print(f"Checking robots.txt compliance for {args.url}...")
        try:
            res = check_robots_txt(args.url, "/")
            if res.allowed:
                print(f"STATUS: ALLOWED. Crawl delay: {res.crawl_delay}s")
            else:
                print("STATUS: DENIED")
        except Exception as e:
            print(f"Error checking compliance: {e}")
            
    elif args.export_only:
        out_path = args.output or "output/exported_suppliers.csv"
        print(f"Exporting local DB to {out_path}...")
        store = DataStore()
        store.export_to_csv(out_path)
        print("Export complete.")
        
    elif args.portal:
        run_pipeline(args.portal, args.category, args.max_pages)
        
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
