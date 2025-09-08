# GA Lottery Scraper

A comprehensive web scraper designed to find hidden games and prizes on the Georgia Lottery website by capturing network traffic and analyzing API responses.

## Features

- **Network Traffic Capture**: Uses Playwright to capture all network responses
- **Smart Filtering**: Automatically filters for lottery-related data
- **Enhanced Detection**: Looks for hidden games, remaining prizes, and unpublished content
- **Data Analysis**: Comprehensive analysis of captured data
- **Respectful Scraping**: Includes delays and realistic browser behavior

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
playwright install chromium
```

2. Run the scraper:
```bash
python recorder.py
```

3. Analyze results:
```bash
python analyzer.py
```

## Files

- `recorder.py` - Main scraper that captures network traffic
- `analyzer.py` - Analyzes captured data for hidden content
- `network_dumps/` - Directory containing captured responses
- `requirements.txt` - Python dependencies

## How It Works

1. **Browser Automation**: Opens a real browser and visits target pages
2. **Network Monitoring**: Captures all network responses (JSON, API calls, etc.)
3. **Smart Filtering**: Only saves responses that contain lottery-related data
4. **Data Analysis**: Analyzes captured data for hidden games and prizes
5. **Report Generation**: Creates detailed reports of findings

## Target Pages

- Scratchers main page
- Active games
- Top prizes claimed
- Remaining prizes
- Odds information

## Legal Notice

This tool is for educational and research purposes. Please ensure you comply with the website's terms of service and applicable laws when using this scraper.
