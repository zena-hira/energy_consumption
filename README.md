# Octopus Energy Usage Analysis Tools

A comprehensive suite of tools to analyze your energy consumption patterns since switching to Octopus Energy. Track monthly trends, compare year-over-year usage, and visualize your energy data with detailed charts and reports.

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Create virtual environment
python3 -m venv octopus_env
source octopus_env/bin/activate  # On Windows: octopus_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Your Account

**🔒 IMPORTANT: Your credentials will be kept secure and NOT committed to git**

Choose one of these methods:

#### Option A: Interactive Setup (Recommended)
```bash
python setup_octopus_analysis.py
```

#### Option B: Manual Configuration File
```bash
# Copy the sample and fill in your details
cp octopus_config.sample.json octopus_config.json
# Edit octopus_config.json with your actual credentials
```

#### Option C: Environment Variables
```bash
# Copy the sample and fill in your details  
cp .env.sample .env
# Edit .env with your actual credentials

# Or set directly:
export OCTOPUS_API_KEY="sk_live_your_key_here"
export OCTOPUS_MPAN="your_mpan_here"
export OCTOPUS_SERIAL="your_serial_here"
export OCTOPUS_START_DATE="2023-07-01"
```

You'll need:
- **Octopus Energy API key** (from Settings > API Access in your account)
- **Switch date** (when you joined Octopus Energy)

### 3. Run Analysis
```bash
# Monthly usage tracking (recommended)
python monthly_usage_tracker.py

# Before/after comparison
python octopus_energy_analyzer.py
```

## 📊 What You'll Get

### Monthly Usage Tracker
- **Year-by-month table**: Structured consumption data
- **Multiple visualizations**: 4-panel chart with year overlays
- **Daily consumption chart**: Individual daily values with 14-day rolling averages
- **Year-over-year comparison**: Vertical lines connecting same calendar days across years

### Generated Files
- `monthly_usage_analysis_overlay.png` - Four-panel monthly analysis with year overlays
- `daily_consumption_year_comparison.png` - Daily consumption with year-over-year comparison
- `monthly_usage_report.json` - Complete structured data export
- `octopus_config.json` - Your configuration (keep private!)

## 📈 Chart Types

### 1. Monthly Analysis (4-Panel Chart)
- **Top Left**: Monthly total consumption by year (line chart)
- **Top Right**: Average daily consumption by year (line chart)  
- **Bottom Left**: Seasonal comparison by year (grouped bar chart)
- **Bottom Right**: Monthly consumption heatmap across years

### 2. Daily Consumption Chart
- **Scatter dots**: Individual daily consumption values
- **Faint lines**: Connect daily dots within each year
- **Rolling average**: 14-day smoothed trend lines
- **Vertical lines**: Connect same calendar days across different years

### 3. Console Output
```
MONTHLY SUMS (kWh) BY YEAR
Month             2023      2024      2025
------------------------------------------
January                   2394.4    2772.3
February                  1719.5    1940.3
...
```

## 🔧 Configuration

### API Key Setup
1. Log into your Octopus Energy account
2. Navigate to **Settings > API Access**
3. Copy your API key (format: `sk_live_...`)

### Manual Configuration
Edit `octopus_config.json`:
```json
{
  "api_key": "sk_live_your_key_here",
  "mpan": "your_mpan_number",
  "serial_number": "your_meter_serial",
  "octopus_start_date": "2023-07-01"
}
```

## 📋 Features

### Data Analysis
- ✅ Monthly consumption totals and daily averages
- ✅ Year-over-year comparisons
- ✅ Seasonal trend analysis
- ✅ Rolling averages (14-day window)
- ✅ Peak and low usage identification
- ✅ Recent trend analysis (last 3 vs previous 3 months)

### Visualizations
- ✅ Multiple chart types with year overlays
- ✅ Daily consumption scatter plots
- ✅ Heatmap visualizations
- ✅ Rolling average trend lines
- ✅ Year-over-year connection lines

### Data Export
- ✅ Structured JSON reports
- ✅ High-resolution PNG charts (300 DPI)
- ✅ Console table output
- ✅ Detailed monthly breakdowns

## 🔍 Understanding Your Data

### Seasonal Patterns
- **Winter (Dec-Feb)**: Highest consumption due to heating
- **Summer (Jun-Aug)**: Lowest consumption 
- **Spring/Autumn**: Moderate consumption levels

### Key Metrics
- **Total consumption**: Cumulative kWh since joining Octopus
- **Average monthly**: Mean monthly consumption
- **Average daily**: Mean daily consumption across all periods
- **Peak month**: Highest consumption month and daily average
- **Low month**: Lowest consumption month and daily average

### Trend Analysis
- **Recent trend**: Compares last 3 months vs previous 3 months
- **Year-over-year**: Same month comparisons across different years
- **Rolling averages**: Smoothed trends to identify patterns

## 🛠 Troubleshooting

### Common Issues

**"API request failed: 401"**
- Check your API key is correct and active
- Ensure proper base64 encoding (handled automatically)

**"No data available"**
- Verify your meter has smart readings
- Check the date range isn't too recent
- Confirm MPAN and serial number are correct

**"Configuration missing"**
- Run `python setup_octopus_analysis.py` first
- Check `octopus_config.json` exists and is valid

**"Externally-managed-environment"**
- Use virtual environment: `python3 -m venv octopus_env`
- Activate it before installing packages

### Data Quality
- **Half-hourly readings**: Octopus provides 30-minute interval data
- **Smart meter required**: Analysis needs automated meter readings
- **Data availability**: Recent data may have 1-2 day delay

## 📁 File Structure

```
octopus-energy-analysis/
├── monthly_usage_tracker.py      # Main analysis tool
├── octopus_energy_analyzer.py    # Before/after comparison
├── setup_octopus_analysis.py     # Configuration helper
├── requirements.txt              # Python dependencies
├── README.md                     # This documentation
├── octopus_config.json          # Your configuration
├── octopus_env/                 # Virtual environment
└── Generated Files:
    ├── monthly_usage_analysis_overlay.png
    ├── daily_consumption_year_comparison.png
    └── monthly_usage_report.json
```

## 🔒 Privacy & Security

- **Credentials Protected**: Configuration files are automatically ignored by git
- **Multiple Config Options**: Use config files, environment variables, or interactive setup
- **Local Processing**: All analysis runs locally on your machine
- **No Data Sharing**: Your consumption data stays on your computer
- **Octopus API**: Uses official Octopus Energy REST API

**See [SECURITY.md](SECURITY.md) for detailed security guidelines**

## 📊 Sample Output

### Console Report
```
OVERALL SUMMARY:
  Period: 25 months since switching to Octopus
  Total consumption: 30557.2 kWh
  Average monthly usage: 1222.3 kWh
  Average daily usage: 42.0 kWh/day

HIGHEST USAGE:
  January 2025: 2772.3 kWh (89.4 kWh/day average)

LOWEST USAGE:
  June 2025: 367.6 kWh (12.3 kWh/day average)

RECENT TREND (last 3 months vs previous 3):
  Recent average: 19.0 kWh/day
  Previous average: 14.1 kWh/day
  Change: +34.9%
```

## 🤝 Contributing

Feel free to enhance these tools:
- Add gas consumption analysis
- Include cost calculations with tariff data
- Add export to CSV functionality
- Create additional visualization types

## 📄 License

This project is for personal use with your own Octopus Energy data. Respect Octopus Energy's API terms of service.