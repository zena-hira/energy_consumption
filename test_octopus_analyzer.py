#!/usr/bin/env python3
"""
Test suite for Octopus Energy Analysis Tools
"""

import unittest
from unittest.mock import patch, Mock, MagicMock
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
import tempfile
import base64

# Import the modules to test
from monthly_usage_tracker import OctopusEnergyAPI, MonthlyUsageAnalyzer
from octopus_energy_analyzer import EnergyUsageAnalyzer, MeterInfo


class TestOctopusEnergyAPI(unittest.TestCase):
    """Test the OctopusEnergyAPI class"""
    
    def setUp(self):
        self.api_key = "sk_live_test_key"
        self.api = OctopusEnergyAPI(self.api_key)
        self.mpan = "1900091197530"
        self.serial = "23E5032553"
    
    def test_api_initialization(self):
        """Test API client initialization"""
        self.assertEqual(self.api.api_key, self.api_key)
        self.assertEqual(self.api.base_url, "https://api.octopus.energy")
    
    def test_auth_header_encoding(self):
        """Test that API key is properly base64 encoded for auth"""
        expected_auth = base64.b64encode(f"{self.api_key}:".encode()).decode()
        
        with patch('requests.get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                'results': [],
                'next': None
            }
            mock_get.return_value = mock_response
            
            self.api.get_consumption_data(
                self.mpan, self.serial, 
                "2023-01-01T00:00:00Z", "2023-01-02T00:00:00Z"
            )
            
            # Check that the authorization header was set correctly
            call_args = mock_get.call_args
            headers = call_args[1]['headers']
            self.assertEqual(headers['Authorization'], f'Basic {expected_auth}')
    
    @patch('requests.get')
    def test_successful_consumption_data_retrieval(self, mock_get):
        """Test successful API response handling"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'results': [
                {
                    'consumption': 1.5,
                    'interval_start': '2023-01-01T00:00:00Z',
                    'interval_end': '2023-01-01T00:30:00Z'
                },
                {
                    'consumption': 2.0,
                    'interval_start': '2023-01-01T00:30:00Z', 
                    'interval_end': '2023-01-01T01:00:00Z'
                }
            ],
            'next': None
        }
        mock_get.return_value = mock_response
        
        result = self.api.get_consumption_data(
            self.mpan, self.serial,
            "2023-01-01T00:00:00Z", "2023-01-02T00:00:00Z"
        )
        
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['consumption'], 1.5)
        self.assertEqual(result[1]['consumption'], 2.0)
    
    @patch('requests.get')
    def test_api_error_handling(self, mock_get):
        """Test API error response handling"""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        mock_get.return_value = mock_response
        
        with self.assertRaises(Exception) as context:
            self.api.get_consumption_data(
                self.mpan, self.serial,
                "2023-01-01T00:00:00Z", "2023-01-02T00:00:00Z"
            )
        
        self.assertIn("API request failed: 401", str(context.exception))
    
    @patch('requests.get')
    def test_pagination_handling(self, mock_get):
        """Test that pagination is handled correctly"""
        # First page
        first_response = Mock()
        first_response.status_code = 200
        first_response.json.return_value = {
            'results': [{'consumption': 1.0, 'interval_start': '2023-01-01T00:00:00Z'}],
            'next': 'https://api.octopus.energy/v1/electricity-meter-points/test/meters/test/consumption/?page=2'
        }
        
        # Second page
        second_response = Mock()
        second_response.status_code = 200
        second_response.json.return_value = {
            'results': [{'consumption': 2.0, 'interval_start': '2023-01-01T00:30:00Z'}],
            'next': None
        }
        
        mock_get.side_effect = [first_response, second_response]
        
        result = self.api.get_consumption_data(
            self.mpan, self.serial,
            "2023-01-01T00:00:00Z", "2023-01-02T00:00:00Z"
        )
        
        self.assertEqual(len(result), 2)
        self.assertEqual(mock_get.call_count, 2)


class TestMonthlyUsageAnalyzer(unittest.TestCase):
    """Test the MonthlyUsageAnalyzer class"""
    
    def setUp(self):
        self.mock_api = Mock(spec=OctopusEnergyAPI)
        self.analyzer = MonthlyUsageAnalyzer(self.mock_api)
        
        # Create sample data
        self.sample_data = [
            {'consumption': 1.5, 'interval_start': '2023-01-01T00:00:00Z'},
            {'consumption': 2.0, 'interval_start': '2023-01-01T00:30:00Z'},
            {'consumption': 1.8, 'interval_start': '2023-01-01T01:00:00Z'},
            {'consumption': 2.2, 'interval_start': '2023-02-01T00:00:00Z'},
            {'consumption': 1.9, 'interval_start': '2023-02-01T00:30:00Z'},
        ]
    
    def test_monthly_usage_data_processing(self):
        """Test that consumption data is processed correctly"""
        self.mock_api.get_consumption_data.return_value = self.sample_data
        
        df = self.analyzer.get_monthly_usage("test_mpan", "test_serial", "2023-01-01")
        
        self.assertIsNotNone(df)
        self.assertIn('consumption', df.columns)
        self.assertIn('year', df.columns)
        self.assertIn('month', df.columns)
        self.assertEqual(len(df), 5)
    
    def test_monthly_trends_analysis(self):
        """Test monthly trends calculation"""
        # Create test DataFrame
        dates = pd.date_range('2023-01-01', periods=60, freq='30T')
        df = pd.DataFrame({
            'interval_start': dates,
            'consumption': np.random.uniform(1.0, 3.0, 60),
            'date': dates.date,
            'year': dates.year,
            'month': dates.month,
            'year_month': dates.to_period('M')
        })
        
        monthly_stats = self.analyzer.analyze_monthly_trends(df)
        
        self.assertIn('total_kwh', monthly_stats.columns)
        self.assertIn('avg_daily_kwh', monthly_stats.columns)
        self.assertIn('month_name', monthly_stats.columns)
        self.assertTrue(len(monthly_stats) > 0)
    
    def test_yearly_table_creation(self):
        """Test year-by-month table creation"""
        # Create test data spanning multiple years
        monthly_data = pd.DataFrame({
            'year_month': [
                pd.Period('2023-01'), pd.Period('2023-02'),
                pd.Period('2024-01'), pd.Period('2024-02')
            ],
            'total_kwh': [100.0, 150.0, 120.0, 160.0],
            'avg_daily_kwh': [3.2, 5.4, 3.9, 5.7]
        })
        
        result = self.analyzer.create_yearly_table(monthly_data)
        
        self.assertIn('monthly_by_year', result)
        self.assertIn('yearly_totals', result)
        self.assertIn('January', result['monthly_by_year'])
    
    def test_season_classification(self):
        """Test seasonal classification helper"""
        winter_period = pd.Period('2023-01')
        spring_period = pd.Period('2023-04')
        summer_period = pd.Period('2023-07')
        autumn_period = pd.Period('2023-10')
        
        self.assertEqual(self.analyzer._get_season(winter_period), 'Winter')
        self.assertEqual(self.analyzer._get_season(spring_period), 'Spring')
        self.assertEqual(self.analyzer._get_season(summer_period), 'Summer')
        self.assertEqual(self.analyzer._get_season(autumn_period), 'Autumn')


class TestEnergyUsageAnalyzer(unittest.TestCase):
    """Test the EnergyUsageAnalyzer class from octopus_energy_analyzer.py"""
    
    def setUp(self):
        self.mock_api = Mock(spec=OctopusEnergyAPI)
        self.analyzer = EnergyUsageAnalyzer(self.mock_api)
        self.meter_info = MeterInfo("test_mpan", "test_serial")
    
    def test_meter_info_dataclass(self):
        """Test MeterInfo dataclass"""
        self.assertEqual(self.meter_info.mpan, "test_mpan")
        self.assertEqual(self.meter_info.serial_number, "test_serial")
    
    def test_comparison_report_generation(self):
        """Test comparison report generation with mock data"""
        # Mock data for before and after periods
        before_data = [
            {'consumption': 2.0, 'interval_start': '2022-12-01T00:00:00Z'},
            {'consumption': 2.5, 'interval_start': '2022-12-01T00:30:00Z'},
        ]
        after_data = [
            {'consumption': 1.8, 'interval_start': '2023-07-01T00:00:00Z'},
            {'consumption': 2.2, 'interval_start': '2023-07-01T00:30:00Z'},
        ]
        
        self.mock_api.get_consumption_data.side_effect = [before_data, after_data]
        
        report = self.analyzer.analyze_usage_comparison(
            self.meter_info, "2023-07-01"
        )
        
        self.assertIn('switch_date', report)
        self.assertIn('before_period', report)
        self.assertIn('after_period', report)
        self.assertIn('comparison', report)


class TestConfigurationHandling(unittest.TestCase):
    """Test configuration file handling"""
    
    def setUp(self):
        self.test_config = {
            "api_key": "sk_live_test_key",
            "mpan": "1900091197530",
            "serial_number": "23E5032553",
            "octopus_start_date": "2023-07-01"
        }
    
    def test_config_file_creation(self):
        """Test configuration file creation and loading"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_config, f)
            config_path = f.name
        
        try:
            # Test loading config
            with open(config_path, 'r') as f:
                loaded_config = json.load(f)
            
            self.assertEqual(loaded_config['api_key'], self.test_config['api_key'])
            self.assertEqual(loaded_config['mpan'], self.test_config['mpan'])
            
        finally:
            os.unlink(config_path)
    
    def test_config_validation(self):
        """Test configuration validation"""
        # Test complete config
        complete_config = self.test_config
        self.assertTrue(all([
            complete_config.get('api_key'),
            complete_config.get('mpan'),
            complete_config.get('serial_number'),
            complete_config.get('octopus_start_date')
        ]))
        
        # Test incomplete config
        incomplete_config = {k: v for k, v in self.test_config.items() if k != 'api_key'}
        self.assertFalse(all([
            incomplete_config.get('api_key'),
            incomplete_config.get('mpan'),
            incomplete_config.get('serial_number'),
            incomplete_config.get('octopus_start_date')
        ]))


class TestDataValidation(unittest.TestCase):
    """Test data validation and error handling"""
    
    def test_date_validation(self):
        """Test date format validation"""
        valid_dates = ["2023-01-01", "2024-12-31", "2023-07-15"]
        invalid_dates = ["2023-13-01", "not-a-date", "2023/01/01", ""]
        
        for date_str in valid_dates:
            try:
                datetime.strptime(date_str, '%Y-%m-%d')
                valid = True
            except ValueError:
                valid = False
            self.assertTrue(valid, f"Date {date_str} should be valid")
        
        for date_str in invalid_dates:
            try:
                datetime.strptime(date_str, '%Y-%m-%d')
                valid = True
            except ValueError:
                valid = False
            self.assertFalse(valid, f"Date {date_str} should be invalid")
    
    def test_consumption_data_validation(self):
        """Test consumption data validation"""
        valid_consumption = [0.0, 1.5, 10.0, 100.0]
        invalid_consumption = [-1.0, "not_a_number", None]
        
        for value in valid_consumption:
            self.assertIsInstance(pd.to_numeric(value, errors='coerce'), (int, float))
            self.assertGreaterEqual(pd.to_numeric(value), 0)
        
        for value in invalid_consumption:
            result = pd.to_numeric(value, errors='coerce')
            self.assertTrue(pd.isna(result) or result < 0)
    
    def test_empty_dataframe_handling(self):
        """Test handling of empty DataFrames"""
        empty_df = pd.DataFrame()
        
        # Test that empty DataFrame is handled gracefully
        self.assertTrue(empty_df.empty)
        
        # Test operations on empty DataFrame
        if not empty_df.empty and 'consumption' in empty_df.columns:
            total = empty_df['consumption'].sum()
        else:
            total = 0
        
        self.assertEqual(total, 0)


class TestChartGeneration(unittest.TestCase):
    """Test chart generation functionality"""
    
    def setUp(self):
        # Create sample data for chart testing
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        self.sample_df = pd.DataFrame({
            'date': dates.date,
            'year': dates.year,
            'consumption': np.random.uniform(10, 50, 100),
            'interval_start': dates
        })
    
    @patch('matplotlib.pyplot.savefig')
    @patch('matplotlib.pyplot.show')
    def test_chart_creation_calls(self, mock_show, mock_savefig):
        """Test that chart creation methods are called"""
        mock_api = Mock(spec=OctopusEnergyAPI)
        analyzer = MonthlyUsageAnalyzer(mock_api)
        
        # Test daily consumption chart
        analyzer.create_daily_consumption_chart(self.sample_df)
        
        # Verify that savefig was called (chart was generated)
        mock_savefig.assert_called()
    
    def test_rolling_average_calculation(self):
        """Test rolling average calculation"""
        # Create test series
        test_data = pd.Series([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        
        # Calculate 3-day rolling average
        rolling_avg = test_data.rolling(window=3, center=True).mean()
        
        # Check that rolling average is calculated correctly
        # Middle values should be average of surrounding values
        self.assertAlmostEqual(rolling_avg.iloc[4], 5.0)  # (4+5+6)/3 = 5
        
        # Check that NaN values exist at edges
        self.assertTrue(pd.isna(rolling_avg.iloc[0]))


class TestIntegration(unittest.TestCase):
    """Integration tests (require mocking or test API key)"""
    
    @patch('monthly_usage_tracker.OctopusEnergyAPI')
    def test_full_analysis_pipeline(self, mock_api_class):
        """Test the complete analysis pipeline"""
        # Mock the API class
        mock_api_instance = Mock()
        mock_api_class.return_value = mock_api_instance
        
        # Mock consumption data
        mock_consumption_data = []
        base_date = datetime(2023, 1, 1)
        for i in range(48):  # 24 hours of half-hourly data
            mock_consumption_data.append({
                'consumption': np.random.uniform(1.0, 3.0),
                'interval_start': (base_date + timedelta(minutes=30*i)).isoformat() + 'Z'
            })
        
        mock_api_instance.get_consumption_data.return_value = mock_consumption_data
        
        # Test the analyzer
        analyzer = MonthlyUsageAnalyzer(mock_api_instance)
        df = analyzer.get_monthly_usage("test_mpan", "test_serial", "2023-01-01")
        
        self.assertIsNotNone(df)
        self.assertGreater(len(df), 0)
    
    def test_error_recovery(self):
        """Test error recovery and graceful degradation"""
        mock_api = Mock(spec=OctopusEnergyAPI)
        
        # Simulate API failure
        mock_api.get_consumption_data.side_effect = Exception("API Error")
        
        analyzer = MonthlyUsageAnalyzer(mock_api)
        
        # Test that exceptions are handled gracefully
        with self.assertRaises(Exception):
            analyzer.get_monthly_usage("test_mpan", "test_serial", "2023-01-01")


def create_test_suite():
    """Create a test suite with all test cases"""
    suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestOctopusEnergyAPI,
        TestMonthlyUsageAnalyzer,
        TestEnergyUsageAnalyzer,
        TestConfigurationHandling,
        TestDataValidation,
        TestChartGeneration,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    return suite


if __name__ == '__main__':
    # Run all tests
    runner = unittest.TextTestRunner(verbosity=2)
    suite = create_test_suite()
    result = runner.run(suite)
    
    # Print summary
    print(f"\nTest Summary:")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")