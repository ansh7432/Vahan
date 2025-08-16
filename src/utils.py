"""
Utility functions for the vehicle registration dashboard
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import streamlit as st

def create_metric_card(title: str, value: str, delta: str = None, delta_color: str = "normal"):
    """Create a metric card for Streamlit dashboard"""
    if delta:
        st.metric(title, value, delta, delta_color=delta_color)
    else:
        st.metric(title, value)

def format_number(num: float, suffix: str = "") -> str:
    """Format large numbers with appropriate suffixes"""
    if num >= 1_000_000:
        return f"{num/1_000_000:.1f}M{suffix}"
    elif num >= 1_000:
        return f"{num/1_000:.1f}K{suffix}"
    else:
        return f"{num:.0f}{suffix}"

def format_percentage(num: float) -> str:
    """Format percentage with proper sign and color"""
    if num > 0:
        return f"+{num:.1f}%"
    elif num < 0:
        return f"{num:.1f}%"
    else:
        return "0.0%"

def get_color_palette():
    """Get consistent color palette for visualizations"""
    return {
        'primary': '#1f77b4',
        'secondary': '#ff7f0e', 
        'success': '#2ca02c',
        'warning': '#d62728',
        'info': '#9467bd',
        'colors': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', 
                   '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
    }

def create_time_series_chart(df: pd.DataFrame, x_col: str, y_col: str, 
                           color_col: str = None, title: str = "Time Series") -> go.Figure:
    """Create an interactive time series chart"""
    colors = get_color_palette()
    
    if color_col:
        fig = px.line(df, x=x_col, y=y_col, color=color_col, 
                     title=title, color_discrete_sequence=colors['colors'])
    else:
        fig = px.line(df, x=x_col, y=y_col, title=title,
                     color_discrete_sequence=[colors['primary']])
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12),
        title_font_size=16,
        xaxis=dict(showgrid=True, gridcolor='lightgray'),
        yaxis=dict(showgrid=True, gridcolor='lightgray')
    )
    
    return fig

def create_bar_chart(df: pd.DataFrame, x_col: str, y_col: str, 
                    color_col: str = None, title: str = "Bar Chart") -> go.Figure:
    """Create an interactive bar chart"""
    colors = get_color_palette()
    
    if color_col:
        fig = px.bar(df, x=x_col, y=y_col, color=color_col,
                    title=title, color_discrete_sequence=colors['colors'])
    else:
        fig = px.bar(df, x=x_col, y=y_col, title=title,
                    color_discrete_sequence=[colors['primary']])
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12),
        title_font_size=16,
        xaxis=dict(showgrid=True, gridcolor='lightgray'),
        yaxis=dict(showgrid=True, gridcolor='lightgray')
    )
    
    return fig

def create_growth_chart(df: pd.DataFrame, title: str = "Growth Analysis") -> go.Figure:
    """Create a specialized chart for growth metrics"""
    colors = get_color_palette()
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Add registrations bar chart
    fig.add_trace(
        go.Bar(x=df.index, y=df['registrations'], name="Registrations",
               marker_color=colors['primary']),
        secondary_y=False,
    )
    
    # Add growth line chart
    if 'yoy_growth' in df.columns:
        fig.add_trace(
            go.Scatter(x=df.index, y=df['yoy_growth'], name="YoY Growth (%)",
                      line=dict(color=colors['secondary'], width=3)),
            secondary_y=True,
        )
    
    # Set layout
    fig.update_xaxes(title_text="Period")
    fig.update_yaxes(title_text="Registrations", secondary_y=False)
    fig.update_yaxes(title_text="Growth (%)", secondary_y=True)
    fig.update_layout(title_text=title)
    
    return fig

def create_market_share_pie(df: pd.DataFrame, title: str = "Market Share") -> go.Figure:
    """Create a pie chart for market share analysis"""
    colors = get_color_palette()
    
    fig = px.pie(df, values='registrations', names='manufacturer',
                title=title, color_discrete_sequence=colors['colors'])
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(
        font=dict(size=12),
        title_font_size=16
    )
    
    return fig

def create_heatmap(df: pd.DataFrame, x_col: str, y_col: str, 
                  value_col: str, title: str = "Heatmap") -> go.Figure:
    """Create a heatmap for correlation analysis"""
    pivot_df = df.pivot(index=y_col, columns=x_col, values=value_col)
    
    fig = px.imshow(pivot_df, title=title, aspect="auto",
                   color_continuous_scale="RdYlBu_r")
    
    fig.update_layout(
        font=dict(size=12),
        title_font_size=16
    )
    
    return fig

def calculate_growth_rate(current_value: float, previous_value: float) -> float:
    """Calculate growth rate between two values"""
    if previous_value == 0:
        return 0
    return ((current_value - previous_value) / previous_value) * 100

def get_trend_indicator(growth_rate: float) -> str:
    """Get trend indicator emoji based on growth rate"""
    if growth_rate > 10:
        return "📈 Strong Growth"
    elif growth_rate > 0:
        return "📊 Positive Growth"
    elif growth_rate > -10:
        return "📉 Slight Decline"
    else:
        return "⚠️ Significant Decline"

def filter_dataframe(df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
    """Apply filters to dataframe"""
    filtered_df = df.copy()
    
    for column, values in filters.items():
        if values and column in filtered_df.columns:
            if isinstance(values, list):
                filtered_df = filtered_df[filtered_df[column].isin(values)]
            else:
                filtered_df = filtered_df[filtered_df[column] == values]
    
    return filtered_df

def get_date_range_options():
    """Get predefined date range options"""
    current_date = datetime.now()
    
    return {
        "Last 3 Months": (current_date - timedelta(days=90), current_date),
        "Last 6 Months": (current_date - timedelta(days=180), current_date),
        "Last Year": (current_date - timedelta(days=365), current_date),
        "Last 2 Years": (current_date - timedelta(days=730), current_date),
        "All Time": (datetime(2020, 1, 1), current_date)
    }

def export_chart_data(fig: go.Figure, filename: str):
    """Export chart data to various formats"""
    # This would implement export functionality
    # For now, just return the figure
    return fig

def create_dashboard_summary(stats: Dict) -> str:
    """Create a summary text for the dashboard"""
    summary = f"""
    📊 **Dashboard Summary**
    
    - **Total Records**: {format_number(stats.get('total_records', 0))}
    - **Date Range**: {stats.get('date_range', {}).get('start', 'N/A')} to {stats.get('date_range', {}).get('end', 'N/A')}
    - **Vehicle Categories**: {stats.get('vehicle_categories', 0)}
    - **Manufacturers**: {stats.get('manufacturers', 0)}
    - **Total Registrations**: {format_number(stats.get('total_registrations', 0))}
    """
    
    return summary

# Investment insights helper functions
def identify_market_leaders(df: pd.DataFrame) -> List[str]:
    """Identify market leaders based on registration volumes"""
    market_leaders = df.groupby('manufacturer')['registrations'].sum().nlargest(5).index.tolist()
    return market_leaders

def find_fastest_growing_segments(df: pd.DataFrame) -> Dict:
    """Find fastest growing vehicle segments"""
    if 'yoy_growth' not in df.columns:
        return {}
    
    growth_by_category = df.groupby('vehicle_category')['yoy_growth'].mean().sort_values(ascending=False)
    growth_by_manufacturer = df.groupby('manufacturer')['yoy_growth'].mean().sort_values(ascending=False)
    
    return {
        'categories': growth_by_category.head(3).to_dict(),
        'manufacturers': growth_by_manufacturer.head(5).to_dict()
    }

def calculate_market_concentration(df: pd.DataFrame) -> float:
    """Calculate market concentration using Herfindahl-Hirschman Index"""
    market_shares = df.groupby('manufacturer')['registrations'].sum()
    total_registrations = market_shares.sum()
    
    if total_registrations == 0:
        return 0
    
    market_share_percentages = (market_shares / total_registrations) * 100
    hhi = (market_share_percentages ** 2).sum()
    
    return hhi

def get_investment_insights(df: pd.DataFrame) -> Dict:
    """Generate investment insights from the data"""
    insights = {
        'market_leaders': identify_market_leaders(df),
        'fastest_growing': find_fastest_growing_segments(df),
        'market_concentration': calculate_market_concentration(df),
        'emerging_trends': []  # Would be populated with more complex analysis
    }
    
    return insights
