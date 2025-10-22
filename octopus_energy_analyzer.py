#!/usr/bin/env python3
"""
Octopus Energy Usage Analyzer
Connects to Octopus Energy API to fetch and analyze energy consumption data
"""

import requests
import json
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt
from typing import Optional, Dict, List
import os
import base64
from dataclasses import dataclass

# Try to load .env file if it exists
try:
    from load_env import load_env_file
    load_env_file()
except ImportError:
    pass  # load_env.py not available, continue without it

@dataclass
class MeterInfo:
    mpan: str
    serial_number: str
    
class OctopusEnergyAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.octopus.energy"
        
    def get_consumption_data(self, mpan: str, serial_number: str, 
                           period_from: str, period_to: str) -> List[Dict]:
        """
        Fetch electricity consumption data for a given period
        
        Args:
            mpan: Meter Point Administration Number
            serial_number: Electricity meter serial number
            period_from: Start date in ISO format (YYYY-MM-DDTHH:MM:SSZ)
            period_to: End date in ISO format (YYYY-MM-DDTHH:MM:SSZ)
        """
        url = f"{self.base_url}/v1/electricity-meter-points/{mpan}/meters/{serial_number}/consumption/"
        
        params = {
            'period_from': period_from,
            'period_to': period_to,
            'page_size': 25000  # Max page size
        }
        
        # Encode API key for basic auth (username is API key, password is empty)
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
            params = {}  # Clear params for subsequent requests as they're in the URL
            
        return all_results
    
    def get_account_info(self) -> Dict:
        """Get account information including meter details"""
        url = f"{self.base_url}/v1/accounts/"
        
        # Encode API key for basic auth (username is API key, password is empty)
        auth_string = f"{self.api_key}:"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_auth}'
        }
        
        response = requests.get(url, headers=headers)
        
        if response.status_code != 200:
            raise Exception(f"Failed to get account info: {response.status_code} - {response.text}")
            
        return response.json()

class EnergyUsageAnalyzer:
    def __init__(self, api: OctopusEnergyAPI):
        self.api = api
        
    def analyze_usage_comparison(self, meter_info: MeterInfo, 
                               octopus_start_date: str) -> Dict:
        """
        Compare energy usage before and after switching to Octopus
        
        Args:
            meter_info: Meter information
            octopus_start_date: Date when switched to Octopus (YYYY-MM-DD)
        """
        # Convert to datetime
        switch_date = datetime.fromisoformat(octopus_start_date)
        now = datetime.now()
        
        # Calculate periods
        # Before Octopus: same duration before switch date
        days_since_switch = (now - switch_date).days
        before_start = switch_date - timedelta(days=days_since_switch)
        
        print(f"Analyzing usage comparison:")
        print(f"Before Octopus: {before_start.date()} to {switch_date.date()}")
        print(f"After Octopus: {switch_date.date()} to {now.date()}")
        
        # Fetch data for both periods
        before_data = self.api.get_consumption_data(
            meter_info.mpan, 
            meter_info.serial_number,
            before_start.isoformat() + 'Z',
            switch_date.isoformat() + 'Z'
        )
        
        after_data = self.api.get_consumption_data(
            meter_info.mpan,
            meter_info.serial_number, 
            switch_date.isoformat() + 'Z',
            now.isoformat() + 'Z'
        )
        
        # Convert to DataFrames for analysis
        before_df = pd.DataFrame(before_data)
        after_df = pd.DataFrame(after_data)
        
        print(f"Found {len(before_data)} readings before Octopus")
        print(f"Found {len(after_data)} readings after Octopus")
        
        # Debug: show sample data structure
        if after_data:
            print("Sample after data:", after_data[0] if after_data else "No data")
        if before_data:
            print("Sample before data:", before_data[0] if before_data else "No data")
        
        if not before_df.empty and 'interval_start' in before_df.columns:
            before_df['interval_start'] = pd.to_datetime(before_df['interval_start'], utc=True)
            before_df['date'] = before_df['interval_start'].dt.date
            
        if not after_df.empty and 'interval_start' in after_df.columns:
            after_df['interval_start'] = pd.to_datetime(after_df['interval_start'], utc=True)
            after_df['date'] = after_df['interval_start'].dt.date
        
        return self._generate_comparison_report(before_df, after_df, switch_date)
    
    def _generate_comparison_report(self, before_df: pd.DataFrame, 
                                  after_df: pd.DataFrame, 
                                  switch_date: datetime) -> Dict:
        """Generate detailed comparison report"""
        
        report = {
            'switch_date': switch_date.date(),
            'before_period': {},
            'after_period': {},
            'comparison': {}
        }
        
        # Before Octopus analysis
        if not before_df.empty:
            before_total = before_df['consumption'].sum()
            before_days = len(before_df['date'].unique())
            before_avg_daily = before_total / before_days if before_days > 0 else 0
            
            report['before_period'] = {
                'total_consumption_kwh': round(before_total, 2),
                'days': before_days,
                'average_daily_kwh': round(before_avg_daily, 2),
                'readings_count': len(before_df)
            }
        
        # After Octopus analysis  
        if not after_df.empty:
            after_total = after_df['consumption'].sum()
            after_days = len(after_df['date'].unique())
            after_avg_daily = after_total / after_days if after_days > 0 else 0
            
            report['after_period'] = {
                'total_consumption_kwh': round(after_total, 2),
                'days': after_days,
                'average_daily_kwh': round(after_avg_daily, 2),
                'readings_count': len(after_df)
            }
        
        # Comparison
        if report['before_period'] and report['after_period']:
            before_daily = report['before_period']['average_daily_kwh']
            after_daily = report['after_period']['average_daily_kwh']
            
            if before_daily > 0:
                change_percent = ((after_daily - before_daily) / before_daily) * 100
                report['comparison'] = {
                    'daily_usage_change_kwh': round(after_daily - before_daily, 2),
                    'daily_usage_change_percent': round(change_percent, 1),
                    'trend': 'increased' if change_percent > 0 else 'decreased' if change_percent < 0 else 'unchanged'
                }
        
        return report
    
    def create_usage_chart(self, meter_info: MeterInfo, octopus_start_date: str):
        """Create a visual chart of usage comparison"""
        switch_date = datetime.fromisoformat(octopus_start_date)
        now = datetime.now()
        
        # Get data for charting (last 6 months for better visualization)
        chart_start = max(switch_date - timedelta(days=90), now - timedelta(days=180))
        
        data = self.api.get_consumption_data(
            meter_info.mpan,
            meter_info.serial_number,
            chart_start.isoformat() + 'Z', 
            now.isoformat() + 'Z'
        )
        
        if not data:
            print("No data available for charting")
            return
            
        df = pd.DataFrame(data)
        df['interval_start'] = pd.to_datetime(df['interval_start'])
        df['date'] = df['interval_start'].dt.date
        
        # Group by date for daily totals
        daily_usage = df.groupby('date')['consumption'].sum().reset_index()
        daily_usage['date'] = pd.to_datetime(daily_usage['date'])
        
        # Create the chart
        plt.figure(figsize=(12, 6))
        
        # Split data into before and after Octopus
        before_octopus = daily_usage[daily_usage['date'] < switch_date]
        after_octopus = daily_usage[daily_usage['date'] >= switch_date]
        
        if not before_octopus.empty:
            plt.plot(before_octopus['date'], before_octopus['consumption'], 
                    'b-', label='Before Octopus', alpha=0.7)
                    
        if not after_octopus.empty:
            plt.plot(after_octopus['date'], after_octopus['consumption'], 
                    'g-', label='After Octopus', alpha=0.7)
        
        # Add vertical line at switch date
        plt.axvline(x=switch_date, color='red', linestyle='--', 
                   label=f'Switched to Octopus ({switch_date.date()})')
        
        plt.xlabel('Date')
        plt.ylabel('Daily Consumption (kWh)')
        plt.title('Daily Energy Consumption: Before vs After Octopus Energy')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        plt.savefig('energy_usage_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Chart saved as 'energy_usage_comparison.png'")

def load_config():
    """Load configuration from file or environment variables"""
    config = {}
    
    # Try to load from config file first
    config_file = 'octopus_config.json'
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load config file {config_file}: {e}")
    
    # Override with environment variables if set (more secure)
    config['api_key'] = os.getenv('OCTOPUS_API_KEY', config.get('api_key', ''))
    config['mpan'] = os.getenv('OCTOPUS_MPAN', config.get('mpan', ''))
    config['serial_number'] = os.getenv('OCTOPUS_SERIAL', config.get('serial_number', ''))
    config['octopus_start_date'] = os.getenv('OCTOPUS_START_DATE', config.get('octopus_start_date', ''))
    
    return config

def main():
    """Main function to run the energy usage analysis"""
    
    config = load_config()
    
    API_KEY = config.get('api_key', '')
    MPAN = config.get('mpan', '')
    SERIAL_NUMBER = config.get('serial_number', '')
    OCTOPUS_START_DATE = config.get('octopus_start_date', '')
    
    if not all([API_KEY, MPAN, SERIAL_NUMBER, OCTOPUS_START_DATE]):
        print("Configuration missing! Please run setup first:")
        print("python setup_octopus_analysis.py")
        print("\nOr set these environment variables:")
        print("- OCTOPUS_API_KEY")
        print("- OCTOPUS_MPAN") 
        print("- OCTOPUS_SERIAL")
        print("- OCTOPUS_START_DATE")
        return
    
    try:
        # Initialize API and analyzer
        api = OctopusEnergyAPI(API_KEY)
        analyzer = EnergyUsageAnalyzer(api)
        meter_info = MeterInfo(MPAN, SERIAL_NUMBER)
        
        print("Fetching your energy usage data...")
        
        # Run the analysis
        report = analyzer.analyze_usage_comparison(meter_info, OCTOPUS_START_DATE)
        
        # Display results
        print("\n" + "="*50)
        print("ENERGY USAGE COMPARISON REPORT")
        print("="*50)
        
        print(f"\nSwitch Date: {report['switch_date']}")
        
        if report['before_period']:
            print(f"\nBEFORE OCTOPUS:")
            print(f"  Total consumption: {report['before_period']['total_consumption_kwh']} kWh")
            print(f"  Period: {report['before_period']['days']} days")
            print(f"  Average daily usage: {report['before_period']['average_daily_kwh']} kWh/day")
        
        if report['after_period']:
            print(f"\nAFTER OCTOPUS:")
            print(f"  Total consumption: {report['after_period']['total_consumption_kwh']} kWh")
            print(f"  Period: {report['after_period']['days']} days") 
            print(f"  Average daily usage: {report['after_period']['average_daily_kwh']} kWh/day")
        
        if report['comparison']:
            comp = report['comparison']
            print(f"\nCOMPARISSON:")
            print(f"  Daily usage has {comp['trend']} by {abs(comp['daily_usage_change_kwh'])} kWh/day")
            print(f"  That's a {comp['daily_usage_change_percent']}% change")
        
        # Create visualization
        print(f"\nGenerating usage chart...")
        analyzer.create_usage_chart(meter_info, OCTOPUS_START_DATE)
        
        # Save detailed report
        with open('energy_usage_report.json', 'w') as f:
            json.dump(report, f, indent=2, default=str)
        print("Detailed report saved as 'energy_usage_report.json'")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Please check your API key and meter details are correct.")

if __name__ == "__main__":
    main()