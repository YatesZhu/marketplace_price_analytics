"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_overview_summary(cleaned_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build one-row overall summary statistics for the current batch.
    """
    return pd.DataFrame(
        [
            {
                "crawl_batch_id": cleaned_df["crawl_batch_id"].iloc[0],
                "item_count": len(cleaned_df),
                "avg_price": cleaned_df["current_price_num"].mean(),
                "median_price": cleaned_df["current_price_num"].median(),
                "avg_shipping": cleaned_df["shipping_cost_num"].mean(),
                "avg_total_cost": cleaned_df["total_cost"].mean(),
                "median_total_cost": cleaned_df["total_cost"].median(),
                "min_total_cost": cleaned_df["total_cost"].min(),
                "max_total_cost": cleaned_df["total_cost"].max(),
                "free_shipping_ratio": cleaned_df["shipping_type"].eq("free").mean(),
                "outlier_ratio": cleaned_df["is_price_outlier"].mean(),
            }
        ]
    )
