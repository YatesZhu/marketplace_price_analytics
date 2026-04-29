"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


from urllib.parse import urlencode


def build_search_url(
    base_search_url: str,
    keyword: str,
    page_no: int = 1,
    sold_only: bool = False,
    page_size: int = 60,
    sort: str = "best_match",
) -> str:
    """
    Build an public marketplace search results URL.
    """
    sort_mapping = {
        "best_match": "",
        "ending_soonest": "1",
        "newly_listed": "10",
        "price_plus_shipping_lowest": "15",
        "price_plus_shipping_highest": "16",
    }

    params = {
        "_nkw": keyword,
        "_pgn": page_no,
        "_ipg": page_size,
    }

    sort_value = sort_mapping.get(sort, "")
    if sort_value:
        params["_sop"] = sort_value

    if sold_only:
        params["LH_Sold"] = "1"
        params["LH_Complete"] = "1"

    return f"{base_search_url}?{urlencode(params)}"
