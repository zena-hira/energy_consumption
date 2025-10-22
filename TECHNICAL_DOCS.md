# Technical Documentation

## Architecture Overview

The Octopus Energy analysis tools consist of three main components:

### Core Components

1. **OctopusEnergyAPI** - API client for Octopus Energy REST API
2. **MonthlyUsageAnalyzer** - Data processing and analysis engine  
3. **Visualization Engine** - Chart generation and data presentation

## API Client (`OctopusEnergyAPI`)

### Authentication
```python
# Base64 encoding for HTTP Basic Auth
auth_string = f"{api_key}:"
encoded_auth = base64.b64encode(auth_string.encode()).decode()
headers = {'Authorization': f'Basic {encoded_auth}'}
```

### Endpoints Used
- **Consumption Data**: `/v1/electricity-meter-points/{mpan}/meters/{serial}/consumption/`
- **Account Info**: `/v1/accounts/`

### Rate Limiting
- Octopus API has generous rate limits
- Pagination handled automatically with `page_size=25000`
- Follows `next` URLs for complete data retrieval

## Data Processing Pipeline

### 1. Data Retrieval
```python
def get_consumption_data(mpan, serial, period_from, period_to):
    # Fetches half-hourly consumption readings
    # Returns list of dicts with interval_start, interval_end, consumption
```

### 2. Data Transformation
```python
# Convert to pandas DataFrame
df = pd.DataFrame(data)
df['interval_start'] = pd.to_datetime(df['interval_start'], utc=True)
df['consumption'] = pd.to_numeric(df['consumption'])

# Extract time components
df['date'] = df['interval_start'].dt.date
df['year'] = df['interval_start'].dt.year
df['month'] = df['interval_start'].dt.month
df['year_month'] = df['interval_start'].dt.to_period('M')
```

### 3. Aggregation
```python
# Daily totals
daily_data = df.groupby(['date', 'year']).agg({
    'consumption': 'sum'
}).reset_index()

# Monthly statistics
monthly_stats = df.groupby('year_month').agg({
    'consumption': ['sum', 'count'],
    'date': ['min', 'max']
}).round(2)
```

## Visualization Architecture

### Chart Types

#### 1. Year Overlay Charts
```python
# Create pivot table for year comparison
pivot_table = monthly_stats.pivot(index='month', columns='year', values='total_kwh')

# Plot each year as separate line
for year in years:
    year_data = pivot_table[year].dropna()
    plt.plot(year_data.index, year_data.values, label=year)
```

#### 2. Daily Consumption with Rolling Average
```python
# 14-day rolling average
year_data['rolling_avg'] = year_data['consumption'].rolling(window=14, center=True).mean()

# Scatter plot for daily values
plt.scatter(day_of_year, consumption, alpha=0.7)

# Line plot for rolling average
plt.plot(day_of_year, rolling_avg, linewidth=3)
```

#### 3. Year-over-Year Comparison Lines
```python
# Connect same calendar days across years
for day_of_year in range(1, 366):
    day_values = pivot_data.loc[day_of_year].dropna()
    if len(day_values) > 1:
        plt.plot([day_of_year, day_of_year], 
                [min(day_values), max(day_values)],
                color='gray', alpha=0.2)
```

## Data Structures

### Configuration Schema
```json
{
  "api_key": "string",           // Octopus Energy API key
  "mpan": "string",              // Meter Point Administration Number
  "serial_number": "string",     // Electricity meter serial
  "octopus_start_date": "string" // ISO date format YYYY-MM-DD
}
```

### API Response Schema
```json
{
  "count": "integer",
  "next": "string|null",
  "previous": "string|null", 
  "results": [
    {
      "consumption": "float",           // kWh consumed in interval
      "interval_start": "string",       // ISO datetime
      "interval_end": "string"          // ISO datetime
    }
  ]
}
```

### Monthly Statistics Schema
```python
{
  'total_consumption_kwh': float,    # Monthly total
  'days': int,                       # Days in period
  'average_daily_kwh': float,        # Daily average
  'readings_count': int              # Number of readings
}
```

## Performance Considerations

### Memory Usage
- Large datasets (25+ months) can use significant memory
- Pandas operations are memory-efficient for time series
- Consider chunking for very large date ranges

### API Efficiency
- Single API call per analysis run
- Caches data in DataFrame for multiple chart generation
- Pagination handled transparently

### Chart Rendering
- High DPI (300) for publication quality
- Multiple subplots in single figure for efficiency
- Matplotlib backend optimization for large datasets

## Error Handling

### API Errors
```python
if response.status_code != 200:
    raise Exception(f"API request failed: {response.status_code} - {response.text}")
```

### Data Validation
```python
# Check for empty datasets
if df.empty:
    print("No consumption data found!")
    return None

# Validate date ranges
if not before_df.empty and 'interval_start' in before_df.columns:
    before_df['interval_start'] = pd.to_datetime(before_df['interval_start'], utc=True)
```

### Configuration Validation
```python
if not all([API_KEY, MPAN, SERIAL_NUMBER, OCTOPUS_START_DATE]):
    print("Configuration missing! Please run setup first.")
    return
```

## Extensibility

### Adding New Chart Types
1. Create method in `MonthlyUsageAnalyzer` class
2. Follow naming convention: `create_*_chart()`
3. Use consistent color scheme and styling
4. Save with descriptive filename

### Adding New Metrics
1. Extend aggregation in `analyze_monthly_trends()`
2. Update report generation in `generate_monthly_report()`
3. Add to JSON export schema

### Supporting Gas Data
```python
# Gas endpoint (similar pattern)
url = f"{base_url}/v1/gas-meter-points/{mprn}/meters/{serial}/consumption/"
```

## Dependencies

### Core Libraries
- **requests**: HTTP client for API calls
- **pandas**: Data manipulation and analysis
- **matplotlib**: Chart generation and visualization
- **numpy**: Numerical operations for trend analysis

### Optional Enhancements
- **seaborn**: Statistical visualization (currently imported but minimal usage)
- **plotly**: Interactive charts (potential future enhancement)
- **scipy**: Advanced statistical analysis

## Testing Considerations

### Unit Tests
```python
# Mock API responses
@patch('requests.get')
def test_consumption_data_retrieval(mock_get):
    mock_get.return_value.json.return_value = sample_response
    # Test data processing logic
```

### Integration Tests
```python
# Test with real API (requires valid credentials)
def test_real_api_integration():
    # Use test account or limited date range
```

### Data Validation Tests
```python
def test_data_aggregation():
    # Verify monthly totals match daily sums
    # Check rolling average calculations
```

## Security Best Practices

### API Key Handling
- Never commit API keys to version control
- Use environment variables or config files
- Validate key format before API calls

### Data Privacy
- All processing happens locally
- No data transmitted to third parties
- Configuration files should be in .gitignore

### Input Validation
```python
# Validate date formats
try:
    datetime.strptime(switch_date, '%Y-%m-%d')
except ValueError:
    print("Invalid date format. Please use YYYY-MM-DD")
```

## Deployment Considerations

### Environment Setup
- Python 3.8+ recommended
- Virtual environment isolation
- Platform-specific installation instructions

### File Permissions
- Configuration files should be readable only by user
- Generated charts can be world-readable
- Log files (if added) should be user-only

### Cross-Platform Compatibility
- Path handling uses `os.path` or `pathlib`
- Date/time handling respects system timezone
- Chart display works on headless systems (save-only mode)