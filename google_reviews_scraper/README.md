# Google Reviews Scraper

A web scraping application built with Scrapy to collect Google reviews for businesses and generate reports.

## Features

- Scrape Google reviews for any business
- Extract business information (name, address, rating)
- Collect reviewer names, ratings, dates, and review text
- Export data to CSV and JSON formats
- Generate summary reports with statistics
- Create rating distribution charts

## Requirements

- Python 3.6+
- Scrapy
- pandas
- matplotlib

## Installation

1. Clone this repository
2. Install the required packages:

```
pip install scrapy pandas matplotlib
```

## Usage

### Basic Usage

Run the scraper with the command-line interface:

```
python run_scraper.py --business "Business Name" --location "City, State" --report
```

Arguments:
- `--business` or `-b`: Business name to search for (required)
- `--location` or `-l`: Location of the business (optional)
- `--report` or `-r`: Generate a report after scraping (optional)

### Advanced Usage

You can also run the scraper directly with Scrapy:

```
scrapy crawl google_reviews -a business_name="Business Name" -a location="City, State"
```

## Output

The scraper generates the following outputs:

1. **CSV File**: `output/[business_name]_[timestamp].csv`
2. **JSON File**: `output/[business_name]_[timestamp].json`
3. **Report** (if enabled): `reports/[business_name]_[timestamp]_report.txt`
4. **Chart** (if enabled): `reports/[business_name]_[timestamp]_chart.png`

## Report Example

The report includes:
- Business information (name, address, overall rating)
- Review statistics (count, average rating)
- Rating distribution
- Top 5 most recent reviews

## Notes

- Google may block automated requests. Use responsibly and respect robots.txt.
- The scraper may need adjustments as Google's HTML structure changes.
- For educational purposes only. Check Google's Terms of Service before use.