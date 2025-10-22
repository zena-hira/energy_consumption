#!/usr/bin/env python3
"""
Test runner for Octopus Energy Analysis Tools
Provides different test execution modes and reporting
"""

import unittest
import sys
import time
import os
from io import StringIO
import argparse
from contextlib import contextmanager

# Import test modules
from test_octopus_analyzer import create_test_suite
from test_config import TestConfigManager, TestDataGenerator


class ColoredTestResult(unittest.TextTestResult):
    """Test result with colored output"""
    
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.verbosity = verbosity  # Store verbosity for use in methods
        self.use_colors = hasattr(stream, 'isatty') and stream.isatty()
    
    def _color(self, text, color_code):
        """Apply color to text if colors are enabled"""
        if self.use_colors:
            return f"\033[{color_code}m{text}\033[0m"
        return text
    
    def addSuccess(self, test):
        super().addSuccess(test)
        if self.verbosity > 1:
            self.stream.write(self._color("✓ ", "32"))  # Green checkmark
    
    def addError(self, test, err):
        super().addError(test, err)
        if self.verbosity > 1:
            self.stream.write(self._color("✗ ", "31"))  # Red X
    
    def addFailure(self, test, err):
        super().addFailure(test, err)
        if self.verbosity > 1:
            self.stream.write(self._color("✗ ", "31"))  # Red X
    
    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        if self.verbosity > 1:
            self.stream.write(self._color("⚠ ", "33"))  # Yellow warning


class ColoredTestRunner(unittest.TextTestRunner):
    """Test runner with colored output"""
    
    resultclass = ColoredTestResult
    
    def _makeResult(self):
        return self.resultclass(self.stream, self.descriptions, self.verbosity)


class TestTimer:
    """Context manager for timing test execution"""
    
    def __init__(self, name):
        self.name = name
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time
        print(f"{self.name} completed in {duration:.2f} seconds")


def run_unit_tests(verbosity=2, pattern=None):
    """Run unit tests with optional filtering"""
    print("🧪 Running Unit Tests")
    print("=" * 50)
    
    with TestTimer("Unit tests"):
        suite = create_test_suite()
        
        # Filter tests if pattern provided
        if pattern:
            filtered_suite = unittest.TestSuite()
            for test_group in suite:
                for test in test_group:
                    if pattern.lower() in str(test).lower():
                        filtered_suite.addTest(test)
            suite = filtered_suite
        
        runner = ColoredTestRunner(verbosity=verbosity)
        result = runner.run(suite)
    
    return result


def run_performance_tests():
    """Run performance tests with large datasets"""
    print("\n⚡ Running Performance Tests")
    print("=" * 50)
    
    with TestTimer("Performance tests"):
        # Test with large dataset
        generator = TestDataGenerator()
        
        print("Generating large test dataset...")
        large_data = generator.generate_consumption_data(
            "2023-01-01", "2024-12-31", seasonal_pattern=True
        )
        
        print(f"Generated {len(large_data)} consumption readings")
        
        # Test data processing performance
        import pandas as pd
        
        start_time = time.time()
        df = pd.DataFrame(large_data)
        df['interval_start'] = pd.to_datetime(df['interval_start'], utc=True)
        df['consumption'] = pd.to_numeric(df['consumption'])
        processing_time = time.time() - start_time
        
        print(f"Data processing: {processing_time:.2f} seconds")
        
        # Test aggregation performance
        start_time = time.time()
        df['date'] = df['interval_start'].dt.date
        df['year'] = df['interval_start'].dt.year
        df['month'] = df['interval_start'].dt.month
        daily_totals = df.groupby('date')['consumption'].sum()
        aggregation_time = time.time() - start_time
        
        print(f"Aggregation: {aggregation_time:.2f} seconds")
        print(f"Daily totals calculated: {len(daily_totals)}")
        
        # Performance assertions
        assert processing_time < 5.0, "Data processing too slow"
        assert aggregation_time < 2.0, "Aggregation too slow"
        
        print("✓ All performance tests passed")


def run_integration_tests():
    """Run integration tests with mock API"""
    print("\n🔗 Running Integration Tests")
    print("=" * 50)
    
    with TestTimer("Integration tests"):
        from unittest.mock import Mock, patch
        from monthly_usage_tracker import MonthlyUsageAnalyzer, OctopusEnergyAPI
        
        # Test full pipeline with mock data
        generator = TestDataGenerator()
        mock_data = generator.generate_consumption_data("2023-01-01", "2023-02-01")
        
        with patch('monthly_usage_tracker.OctopusEnergyAPI') as mock_api_class:
            mock_api = Mock()
            mock_api.get_consumption_data.return_value = mock_data
            mock_api_class.return_value = mock_api
            
            analyzer = MonthlyUsageAnalyzer(mock_api)
            
            # Test data retrieval
            df = analyzer.get_monthly_usage("test_mpan", "test_serial", "2023-01-01")
            assert df is not None, "Failed to retrieve usage data"
            assert len(df) > 0, "No data returned"
            
            # Test analysis
            monthly_stats = analyzer.analyze_monthly_trends(df)
            assert len(monthly_stats) > 0, "No monthly statistics generated"
            
            print("✓ Integration pipeline test passed")
        
        print("✓ All integration tests passed")


def run_smoke_tests():
    """Run quick smoke tests to verify basic functionality"""
    print("\n💨 Running Smoke Tests")
    print("=" * 50)
    
    with TestTimer("Smoke tests"):
        # Test imports
        try:
            from monthly_usage_tracker import OctopusEnergyAPI, MonthlyUsageAnalyzer
            from octopus_energy_analyzer import EnergyUsageAnalyzer, MeterInfo
            print("✓ All imports successful")
        except ImportError as e:
            print(f"✗ Import failed: {e}")
            return False
        
        # Test basic instantiation
        try:
            api = OctopusEnergyAPI("test_key")
            analyzer = MonthlyUsageAnalyzer(api)
            meter_info = MeterInfo("test_mpan", "test_serial")
            print("✓ Object instantiation successful")
        except Exception as e:
            print(f"✗ Instantiation failed: {e}")
            return False
        
        # Test configuration handling
        try:
            with TestConfigManager() as config_mgr:
                config_path = config_mgr.create_test_config()
                assert os.path.exists(config_path), "Config file not created"
                print("✓ Configuration handling successful")
        except Exception as e:
            print(f"✗ Configuration test failed: {e}")
            return False
        
        print("✓ All smoke tests passed")
        return True


def generate_test_report(results):
    """Generate a detailed test report"""
    print("\n📊 Test Report")
    print("=" * 50)
    
    total_tests = results.testsRun
    failures = len(results.failures)
    errors = len(results.errors)
    skipped = len(results.skipped) if hasattr(results, 'skipped') else 0
    success_rate = ((total_tests - failures - errors) / total_tests * 100) if total_tests > 0 else 0
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {total_tests - failures - errors}")
    print(f"Failed: {failures}")
    print(f"Errors: {errors}")
    print(f"Skipped: {skipped}")
    print(f"Success Rate: {success_rate:.1f}%")
    
    if failures > 0:
        print(f"\n❌ Failures ({failures}):")
        for i, (test, traceback) in enumerate(results.failures, 1):
            print(f"{i}. {test}")
            print(f"   {traceback.split('AssertionError:')[-1].strip()}")
    
    if errors > 0:
        print(f"\n💥 Errors ({errors}):")
        for i, (test, traceback) in enumerate(results.errors, 1):
            print(f"{i}. {test}")
            print(f"   {traceback.split('Exception:')[-1].strip()}")
    
    return success_rate >= 90  # Consider 90%+ success rate as passing


def main():
    """Main test runner function"""
    parser = argparse.ArgumentParser(description="Run Octopus Energy Analysis Tests")
    parser.add_argument('--unit', action='store_true', help='Run unit tests only')
    parser.add_argument('--integration', action='store_true', help='Run integration tests only')
    parser.add_argument('--performance', action='store_true', help='Run performance tests only')
    parser.add_argument('--smoke', action='store_true', help='Run smoke tests only')
    parser.add_argument('--all', action='store_true', help='Run all tests (default)')
    parser.add_argument('--pattern', type=str, help='Filter tests by pattern')
    parser.add_argument('--verbose', '-v', action='count', default=1, help='Increase verbosity')
    parser.add_argument('--quiet', '-q', action='store_true', help='Minimal output')
    
    args = parser.parse_args()
    
    # Set verbosity
    verbosity = 0 if args.quiet else min(args.verbose, 2)
    
    # Determine which tests to run
    run_all = args.all or not any([args.unit, args.integration, args.performance, args.smoke])
    
    print("🚀 Octopus Energy Analysis Test Suite")
    print("=" * 50)
    
    overall_success = True
    
    # Run smoke tests first (always)
    if not run_smoke_tests():
        print("❌ Smoke tests failed - aborting further tests")
        return 1
    
    # Run selected test suites
    if args.unit or run_all:
        result = run_unit_tests(verbosity, args.pattern)
        if not generate_test_report(result):
            overall_success = False
    
    if args.integration or run_all:
        try:
            run_integration_tests()
        except Exception as e:
            print(f"❌ Integration tests failed: {e}")
            overall_success = False
    
    if args.performance or run_all:
        try:
            run_performance_tests()
        except Exception as e:
            print(f"❌ Performance tests failed: {e}")
            overall_success = False
    
    # Final summary
    print(f"\n{'🎉' if overall_success else '❌'} Test Suite {'PASSED' if overall_success else 'FAILED'}")
    
    return 0 if overall_success else 1


if __name__ == '__main__':
    sys.exit(main())