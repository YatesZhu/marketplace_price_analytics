"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import re
from urllib.parse import urlsplit, urlunsplit

from parsel import Selector

from src.crawler.utils.item_id_extractor import extract_item_id


def clean_text(value: str | None) -> str | None:
    """
    Normalize whitespace in a text value.
    """
    if value is None:
        return None
    value = re.sub(r"\s+", " ", value).strip()
    return value or None


def first_non_empty_text(selector: Selector, candidates: list[str]) -> str | None:
    """
    Return the first non-empty text value from multiple selector candidates.
    """
    for candidate in candidates:
        values = selector.css(candidate).getall()
        values = [clean_text(item) for item in values]
        values = [item for item in values if item]
        if values:
            return " ".join(values)
    return None


def normalize_item_url(url: str | None) -> str | None:
    """
    Remove query parameters and fragments from the URL.
    """
    if not url:
        return None
    split = urlsplit(url)
    return urlunsplit((split.scheme, split.netloc, split.path, "", ""))


def looks_like_listing_url(url: str | None) -> bool:
    """
    Heuristic filter to keep listing URLs and drop generic navigation links.
    """
    if not url:
        return False
    lowered = url.lower()
    return "/itm/" in lowered and "marketplace." in lowered


def parse_result_card(card: Selector) -> dict:
    """
    Parse a single public marketplace search result card using multiple selector fallbacks.
    """
    title = first_non_empty_text(
        card,
        [
            ".s-item__title span::text",
            ".s-item__title::text",
            ".s-item__title--tagblock ::text",
        ],
    )

    raw_price = first_non_empty_text(
        card,
        [
            ".s-item__price ::text",
            ".s-item__detail--primary .s-item__price ::text",
        ],
    )

    raw_shipping = first_non_empty_text(
        card,
        [
            ".s-item__shipping ::text",
            ".s-item__logisticsCost ::text",
            ".s-item__freeXDays::text",
        ],
    )

    condition = first_non_empty_text(
        card,
        [
            ".SECONDARY_INFO ::text",
            ".s-item__subtitle ::text",
        ],
    )

    item_url = card.css(".s-item__link::attr(href)").get()
    item_url = normalize_item_url(item_url)

    card_text_blob = " ".join(
        [text.strip() for text in card.css("*::text").getall() if text.strip()]
    ).lower()

    is_sponsored = "sponsored" in card_text_blob
    item_id = extract_item_id(item_url)

    return {
        "product_title": title,
        "current_price": raw_price,
        "shipping_cost": raw_shipping,
        "condition": condition,
        "item_url": item_url,
        "item_id": item_id,
        "raw_price_text": raw_price,
        "raw_shipping_text": raw_shipping,
        "is_sponsored": is_sponsored,
    }
