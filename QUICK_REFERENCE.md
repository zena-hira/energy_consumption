# Quick Reference Guide

## 🚀 Getting Started (5 minutes)

```bash
# 1. Setup
python3 -m venv octopus_env && source octopus_env/bin/activate
pip install requests pandas matplotlib numpy seaborn

# 2. Configure
python setup_octopus_analysis.py
# Enter your API key and switch date when prompted

# 3. Analyze
python monthly_usage_tracker.py
```

## 📊 Output Files

| File | Description |
|------|-------------|
| `monthly_usage_analysis_overlay.png` | 4-panel monthly analysis with year overlays |
| `daily_consumption_year_comparison.png` | Daily dots with year-over-year comparison lines |
| `monthly_usage_report.json` | Complete structured data export |

## 🔧 Configuration File

**Location**: `octopus_config.json`

```json
{
  "api_key": "sk_live_your_key_here",
  "mpan": "1900091197530", 
  "serial_number": "23E5032553",
  "octopus_start_date": "2023-07-01"
}
```

## 📈 Chart Types Quick Guide

### Monthly Analysis (4 Panels)
1. **Top Left**: Monthly totals by year (line chart)
2. **Top Right**: Daily averages by year (line chart)  
3. **Bottom Left**: Seasonal comparison (grouped bars)
4. **Bottom Right**: Consumption heatmap

### Daily Analysis
- **Dots**: Individual daily consumption
- **Lines**: 14-day rolling averages
- **Vertical lines**: Same-day year comparisons

## 🔍 Key Metrics Explained

| Metric | Description | Typical Range |
|--------|-------------|---------------|
| **Daily Average** | kWh per day | 10-100 kWh |
| **Monthly Total** | kWh per month | 300-3000 kWh |
| **Seasonal Variation** | Winter vs Summer | 2-5x difference |
| **Rolling Average** | 14-day smoothed trend | Follows seasonal pattern |

## 🎯 Common Use Cases

### Find Your Peak Usage
```
Look for: Highest bars in monthly chart
Typical: January/February (heating season)
```

### Identify Efficiency Improvements
```
Look for: Downward trends in rolling averages
Compare: Same months across different years
```

### Seasonal Pattern Analysis
```
Look for: Consistent winter peaks, summer lows
Compare: Year-over-year seasonal differences
```

## 🛠 Troubleshooting Quick Fixes

| Problem | Solution |
|---------|----------|
| `API request failed: 401` | Check API key in config file |
| `No data available` | Verify MPAN/serial numbers |
| `Configuration missing` | Run `setup_octopus_analysis.py` |
| `externally-managed-environment` | Use virtual environment |
| Charts don't display | Install matplotlib backend |

## 📋 Command Cheat Sheet

```bash
# Full analysis
python monthly_usage_tracker.py

# Setup/reconfigure  
python setup_octopus_analysis.py

# Before/after comparison
python octopus_energy_analyzer.py

# Check configuration
cat octopus_config.json

# View generated files
ls -la *.png *.json
```

## 🔄 Update Your Analysis

```bash
# Activate environment
source octopus_env/bin/activate

# Run latest analysis (includes new data)
python monthly_usage_tracker.py

# Charts automatically include latest data
```

## 📊 Reading Your Data

### Console Output Format
```
Month             2023      2024      2025
------------------------------------------
January                   2394.4    2772.3
February                  1719.5    1940.3
```

### Understanding Trends
- **Increasing**: Values go up year-over-year
- **Decreasing**: Values go down year-over-year  
- **Seasonal**: Regular winter/summer patterns
- **Anomalies**: Unusual spikes or drops

## 🎨 Customization Options

### Change Rolling Average Window
```python
# In monthly_usage_tracker.py, line ~XXX
rolling_avg = year_data['consumption'].rolling(window=14, center=True).mean()
# Change 14 to desired number of days
```

### Modify Chart Colors
```python
# In create_monthly_chart(), modify colors array
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
```

### Adjust Chart Size
```python
# Modify figsize parameter
plt.figure(figsize=(15, 10))  # width, height in inches
```

## 📱 Sharing Your Results

### High-Quality Images
- Charts saved at 300 DPI (publication quality)
- PNG format (universal compatibility)
- Transparent backgrounds where appropriate

### Data Export
- JSON format for further analysis
- Structured monthly data
- Easy import into Excel/Google Sheets

## 🔒 Privacy Notes

- ✅ All processing happens locally
- ✅ No data sent to external services  
- ✅ API key stays on your machine
- ⚠️ Keep `octopus_config.json` private
- ⚠️ Don't share API keys

## 📞 Getting Help

### Check These First
1. API key is correct and active
2. Virtual environment is activated
3. All dependencies installed
4. Configuration file exists and valid

### Common Data Issues
- **Recent data delay**: Octopus updates with 1-2 day lag
- **Missing readings**: Some meters have gaps in data
- **Timezone handling**: All times converted to UTC automatically

### Performance Tips
- **Large datasets**: Analysis handles 2+ years efficiently
- **Memory usage**: Restart if processing very large ranges
- **Chart generation**: May take 10-30 seconds for complex charts