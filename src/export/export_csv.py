"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


from pathlib import Path

import pandas as pd


def export_csv(df: pd.DataFrame, path: str | Path) -> None:
    """
    Write a DataFrame to CSV with UTF-8 BOM encoding.
    """
    path_obj = Path(path)
    path_obj.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path_obj, index=False, encoding="utf-8-sig")
