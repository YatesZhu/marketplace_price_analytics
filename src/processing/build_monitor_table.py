"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def build_monitor_changes(current_df: pd.DataFrame, history_df: pd.DataFrame | None = None) -> pd.DataFrame:
    """
    Compare the current cleaned batch against the most recent prior record for the
    same monitor key.
    """
    current_df = current_df.copy()
    if history_df is None or history_df.empty:
        return pd.DataFrame(
            columns=[
                "listing_key",
                "item_id",
                "product_title",
                "search_keyword",
                "previous_total_cost",
                "current_total_cost",
                "price_change",
                "price_change_pct",
                "previous_crawl_time",
                "current_crawl_time",
                "change_direction",
                "crawl_batch_id",
            ]
        )

    current_batch_id = current_df["crawl_batch_id"].iloc[0]
    history_df = history_df.copy()
    prior_history = history_df[history_df["crawl_batch_id"] != current_batch_id].copy()

    if prior_history.empty:
        return pd.DataFrame(
            columns=[
                "listing_key",
                "item_id",
                "product_title",
                "search_keyword",
                "previous_total_cost",
                "current_total_cost",
                "price_change",
                "price_change_pct",
                "previous_crawl_time",
                "current_crawl_time",
                "change_direction",
                "crawl_batch_id",
            ]
        )

    prior_history["crawl_time_dt"] = pd.to_datetime(prior_history["crawl_time"], errors="coerce")
    prior_latest = (
        prior_history
        .sort_values("crawl_time_dt")
        .groupby("listing_key", as_index=False)
        .tail(1)
        .drop(columns=["crawl_time_dt"])
    )

    merged = current_df.merge(
        prior_latest[
            [
                "listing_key",
                "total_cost",
                "crawl_time",
            ]
        ],
        on="listing_key",
        how="left",
        suffixes=("", "_previous"),
    )

    merged["previous_total_cost"] = merged["total_cost_previous"]
    merged["current_total_cost"] = merged["total_cost"]
    merged["price_change"] = merged["current_total_cost"] - merged["previous_total_cost"]
    merged["price_change_pct"] = (
        merged["price_change"] / merged["previous_total_cost"]
    ).where(merged["previous_total_cost"].notna() & (merged["previous_total_cost"] != 0))

    def _direction(row):
        if pd.isna(row["previous_total_cost"]) or pd.isna(row["current_total_cost"]):
            return "new_or_unmatched"
        if row["price_change"] > 0:
            return "up"
        if row["price_change"] < 0:
            return "down"
        return "unchanged"

    merged["change_direction"] = merged.apply(_direction, axis=1)
    merged["previous_crawl_time"] = merged["crawl_time_previous"]
    merged["current_crawl_time"] = merged["crawl_time"]

    columns = [
        "listing_key",
        "item_id",
        "product_title",
        "search_keyword",
        "previous_total_cost",
        "current_total_cost",
        "price_change",
        "price_change_pct",
        "previous_crawl_time",
        "current_crawl_time",
        "change_direction",
        "crawl_batch_id",
    ]
    return merged[columns]
