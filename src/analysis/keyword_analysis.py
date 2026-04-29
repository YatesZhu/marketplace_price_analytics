"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_keyword_summary(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate pricing metrics by search keyword.
    """
    return (
        cleaned_df.groupby("search_keyword", dropna=False)
        .agg(
            item_count=("item_url", "count"),
            avg_total_cost=("total_cost", "mean"),
            median_total_cost=("total_cost", "median"),
            free_shipping_ratio=("shipping_type", lambda series: (series == "free").mean()),
            outlier_ratio=("is_price_outlier", "mean"),
        )
        .reset_index()
        .sort_values(["item_count", "avg_total_cost"], ascending=[False, False])
        .reset_index(drop=True)
    )
