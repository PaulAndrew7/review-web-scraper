import scrapy
import json
import re
from urllib.parse import urlencode
from ..items import GoogleReviewItem


class GoogleReviewsSpider(scrapy.Spider):
    name = "google_reviews"
    allowed_domains = ["google.com", "maps.google.com"]
    
    def __init__(self, business_name=None, location=None, *args, **kwargs):
        super(GoogleReviewsSpider, self).__init__(*args, **kwargs)
        self.business_name = business_name
        self.location = location
        
    def start_requests(self):
        if not self.business_name:
            self.logger.error("Business name is required")
            return
            
        # Format the search query
        query = f"{self.business_name}"
        if self.location:
            query += f" {self.location}"
            
        # Create the Google Maps search URL
        params = {
            'q': query,
            'tbm': 'map'
        }
        url = f"https://www.google.com/search?{urlencode(params)}"
        
        yield scrapy.Request(
            url=url,
            callback=self.parse_search_results,
            meta={'business_name': self.business_name}
        )
        
    def parse_search_results(self, response):
        # Extract the business listing URL from search results
        business_links = response.css('a.L48Cpd::attr(href)').getall()
        
        if not business_links:
            self.logger.warning("No business listings found")
            return
            
        # Follow the first business listing
        yield response.follow(
            url=business_links[0],
            callback=self.parse_business_page,
            meta={'business_name': response.meta['business_name']}
        )
        
    def parse_business_page(self, response):
        # Extract business information
        business_name = response.css('h1.DUwDvf::text').get() or response.meta['business_name']
        address = response.css('div[data-tooltip="Copy address"] ::text').get()
        rating = response.css('div.F7nice span::text').get()
        total_reviews = response.css('span.F7nice span::text').get()
        
        # Find the "Reviews" section and follow it
        reviews_link = response.css('a[data-tab-index="1"]::attr(href)').get()
        
        if reviews_link:
            yield response.follow(
                url=reviews_link,
                callback=self.parse_reviews,
                meta={
                    'business_name': business_name,
                    'address': address,
                    'rating': rating,
                    'total_reviews': total_reviews
                }
            )
        
    def parse_reviews(self, response):
        # Extract review information
        reviews = response.css('div.jftiEf')
        
        for review in reviews:
            reviewer_name = review.css('div.d4r55::text').get()
            review_date = review.css('span.rsqaWe::text').get()
            review_rating = len(review.css('span.kvMYJc'))
            review_text = review.css('span.wiI7pd::text').get()
            
            yield {
                'business_name': response.meta['business_name'],
                'address': response.meta.get('address'),
                'overall_rating': response.meta.get('rating'),
                'total_reviews': response.meta.get('total_reviews'),
                'reviewer_name': reviewer_name,
                'review_date': review_date,
                'review_rating': review_rating,
                'review_text': review_text
            }
            
        # Check for pagination and follow next page
        next_page = response.css('button[aria-label="Next page"]::attr(jsaction)').get()
        if next_page and 'disabled' not in next_page:
            next_page_url = response.css('button[aria-label="Next page"]::attr(data-url)').get()
            if next_page_url:
                yield response.follow(
                    url=next_page_url,
                    callback=self.parse_reviews,
                    meta=response.meta
                )
