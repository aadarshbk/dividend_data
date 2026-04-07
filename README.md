# Sharesansar Dividend History Scraper

This script scrapes dividend history data from Sharesansar company pages using Selenium.

## Features

* Opens each company page automatically
* Clicks the **Cash Dividend** tab
* Sets table display to **50 entries**
* Handles pagination to collect all available rows
* Skips companies with no dividend data
* Exports clean CSV output

## Requirements

Install dependencies:

```bash
pip install selenium pandas webdriver-manager
```

## Run Script

```bash
python fetcher.py
```

## Output

A CSV file is generated automatically:

```bash
mf_dividend_history_YYYYMMDD_HHMMSS.csv
```

## Configuration

Edit the `SYMBOLS` list inside the script to change target companies.

Example:

```python
SYMBOLS = ["BNL", "BNT", "UNL"]
```

## Notes

* Chrome browser must be installed
* ChromeDriver is managed automatically by `webdriver-manager`
