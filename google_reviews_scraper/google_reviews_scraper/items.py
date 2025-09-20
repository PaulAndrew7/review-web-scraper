# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class GoogleReviewItem(scrapy.Item):
    business_name = scrapy.Field()
    address = scrapy.Field()
    overall_rating = scrapy.Field()
    total_reviews = scrapy.Field()
    reviewer_name = scrapy.Field()
    review_date = scrapy.Field()
    review_rating = scrapy.Field()
    review_text = scrapy.Field()
