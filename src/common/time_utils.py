"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


from datetime import datetime
from zoneinfo import ZoneInfo


def now_iso(timezone_name: str = "America/Los_Angeles") -> str:
    """
    Return an ISO-8601 timestamp with timezone offset.
    """
    return datetime.now(ZoneInfo(timezone_name)).isoformat(timespec="seconds")


def batch_id_now(prefix: str = "marketplace_batch", timezone_name: str = "America/Los_Angeles") -> str:
    """
    Create a batch identifier such as 20260423_095500_marketplace_batch.
    """
    current = datetime.now(ZoneInfo(timezone_name))
    return f"{current.strftime('%Y%m%d_%H%M%S')}_{prefix}"


def date_from_iso(value: str) -> str:
    """
    Convert an ISO timestamp string to YYYY-MM-DD.
    """
    return datetime.fromisoformat(value).date().isoformat()
