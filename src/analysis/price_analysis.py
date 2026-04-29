"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_price_bucket_summary(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize listings by total-cost bucket.
    """
    summary = (
        cleaned_df.groupby("price_bucket", dropna=False)
        .size()
        .rename("item_count")
        .reset_index()
    )
    total = summary["item_count"].sum()
    summary["item_ratio"] = summary["item_count"] / total if total else 0
    return summary.sort_values("price_bucket").reset_index(drop=True)
