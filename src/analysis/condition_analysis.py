"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_condition_summary(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate pricing metrics by normalized condition.
    """
    return (
        cleaned_df.groupby("condition_std", dropna=False)
        .agg(
            item_count=("item_url", "count"),
            avg_price=("current_price_num", "mean"),
            median_price=("current_price_num", "median"),
            avg_total_cost=("total_cost", "mean"),
            median_total_cost=("total_cost", "median"),
        )
        .reset_index()
        .sort_values(["item_count", "avg_total_cost"], ascending=[False, False])
        .reset_index(drop=True)
    )
