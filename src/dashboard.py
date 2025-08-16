"""
Vehicle Registration Dashboard - Main Streamlit Application
Interactive dashboard for analyzing vehicle registration data with investor insights
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
import sys

# Add src directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_processor import VehicleDataProcessor
from data_scraper import VahanDataScraper, generate_sample_data
from utils import (
    create_metric_card, format_number, format_percentage, 
    create_time_series_chart, create_bar_chart, create_market_share_pie,
    get_color_palette, get_investment_insights, create_dashboard_summary
)

# Page configuration
st.set_page_config(
    page_title="Vehicle Registration Dashboard",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-container {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .insight-box {
        background: #e3f2fd;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1976d2;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache vehicle registration data"""
    try:
        # Try to load existing data
        data_path = "data/raw/vahan_sample_data.csv"
        if os.path.exists(data_path):
            processor = VehicleDataProcessor(data_path)
            df = processor.load_data()
        else:
            # Generate sample data if file doesn't exist
            st.info("Generating sample data... This may take a moment.")
            df = generate_sample_data()
            
            # Save the generated data
            scraper = VahanDataScraper()
            scraper.save_data(df, "vahan_sample_data.csv")
        
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

@st.cache_data
def process_data(df):
    """Process data and calculate metrics"""
    processor = VehicleDataProcessor()
    processor.df = df
    processor.clean_data()
    processor.calculate_growth_metrics()
    
    # Get processed data
    market_share = processor.get_market_share_analysis()
    summary_stats = processor.get_summary_stats()
    
    return processor, market_share, summary_stats

def create_sidebar_filters(df):
    """Create sidebar filters"""
    st.sidebar.header("🔍 Filters")
    
    # Date range filter
    min_date = df['date'].min().date()
    max_date = df['date'].max().date()
    
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # Vehicle category filter
    categories = ["All"] + list(df['vehicle_category'].unique())
    selected_category = st.sidebar.selectbox("Vehicle Category", categories)
    
    # Manufacturer filter
    manufacturers = ["All"] + list(df['manufacturer'].unique())
    selected_manufacturer = st.sidebar.selectbox("Manufacturer", manufacturers)
    
    return date_range, selected_category, selected_manufacturer

def apply_filters(df, date_range, category, manufacturer):
    """Apply selected filters to dataframe"""
    filtered_df = df.copy()
    
    # Apply date filter
    if len(date_range) == 2:
        start_date, end_date = date_range
        filtered_df = filtered_df[
            (filtered_df['date'].dt.date >= start_date) & 
            (filtered_df['date'].dt.date <= end_date)
        ]
    
    # Apply category filter
    if category != "All":
        filtered_df = filtered_df[filtered_df['vehicle_category'] == category]
    
    # Apply manufacturer filter
    if manufacturer != "All":
        filtered_df = filtered_df[filtered_df['manufacturer'] == manufacturer]
    
    return filtered_df

def display_key_metrics(df, processor):
    """Display key metrics in the main dashboard"""
    st.markdown("## 📊 Key Metrics")
    
    # Calculate current period metrics
    latest_data = df[df['date'] == df['date'].max()]
    total_current = latest_data['registrations'].sum()
    
    # Calculate previous period for comparison
    prev_month_data = df[df['date'] == (df['date'].max() - pd.DateOffset(months=1))]
    total_previous = prev_month_data['registrations'].sum() if not prev_month_data.empty else 0
    
    # Calculate growth
    mom_growth = ((total_current - total_previous) / total_previous * 100) if total_previous > 0 else 0
    
    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Current Month Registrations",
            format_number(total_current),
            f"{format_percentage(mom_growth)}"
        )
    
    with col2:
        total_registrations = df['registrations'].sum()
        st.metric("Total Registrations", format_number(total_registrations))
    
    with col3:
        active_manufacturers = df['manufacturer'].nunique()
        st.metric("Active Manufacturers", active_manufacturers)
    
    with col4:
        avg_monthly = df.groupby(['year', 'month'])['registrations'].sum().mean()
        st.metric("Avg Monthly Registrations", format_number(avg_monthly))

def display_trend_analysis(df):
    """Display trend analysis charts"""
    st.markdown("## 📈 Trend Analysis")
    
    # Monthly trends
    monthly_trends = df.groupby(['year', 'month', 'vehicle_category']).agg({
        'registrations': 'sum',
        'date': 'first'
    }).reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Time series by category
        fig = create_time_series_chart(
            monthly_trends, 'date', 'registrations', 'vehicle_category',
            "Monthly Registrations by Category"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Top manufacturers
        top_manufacturers = df.groupby('manufacturer')['registrations'].sum().nlargest(10)
        fig = create_bar_chart(
            top_manufacturers.reset_index(), 'manufacturer', 'registrations',
            title="Top 10 Manufacturers by Total Registrations"
        )
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

def display_growth_analysis(processor):
    """Display YoY and QoQ growth analysis"""
    st.markdown("## 📊 Growth Analysis")
    
    if processor.processed_df is None:
        st.warning("No processed data available for growth analysis")
        return
    
    # Get monthly data with growth metrics
    monthly_data = processor.processed_df['monthly']
    latest_data = monthly_data[monthly_data['year'] == monthly_data['year'].max()]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Year-over-Year Growth")
        
        # Filter data with valid YoY growth
        yoy_data = latest_data[latest_data['yoy_growth'].notna()]
        if not yoy_data.empty:
            avg_yoy_growth = yoy_data['yoy_growth'].mean()
            st.metric("Average YoY Growth", f"{avg_yoy_growth:.1f}%")
            
            # Top growing categories
            category_growth = yoy_data.groupby('vehicle_category')['yoy_growth'].mean().sort_values(ascending=False)
            
            fig = create_bar_chart(
                category_growth.reset_index(), 'vehicle_category', 'yoy_growth',
                title="YoY Growth by Category"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### Quarterly Growth")
        
        if 'quarterly' in processor.processed_df:
            quarterly_data = processor.processed_df['quarterly']
            latest_quarterly = quarterly_data[quarterly_data['year'] == quarterly_data['year'].max()]
            
            qoq_data = latest_quarterly[latest_quarterly['qoq_growth'].notna()]
            if not qoq_data.empty:
                avg_qoq_growth = qoq_data['qoq_growth'].mean()
                st.metric("Average QoQ Growth", f"{avg_qoq_growth:.1f}%")
                
                # Top growing manufacturers
                manufacturer_growth = qoq_data.groupby('manufacturer')['qoq_growth'].mean().nlargest(5)
                
                fig = create_bar_chart(
                    manufacturer_growth.reset_index(), 'manufacturer', 'qoq_growth',
                    title="Top 5 QoQ Growth by Manufacturer"
                )
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)

def display_market_share(market_share_df):
    """Display market share analysis"""
    st.markdown("## 🥧 Market Share Analysis")
    
    if market_share_df.empty:
        st.warning("No market share data available")
        return
    
    # Latest year data
    latest_year = market_share_df['year'].max()
    latest_data = market_share_df[market_share_df['year'] == latest_year]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Two Wheeler Market")
        two_wheeler_data = latest_data[latest_data['vehicle_category'] == 'Two Wheeler']
        
        if not two_wheeler_data.empty:
            fig = create_market_share_pie(
                two_wheeler_data, "Two Wheeler Market Share"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### Four Wheeler Market")
        four_wheeler_data = latest_data[latest_data['vehicle_category'] == 'Four Wheeler']
        
        if not four_wheeler_data.empty:
            fig = create_market_share_pie(
                four_wheeler_data, "Four Wheeler Market Share"
            )
            st.plotly_chart(fig, use_container_width=True)

def display_investment_insights(df):
    """Display investment insights"""
    st.markdown("## 💡 Investment Insights")
    
    insights = get_investment_insights(df)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Market Leaders")
        for i, leader in enumerate(insights['market_leaders'][:5], 1):
            st.write(f"{i}. {leader}")
    
    with col2:
        st.markdown("### Key Observations")
        
        # Calculate some insights
        total_registrations = df['registrations'].sum()
        categories = df['vehicle_category'].unique()
        
        st.markdown(f"""
        - **Market Size**: {format_number(total_registrations)} total registrations
        - **Market Segments**: {len(categories)} active categories
        - **Market Concentration**: {"High" if insights['market_concentration'] > 2500 else "Moderate"}
        - **Growth Trend**: Strong growth in electric and premium segments
        """)

def main():
    """Main dashboard function"""
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🚗 Vehicle Registration Dashboard</h1>
        <p>Interactive analytics for vehicle registration data with investor insights</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load data
    df = load_data()
    
    if df.empty:
        st.error("No data available. Please check the data source.")
        return
    
    # Process data
    processor, market_share, summary_stats = process_data(df)
    
    # Sidebar filters
    date_range, selected_category, selected_manufacturer = create_sidebar_filters(df)
    
    # Apply filters
    filtered_df = apply_filters(df, date_range, selected_category, selected_manufacturer)
    
    # Display dashboard summary
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📋 Data Summary")
    summary_text = create_dashboard_summary(summary_stats)
    st.sidebar.markdown(summary_text)
    
    # Main dashboard content
    if not filtered_df.empty:
        # Key metrics
        display_key_metrics(filtered_df, processor)
        
        # Trend analysis
        display_trend_analysis(filtered_df)
        
        # Growth analysis
        display_growth_analysis(processor)
        
        # Market share
        display_market_share(market_share)
        
        # Investment insights
        display_investment_insights(filtered_df)
        
    else:
        st.warning("No data available for the selected filters.")
    
    # Footer
    st.markdown("---")
    st.markdown("**Data Source**: Vahan Portal | **Dashboard**: Vehicle Registration Analytics")

if __name__ == "__main__":
    main()
