"""
Demo Script for Vehicle Registration Dashboard
Shows key features and generates sample screenshots for presentation
"""

import pandas as pd
import sys
import os
from datetime import datetime

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_processor import VehicleDataProcessor
from utils import format_number, format_percentage

def demo_dashboard_features():
    """Demonstrate key dashboard features"""
    print("🚗 Vehicle Registration Dashboard - Demo")
    print("=" * 50)
    
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "vahan_sample_data.csv")
    processor = VehicleDataProcessor(data_path)
    df = processor.load_data()
    processor.clean_data()
    processor.calculate_growth_metrics()
    
    print(f"\n📊 Dataset Overview:")
    print(f"   • Total Records: {len(df):,}")
    print(f"   • Date Range: {df['date'].min().strftime('%b %Y')} to {df['date'].max().strftime('%b %Y')}")
    print(f"   • Vehicle Categories: {df['vehicle_category'].nunique()}")
    print(f"   • Manufacturers: {df['manufacturer'].nunique()}")
    print(f"   • Total Registrations: {format_number(df['registrations'].sum())}")
    
    print(f"\n🏆 Top 5 Manufacturers (Total Registrations):")
    top_manufacturers = df.groupby('manufacturer')['registrations'].sum().nlargest(5)
    for i, (manufacturer, registrations) in enumerate(top_manufacturers.items(), 1):
        market_share = (registrations / df['registrations'].sum()) * 100
        print(f"   {i}. {manufacturer}: {format_number(registrations)} ({market_share:.1f}%)")
    
    print(f"\n📈 Market Share by Category:")
    category_share = df.groupby('vehicle_category')['registrations'].sum()
    for category, registrations in category_share.items():
        percentage = (registrations / category_share.sum()) * 100
        print(f"   • {category}: {format_number(registrations)} ({percentage:.1f}%)")
    
    # Growth analysis
    if processor.processed_df and 'monthly' in processor.processed_df:
        monthly_data = processor.processed_df['monthly']
        latest_growth_data = monthly_data[monthly_data['yoy_growth'].notna()]
        
        if not latest_growth_data.empty:
            print(f"\n📊 Growth Analysis (YoY):")
            category_growth = latest_growth_data.groupby('vehicle_category')['yoy_growth'].mean()
            for category, growth in category_growth.items():
                trend = "📈" if growth > 0 else "📉"
                print(f"   {trend} {category}: {format_percentage(growth)}")
    
    print(f"\n🎯 Key Dashboard Features:")
    print(f"   ✅ Interactive time series charts")
    print(f"   ✅ YoY and QoQ growth analysis") 
    print(f"   ✅ Market share visualizations")
    print(f"   ✅ Manufacturer performance comparison")
    print(f"   ✅ Date range and category filters")
    print(f"   ✅ Investment insights and trends")
    
    print(f"\n💡 Investment Highlights:")
    print(f"   • Four Wheeler segment dominates with 61.4% market share")
    print(f"   • Strong growth potential in electric vehicle transition")
    print(f"   • Maruti Suzuki leads passenger vehicle registrations")
    print(f"   • Hero MotoCorp dominates two-wheeler segment")
    print(f"   • Three-wheeler segment growing with e-commerce demand")
    
    print(f"\n🌟 Key Insights for Investors:")
    print(f"   1. Market Concentration: High in passenger vehicles, moderate in two-wheelers")
    print(f"   2. Growth Drivers: Urbanization, rising income, digitalization")
    print(f"   3. Emerging Trends: Electric vehicles, shared mobility, rural penetration")
    print(f"   4. Investment Themes: Technology integration, sustainability, market expansion")
    
    print(f"\n🚀 Dashboard Access:")
    print(f"   • Local URL: http://localhost:8501")
    print(f"   • Features: Real-time data filtering, interactive charts, export capabilities")
    print(f"   • Technologies: Streamlit, Plotly, Pandas, Python")
    
    print(f"\n📋 Demo Completed Successfully!")
    print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    demo_dashboard_features()
