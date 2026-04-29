"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_monitor_direction_summary(monitor_df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize price-change direction counts for the current batch.
    """
    if monitor_df.empty:
        return pd.DataFrame(columns=["change_direction", "item_count"])
    return (
        monitor_df.groupby("change_direction", dropna=False)
        .size()
        .rename("item_count")
        .reset_index()
        .sort_values("item_count", ascending=False)
        .reset_index(drop=True)
    )
