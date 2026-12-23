import os
import pandas as pd
import requests
from typing import Dict, List, Optional
from datetime import datetime

class WorldBankCollector:
    def __init__(self):
        self.base_url = "https://api.worldbank.org/v2"

    def _fetch_indicator(self, indicator: str, year_start: int) -> pd.DataFrame:
        """Fetch every page of one indicator for all countries"""
        endpoint = f"{self.base_url}/country/all/indicator/{indicator}"
        params = {
            "format": "json",
            "date": f"{year_start}:{datetime.now().year}",
            "per_page": 1000
        }
        records = []
        page = pages = 1
        while page <= pages:
            response = requests.get(endpoint, params={**params, "page": page}, timeout=30)
            response.raise_for_status()
            body = response.json()
            # A rejected request comes back as 200 with only a "message" entry
            if "message" in body[0]:
                raise ValueError(f"{indicator}: {body[0]['message'][0]['value']}")
            pages = body[0]["pages"]
            records.extend(body[1] or [])
            page += 1
        return pd.DataFrame(records)

    def fetch_digital_adoption_index(self, year_start: int = 2016) -> pd.DataFrame:
        """
        Fetch Digital Adoption Index (DAI) data from World Bank
        DAI measures countries' digital adoption across three dimensions:
        people, government, and business
        """
        try:
            # World Bank API indicator for Digital Adoption Index
            return self._fetch_indicator("IE.DAI.GOVT.XQ", year_start)
            
        except Exception as e:
            print(f"Error fetching World Bank DAI data: {str(e)}")
            return pd.DataFrame()
    
    def fetch_government_effectiveness(self, year_start: int = 2016) -> pd.DataFrame:
        """
        Fetch Government Effectiveness indicators
        Measures quality of public services, civil service, policy implementation
        """
        try:
            # Replaces GE.EST, which the World Bank has archived
            return self._fetch_indicator("GOV_WGI_GE.EST", year_start)
            
        except Exception as e:
            print(f"Error fetching government effectiveness data: {str(e)}")
            return pd.DataFrame()
    
    def save_data(self, df: pd.DataFrame, category: str):
        """Save collected data to CSV"""
        if not df.empty:
            timestamp = datetime.now().strftime("%Y%m%d")
            filename = f"data/raw/worldbank_{category}_{timestamp}.csv"
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            df.to_csv(filename, index=False)
            print(f"Saved World Bank {category} data to {filename}")
