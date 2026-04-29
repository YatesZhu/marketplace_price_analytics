"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""

import json
import re
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

from src.common.time_utils import now_iso
from src.crawler.utils.item_id_extractor import extract_item_id
from src.crawler.utils.url_builder import build_search_url


def _normalize_title(value: str | None) -> str | None:
    if not value:
        return None
    value = re.sub(r"\s+", " ", value).strip()
    value = re.sub(r"\s*Opens in a new window or tab\s*", "", value, flags=re.IGNORECASE).strip()
    if not value or value.lower() in {"shop on marketplace", "new low price"}:
        return None
    if len(value) < 8:
        return None
    return value


def _normalize_text(value: str | None) -> str | None:
    if not value:
        return None
    value = re.sub(r"\s+", " ", value).strip()
    return value or None


def _extract_rows_via_dom(
    debug_url: str,
    search_url: str,
    keyword: str,
    category: str | None,
    crawl_batch_id: str,
    timezone: str,
    page_no: int,
) -> list[dict[str, Any]]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.connect_over_cdp(debug_url)
        contexts = browser.contexts
        if not contexts:
            raise RuntimeError("No browser contexts found in the live Brave instance.")

        context = contexts[0]
        target_page = None
        for page in context.pages:
            url = page.url or ""
            if "public-marketplace.example" in url and "/sch/" in url:
                target_page = page
                break

        if target_page is None:
            target_page = context.new_page()

        target_page.bring_to_front()
        target_page.goto(search_url, wait_until="domcontentloaded", timeout=60000)
        # Wait briefly for public marketplace result cards to render before DOM extraction.
        target_page.wait_for_timeout(4000)
        try:
            target_page.wait_for_load_state("networkidle", timeout=10000)
        except Exception:
            pass

        rows = target_page.evaluate(
            r"""
() => {
  const clean = (value) => (value || '').replace(/\s+/g, ' ').trim();
  const priceRegex = /(?:US\s*)?\$\s*\d[\d,]*(?:\.\d{2})?(?:\s*to\s*(?:US\s*)?\$\s*\d[\d,]*(?:\.\d{2})?)?/i;
  const shippingRegex = /(?:^|\b)(free\s+(?:shipping|delivery)|\+\$?\d[\d,.]*\s+(?:shipping|delivery)|local\s+pickup|see\s+details|not\s+specified|arrives\s+in\s+\d)/i;
  const conditionRegex = /^(brand\s+new|new|used|pre-owned|open\s+box|seller\s+refurbished|certified\s+refurbished|excellent\s*-\s*refurbished|for\s+parts(?:\s+or\s+not\s+working)?|parts\s+only)$/i;
  const throwawayLineRegex = /^(shop on marketplace|new low price|buy it now|or best offer|shop now|compare|watch|sponsored)$/i;

  const cards = Array.from(document.querySelectorAll('li.s-card, div.su-card-container, div.s-card-container'));
  const seen = new Set();
  const output = [];

  for (const card of cards) {
    const primaryLink = card.querySelector('a[href*="/itm/"]');
    if (!primaryLink || !primaryLink.href || seen.has(primaryLink.href)) continue;

    const href = primaryLink.href;
    const titleRaw = primaryLink.getAttribute('aria-label') || primaryLink.querySelector('img')?.getAttribute('alt') || '';
    let title = clean(titleRaw).replace(/\s*Opens in a new window or tab\s*/gi, '').trim();

    const lines = (card.innerText || '')
      .split(/\n+/)
      .map((line) => clean(line).replace(/\s*Opens in a new window or tab\s*/gi, '').trim())
      .filter(Boolean)
      .filter((line) => !throwawayLineRegex.test(line));

    if (!title || /^shop on marketplace$/i.test(title) || /^brand new$/i.test(title)) {
      title = lines.find((line) => line.length >= 8 && !priceRegex.test(line) && !shippingRegex.test(line) && !conditionRegex.test(line) && !throwawayLineRegex.test(line)) || '';
    }
    if (!title) continue;

    const price = lines.find((line) => priceRegex.test(line)) || '';
    const shipping = lines.find((line) => shippingRegex.test(line)) || '';
    const condition = lines.find((line) => conditionRegex.test(line)) || '';
    const isSponsored = /s\s*p[оo]\s*n\s*sored|sponsored/i.test(card.innerText || '');

    seen.add(href);
    output.push({
      product_title: title,
      current_price: price,
      shipping_cost: shipping,
      condition: condition,
      item_url: href,
      raw_price_text: price,
      raw_shipping_text: shipping,
      is_sponsored: isSponsored,
    });
  }

  return output;
}
"""
        )

    crawl_time = now_iso(timezone)
    normalized_rows = []
    seen_urls = set()
    for row in rows:
        item_url = _normalize_text(row.get("item_url"))
        product_title = _normalize_title(row.get("product_title"))
        item_id = extract_item_id(item_url)
        if not item_url or not product_title or item_url in seen_urls:
            continue
        if not item_id:
            continue
        if "public-marketplace.example/itm/123456" in item_url:
            continue
        seen_urls.add(item_url)
        normalized_rows.append(
            {
                "product_title": product_title,
                "current_price": _normalize_text(row.get("current_price")),
                "shipping_cost": _normalize_text(row.get("shipping_cost")),
                "condition": _normalize_text(row.get("condition")),
                "category": category,
                "item_url": item_url,
                "item_id": item_id,
                "crawl_time": crawl_time,
                "search_keyword": keyword,
                "currency": "USD",
                "page_no": page_no,
                "position_in_page": len(normalized_rows) + 1,
                "source_site": "public_marketplace",
                "raw_price_text": _normalize_text(row.get("raw_price_text")),
                "raw_shipping_text": _normalize_text(row.get("raw_shipping_text")),
                "is_sponsored": bool(row.get("is_sponsored")),
                "crawl_batch_id": crawl_batch_id,
            }
        )
    return normalized_rows


def capture_live_brave_results(
    *,
    debug_url: str,
    base_search_url: str,
    keyword: str,
    category: str | None,
    sold_only: bool,
    page_size: int,
    sort: str,
    crawl_batch_id: str,
    timezone: str,
    output_file: str | Path,
    max_pages: int = 1,
) -> list[dict[str, Any]]:
    all_rows: list[dict[str, Any]] = []
    seen_item_urls: set[str] = set()

    for page_no in range(1, max_pages + 1):
        search_url = build_search_url(
            base_search_url=base_search_url,
            keyword=keyword,
            page_no=page_no,
            sold_only=sold_only,
            page_size=page_size,
            sort=sort,
        )
        page_rows = _extract_rows_via_dom(
            debug_url=debug_url,
            search_url=search_url,
            keyword=keyword,
            category=category,
            crawl_batch_id=crawl_batch_id,
            timezone=timezone,
            page_no=page_no,
        )

        fresh_rows = []
        for row in page_rows:
            item_url = row.get("item_url")
            if not item_url or item_url in seen_item_urls:
                continue
            seen_item_urls.add(item_url)
            fresh_rows.append(row)

        all_rows.extend(fresh_rows)

        if not page_rows:
            break

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        for row in all_rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
    return all_rows
