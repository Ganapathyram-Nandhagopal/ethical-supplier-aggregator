import sqlite3
import pandas as pd
from typing import List
from models.supplier_record import SupplierRecord
import os

class DataStore:
    def __init__(self, db_path: str = "suppliers.db"):
        self.db_path = db_path
        self._init_db()
        
    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT NOT NULL,
                contact_person TEXT,
                public_phone TEXT,
                industry TEXT,
                source_url TEXT,
                scraped_at TEXT,
                portal TEXT,
                UNIQUE(company_name, public_phone)
            )
        ''')
        conn.commit()
        conn.close()

    def save_records(self, records: List[SupplierRecord]) -> int:
        if not records:
            return 0
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        saved_count = 0
        for record in records:
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO suppliers (
                        company_name, contact_person, public_phone, 
                        industry, source_url, scraped_at, portal
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    record.company_name,
                    record.contact_person,
                    record.public_phone,
                    record.industry,
                    record.source_url,
                    record.scraped_at,
                    record.portal
                ))
                if cursor.rowcount > 0:
                    saved_count += 1
            except Exception as e:
                print(f"Database error on record {record.company_name}: {e}")
                
        conn.commit()
        conn.close()
        return saved_count

    def export_to_csv(self, output_path: str) -> None:
        if not os.path.exists(os.path.dirname(output_path)):
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql(
            "SELECT company_name, contact_person, public_phone, industry FROM suppliers",
            con=conn
        )
        
        # Rename to required output headers
        df.columns = ['Company Name', 'Contact Person', 'Public Phone', 'Industry']
        
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        conn.close()
