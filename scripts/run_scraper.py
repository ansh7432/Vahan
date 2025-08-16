"""
Script to run the Vahan data scraper and generate sample data
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_scraper import VahanDataScraper, generate_sample_data
from data_processor import VehicleDataProcessor

def main():
    """Main function to scrape and process vehicle registration data"""
    print("🚗 Vehicle Registration Data Scraper")
    print("=====================================")
    
    # Create data directories if they don't exist
    os.makedirs("../data/raw", exist_ok=True)
    os.makedirs("../data/processed", exist_ok=True)
    
    print("\n1. Generating sample vehicle registration data...")
    
    # Generate sample data (since actual Vahan API requires authentication)
    try:
        df = generate_sample_data()
        print(f"✅ Generated {len(df)} records of sample data")
        print(f"   Date range: {df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}")
        print(f"   Categories: {', '.join(df['vehicle_category'].unique())}")
        print(f"   Manufacturers: {df['manufacturer'].nunique()} unique manufacturers")
        
    except Exception as e:
        print(f"❌ Error generating sample data: {e}")
        return
    
    print("\n2. Saving raw data...")
    
    # Save raw data
    try:
        scraper = VahanDataScraper()
        filepath = scraper.save_data(df, "vahan_sample_data.csv")
        print(f"✅ Raw data saved to: {filepath}")
        
    except Exception as e:
        print(f"❌ Error saving raw data: {e}")
        return
    
    print("\n3. Processing data and calculating metrics...")
    
    # Process the data
    try:
        processor = VehicleDataProcessor()
        processor.df = df
        processor.clean_data()
        processor.calculate_growth_metrics()
        
        # Get summary statistics
        stats = processor.get_summary_stats()
        print(f"✅ Data processed successfully")
        print(f"   Total registrations: {stats['total_registrations']:,}")
        print(f"   Average monthly registrations: {stats['avg_monthly_registrations']:,.0f}")
        
        # Export processed data
        processor.export_processed_data("../data/processed")
        print(f"✅ Processed data exported to: ../data/processed/")
        
    except Exception as e:
        print(f"❌ Error processing data: {e}")
        return
    
    print("\n4. Generating sample insights...")
    
    # Generate some sample insights
    try:
        # Market share analysis
        market_share = processor.get_market_share_analysis()
        top_manufacturers = processor.get_top_manufacturers(top_n=5)
        
        print("✅ Sample insights generated:")
        print("\n📊 Top 5 Manufacturers by Total Registrations:")
        for i, (idx, row) in enumerate(top_manufacturers.head().iterrows(), 1):
            print(f"   {i}. {row['manufacturer']}: {row['registrations']:,}")
        
        # Category breakdown
        category_totals = df.groupby('vehicle_category')['registrations'].sum()
        print("\n🚗 Registrations by Category:")
        for category, total in category_totals.items():
            percentage = (total / category_totals.sum()) * 100
            print(f"   {category}: {total:,} ({percentage:.1f}%)")
        
    except Exception as e:
        print(f"❌ Error generating insights: {e}")
    
    print(f"\n🎉 Data scraping and processing completed successfully!")
    print(f"💡 Next steps:")
    print(f"   1. Run the dashboard: streamlit run src/dashboard.py")
    print(f"   2. Explore the data in the interactive dashboard")
    print(f"   3. Analyze investment opportunities and trends")

if __name__ == "__main__":
    main()
