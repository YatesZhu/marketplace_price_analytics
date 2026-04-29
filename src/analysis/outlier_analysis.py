"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_outlier_table(cleaned_df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """
    Return the top outlier listings ordered by total cost.
    """
    outliers = cleaned_df[cleaned_df["is_price_outlier"]].copy()
    if outliers.empty:
        return outliers
    return outliers.sort_values("total_cost", ascending=False).head(top_n).reset_index(drop=True)
