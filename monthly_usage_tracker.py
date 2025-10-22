#!/usr/bin/env python3
"""
Octopus Energy Monthly Usage Tracker
Shows monthly energy consumption trends since switching to Octopus
"""

import requests
import json
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import Dict, List
import os
import base64
import calendar

# Try to load .env file if it exists
try:
    from load_env import load_env_file
    load_env_file()
except ImportError:
    pass  # load_env.py not available, continue without it

class OctopusEnergyAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.octopus.energy"
        
    def get_consumption_data(self, mpan: str, serial_number: str, 
                           period_from: str, period_to: str) -> List[Dict]:
        """Fetch electricity consumption data for a given period"""
        url = f"{self.base_url}/v1/electricity-meter-points/{mpan}/meters/{serial_number}/consumption/"
        
        params = {
            'period_from': period_from,
            'period_to': period_to,
            'page_size': 25000
        }
        
        # Encode API key for basic auth
        auth_string = f"{self.api_key}:"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_auth}'
        }
        
        all_results = []
        
        while url:
            response = requests.get(url, params=params, headers=headers)
            
            if response.status_code != 200:
                raise Exception(f"API request failed: {response.status_code} - {response.text}")
            
            data = response.json()
            all_results.extend(data['results'])
            
            url = data.get('next')
            params = {}
            
        return all_results

class MonthlyUsageAnalyzer:
    def __init__(self, api: OctopusEnergyAPI):
        self.api = api
        
    def get_monthly_usage(self, mpan: str, serial_number: str, start_date: str):
        """Get monthly usage breakdown since start date"""
        
        start = datetime.fromisoformat(start_date)
        now = datetime.now()
        
        print(f"Fetching usage data from {start.date()} to {now.date()}...")
        
        # Get all data since Octopus start
        data = self.api.get_consumption_data(
            mpan, serial_number,
            start.isoformat() + 'Z',
            now.isoformat() + 'Z'
        )
        
        if not data:
            print("No consumption data found!")
            return None
            
        print(f"Retrieved {len(data)} consumption readings")
        
        # Convert to DataFrame
        df = pd.DataFrame(data)
        df['interval_start'] = pd.to_datetime(df['interval_start'], utc=True)
        df['consumption'] = pd.to_numeric(df['consumption'])
        
        # Extract date components
        df['date'] = df['interval_start'].dt.date
        df['year'] = df['interval_start'].dt.year
        df['month'] = df['interval_start'].dt.month
        df['year_month'] = df['interval_start'].dt.to_period('M')
        
        return df
    
    def analyze_monthly_trends(self, df: pd.DataFrame):
        """Analyze monthly consumption trends"""
        
        # Group by month-year
        monthly_stats = df.groupby('year_month').agg({
            'consumption': ['sum', 'count'],
            'date': ['min', 'max']
        }).round(2)
        
        # Flatten column names
        monthly_stats.columns = ['total_kwh', 'readings_count', 'period_start', 'period_end']
        monthly_stats = monthly_stats.reset_index()
        
        # Calculate days in each period for daily averages
        monthly_stats['days'] = (
            pd.to_datetime(monthly_stats['period_end']) - 
            pd.to_datetime(monthly_stats['period_start'])
        ).dt.days + 1
        
        monthly_stats['avg_daily_kwh'] = (
            monthly_stats['total_kwh'] / monthly_stats['days']
        ).round(2)
        
        # Add month names for readability
        monthly_stats['month_name'] = monthly_stats['year_month'].apply(
            lambda x: f"{calendar.month_name[x.month]} {x.year}"
        )
        
        return monthly_stats
    
    def create_monthly_chart(self, monthly_stats: pd.DataFrame):
        """Create visualizations of monthly usage with year overlays"""
        
        # Prepare data for year overlay
        monthly_stats['year'] = monthly_stats['year_month'].apply(lambda x: x.year)
        monthly_stats['month'] = monthly_stats['year_month'].apply(lambda x: x.month)
        
        # Create pivot tables
        total_pivot = monthly_stats.pivot(index='month', columns='year', values='total_kwh').fillna(0)
        daily_pivot = monthly_stats.pivot(index='month', columns='year', values='avg_daily_kwh').fillna(0)
        
        # Set up the plotting style
        plt.style.use('default')
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # Define colors for each year
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
        markers = ['o', 's', '^', 'D', 'v']
        
        years = sorted(total_pivot.columns)
        month_names = [calendar.month_name[i][:3] for i in range(1, 13)]
        
        # 1. Monthly total consumption by year
        for i, year in enumerate(years):
            year_data = total_pivot[year]
            months_with_data = year_data[year_data > 0]
            
            if not months_with_data.empty:
                ax1.plot(months_with_data.index, months_with_data.values,
                        marker=markers[i % len(markers)], 
                        color=colors[i % len(colors)],
                        linewidth=2.5, 
                        markersize=8,
                        label=f'{year}',
                        alpha=0.8)
        
        ax1.set_title('Monthly Total Consumption by Year', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Total kWh')
        ax1.set_xticks(range(1, 13))
        ax1.set_xticklabels(month_names)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # 2. Daily average consumption by year
        for i, year in enumerate(years):
            year_data = daily_pivot[year]
            months_with_data = year_data[year_data > 0]
            
            if not months_with_data.empty:
                ax2.plot(months_with_data.index, months_with_data.values,
                        marker=markers[i % len(markers)], 
                        color=colors[i % len(colors)],
                        linewidth=2.5, 
                        markersize=8,
                        label=f'{year}',
                        alpha=0.8)
        
        ax2.set_title('Average Daily Consumption by Year', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Average kWh/day')
        ax2.set_xticks(range(1, 13))
        ax2.set_xticklabels(month_names)
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        
        # 3. Seasonal comparison by year
        seasonal_data = {}
        for year in years:
            year_monthly = monthly_stats[monthly_stats['year'] == year]
            if not year_monthly.empty:
                year_monthly['season'] = year_monthly['year_month'].apply(self._get_season)
                seasonal_avg = year_monthly.groupby('season')['avg_daily_kwh'].mean()
                seasonal_data[year] = seasonal_avg
        
        if seasonal_data:
            seasons = ['Winter', 'Spring', 'Summer', 'Autumn']
            x_pos = np.arange(len(seasons))
            width = 0.25
            
            for i, year in enumerate(years):
                if year in seasonal_data:
                    values = [seasonal_data[year].get(season, 0) for season in seasons]
                    ax3.bar(x_pos + i * width, values, width, 
                           label=f'{year}', 
                           color=colors[i % len(colors)],
                           alpha=0.8)
            
            ax3.set_title('Seasonal Average Daily Usage by Year', fontsize=14, fontweight='bold')
            ax3.set_ylabel('Average kWh/day')
            ax3.set_xticks(x_pos + width)
            ax3.set_xticklabels(seasons)
            ax3.grid(True, alpha=0.3)
            ax3.legend()
        else:
            ax3.text(0.5, 0.5, 'Insufficient data\nfor seasonal analysis', 
                    ha='center', va='center', transform=ax3.transAxes, fontsize=12)
            ax3.set_title('Seasonal Analysis', fontsize=14, fontweight='bold')
        
        # 4. Year-over-year monthly comparison (heatmap style)
        if len(years) > 1:
            # Create a comparison matrix
            comparison_data = total_pivot.T  # Transpose so years are rows, months are columns
            
            im = ax4.imshow(comparison_data.values, cmap='YlOrRd', aspect='auto')
            
            # Set ticks and labels
            ax4.set_xticks(range(12))
            ax4.set_xticklabels(month_names)
            ax4.set_yticks(range(len(years)))
            ax4.set_yticklabels(years)
            
            # Add text annotations
            for i in range(len(years)):
                for j in range(12):
                    value = comparison_data.iloc[i, j]
                    if value > 0:
                        text = ax4.text(j, i, f'{value:.0f}',
                                       ha="center", va="center", 
                                       color="white" if value > comparison_data.values.max()/2 else "black",
                                       fontsize=8)
            
            ax4.set_title('Monthly Consumption Heatmap (kWh)', fontsize=14, fontweight='bold')
            
            # Add colorbar
            cbar = plt.colorbar(im, ax=ax4)
            cbar.set_label('kWh', rotation=270, labelpad=15)
        else:
            ax4.text(0.5, 0.5, 'Need multiple years\nfor comparison', 
                    ha='center', va='center', transform=ax4.transAxes, fontsize=12)
            ax4.set_title('Year Comparison', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('monthly_usage_analysis_overlay.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Year overlay charts saved as 'monthly_usage_analysis_overlay.png'")
    
    def create_daily_consumption_chart(self, df: pd.DataFrame):
        """Create a chart showing daily consumption with year-over-year comparisons"""
        
        # Group by date to get daily totals
        daily_data = df.groupby(['date', 'year']).agg({
            'consumption': 'sum'
        }).reset_index()
        
        # Convert date to datetime and extract day of year
        daily_data['datetime'] = pd.to_datetime(daily_data['date'])
        daily_data['day_of_year'] = daily_data['datetime'].dt.dayofyear
        daily_data['month_day'] = daily_data['datetime'].dt.strftime('%m-%d')
        
        # Create pivot table to align same days across years
        pivot_data = daily_data.pivot(index='day_of_year', columns='year', values='consumption')
        
        # Create the chart
        plt.figure(figsize=(15, 10))
        
        # Define colors for each year
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
        
        years = sorted(pivot_data.columns)
        
        # Plot each year's data
        for i, year in enumerate(years):
            year_data = pivot_data[year].dropna()
            
            # Plot daily consumption as dots
            plt.scatter(year_data.index, year_data.values, 
                       color=colors[i % len(colors)], 
                       alpha=0.7, 
                       s=15,
                       zorder=2,
                       label=f'{year} Daily')
            
            # Calculate and plot rolling average (14-day window)
            if len(year_data) >= 14:
                rolling_avg = year_data.rolling(window=14, center=True).mean()
                rolling_avg = rolling_avg.dropna()
                
                plt.plot(rolling_avg.index, rolling_avg.values,
                        color=colors[i % len(colors)],
                        linewidth=3,
                        alpha=0.9,
                        zorder=3,
                        label=f'{year} 14-day avg')
        
        # Connect same days across different years with faint lines
        for day_of_year in range(1, 366):
            if day_of_year in pivot_data.index:
                day_values = pivot_data.loc[day_of_year].dropna()
                if len(day_values) > 1:  # Only connect if we have data for multiple years
                    year_positions = [year for year in day_values.index]
                    consumption_values = day_values.values
                    
                    # Create vertical lines connecting same days across years
                    for j in range(len(consumption_values)):
                        plt.plot([day_of_year, day_of_year], 
                               [min(consumption_values), max(consumption_values)],
                               color='gray', 
                               linewidth=0.3, 
                               alpha=0.2,
                               zorder=1)
        
        plt.title('Daily Energy Consumption with Year-over-Year Comparison', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Day of Year', fontsize=12)
        plt.ylabel('Daily Consumption (kWh)', fontsize=12)
        
        # Set x-axis to show months
        month_starts = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        plt.xticks(month_starts, month_names)
        plt.xlim(1, 365)
        
        # Add grid
        plt.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
        
        # Add legend
        plt.legend(loc='upper right', frameon=True, fancybox=True, shadow=True)
        
        plt.tight_layout()
        plt.savefig('daily_consumption_year_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Daily consumption year comparison chart saved as 'daily_consumption_year_comparison.png'")
    
    def _get_season(self, period):
        """Helper to determine season from period"""
        month = period.month
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:
            return 'Autumn'
    
    def create_yearly_table(self, monthly_stats: pd.DataFrame):
        """Create a year-by-month table of consumption"""
        
        # Extract year and month from the data
        monthly_stats['year'] = monthly_stats['year_month'].apply(lambda x: x.year)
        monthly_stats['month'] = monthly_stats['year_month'].apply(lambda x: x.month)
        
        # Create pivot table
        pivot_table = monthly_stats.pivot(index='month', columns='year', values='total_kwh')
        
        # Fill missing values with 0 and round to 1 decimal place
        pivot_table = pivot_table.fillna(0).round(1)
        
        # Create month names for the index
        month_names = [calendar.month_name[i] for i in range(1, 13)]
        
        print("\n" + "="*60)
        print("MONTHLY SUMS (kWh) BY YEAR")
        print("="*60)
        
        # Print header
        years = sorted(pivot_table.columns)
        header = f"{'Month':<12}"
        for year in years:
            header += f"{year:>10}"
        print(header)
        print("-" * len(header))
        
        # Print data for each month
        yearly_data = {}
        for month_num in range(1, 13):
            month_name = calendar.month_name[month_num]
            row = f"{month_name:<12}"
            month_data = {}
            
            for year in years:
                value = pivot_table.loc[month_num, year] if month_num in pivot_table.index else 0
                if value > 0:
                    row += f"{value:>10.1f}"
                    month_data[str(year)] = value
                else:
                    row += f"{'':>10}"
                    month_data[str(year)] = None
            
            print(row)
            yearly_data[month_name] = month_data
        
        # Print yearly totals
        print("-" * len(header))
        totals_row = f"{'TOTAL':<12}"
        yearly_totals = {}
        for year in years:
            if year in pivot_table.columns:
                total = pivot_table[year].sum()
                totals_row += f"{total:>10.1f}"
                yearly_totals[str(year)] = total
            else:
                totals_row += f"{'':>10}"
                yearly_totals[str(year)] = 0
        print(totals_row)
        
        return {
            'monthly_by_year': yearly_data,
            'yearly_totals': yearly_totals,
            'pivot_table': pivot_table.to_dict()
        }

    def generate_monthly_report(self, monthly_stats: pd.DataFrame):
        """Generate detailed monthly report"""
        
        print("\n" + "="*60)
        print("MONTHLY ENERGY USAGE REPORT")
        print("="*60)
        
        total_months = len(monthly_stats)
        total_consumption = monthly_stats['total_kwh'].sum()
        avg_monthly = monthly_stats['total_kwh'].mean()
        avg_daily_overall = monthly_stats['avg_daily_kwh'].mean()
        
        print(f"\nOVERALL SUMMARY:")
        print(f"  Period: {total_months} months since switching to Octopus")
        print(f"  Total consumption: {total_consumption:.1f} kWh")
        print(f"  Average monthly usage: {avg_monthly:.1f} kWh")
        print(f"  Average daily usage: {avg_daily_overall:.1f} kWh/day")
        
        # Find highest and lowest months
        highest_month = monthly_stats.loc[monthly_stats['total_kwh'].idxmax()]
        lowest_month = monthly_stats.loc[monthly_stats['total_kwh'].idxmin()]
        
        print(f"\nHIGHEST USAGE:")
        print(f"  {highest_month['month_name']}: {highest_month['total_kwh']:.1f} kWh")
        print(f"  ({highest_month['avg_daily_kwh']:.1f} kWh/day average)")
        
        print(f"\nLOWEST USAGE:")
        print(f"  {lowest_month['month_name']}: {lowest_month['total_kwh']:.1f} kWh")
        print(f"  ({lowest_month['avg_daily_kwh']:.1f} kWh/day average)")
        
        # Recent trends (last 3 months vs previous 3 months if available)
        if len(monthly_stats) >= 6:
            recent_3 = monthly_stats.tail(3)['avg_daily_kwh'].mean()
            previous_3 = monthly_stats.iloc[-6:-3]['avg_daily_kwh'].mean()
            change = ((recent_3 - previous_3) / previous_3) * 100
            
            print(f"\nRECENT TREND (last 3 months vs previous 3):")
            print(f"  Recent average: {recent_3:.1f} kWh/day")
            print(f"  Previous average: {previous_3:.1f} kWh/day")
            print(f"  Change: {change:+.1f}%")
        
        print(f"\nMONTHLY BREAKDOWN:")
        print("-" * 60)
        for _, row in monthly_stats.iterrows():
            print(f"{row['month_name']:<15} {row['total_kwh']:>8.1f} kWh  "
                  f"({row['avg_daily_kwh']:>5.1f} kWh/day)")
        
        return {
            'total_months': total_months,
            'total_consumption': total_consumption,
            'average_monthly': avg_monthly,
            'average_daily': avg_daily_overall,
            'highest_month': highest_month.to_dict(),
            'lowest_month': lowest_month.to_dict(),
            'monthly_data': monthly_stats.to_dict('records')
        }

def main():
    """Main function"""
    
    # Load configuration from file or environment variables
    config = {}
    config_file = 'octopus_config.json'
    
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load config file {config_file}: {e}")
    
    # Override with environment variables if set (more secure)
    api_key = os.getenv('OCTOPUS_API_KEY', config.get('api_key', ''))
    mpan = os.getenv('OCTOPUS_MPAN', config.get('mpan', ''))
    serial_number = os.getenv('OCTOPUS_SERIAL', config.get('serial_number', ''))
    start_date = os.getenv('OCTOPUS_START_DATE', config.get('octopus_start_date', ''))
    
    if not all([api_key, mpan, serial_number, start_date]):
        print("Missing configuration! Please provide via:")
        print("1. octopus_config.json file (copy from octopus_config.sample.json)")
        print("2. Environment variables: OCTOPUS_API_KEY, OCTOPUS_MPAN, OCTOPUS_SERIAL, OCTOPUS_START_DATE")
        print("3. Run setup: python setup_octopus_analysis.py")
        return
    
    try:
        # Initialize API and analyzer
        api = OctopusEnergyAPI(api_key)
        analyzer = MonthlyUsageAnalyzer(api)
        
        # Get monthly usage data
        df = analyzer.get_monthly_usage(mpan, serial_number, start_date)
        
        if df is None or df.empty:
            print("No data available for analysis")
            return
        
        # Analyze monthly trends
        monthly_stats = analyzer.analyze_monthly_trends(df)
        
        # Create yearly comparison table
        yearly_table_data = analyzer.create_yearly_table(monthly_stats)
        
        # Generate report
        report_data = analyzer.generate_monthly_report(monthly_stats)
        
        # Create visualizations
        print(f"\nGenerating monthly usage charts...")
        
        analyzer.create_monthly_chart(monthly_stats)
        
        print(f"\nGenerating daily consumption chart with year-over-year comparison...")
        analyzer.create_daily_consumption_chart(df)
        
        # Combine all report data
        full_report = {
            **report_data,
            'yearly_table': yearly_table_data
        }
        
        # Save detailed report
        with open('monthly_usage_report.json', 'w') as f:
            json.dump(full_report, f, indent=2, default=str)
        print("Detailed report saved as 'monthly_usage_report.json'")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()