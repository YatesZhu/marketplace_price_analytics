"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


REQUIRED_COLUMNS = [
    "product_title",
    "item_url",
    "crawl_time",
    "search_keyword",
    "crawl_batch_id",
]


def validate_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add record-level validation fields.
    """
    df = df.copy()

    issues = []
    for _, row in df.iterrows():
        row_issues = []
        for column in REQUIRED_COLUMNS:
            value = row.get(column)
            if pd.isna(value) or value in (None, ""):
                row_issues.append(f"missing_{column}")

        if row.get("current_price_num") is None or pd.isna(row.get("current_price_num")):
            row_issues.append("invalid_price")

        if not row.get("item_id"):
            row_issues.append("missing_item_id")

        issues.append(";".join(row_issues))

    df["data_issue"] = issues
    df["is_valid_record"] = df["data_issue"].eq("")
    return df
