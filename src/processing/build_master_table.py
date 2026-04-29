"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


from pathlib import Path

import pandas as pd


def update_cleaned_history(cleaned_df: pd.DataFrame, history_file: str | Path) -> pd.DataFrame:
    """
    Append the current cleaned batch to the historical cleaned table.
    """
    history_path = Path(history_file)
    history_path.parent.mkdir(parents=True, exist_ok=True)

    if history_path.exists() and history_path.stat().st_size > 0:
        history_df = pd.read_csv(history_path)
        combined = pd.concat([history_df, cleaned_df], ignore_index=True)
    else:
        combined = cleaned_df.copy()

    combined.to_csv(history_path, index=False, encoding="utf-8-sig")
    return combined
