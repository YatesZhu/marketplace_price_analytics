"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_category_summary(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate pricing metrics by normalized category.
    """
    return (
        cleaned_df.groupby("category_std", dropna=False)
        .agg(
            item_count=("item_url", "count"),
            avg_price=("current_price_num", "mean"),
            median_price=("current_price_num", "median"),
            avg_shipping=("shipping_cost_num", "mean"),
            avg_total_cost=("total_cost", "mean"),
            min_total_cost=("total_cost", "min"),
            max_total_cost=("total_cost", "max"),
            free_shipping_ratio=("shipping_type", lambda series: (series == "free").mean()),
        )
        .reset_index()
        .sort_values(["item_count", "avg_total_cost"], ascending=[False, False])
        .reset_index(drop=True)
    )
