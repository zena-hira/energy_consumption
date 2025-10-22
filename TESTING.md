# Testing Documentation

## Overview

The Octopus Energy Analysis Tools include a comprehensive test suite to ensure reliability and correctness. The tests cover unit testing, integration testing, performance testing, and configuration validation.

## Test Structure

```
tests/
├── test_octopus_analyzer.py    # Main test suite
├── test_setup.py               # Setup script tests
├── test_config.py              # Test utilities and data generators
├── run_tests.py                # Test runner with multiple modes
├── pytest.ini                  # Pytest configuration
└── TESTING.md                  # This documentation
```

## Running Tests

### Quick Start
```bash
# Install testing dependencies
pip install pytest pytest-cov pytest-mock

# Run all tests
python run_tests.py

# Run with pytest
pytest
```

### Test Categories

#### 1. Smoke Tests (Quick Validation)
```bash
python run_tests.py --smoke
```
- Import validation
- Basic object instantiation
- Configuration file handling
- **Duration**: ~5 seconds

#### 2. Unit Tests (Core Functionality)
```bash
python run_tests.py --unit
```
- API client functionality
- Data processing logic
- Chart generation
- Error handling
- **Duration**: ~30 seconds

#### 3. Integration Tests (End-to-End)
```bash
python run_tests.py --integration
```
- Full analysis pipeline
- Mock API interactions
- File I/O operations
- **Duration**: ~60 seconds

#### 4. Performance Tests (Large Datasets)
```bash
python run_tests.py --performance
```
- Large dataset processing
- Memory usage validation
- Processing speed benchmarks
- **Duration**: ~120 seconds

### Advanced Options

```bash
# Filter tests by pattern
python run_tests.py --pattern "api"

# Increase verbosity
python run_tests.py --verbose --verbose

# Quiet mode
python run_tests.py --quiet

# Run specific test with pytest
pytest test_octopus_analyzer.py::TestOctopusEnergyAPI::test_api_initialization -v
```

## Test Coverage

### Core Components Tested

| Component | Coverage | Test Types |
|-----------|----------|------------|
| `OctopusEnergyAPI` | 95% | Unit, Integration |
| `MonthlyUsageAnalyzer` | 90% | Unit, Integration, Performance |
| `EnergyUsageAnalyzer` | 85% | Unit, Integration |
| Configuration Handling | 100% | Unit |
| Data Validation | 95% | Unit |
| Chart Generation | 80% | Unit, Integration |

### Test Scenarios

#### API Client Tests
- ✅ Authentication header encoding
- ✅ Successful data retrieval
- ✅ Error response handling
- ✅ Pagination handling
- ✅ Rate limiting scenarios

#### Data Processing Tests
- ✅ DataFrame creation and validation
- ✅ Date/time parsing
- ✅ Monthly aggregation
- ✅ Rolling average calculation
- ✅ Empty dataset handling

#### Configuration Tests
- ✅ File creation and loading
- ✅ Validation logic
- ✅ Error scenarios
- ✅ Environment variable handling

#### Chart Generation Tests
- ✅ File creation verification
- ✅ Data visualization accuracy
- ✅ Multiple chart types
- ✅ Error handling

## Mock Data and Fixtures

### Test Data Generator
```python
from test_config import TestDataGenerator

generator = TestDataGenerator()

# Generate realistic consumption data
data = generator.generate_consumption_data(
    start_date="2023-01-01",
    end_date="2023-12-31",
    seasonal_pattern=True
)

# Generate monthly statistics
stats = generator.generate_monthly_stats([2023, 2024])
```

### Mock API Responses
```python
from test_config import MockAPIResponse, SAMPLE_API_RESPONSE

# Create mock response
mock_response = MockAPIResponse(
    data=SAMPLE_API_RESPONSE['results'],
    status_code=200
)

# Error scenarios
error_response = MockAPIResponse(
    data=[],
    status_code=401,
    error_text="Unauthorized"
)
```

## Continuous Integration

### GitHub Actions Example
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Run tests
      run: |
        python run_tests.py --all
```

### Pre-commit Hooks
```bash
# Install pre-commit
pip install pre-commit

# Add to .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: tests
        name: Run tests
        entry: python run_tests.py --smoke
        language: system
        pass_filenames: false
```

## Performance Benchmarks

### Expected Performance
| Operation | Dataset Size | Expected Time | Memory Usage |
|-----------|--------------|---------------|--------------|
| Data Loading | 1 year (17,520 readings) | < 2 seconds | < 50 MB |
| Monthly Aggregation | 2 years (35,040 readings) | < 1 second | < 100 MB |
| Chart Generation | 2 years | < 5 seconds | < 200 MB |
| Full Analysis | 2 years | < 10 seconds | < 300 MB |

### Performance Test Results
```bash
python run_tests.py --performance

# Expected output:
# Generating large test dataset...
# Generated 35040 consumption readings
# Data processing: 1.23 seconds
# Aggregation: 0.45 seconds
# Daily totals calculated: 730
# ✓ All performance tests passed
```

## Test Data Validation

### Consumption Data Validation
```python
from test_config import TestAssertions

# Validate API response data
TestAssertions.assert_consumption_data_valid(api_response_data)

# Validate monthly statistics
TestAssertions.assert_monthly_stats_valid(monthly_stats_df)

# Validate chart file creation
TestAssertions.assert_chart_files_created(['chart1.png', 'chart2.png'])
```

### Data Quality Checks
- ✅ Non-negative consumption values
- ✅ Reasonable consumption ranges (0-1000 kWh per 30min)
- ✅ Valid timestamp formats
- ✅ Consistent data types
- ✅ No missing required fields

## Debugging Tests

### Running Individual Tests
```bash
# Run specific test class
python -m unittest test_octopus_analyzer.TestOctopusEnergyAPI -v

# Run specific test method
python -m unittest test_octopus_analyzer.TestOctopusEnergyAPI.test_api_initialization -v

# Run with pdb debugger
python -m pdb -m unittest test_octopus_analyzer.TestOctopusEnergyAPI.test_api_initialization
```

### Test Output Analysis
```bash
# Detailed failure information
python run_tests.py --verbose --verbose

# Generate coverage report
pytest --cov=monthly_usage_tracker --cov-report=html
open htmlcov/index.html
```

## Common Test Issues

### Import Errors
```bash
# Ensure modules are in Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or run from project root
cd /path/to/octopus-energy-analysis
python run_tests.py
```

### Mock API Issues
```bash
# Verify mock setup
python -c "from unittest.mock import Mock; print('Mock available')"

# Check test data generation
python -c "from test_config import TestDataGenerator; print('Test data generator working')"
```

### Chart Generation Issues
```bash
# Install matplotlib backend
pip install matplotlib[gui]

# Or use non-interactive backend
export MPLBACKEND=Agg
python run_tests.py
```

## Adding New Tests

### Test Structure Template
```python
import unittest
from unittest.mock import patch, Mock

class TestNewFeature(unittest.TestCase):
    """Test new feature functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_data = create_test_data()
    
    def tearDown(self):
        """Clean up after tests"""
        cleanup_test_files()
    
    def test_feature_success(self):
        """Test successful feature operation"""
        result = new_feature(self.test_data)
        self.assertIsNotNone(result)
    
    def test_feature_error_handling(self):
        """Test feature error handling"""
        with self.assertRaises(ValueError):
            new_feature(invalid_data)
```

### Best Practices
1. **Descriptive test names**: `test_api_handles_rate_limiting_gracefully`
2. **Arrange-Act-Assert pattern**: Setup, execute, verify
3. **Mock external dependencies**: API calls, file I/O, network requests
4. **Test edge cases**: Empty data, invalid inputs, error conditions
5. **Use fixtures**: Reusable test data and setup
6. **Clean up**: Remove temporary files and reset state

## Test Maintenance

### Regular Tasks
- [ ] Update test data when API changes
- [ ] Add tests for new features
- [ ] Review and update performance benchmarks
- [ ] Maintain mock data accuracy
- [ ] Update documentation

### Monitoring Test Health
```bash
# Run tests regularly
python run_tests.py --all

# Check coverage trends
pytest --cov=. --cov-report=term-missing

# Performance regression testing
python run_tests.py --performance > performance.log
```

## Troubleshooting

### Common Solutions

**Tests fail with import errors**
```bash
pip install -r requirements.txt
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

**Mock API tests fail**
```bash
pip install pytest-mock
# Verify mock setup in test_config.py
```

**Chart generation tests fail**
```bash
pip install matplotlib seaborn
export MPLBACKEND=Agg  # Use non-interactive backend
```

**Performance tests timeout**
```bash
# Reduce dataset size in test_config.py
# Or increase timeout in pytest.ini
```

For additional help, check the test output logs and error messages for specific guidance.