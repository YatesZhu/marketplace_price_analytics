"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def summarize_data_quality(quality_df: pd.DataFrame) -> dict:
    """
    Convert the single-row quality summary DataFrame into a compact dictionary.
    """
    if quality_df.empty:
        return {}
    return quality_df.iloc[0].to_dict()
