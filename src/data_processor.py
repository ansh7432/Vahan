"""
Data processor for vehicle registration analysis
Handles data cleaning, transformation, and calculation of key metrics
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class VehicleDataProcessor:
    """Process and analyze vehicle registration data"""
    
    def __init__(self, data_path: str = None):
        self.data_path = data_path
        self.df = None
        self.processed_df = None
        
    def load_data(self, data_path: str = None) -> pd.DataFrame:
        """Load vehicle registration data from CSV"""
        if data_path:
            self.data_path = data_path
            
        try:
            self.df = pd.read_csv(self.data_path)
            self.df['date'] = pd.to_datetime(self.df['date'])
            logger.info(f"Loaded data with {len(self.df)} records")
            return self.df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return pd.DataFrame()
    
    def clean_data(self) -> pd.DataFrame:
        """Clean and prepare data for analysis"""
        if self.df is None:
            logger.error("No data loaded")
            return pd.DataFrame()
        
        # Remove duplicates
        initial_count = len(self.df)
        self.df = self.df.drop_duplicates()
        logger.info(f"Removed {initial_count - len(self.df)} duplicate records")
        
        # Handle missing values
        self.df['registrations'] = self.df['registrations'].fillna(0)
        
        # Add derived columns
        self.df['quarter'] = self.df['date'].dt.quarter
        self.df['year_quarter'] = self.df['year'].astype(str) + '-Q' + self.df['quarter'].astype(str)
        
        # Sort data
        self.df = self.df.sort_values(['vehicle_category', 'manufacturer', 'date'])
        
        return self.df
    
    def calculate_growth_metrics(self) -> pd.DataFrame:
        """Calculate YoY and QoQ growth metrics"""
        if self.df is None:
            logger.error("No data loaded")
            return pd.DataFrame()
        
        # Create a copy for processing
        df = self.df.copy()
        
        # Calculate monthly aggregates
        monthly_agg = df.groupby(['year', 'month', 'vehicle_category', 'manufacturer']).agg({
            'registrations': 'sum',
            'date': 'first'
        }).reset_index()
        
        # Calculate quarterly aggregates
        quarterly_agg = df.groupby(['year', 'quarter', 'vehicle_category', 'manufacturer']).agg({
            'registrations': 'sum',
            'date': 'first'
        }).reset_index()
        
        # Calculate YoY growth
        monthly_agg = self._calculate_yoy_growth(monthly_agg)
        quarterly_agg = self._calculate_qoq_growth(quarterly_agg)
        
        self.processed_df = {
            'monthly': monthly_agg,
            'quarterly': quarterly_agg
        }
        
        return monthly_agg
    
    def _calculate_yoy_growth(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate Year-over-Year growth"""
        df = df.sort_values(['vehicle_category', 'manufacturer', 'year', 'month'])
        
        # Calculate YoY growth
        df['prev_year_registrations'] = df.groupby(['vehicle_category', 'manufacturer', 'month'])['registrations'].shift(1)
        df['yoy_growth'] = ((df['registrations'] - df['prev_year_registrations']) / df['prev_year_registrations']) * 100
        df['yoy_growth'] = df['yoy_growth'].round(2)
        
        return df
    
    def _calculate_qoq_growth(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate Quarter-over-Quarter growth"""
        df = df.sort_values(['vehicle_category', 'manufacturer', 'year', 'quarter'])
        
        # Calculate QoQ growth
        df['prev_quarter_registrations'] = df.groupby(['vehicle_category', 'manufacturer'])['registrations'].shift(1)
        df['qoq_growth'] = ((df['registrations'] - df['prev_quarter_registrations']) / df['prev_quarter_registrations']) * 100
        df['qoq_growth'] = df['qoq_growth'].round(2)
        
        return df
    
    def get_market_share_analysis(self, period: str = 'yearly') -> pd.DataFrame:
        """Calculate market share by manufacturer and category"""
        if self.df is None:
            return pd.DataFrame()
        
        if period == 'yearly':
            group_cols = ['year', 'vehicle_category', 'manufacturer']
        elif period == 'quarterly':
            group_cols = ['year', 'quarter', 'vehicle_category', 'manufacturer']
        else:
            group_cols = ['year', 'month', 'vehicle_category', 'manufacturer']
        
        # Aggregate registrations
        agg_df = self.df.groupby(group_cols)['registrations'].sum().reset_index()
        
        # Calculate total by category and period
        total_cols = [col for col in group_cols if col != 'manufacturer']
        totals = agg_df.groupby(total_cols)['registrations'].sum().reset_index()
        totals.rename(columns={'registrations': 'total_registrations'}, inplace=True)
        
        # Merge and calculate market share
        market_share_df = agg_df.merge(totals, on=total_cols)
        market_share_df['market_share'] = (market_share_df['registrations'] / market_share_df['total_registrations']) * 100
        market_share_df['market_share'] = market_share_df['market_share'].round(2)
        
        return market_share_df
    
    def get_top_manufacturers(self, category: str = None, top_n: int = 10, period: str = 'yearly') -> pd.DataFrame:
        """Get top manufacturers by registration volume"""
        if self.df is None:
            return pd.DataFrame()
        
        df = self.df.copy()
        
        # Filter by category if specified
        if category:
            df = df[df['vehicle_category'] == category]
        
        # Group by manufacturer and period
        if period == 'yearly':
            group_cols = ['year', 'manufacturer']
        elif period == 'quarterly':
            group_cols = ['year', 'quarter', 'manufacturer']
        else:
            group_cols = ['year', 'month', 'manufacturer']
        
        top_manufacturers = df.groupby(group_cols)['registrations'].sum().reset_index()
        
        # Get latest period data for ranking
        latest_period = top_manufacturers.groupby(['manufacturer'])['registrations'].sum().reset_index()
        latest_period = latest_period.nlargest(top_n, 'registrations')
        
        return latest_period
    
    def get_trend_analysis(self, manufacturer: str = None, category: str = None) -> Dict:
        """Get trend analysis for specific manufacturer or category"""
        if self.df is None:
            return {}
        
        df = self.df.copy()
        
        # Apply filters
        if manufacturer:
            df = df[df['manufacturer'] == manufacturer]
        if category:
            df = df[df['vehicle_category'] == category]
        
        # Monthly trends
        monthly_trend = df.groupby(['year', 'month'])['registrations'].sum().reset_index()
        monthly_trend['date'] = pd.to_datetime(monthly_trend[['year', 'month']].assign(day=1))
        
        # Calculate trend metrics
        latest_month = monthly_trend['registrations'].iloc[-1] if len(monthly_trend) > 0 else 0
        previous_month = monthly_trend['registrations'].iloc[-2] if len(monthly_trend) > 1 else 0
        mom_growth = ((latest_month - previous_month) / previous_month * 100) if previous_month > 0 else 0
        
        # Yearly totals
        yearly_trend = df.groupby('year')['registrations'].sum().reset_index()
        
        return {
            'monthly_trend': monthly_trend,
            'yearly_trend': yearly_trend,
            'latest_month_registrations': latest_month,
            'mom_growth': round(mom_growth, 2),
            'total_registrations': df['registrations'].sum()
        }
    
    def get_summary_stats(self) -> Dict:
        """Get summary statistics for the dataset"""
        if self.df is None:
            return {}
        
        stats = {
            'total_records': len(self.df),
            'date_range': {
                'start': self.df['date'].min().strftime('%Y-%m-%d'),
                'end': self.df['date'].max().strftime('%Y-%m-%d')
            },
            'vehicle_categories': self.df['vehicle_category'].nunique(),
            'manufacturers': self.df['manufacturer'].nunique(),
            'total_registrations': self.df['registrations'].sum(),
            'avg_monthly_registrations': self.df.groupby(['year', 'month'])['registrations'].sum().mean()
        }
        
        return stats
    
    def export_processed_data(self, output_path: str = None):
        """Export processed data to CSV"""
        if self.processed_df is None:
            logger.error("No processed data available")
            return
        
        if output_path is None:
            output_path = "data/processed/"
        
        # Export monthly and quarterly data
        self.processed_df['monthly'].to_csv(f"{output_path}/monthly_analysis.csv", index=False)
        self.processed_df['quarterly'].to_csv(f"{output_path}/quarterly_analysis.csv", index=False)
        
        logger.info(f"Processed data exported to {output_path}")

if __name__ == "__main__":
    # Example usage
    processor = VehicleDataProcessor()
    
    # This would normally load real data
    # processor.load_data("data/raw/vahan_sample_data.csv")
    # processor.clean_data()
    # processor.calculate_growth_metrics()
    
    print("Data processor module loaded successfully")
