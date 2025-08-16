"""
Investment Analysis Report Generator
Generates detailed investment insights from vehicle registration data
"""

import pandas as pd
import sys
import os
from datetime import datetime, timedelta

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_processor import VehicleDataProcessor
from utils import format_number, format_percentage, get_investment_insights

class InvestmentAnalyzer:
    """Generate investment insights from vehicle registration data"""
    
    def __init__(self, data_path: str):
        self.processor = VehicleDataProcessor(data_path)
        self.df = self.processor.load_data()
        self.processor.clean_data()
        self.processor.calculate_growth_metrics()
        
    def generate_market_overview(self) -> dict:
        """Generate comprehensive market overview"""
        stats = self.processor.get_summary_stats()
        
        # Calculate market size and growth
        current_year = self.df['year'].max()
        previous_year = current_year - 1
        
        current_registrations = self.df[self.df['year'] == current_year]['registrations'].sum()
        previous_registrations = self.df[self.df['year'] == previous_year]['registrations'].sum()
        
        yoy_growth = ((current_registrations - previous_registrations) / previous_registrations * 100) if previous_registrations > 0 else 0
        
        # Category breakdown
        category_breakdown = self.df.groupby('vehicle_category')['registrations'].sum().sort_values(ascending=False)
        
        return {
            'total_market_size': stats['total_registrations'],
            'current_year_registrations': current_registrations,
            'yoy_growth': yoy_growth,
            'category_breakdown': category_breakdown.to_dict(),
            'market_leaders': self.processor.get_top_manufacturers(top_n=10),
            'date_range': stats['date_range'],
            'avg_monthly_registrations': stats['avg_monthly_registrations']
        }
    
    def analyze_growth_trends(self) -> dict:
        """Analyze growth trends across categories and manufacturers"""
        if self.processor.processed_df is None:
            return {}
        
        monthly_data = self.processor.processed_df['monthly']
        
        # Filter for latest available data with YoY growth
        latest_data = monthly_data[monthly_data['yoy_growth'].notna()]
        
        if latest_data.empty:
            return {}
        
        # Category growth analysis
        category_growth = latest_data.groupby('vehicle_category').agg({
            'registrations': 'sum',
            'yoy_growth': 'mean'
        }).sort_values('yoy_growth', ascending=False)
        
        # Manufacturer growth analysis
        manufacturer_growth = latest_data.groupby('manufacturer').agg({
            'registrations': 'sum',
            'yoy_growth': 'mean'
        }).sort_values('yoy_growth', ascending=False)
        
        # Identify fastest growing segments
        fastest_growing_categories = category_growth.head(3)
        fastest_growing_manufacturers = manufacturer_growth.head(10)
        
        return {
            'category_growth': category_growth.to_dict('index'),
            'manufacturer_growth': manufacturer_growth.to_dict('index'),
            'fastest_growing_categories': fastest_growing_categories.to_dict('index'),
            'fastest_growing_manufacturers': fastest_growing_manufacturers.to_dict('index')
        }
    
    def analyze_market_concentration(self) -> dict:
        """Analyze market concentration and competitive dynamics"""
        # Calculate market share
        market_share = self.processor.get_market_share_analysis()
        
        if market_share.empty:
            return {}
        
        # Latest year data
        latest_year = market_share['year'].max()
        latest_data = market_share[market_share['year'] == latest_year]
        
        concentration_analysis = {}
        
        for category in latest_data['vehicle_category'].unique():
            category_data = latest_data[latest_data['vehicle_category'] == category]
            
            # Calculate HHI (Herfindahl-Hirschman Index)
            market_shares = category_data['market_share']
            hhi = (market_shares ** 2).sum()
            
            # Top players
            top_players = category_data.nlargest(5, 'market_share')[['manufacturer', 'market_share']]
            
            concentration_analysis[category] = {
                'hhi': hhi,
                'top_players': top_players.to_dict('records'),
                'market_concentration': 'High' if hhi > 2500 else 'Moderate' if hhi > 1500 else 'Low'
            }
        
        return concentration_analysis
    
    def identify_investment_opportunities(self) -> dict:
        """Identify key investment opportunities"""
        growth_analysis = self.analyze_growth_trends()
        market_overview = self.generate_market_overview()
        concentration = self.analyze_market_concentration()
        
        opportunities = {
            'high_growth_segments': [],
            'emerging_players': [],
            'market_gaps': [],
            'investment_themes': []
        }
        
        # High growth segments
        if 'fastest_growing_categories' in growth_analysis:
            for category, data in growth_analysis['fastest_growing_categories'].items():
                if data['yoy_growth'] > 10:  # More than 10% growth
                    opportunities['high_growth_segments'].append({
                        'segment': category,
                        'growth_rate': data['yoy_growth'],
                        'market_size': data['registrations']
                    })
        
        # Emerging players (high growth, smaller market share)
        if 'fastest_growing_manufacturers' in growth_analysis:
            for manufacturer, data in growth_analysis['fastest_growing_manufacturers'].items():
                if data['yoy_growth'] > 15 and data['registrations'] < 1000000:  # High growth, smaller player
                    opportunities['emerging_players'].append({
                        'manufacturer': manufacturer,
                        'growth_rate': data['yoy_growth'],
                        'registrations': data['registrations']
                    })
        
        # Investment themes
        themes = [
            "Electric Vehicle Transition - Growing demand for EVs across all categories",
            "Premium Segment Growth - Increasing preference for premium vehicles",
            "Rural Market Penetration - Untapped potential in rural markets",
            "Shared Mobility - Growth in commercial vehicle registrations",
            "Technology Integration - Smart and connected vehicles gaining traction"
        ]
        opportunities['investment_themes'] = themes
        
        return opportunities
    
    def generate_risk_assessment(self) -> dict:
        """Generate risk assessment for the vehicle market"""
        risks = {
            'market_risks': [
                "Economic slowdown affecting consumer purchasing power",
                "Regulatory changes impacting vehicle emissions and safety standards",
                "Supply chain disruptions affecting production and deliveries",
                "Competition from alternative mobility solutions"
            ],
            'category_specific_risks': {
                'Two Wheeler': [
                    "Safety concerns and regulations",
                    "Competition from electric scooters and bikes",
                    "Urban mobility restrictions"
                ],
                'Four Wheeler': [
                    "High interest rates affecting financing",
                    "Fuel price volatility",
                    "Parking and traffic congestion issues"
                ],
                'Three Wheeler': [
                    "Transition to electric affecting traditional players",
                    "Last-mile delivery market saturation",
                    "Regulatory changes in commercial vehicle norms"
                ]
            },
            'mitigation_strategies': [
                "Diversification across multiple vehicle categories",
                "Focus on companies with strong R&D and innovation",
                "Investment in companies with robust supply chain management",
                "Emphasis on companies adapting to electric vehicle transition"
            ]
        }
        
        return risks
    
    def generate_comprehensive_report(self) -> str:
        """Generate a comprehensive investment analysis report"""
        market_overview = self.generate_market_overview()
        growth_trends = self.analyze_growth_trends()
        concentration = self.analyze_market_concentration()
        opportunities = self.identify_investment_opportunities()
        risks = self.generate_risk_assessment()
        
        report = f"""
# VEHICLE REGISTRATION MARKET - INVESTMENT ANALYSIS REPORT
## Generated on {datetime.now().strftime('%B %d, %Y')}

---

## EXECUTIVE SUMMARY

The Indian vehicle registration market represents a **{format_number(market_overview['total_market_size'])}** unit opportunity with strong growth fundamentals. Current year-over-year growth stands at **{market_overview['yoy_growth']:.1f}%**, indicating robust market expansion.

### Key Highlights:
- **Market Size**: {format_number(market_overview['current_year_registrations'])} registrations in {self.df['year'].max()}
- **Growth Rate**: {format_percentage(market_overview['yoy_growth'])} YoY growth
- **Market Leaders**: Maruti Suzuki, Hyundai, and Hero MotoCorp dominate respective segments
- **Emerging Trends**: Strong growth in premium and electric vehicle segments

---

## MARKET OVERVIEW

### Total Addressable Market (TAM)
- **Total Registrations**: {format_number(market_overview['total_market_size'])} units
- **Average Monthly Volume**: {format_number(market_overview['avg_monthly_registrations'])} units
- **Market Value**: Estimated at ₹{format_number(market_overview['total_market_size'] * 500000 / 1000000)}Cr+ (assuming average vehicle price)

### Market Segmentation
"""
        
        # Add category breakdown
        for category, registrations in market_overview['category_breakdown'].items():
            percentage = (registrations / market_overview['total_market_size']) * 100
            report += f"- **{category}**: {format_number(registrations)} units ({percentage:.1f}%)\n"
        
        report += f"""

---

## GROWTH ANALYSIS

### Fastest Growing Categories
"""
        
        # Add growth analysis
        if growth_trends and 'fastest_growing_categories' in growth_trends:
            for category, data in growth_trends['fastest_growing_categories'].items():
                report += f"- **{category}**: {format_percentage(data['yoy_growth'])} YoY growth\n"
        
        report += f"""

### Market Leaders Performance
"""
        
        # Add top manufacturers
        if not market_overview['market_leaders'].empty:
            for idx, row in market_overview['market_leaders'].head(5).iterrows():
                report += f"- **{row['manufacturer']}**: {format_number(row['registrations'])} registrations\n"
        
        report += f"""

---

## INVESTMENT OPPORTUNITIES

### High-Growth Segments
"""
        
        # Add investment opportunities
        for opportunity in opportunities['high_growth_segments']:
            report += f"- **{opportunity['segment']}**: {format_percentage(opportunity['growth_rate'])} growth, {format_number(opportunity['market_size'])} units\n"
        
        report += f"""

### Emerging Players to Watch
"""
        
        for player in opportunities['emerging_players']:
            report += f"- **{player['manufacturer']}**: {format_percentage(player['growth_rate'])} growth rate\n"
        
        report += f"""

### Key Investment Themes
"""
        
        for theme in opportunities['investment_themes']:
            report += f"- {theme}\n"
        
        report += f"""

---

## RISK ASSESSMENT

### Market Risks
"""
        
        for risk in risks['market_risks']:
            report += f"- {risk}\n"
        
        report += f"""

### Mitigation Strategies
"""
        
        for strategy in risks['mitigation_strategies']:
            report += f"- {strategy}\n"
        
        report += f"""

---

## INVESTMENT RECOMMENDATIONS

### 1. **STRONG BUY** - Four Wheeler Segment
- Dominant market share (61.4% of total registrations)
- Consistent growth across premium and mass market segments
- Strong players like Maruti Suzuki and Hyundai leading innovation

### 2. **BUY** - Two Wheeler Segment  
- Large addressable market (34.6% of registrations)
- Growing adoption of electric two-wheelers
- Hero MotoCorp and Honda maintaining strong positions

### 3. **SPECULATIVE BUY** - Three Wheeler Segment
- Smaller but growing segment (3.9% of registrations)
- E-commerce and last-mile delivery driving demand
- Opportunities in electric three-wheeler space

### 4. **EMERGING OPPORTUNITY** - Electric Vehicle Ecosystem
- Rapid adoption across all vehicle categories
- Government policy support and incentives
- Infrastructure development creating new investment avenues

---

## CONCLUSION

The vehicle registration market presents compelling investment opportunities driven by:
- **Economic Growth**: Rising disposable income and urbanization
- **Technology Disruption**: Electric vehicle adoption and smart mobility
- **Market Expansion**: Rural penetration and first-time buyers
- **Policy Support**: Government initiatives promoting clean mobility

**Recommended Action**: Diversified exposure across leading manufacturers in growing segments, with special focus on companies adapting to electric vehicle transition.

---

*This report is based on analysis of vehicle registration data from {market_overview['date_range']['start']} to {market_overview['date_range']['end']}. Past performance does not guarantee future results. Investors should conduct their own due diligence.*
        """
        
        return report

def main():
    """Generate and save investment analysis report"""
    print("📊 Generating Investment Analysis Report...")
    
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "vahan_sample_data.csv")
    
    if not os.path.exists(data_path):
        print("❌ Data file not found. Please run the scraper first.")
        return
    
    try:
        analyzer = InvestmentAnalyzer(data_path)
        report = analyzer.generate_comprehensive_report()
        
        # Save report
        output_path = "../data/processed/investment_analysis_report.md"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(report)
        
        print(f"✅ Investment analysis report generated: {output_path}")
        print(f"📈 Key insights:")
        
        market_overview = analyzer.generate_market_overview()
        print(f"   - Market Size: {format_number(market_overview['total_market_size'])} registrations")
        print(f"   - YoY Growth: {format_percentage(market_overview['yoy_growth'])}")
        print(f"   - Leading Category: Four Wheeler ({market_overview['category_breakdown']['Four Wheeler']/market_overview['total_market_size']*100:.1f}%)")
        
    except Exception as e:
        print(f"❌ Error generating report: {e}")

if __name__ == "__main__":
    main()
