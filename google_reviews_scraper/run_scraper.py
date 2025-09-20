import argparse
import os
import subprocess
from report_generator import generate_report

def main():
    """
    Command-line interface for running the Google reviews scraper.
    """
    parser = argparse.ArgumentParser(description='Scrape Google reviews for a business')
    parser.add_argument('--business', '-b', required=True, help='Business name to search for')
    parser.add_argument('--location', '-l', help='Location of the business (city, state, etc.)')
    parser.add_argument('--report', '-r', action='store_true', help='Generate a report after scraping')
    
    args = parser.parse_args()
    
    # Build the scrapy command
    cmd = ['scrapy', 'crawl', 'google_reviews']
    
    # Add business name parameter
    cmd.extend(['-a', f'business_name="{args.business}"'])
    
    # Add location parameter if provided
    if args.location:
        cmd.extend(['-a', f'location="{args.location}"'])
    
    # Run the scraper
    print(f"Scraping reviews for: {args.business}")
    if args.location:
        print(f"Location: {args.location}")
    
    # Create output directory if it doesn't exist
    os.makedirs('output', exist_ok=True)
    
    # Execute the scrapy command
    process = subprocess.run(' '.join(cmd), shell=True)
    
    if process.returncode != 0:
        print("Error: Scraping failed.")
        return
    
    print("Scraping completed successfully.")
    
    # Generate report if requested
    if args.report:
        print("Generating report...")
        generate_report()

if __name__ == "__main__":
    main()