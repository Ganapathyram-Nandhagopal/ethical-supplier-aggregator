from datetime import datetime

class Reporter:
    def __init__(self, portal: str):
        self.portal = portal
        self.start_time = datetime.utcnow()
        self.pages_fetched = 0
        self.records_found = 0
        self.records_saved = 0
        self.skipped_no_name = 0
        
        self.fields_present = {
            'Company Name': 0,
            'Contact Person': 0,
            'Public Phone': 0,
            'Industry': 0
        }
        
        self.robots_allowed = False
        self.crawl_delay = 0.0
        self.http_429_hits = 0
        self.http_403_hits = 0

    def add_records(self, records, saved_count):
        self.pages_fetched += 1
        self.records_found += len(records)
        self.records_saved += saved_count
        
        for record in records:
            if record.company_name:
                self.fields_present['Company Name'] += 1
            else:
                self.skipped_no_name += 1
            if record.contact_person:
                self.fields_present['Contact Person'] += 1
            if record.public_phone:
                self.fields_present['Public Phone'] += 1
            if record.industry:
                self.fields_present['Industry'] += 1

    def generate_report(self, output_path: str):
        total = self.records_found
        if total == 0:
            total = 1 # prevent div/0
            
        report = f"""
========================================
  SUPPLIER AGGREGATOR — RUN REPORT
========================================
Run timestamp    : {self.start_time.strftime('%Y-%m-%d %H:%M:%S UTC')}
Portal           : {self.portal}
Pages fetched    : {self.pages_fetched}
Records found    : {self.records_found}
Records saved    : {self.records_saved}  (after dedup)
Skipped (no name): {self.skipped_no_name}

Field completeness:
  Company Name   : {int(self.fields_present['Company Name'] / total * 100)}% ({self.fields_present['Company Name']}/{self.records_found})
  Contact Person : {int(self.fields_present['Contact Person'] / total * 100)}% ({self.fields_present['Contact Person']}/{self.records_found})
  Public Phone   : {int(self.fields_present['Public Phone'] / total * 100)}% ({self.fields_present['Public Phone']}/{self.records_found})
  Industry       : {int(self.fields_present['Industry'] / total * 100)}% ({self.fields_present['Industry']}/{self.records_found})

Compliance log:
  robots.txt check : {'ALLOWED' if self.robots_allowed else 'DENIED'}
  Crawl delay used : {self.crawl_delay}s
  HTTP 429s hit    : {self.http_429_hits}
  HTTP 403s hit    : {self.http_403_hits}

Output: {output_path}
========================================
"""
        print(report)
