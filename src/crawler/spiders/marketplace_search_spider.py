"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import json
from pathlib import Path

import scrapy
from parsel import Selector

from src.crawler.items import MarketplaceListingItem
from src.crawler.utils.html_saver import save_html
from src.crawler.utils.parse_helpers import looks_like_listing_url, parse_result_card
from src.crawler.utils.url_builder import build_search_url
from src.fallback.playwright_fetcher import fetch_html
from src.common.time_utils import now_iso


class MarketplaceSearchSpider(scrapy.Spider):
    name = "marketplace_search"
    allowed_domains = ["public-marketplace.example"]
    handle_httpstatus_list = [503]

    def __init__(
        self,
        target_json: str | None = None,
        base_search_url: str = "https://public-marketplace.example/search",
        page_size: str = "60",
        save_html_snapshot: str = "false",
        use_playwright_fallback: str = "false",
        html_snapshot_dir: str = "data/raw/html_snapshot",
        failed_pages_dir: str = "data/raw/failed_pages",
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        if not target_json:
            raise ValueError("The spider requires a target_json argument.")

        self.target = json.loads(target_json)
        self.base_search_url = base_search_url
        self.page_size = int(page_size)
        self.save_html_snapshot = str(save_html_snapshot).lower() == "true"
        self.use_playwright_fallback = str(use_playwright_fallback).lower() == "true"
        self.html_snapshot_dir = Path(html_snapshot_dir)
        self.failed_pages_dir = Path(failed_pages_dir)

        self.keyword = self.target["keyword"]
        self.category = self.target.get("category")
        self.max_pages = int(self.target.get("max_pages", 1))
        self.sold_only = bool(self.target.get("sold_only", False))
        self.sort = self.target.get("sort", "best_match")
        self.crawl_batch_id = self.target["crawl_batch_id"]
        self.timezone = self.target.get("timezone", "America/Los_Angeles")

    def start_requests(self):
        url = build_search_url(
            base_search_url=self.base_search_url,
            keyword=self.keyword,
            page_no=1,
            sold_only=self.sold_only,
            page_size=self.page_size,
            sort=self.sort,
        )
        yield scrapy.Request(url=url, callback=self.parse, cb_kwargs={"page_no": 1})

    def parse(self, response: scrapy.http.Response, page_no: int):
        self.logger.info("Parsing keyword=%s page=%s url=%s status=%s", self.keyword, page_no, response.url, response.status)

        if self.save_html_snapshot:
            snapshot_path = self.html_snapshot_dir / f"{self.crawl_batch_id}_{self.keyword.replace(' ', '_')}_p{page_no}.html"
            save_html(response.text, snapshot_path)

        cards = response.css(".s-item")
        if (response.status >= 500 or not cards) and self.use_playwright_fallback:
            self.logger.warning("Scrapy response unusable (status=%s, cards=%s). Trying Playwright fallback: %s", response.status, len(cards), response.url)
            html = fetch_html(response.url)
            selector = Selector(text=html)
            cards = selector.css(".s-item")
            if self.save_html_snapshot:
                snapshot_path = self.html_snapshot_dir / f"{self.crawl_batch_id}_{self.keyword.replace(' ', '_')}_p{page_no}_playwright.html"
                save_html(html, snapshot_path)

        if not cards:
            failed_path = self.failed_pages_dir / f"{self.crawl_batch_id}_{self.keyword.replace(' ', '_')}_p{page_no}.html"
            save_html(response.text, failed_path)
            self.logger.warning("No cards found for keyword=%s page=%s", self.keyword, page_no)

        emitted = 0
        for position, card in enumerate(cards, start=1):
            parsed = parse_result_card(card)
            if not looks_like_listing_url(parsed.get("item_url")):
                continue
            if not parsed.get("product_title"):
                continue

            item = MarketplaceListingItem()
            item["product_title"] = parsed.get("product_title")
            item["current_price"] = parsed.get("current_price")
            item["shipping_cost"] = parsed.get("shipping_cost")
            item["condition"] = parsed.get("condition")
            item["category"] = self.category
            item["item_url"] = parsed.get("item_url")
            item["item_id"] = parsed.get("item_id")
            item["crawl_time"] = now_iso(self.timezone)
            item["search_keyword"] = self.keyword
            item["currency"] = "USD"
            item["page_no"] = page_no
            item["position_in_page"] = position
            item["source_site"] = "marketplace"
            item["raw_price_text"] = parsed.get("raw_price_text")
            item["raw_shipping_text"] = parsed.get("raw_shipping_text")
            item["is_sponsored"] = parsed.get("is_sponsored")
            item["crawl_batch_id"] = self.crawl_batch_id

            emitted += 1
            yield item

        self.logger.info(
            "Parsed keyword=%s page=%s emitted_items=%s",
            self.keyword,
            page_no,
            emitted,
        )

        if page_no < self.max_pages:
            next_page = page_no + 1
            next_url = build_search_url(
                base_search_url=self.base_search_url,
                keyword=self.keyword,
                page_no=next_page,
                sold_only=self.sold_only,
                page_size=self.page_size,
                sort=self.sort,
            )
            yield scrapy.Request(url=next_url, callback=self.parse, cb_kwargs={"page_no": next_page})
