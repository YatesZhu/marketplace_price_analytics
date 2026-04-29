"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import re
from urllib.parse import urlsplit, urlunsplit


ITEM_ID_PATTERNS = [
    re.compile(r"/itm/(?:[^/?]+/)?(\d{9,15})"),
    re.compile(r"[?&]item=(\d{9,15})"),
    re.compile(r"/(\d{9,15})(?:\?|$)"),
]


def strip_query(url: str) -> str:
    """
    Remove URL query string and fragment.
    """
    split = urlsplit(url)
    return urlunsplit((split.scheme, split.netloc, split.path, "", ""))


def extract_item_id(url: str | None) -> str | None:
    """
    Extract an public marketplace item ID from a listing URL.
    """
    if not url:
        return None

    for pattern in ITEM_ID_PATTERNS:
        match = pattern.search(url)
        if match:
            return match.group(1)
    return None
