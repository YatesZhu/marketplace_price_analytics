"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import scrapy


class MarketplaceListingItem(scrapy.Item):
    product_title = scrapy.Field()
    current_price = scrapy.Field()
    shipping_cost = scrapy.Field()
    condition = scrapy.Field()
    category = scrapy.Field()
    item_url = scrapy.Field()
    item_id = scrapy.Field()
    crawl_time = scrapy.Field()
    search_keyword = scrapy.Field()
    currency = scrapy.Field()
    page_no = scrapy.Field()
    position_in_page = scrapy.Field()
    source_site = scrapy.Field()
    raw_price_text = scrapy.Field()
    raw_shipping_text = scrapy.Field()
    is_sponsored = scrapy.Field()
    crawl_batch_id = scrapy.Field()
