"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_shipping_summary(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize shipping patterns by keyword.
    """
    return (
        cleaned_df.groupby("search_keyword", dropna=False)
        .agg(
            item_count=("item_url", "count"),
            avg_shipping=("shipping_cost_num", "mean"),
            median_shipping=("shipping_cost_num", "median"),
            free_shipping_ratio=("shipping_type", lambda series: (series == "free").mean()),
            low_price_high_shipping_count=("is_low_price_high_shipping", "sum"),
        )
        .reset_index()
        .sort_values(["item_count", "avg_shipping"], ascending=[False, False])
        .reset_index(drop=True)
    )
