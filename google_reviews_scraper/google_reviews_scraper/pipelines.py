# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import json
import csv
import os
from datetime import datetime


class CSVExportPipeline:
    def __init__(self):
        self.file = None
        self.csv_writer = None
        self.count = 0
        
    def open_spider(self, spider):
        # Create output directory if it doesn't exist
        os.makedirs('output', exist_ok=True)
        
        # Generate filename with timestamp and business name
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        business_name = getattr(spider, 'business_name', 'unknown').replace(' ', '_')
        filename = f'output/{business_name}_{timestamp}.csv'
        
        self.file = open(filename, 'w', newline='', encoding='utf-8')
        self.csv_writer = csv.writer(self.file)
        
        # Write header row
        self.csv_writer.writerow([
            'Business Name', 'Address', 'Overall Rating', 'Total Reviews',
            'Reviewer Name', 'Review Date', 'Review Rating', 'Review Text'
        ])
        
    def close_spider(self, spider):
        if self.file:
            self.file.close()
            spider.logger.info(f"Exported {self.count} reviews to CSV")
        
    def process_item(self, item, spider):
        # Write item to CSV
        self.csv_writer.writerow([
            item.get('business_name', ''),
            item.get('address', ''),
            item.get('overall_rating', ''),
            item.get('total_reviews', ''),
            item.get('reviewer_name', ''),
            item.get('review_date', ''),
            item.get('review_rating', ''),
            item.get('review_text', '')
        ])
        self.count += 1
        return item


class JSONExportPipeline:
    def __init__(self):
        self.items = []
        
    def open_spider(self, spider):
        pass
        
    def close_spider(self, spider):
        # Create output directory if it doesn't exist
        os.makedirs('output', exist_ok=True)
        
        # Generate filename with timestamp and business name
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        business_name = getattr(spider, 'business_name', 'unknown').replace(' ', '_')
        filename = f'output/{business_name}_{timestamp}.json'
        
        # Write all items to JSON file
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.items, f, ensure_ascii=False, indent=4)
            
        spider.logger.info(f"Exported {len(self.items)} reviews to JSON")
        
    def process_item(self, item, spider):
        # Add item to list
        self.items.append(dict(item))
        return item
