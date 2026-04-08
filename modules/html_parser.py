from bs4 import BeautifulSoup
import re
from datetime import datetime
from typing import List, Dict, Any
from models.supplier_record import SupplierRecord

class HtmlParser:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
    
    def _extract_text(self, container, selector: str) -> str | None:
        element = container.select_one(selector)
        return element.get_text(strip=True) if element else None
    
    def _extract_and_validate_phone(self, container, field_config: Dict[str, Any], phone_selector: str) -> str | None:
        raw_phone = self._extract_text(container, phone_selector)
        if not raw_phone:
            return None
            
        strip_chars = field_config.get('strip_chars', '')
        for char in strip_chars:
            raw_phone = raw_phone.replace(char, '')
            
        regex_validate = field_config.get('regex_validate')
        if regex_validate:
            if re.match(regex_validate, raw_phone):
                return raw_phone
            return None
        return raw_phone

    def parse_listing_page(self, html: str, current_url: str) -> List[SupplierRecord]:
        soup = BeautifulSoup(html, "lxml")
        records = []
        
        selectors = self.config.get('selectors', {})
        field_config = self.config.get('field_cleanup', {})
        
        container_selector = selectors.get('listing_container')
        if not container_selector:
            return []
            
        for container in soup.select(container_selector):
            company_name = self._extract_text(container, selectors.get('company_name', ''))
            
            # Validation
            if not company_name:
                continue
                
            comp_config = field_config.get('company_name', {})
            if comp_config.get('strip_whitespace'):
                company_name = company_name.strip()
            if len(company_name) > comp_config.get('max_length', 200):
                company_name = company_name[:comp_config.get('max_length', 200)]
                
            contact_person = self._extract_text(container, selectors.get('contact_person', ''))
            
            phone_config = field_config.get('public_phone', {})
            public_phone = self._extract_and_validate_phone(container, phone_config, selectors.get('public_phone', ''))
            
            industry = self._extract_text(container, selectors.get('industry', '')) or "Other"
            
            portal_name = self.config.get('portal_name', 'Unknown')
            
            record = SupplierRecord(
                company_name=company_name,
                contact_person=contact_person,
                public_phone=public_phone,
                industry=industry,
                source_url=current_url,
                scraped_at=datetime.utcnow().isoformat(),
                portal=portal_name
            )
            records.append(record)
            
        return records
