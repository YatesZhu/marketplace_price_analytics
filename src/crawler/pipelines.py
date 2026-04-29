"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


class MarketplacePriceAnalyticsPipeline:
    """
    Minimal item pipeline.

    The crawler writes raw JSONL through Scrapy FEEDS, so the pipeline only
    normalizes some obvious string whitespace before export.
    """

    def process_item(self, item, spider):
        for key, value in item.items():
            if isinstance(value, str):
                item[key] = value.strip()
        return item
