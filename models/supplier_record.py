from dataclasses import dataclass

@dataclass
class SupplierRecord:
    company_name: str
    contact_person: str | None
    public_phone: str | None
    industry: str
    source_url: str
    scraped_at: str
    portal: str
