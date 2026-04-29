"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import re
from urllib.parse import urlsplit, urlunsplit

import pandas as pd

from src.common.io_utils import read_yaml
from src.common.constants import PROJECT_ROOT


CLEANING_RULES = read_yaml(PROJECT_ROOT / "configs" / "cleaning_rules.yaml")


def _clean_string(value):
    if value is None:
        return None
    if pd.isna(value):
        return None
    value = re.sub(r"\s+", " ", str(value)).strip()
    if value.lower() in {token.lower() for token in CLEANING_RULES.get("null_like", [])}:
        return None
    return value or None


def normalize_url(url: str | None) -> str | None:
    """
    Remove query string and fragment from URLs.
    """
    url = _clean_string(url)
    if not url:
        return None
    if CLEANING_RULES["url_rules"].get("strip_query_params", True):
        split = urlsplit(url)
        url = urlunsplit((split.scheme, split.netloc, split.path, "", ""))
    return url


def parse_price_to_number(value: str | None) -> tuple[float | None, str]:
    """
    Parse listing price text to a numeric value.

    Examples:
    - "$12.99" -> 12.99
    - "$12.99 to $15.99" -> 12.99 if lower_bound strategy is used
    """
    value = _clean_string(value)
    if not value:
        return None, "missing"

    numbers = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", value)
    if not numbers:
        return None, "parse_failed"

    numeric_values = [float(number.replace(",", "")) for number in numbers]
    strategy = CLEANING_RULES["price_rules"].get("range_strategy", "lower_bound")

    if strategy == "upper_bound":
        return max(numeric_values), "parsed_range"
    if strategy == "mean":
        return sum(numeric_values) / len(numeric_values), "parsed_range"
    if len(numeric_values) > 1:
        return min(numeric_values), "parsed_range"
    return numeric_values[0], "parsed"


def parse_shipping_to_number(value: str | None) -> tuple[float | None, str]:
    """
    Parse shipping text to numeric shipping cost.
    """
    value = _clean_string(value)
    if not value:
        return None, "missing"

    lowered = value.lower()
    if any(token in lowered for token in CLEANING_RULES["shipping_rules"].get("free_tokens", [])):
        return 0.0, "free_shipping"
    if any(token in lowered for token in CLEANING_RULES["shipping_rules"].get("unknown_tokens", [])):
        return None, "unknown"

    numbers = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", value)
    if not numbers:
        return None, "parse_failed"

    return float(numbers[0].replace(",", "")), "parsed"


def normalize_condition(value: str | None) -> str:
    """
    Map raw condition text to a small normalized set.
    """
    value = _clean_string(value)
    if not value:
        return "Other / Unknown"

    lowered = value.lower()
    mapping = CLEANING_RULES.get("condition_mapping", {})
    if lowered in mapping:
        return mapping[lowered]

    for raw_key, mapped_value in mapping.items():
        if raw_key in lowered:
            return mapped_value

    return "Other / Unknown"


def normalize_category(value: str | None) -> str:
    """
    Normalize category text.
    """
    value = _clean_string(value)
    return value or "Unknown"


def assign_shipping_type(shipping_cost_num: float | None) -> str:
    """
    Convert shipping cost to a simple shipping type label.
    """
    if shipping_cost_num is None or pd.isna(shipping_cost_num):
        return "unknown"
    if float(shipping_cost_num) == 0:
        return "free"
    return "paid"


def build_price_bucket(value: float | None) -> str:
    """
    Put a numeric total cost into a human-readable bucket.
    """
    if value is None or pd.isna(value):
        return "Unknown"
    value = float(value)
    if value < 20:
        return "0-20"
    if value < 50:
        return "20-50"
    if value < 100:
        return "50-100"
    if value < 200:
        return "100-200"
    if value < 500:
        return "200-500"
    return "500+"
