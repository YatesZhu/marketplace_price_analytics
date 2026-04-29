"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def deduplicate_within_batch(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Deduplicate records within the same batch, keeping the first record.

    Priority:
    1. item_id
    2. item_url
    """
    df = df.copy()
    before = len(df)

    if "item_id" in df.columns:
        keyed = df["item_id"].fillna("")
        with_item_id = df[keyed != ""].drop_duplicates(subset=["crawl_batch_id", "item_id"], keep="first")
        without_item_id = df[keyed == ""].drop_duplicates(subset=["crawl_batch_id", "item_url"], keep="first")
        deduped = pd.concat([with_item_id, without_item_id], ignore_index=True)
    else:
        deduped = df.drop_duplicates(subset=["crawl_batch_id", "item_url"], keep="first")

    removed = before - len(deduped)
    return deduped, removed
