"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_CORE_COLUMNS = [
    "product_title",
    "current_price",
    "shipping_cost",
    "condition",
    "category",
    "item_url",
    "item_id",
    "crawl_time",
    "search_keyword",
    "currency",
    "page_no",
    "position_in_page",
    "source_site",
    "raw_price_text",
    "raw_shipping_text",
    "is_sponsored",
    "crawl_batch_id",
]

CLEANED_COLUMNS = [
    "product_title",
    "current_price_num",
    "shipping_cost_num",
    "total_cost",
    "condition_std",
    "category_std",
    "item_url",
    "item_id",
    "search_keyword",
    "currency",
    "crawl_time",
    "crawl_date",
    "crawl_batch_id",
    "shipping_type",
    "price_bucket",
    "listing_key",
    "is_price_outlier",
    "is_low_price_high_shipping",
    "is_valid_record",
    "data_issue",
    "raw_price_text",
    "raw_shipping_text",
    "page_no",
    "position_in_page",
    "source_site",
    "is_sponsored",
]
