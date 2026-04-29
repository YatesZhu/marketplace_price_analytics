"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


from pathlib import Path

import pandas as pd


def export_excel_report(
    path: str | Path,
    sheet_mapping: dict[str, pd.DataFrame],
) -> None:
    """
    Write multiple DataFrames into one Excel workbook.
    """
    path_obj = Path(path)
    path_obj.parent.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(path_obj, engine="openpyxl") as writer:
        for sheet_name, df in sheet_mapping.items():
            safe_name = sheet_name[:31]
            df.to_excel(writer, sheet_name=safe_name, index=False)
