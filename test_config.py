#!/usr/bin/env python3
"""
Test configuration and utilities for Octopus Energy Analysis Tests
"""

import json
import tempfile
import os
from datetime import datetime, timedelta
import pandas as pd
import numpy as np


class TestDataGenerator:
    """Generate realistic test data for Octopus Energy analysis"""
    
    @staticmethod
    def generate_consumption_data(start_date: str, end_date: str, 
                                seasonal_pattern: bool = True) -> list:
        """
        Generate realistic consumption data with seasonal patterns
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            seasonal_pattern: Whether to include seasonal variations
        
        Returns:
            List of consumption readings in Octopus API format
        """
        start = datetime.fromisoformat(start_date)
        end = datetime.fromisoformat(end_date)
        
        data = []
        current = start
        
        while current < end:
            # Base consumption (kWh per 30-minute period)
            base_consumption = 1.5
            
            # Seasonal adjustment
            if seasonal_pattern:
                month = current.month
                if month in [12, 1, 2]:  # Winter
                    seasonal_multiplier = 2.5
                elif month in [6, 7, 8]:  # Summer
                    seasonal_multiplier = 0.8
                else:  # Spring/Autumn
                    seasonal_multiplier = 1.5
            else:
                seasonal_multiplier = 1.0
            
            # Daily pattern (higher usage in evening)
            hour = current.hour
            if 17 <= hour <= 22:  # Evening peak
                daily_multiplier = 1.8
            elif 6 <= hour <= 9:   # Morning peak
                daily_multiplier = 1.4
            elif 23 <= hour or hour <= 5:  # Night
                daily_multiplier = 0.6
            else:  # Day
                daily_multiplier = 1.0
            
            # Random variation
            random_factor = np.random.uniform(0.7, 1.3)
            
            consumption = base_consumption * seasonal_multiplier * daily_multiplier * random_factor
            
            data.append({
                'consumption': round(consumption, 3),
                'interval_start': current.isoformat() + 'Z',
                'interval_end': (current + timedelta(minutes=30)).isoformat() + 'Z'
            })
            
            current += timedelta(minutes=30)
        
        return data
    
    @staticmethod
    def generate_monthly_stats(years: list) -> pd.DataFrame:
        """Generate monthly statistics DataFrame for testing"""
        data = []
        
        for year in years:
            for month in range(1, 13):
                # Skip future months for current year
                if year == datetime.now().year and month > datetime.now().month:
                    continue
                
                period = pd.Period(f'{year}-{month:02d}')
                
                # Generate realistic monthly totals
                if month in [12, 1, 2]:  # Winter
                    total_kwh = np.random.uniform(1800, 2500)
                elif month in [6, 7, 8]:  # Summer
                    total_kwh = np.random.uniform(600, 1000)
                else:  # Spring/Autumn
                    total_kwh = np.random.uniform(1200, 1800)
                
                days_in_month = period.days_in_month
                avg_daily = total_kwh / days_in_month
                
                data.append({
                    'year_month': period,
                    'total_kwh': round(total_kwh, 1),
                    'avg_daily_kwh': round(avg_daily, 1),
                    'days': days_in_month,
                    'readings_count': days_in_month * 48,  # 48 half-hourly readings per day
                    'month_name': f"{period.strftime('%B')} {year}"
                })
        
        return pd.DataFrame(data)


class TestConfigManager:
    """Manage test configurations and temporary files"""
    
    def __init__(self):
        self.temp_files = []
    
    def create_test_config(self, **kwargs) -> str:
        """Create a temporary test configuration file"""
        default_config = {
            "api_key": "sk_live_test_key_12345",
            "mpan": "1900091197530",
            "serial_number": "23E5032553",
            "octopus_start_date": "2023-07-01"
        }
        
        # Override defaults with provided kwargs
        config = {**default_config, **kwargs}
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f, indent=2)
            temp_path = f.name
        
        self.temp_files.append(temp_path)
        return temp_path
    
    def cleanup(self):
        """Clean up temporary files"""
        for file_path in self.temp_files:
            try:
                os.unlink(file_path)
            except FileNotFoundError:
                pass
        self.temp_files.clear()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()


class MockAPIResponse:
    """Mock API response for testing"""
    
    def __init__(self, data: list, status_code: int = 200, 
                 next_url: str = None, error_text: str = None):
        self.data = data
        self.status_code = status_code
        self.next_url = next_url
        self.error_text = error_text or ""
    
    def json(self):
        """Return JSON response"""
        if self.status_code != 200:
            raise Exception(f"HTTP {self.status_code}")
        
        return {
            'count': len(self.data),
            'next': self.next_url,
            'previous': None,
            'results': self.data
        }
    
    @property
    def text(self):
        """Return error text"""
        return self.error_text


class TestAssertions:
    """Custom assertions for energy data testing"""
    
    @staticmethod
    def assert_consumption_data_valid(data: list):
        """Assert that consumption data is valid"""
        assert isinstance(data, list), "Data should be a list"
        
        for reading in data:
            assert isinstance(reading, dict), "Each reading should be a dict"
            assert 'consumption' in reading, "Reading should have consumption"
            assert 'interval_start' in reading, "Reading should have interval_start"
            
            # Validate consumption value
            consumption = reading['consumption']
            assert isinstance(consumption, (int, float)), "Consumption should be numeric"
            assert consumption >= 0, "Consumption should be non-negative"
            assert consumption < 1000, "Consumption should be reasonable (< 1000 kWh per 30min)"
            
            # Validate timestamp
            try:
                datetime.fromisoformat(reading['interval_start'].replace('Z', '+00:00'))
            except ValueError:
                assert False, f"Invalid timestamp format: {reading['interval_start']}"
    
    @staticmethod
    def assert_monthly_stats_valid(stats: pd.DataFrame):
        """Assert that monthly statistics are valid"""
        assert isinstance(stats, pd.DataFrame), "Stats should be a DataFrame"
        assert not stats.empty, "Stats should not be empty"
        
        required_columns = ['total_kwh', 'avg_daily_kwh', 'days']
        for col in required_columns:
            assert col in stats.columns, f"Missing required column: {col}"
        
        # Validate data ranges
        assert (stats['total_kwh'] >= 0).all(), "Total kWh should be non-negative"
        assert (stats['avg_daily_kwh'] >= 0).all(), "Daily average should be non-negative"
        assert (stats['days'] > 0).all(), "Days should be positive"
        
        # Check reasonable ranges
        assert (stats['total_kwh'] < 10000).all(), "Monthly total seems too high"
        assert (stats['avg_daily_kwh'] < 500).all(), "Daily average seems too high"
    
    @staticmethod
    def assert_chart_files_created(file_paths: list):
        """Assert that chart files were created"""
        for file_path in file_paths:
            assert os.path.exists(file_path), f"Chart file not created: {file_path}"
            assert os.path.getsize(file_path) > 0, f"Chart file is empty: {file_path}"


# Test data constants
SAMPLE_API_RESPONSE = {
    'count': 2,
    'next': None,
    'previous': None,
    'results': [
        {
            'consumption': 1.234,
            'interval_start': '2023-01-01T00:00:00Z',
            'interval_end': '2023-01-01T00:30:00Z'
        },
        {
            'consumption': 2.567,
            'interval_start': '2023-01-01T00:30:00Z',
            'interval_end': '2023-01-01T01:00:00Z'
        }
    ]
}

SAMPLE_ACCOUNT_RESPONSE = {
    'count': 1,
    'results': [
        {
            'number': 'A-12345678',
            'properties': [
                {
                    'address_line_1': '123 Test Street',
                    'electricity_meter_points': [
                        {
                            'mpan': '1900091197530',
                            'meters': [
                                {
                                    'serial_number': '23E5032553',
                                    'is_smart': True
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    ]
}

# Error scenarios for testing
ERROR_SCENARIOS = {
    'unauthorized': {
        'status_code': 401,
        'text': '{"detail":"Invalid basic header. Credentials not correctly base64 encoded."}'
    },
    'not_found': {
        'status_code': 404,
        'text': '{"detail":"Not found."}'
    },
    'rate_limited': {
        'status_code': 429,
        'text': '{"detail":"Request was throttled."}'
    },
    'server_error': {
        'status_code': 500,
        'text': '{"detail":"Internal server error."}'
    }
}