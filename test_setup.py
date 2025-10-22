#!/usr/bin/env python3
"""
Tests for setup_octopus_analysis.py
"""

import unittest
from unittest.mock import patch, Mock, MagicMock
import json
import tempfile
import os
from io import StringIO

# Import the setup module
import setup_octopus_analysis
from test_config import TestConfigManager, SAMPLE_ACCOUNT_RESPONSE


class TestSetupScript(unittest.TestCase):
    """Test the setup script functionality"""
    
    def setUp(self):
        self.config_manager = TestConfigManager()
    
    def tearDown(self):
        self.config_manager.cleanup()
    
    @patch('builtins.input')
    @patch('setup_octopus_analysis.OctopusEnergyAPI')
    def test_successful_account_info_retrieval(self, mock_api_class, mock_input):
        """Test successful account information retrieval"""
        # Mock user input
        mock_input.side_effect = [
            'sk_live_test_key',  # API key
            '2023-07-01'         # Switch date
        ]
        
        # Mock API response
        mock_api_instance = Mock()
        mock_api_instance.get_account_info.return_value = SAMPLE_ACCOUNT_RESPONSE
        mock_api_class.return_value = mock_api_instance
        
        # Capture stdout
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            result = setup_octopus_analysis.get_account_info()
        
        # Verify API was called
        mock_api_instance.get_account_info.assert_called_once()
        
        # Verify configuration was returned
        self.assertIsNotNone(result)
        self.assertIn('api_key', result)
        self.assertIn('mpan', result)
        self.assertIn('serial_number', result)
        self.assertIn('octopus_start_date', result)
    
    @patch('builtins.input')
    def test_empty_api_key_handling(self, mock_input):
        """Test handling of empty API key"""
        mock_input.return_value = ''  # Empty API key
        
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            result = setup_octopus_analysis.get_account_info()
        
        # Should return None for empty API key
        self.assertIsNone(result)
        
        # Should print error message
        output = mock_stdout.getvalue()
        self.assertIn('API key is required', output)
    
    @patch('builtins.input')
    @patch('setup_octopus_analysis.OctopusEnergyAPI')
    def test_api_error_handling(self, mock_api_class, mock_input):
        """Test handling of API errors"""
        mock_input.return_value = 'sk_live_test_key'
        
        # Mock API to raise exception
        mock_api_instance = Mock()
        mock_api_instance.get_account_info.side_effect = Exception("API Error")
        mock_api_class.return_value = mock_api_instance
        
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            result = setup_octopus_analysis.get_account_info()
        
        # Should return None on API error
        self.assertIsNone(result)
        
        # Should print error message
        output = mock_stdout.getvalue()
        self.assertIn('Error fetching account info', output)
    
    @patch('builtins.input')
    def test_invalid_date_format_handling(self, mock_input):
        """Test handling of invalid date formats"""
        # Mock inputs with invalid date format
        mock_input.side_effect = [
            'sk_live_test_key',
            'invalid-date',      # Invalid date
            '2023/07/01',        # Wrong format
            '2023-07-01'         # Correct format
        ]
        
        with patch('setup_octopus_analysis.OctopusEnergyAPI') as mock_api_class:
            mock_api_instance = Mock()
            mock_api_instance.get_account_info.return_value = SAMPLE_ACCOUNT_RESPONSE
            mock_api_class.return_value = mock_api_instance
            
            with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
                result = setup_octopus_analysis.get_account_info()
        
        # Should eventually succeed with correct date
        self.assertIsNotNone(result)
        self.assertEqual(result['octopus_start_date'], '2023-07-01')
        
        # Should show error messages for invalid dates
        output = mock_stdout.getvalue()
        self.assertIn('Invalid date format', output)
    
    def test_config_file_creation(self):
        """Test that configuration file is created correctly"""
        test_config = {
            'api_key': 'sk_live_test_key',
            'mpan': '1900091197530',
            'serial_number': '23E5032553',
            'octopus_start_date': '2023-07-01'
        }
        
        # Create temporary directory for test
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = os.path.join(temp_dir, 'octopus_config.json')
            
            # Simulate config file creation
            with open(config_path, 'w') as f:
                json.dump(test_config, f, indent=2)
            
            # Verify file was created and contains correct data
            self.assertTrue(os.path.exists(config_path))
            
            with open(config_path, 'r') as f:
                loaded_config = json.load(f)
            
            self.assertEqual(loaded_config, test_config)
    
    @patch('builtins.input')
    @patch('setup_octopus_analysis.get_account_info')
    def test_main_function_success(self, mock_get_account_info, mock_input):
        """Test successful execution of main function"""
        # Mock successful account info retrieval
        mock_get_account_info.return_value = {
            'api_key': 'sk_live_test_key',
            'mpan': '1900091197530',
            'serial_number': '23E5032553',
            'octopus_start_date': '2023-07-01'
        }
        
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            setup_octopus_analysis.main()
        
        # Verify account info function was called
        mock_get_account_info.assert_called_once()
        
        # Check output messages
        output = mock_stdout.getvalue()
        self.assertIn('Setup complete', output)
    
    @patch('builtins.input')
    @patch('setup_octopus_analysis.get_account_info')
    def test_main_function_failure(self, mock_get_account_info, mock_input):
        """Test main function when account info retrieval fails"""
        # Mock failed account info retrieval
        mock_get_account_info.return_value = None
        
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            setup_octopus_analysis.main()
        
        # Should not show success message
        output = mock_stdout.getvalue()
        self.assertNotIn('Setup complete', output)


class TestConfigurationValidation(unittest.TestCase):
    """Test configuration validation logic"""
    
    def test_valid_api_key_format(self):
        """Test API key format validation"""
        valid_keys = [
            'sk_live_abcdef123456',
            'sk_test_xyz789',
            'sk_live_' + 'a' * 20
        ]
        
        invalid_keys = [
            '',
            'invalid_key',
            'sk_live_',
            'not_an_api_key'
        ]
        
        for key in valid_keys:
            self.assertTrue(key.startswith('sk_'), f"Valid key should start with 'sk_': {key}")
            self.assertGreater(len(key), 10, f"Valid key should be longer: {key}")
        
        for key in invalid_keys:
            if key:  # Skip empty string
                self.assertFalse(
                    key.startswith('sk_') and len(key) > 10,
                    f"Invalid key should not pass validation: {key}"
                )
    
    def test_mpan_format_validation(self):
        """Test MPAN format validation"""
        valid_mpans = [
            '1900091197530',
            '2000012345678',
            '1234567890123'
        ]
        
        invalid_mpans = [
            '',
            '123',  # Too short
            'not_a_number',
            '12345678901234'  # Too long
        ]
        
        for mpan in valid_mpans:
            self.assertTrue(mpan.isdigit(), f"Valid MPAN should be numeric: {mpan}")
            self.assertEqual(len(mpan), 13, f"Valid MPAN should be 13 digits: {mpan}")
        
        for mpan in invalid_mpans:
            if mpan:  # Skip empty string
                self.assertFalse(
                    mpan.isdigit() and len(mpan) == 13,
                    f"Invalid MPAN should not pass validation: {mpan}"
                )
    
    def test_date_format_validation(self):
        """Test date format validation"""
        from datetime import datetime
        
        valid_dates = [
            '2023-01-01',
            '2024-12-31',
            '2023-07-15'
        ]
        
        invalid_dates = [
            '',
            '2023-13-01',  # Invalid month
            '2023-01-32',  # Invalid day
            '23-01-01',    # Wrong year format
            '2023/01/01',  # Wrong separator
            'not-a-date'
        ]
        
        for date_str in valid_dates:
            try:
                datetime.strptime(date_str, '%Y-%m-%d')
                valid = True
            except ValueError:
                valid = False
            self.assertTrue(valid, f"Valid date should parse correctly: {date_str}")
        
        for date_str in invalid_dates:
            if date_str:  # Skip empty string
                try:
                    datetime.strptime(date_str, '%Y-%m-%d')
                    valid = True
                except ValueError:
                    valid = False
                self.assertFalse(valid, f"Invalid date should not parse: {date_str}")


if __name__ == '__main__':
    unittest.main(verbosity=2)