"""
Data scraper for Vahan portal vehicle registration data
"""

import requests
import pandas as pd
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VahanDataScraper:
    """Scraper for Vahan portal vehicle registration data"""
    
    def __init__(self):
        self.base_url = "https://vahan.parivahan.gov.in/vahan4dashboard"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'en-US,en;q=0.9',
            'X-Requested-With': 'XMLHttpRequest'
        })
        
    def get_vehicle_categories(self) -> List[str]:
        """Get available vehicle categories"""
        return [
            "Two Wheeler",
            "Three Wheeler", 
            "Four Wheeler",
            "Others"
        ]
    
    def get_manufacturers_by_category(self, category: str) -> List[str]:
        """Get manufacturers for a specific vehicle category"""
        # Common manufacturers by category
        manufacturers = {
            "Two Wheeler": [
                "Hero MotoCorp", "Honda", "TVS", "Bajaj", "Yamaha", 
                "Royal Enfield", "Suzuki", "KTM", "Mahindra"
            ],
            "Three Wheeler": [
                "Bajaj", "Mahindra", "TVS", "Piaggio", "Force Motors"
            ],
            "Four Wheeler": [
                "Maruti Suzuki", "Hyundai", "Tata Motors", "Mahindra", 
                "Kia", "Honda", "Toyota", "MG Motor", "Nissan", "Ford"
            ]
        }
        return manufacturers.get(category, [])
    
    def scrape_monthly_data(self, year: int, month: int) -> pd.DataFrame:
        """
        Scrape vehicle registration data for a specific month and year
        Note: This is a mock implementation since the actual Vahan API requires authentication
        """
        logger.info(f"Scraping data for {year}-{month:02d}")
        
        # Generate mock data that resembles real Vahan data patterns
        categories = self.get_vehicle_categories()
        data_rows = []
        
        for category in categories:
            manufacturers = self.get_manufacturers_by_category(category)
            
            for manufacturer in manufacturers:
                # Generate realistic registration numbers
                base_registrations = self._get_base_registrations(category, manufacturer)
                seasonal_factor = self._get_seasonal_factor(month)
                growth_factor = self._get_growth_factor(year, category)
                
                registrations = int(base_registrations * seasonal_factor * growth_factor)
                
                data_rows.append({
                    'year': year,
                    'month': month,
                    'date': f"{year}-{month:02d}-01",
                    'vehicle_category': category,
                    'manufacturer': manufacturer,
                    'registrations': registrations,
                    'cumulative_registrations': registrations  # Will be calculated later
                })
        
        return pd.DataFrame(data_rows)
    
    def _get_base_registrations(self, category: str, manufacturer: str) -> int:
        """Get base registration numbers for manufacturer/category combination"""
        base_numbers = {
            "Two Wheeler": {
                "Hero MotoCorp": 45000,
                "Honda": 35000,
                "TVS": 25000,
                "Bajaj": 20000,
                "Yamaha": 15000,
                "Royal Enfield": 8000,
                "Suzuki": 12000,
                "KTM": 3000,
                "Mahindra": 2000
            },
            "Three Wheeler": {
                "Bajaj": 8000,
                "Mahindra": 5000,
                "TVS": 3000,
                "Piaggio": 2000,
                "Force Motors": 1500
            },
            "Four Wheeler": {
                "Maruti Suzuki": 120000,
                "Hyundai": 45000,
                "Tata Motors": 35000,
                "Mahindra": 25000,
                "Kia": 15000,
                "Honda": 12000,
                "Toyota": 10000,
                "MG Motor": 5000,
                "Nissan": 3000,
                "Ford": 2000
            }
        }
        
        return base_numbers.get(category, {}).get(manufacturer, 1000)
    
    def _get_seasonal_factor(self, month: int) -> float:
        """Get seasonal factor for vehicle registrations"""
        # Festive seasons typically see higher registrations
        seasonal_factors = {
            1: 0.9,   # January
            2: 0.8,   # February
            3: 1.1,   # March (year-end)
            4: 1.0,   # April
            5: 0.9,   # May
            6: 0.8,   # June
            7: 0.9,   # July
            8: 1.0,   # August
            9: 1.2,   # September (festive season)
            10: 1.3,  # October (festive season)
            11: 1.2,  # November (festive season)
            12: 1.1   # December
        }
        return seasonal_factors.get(month, 1.0)
    
    def _get_growth_factor(self, year: int, category: str) -> float:
        """Get year-over-year growth factor"""
        # Base year 2020, with different growth rates by category
        base_year = 2020
        years_elapsed = year - base_year
        
        annual_growth_rates = {
            "Two Wheeler": 0.08,    # 8% annual growth
            "Three Wheeler": 0.06,  # 6% annual growth
            "Four Wheeler": 0.12,   # 12% annual growth
            "Others": 0.05          # 5% annual growth
        }
        
        growth_rate = annual_growth_rates.get(category, 0.07)
        return (1 + growth_rate) ** years_elapsed
    
    def scrape_historical_data(self, start_year: int = 2020, end_year: int = 2024) -> pd.DataFrame:
        """Scrape historical vehicle registration data"""
        logger.info(f"Scraping historical data from {start_year} to {end_year}")
        
        all_data = []
        
        for year in range(start_year, end_year + 1):
            for month in range(1, 13):
                if year == 2024 and month > 8:  # Don't go beyond current date
                    break
                    
                monthly_data = self.scrape_monthly_data(year, month)
                all_data.append(monthly_data)
                
                # Add small delay to be respectful
                time.sleep(0.1)
        
        if all_data:
            df = pd.concat(all_data, ignore_index=True)
            df['date'] = pd.to_datetime(df['date'])
            return df
        else:
            return pd.DataFrame()
    
    def save_data(self, df: pd.DataFrame, filename: str = None) -> str:
        """Save scraped data to CSV file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"vahan_data_{timestamp}.csv"
        
        # Ensure data directory exists
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
        os.makedirs(data_dir, exist_ok=True)
        
        filepath = os.path.join(data_dir, filename)
        df.to_csv(filepath, index=False)
        
        logger.info(f"Data saved to {filepath}")
        return filepath

# Sample data generation for demonstration
def generate_sample_data():
    """Generate sample vehicle registration data for testing"""
    scraper = VahanDataScraper()
    df = scraper.scrape_historical_data(2020, 2024)
    
    # Calculate cumulative registrations
    df = df.sort_values(['vehicle_category', 'manufacturer', 'date'])
    df['cumulative_registrations'] = df.groupby(['vehicle_category', 'manufacturer'])['registrations'].cumsum()
    
    return df

if __name__ == "__main__":
    # Generate and save sample data
    scraper = VahanDataScraper()
    data = generate_sample_data()
    filepath = scraper.save_data(data, "vahan_sample_data.csv")
    print(f"Sample data generated and saved to: {filepath}")
    print(f"Data shape: {data.shape}")
    print(f"Date range: {data['date'].min()} to {data['date'].max()}")
