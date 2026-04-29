"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


from pathlib import Path

import pandas as pd

from src.common.constants import PROJECT_ROOT
from src.common.io_utils import read_jsonl, write_dataframe
from src.common.time_utils import date_from_iso
from src.processing.build_master_table import update_cleaned_history
from src.processing.build_monitor_table import build_monitor_changes
from src.processing.deduplicate import deduplicate_within_batch
from src.processing.enrich_fields import (
    attach_low_price_high_shipping_flag,
    attach_listing_key,
    attach_outlier_flag,
)
from src.processing.normalize_fields import (
    assign_shipping_type,
    build_price_bucket,
    normalize_category,
    normalize_condition,
    normalize_url,
    parse_price_to_number,
    parse_shipping_to_number,
)
from src.processing.validate_schema import validate_dataframe


def clean_raw_file(
    raw_file: str | Path,
    cleaned_output_file: str | Path,
    raw_csv_output_file: str | Path,
    quality_output_file: str | Path,
    history_file: str | Path,
    monitor_output_file: str | Path,
) -> dict:
    """
    Clean a raw JSONL file and build the cleaned, quality, history, and monitor outputs.
    """
    raw_df = read_jsonl(raw_file)
    if raw_df.empty:
        raise ValueError(f"No raw data found in file: {raw_file}")

    raw_df["crawl_time"] = raw_df["crawl_time"].fillna(pd.Timestamp.utcnow().isoformat())
    raw_df["item_url"] = raw_df["item_url"].apply(normalize_url)
    raw_df["category"] = raw_df["category"].apply(normalize_category)

    write_dataframe(raw_df, raw_csv_output_file)

    df = raw_df.copy()

    price_parsed = df["current_price"].apply(parse_price_to_number)
    df["current_price_num"] = price_parsed.apply(lambda item: item[0])
    df["price_parse_status"] = price_parsed.apply(lambda item: item[1])

    shipping_parsed = df["shipping_cost"].apply(parse_shipping_to_number)
    df["shipping_cost_num"] = shipping_parsed.apply(lambda item: item[0])
    df["shipping_parse_status"] = shipping_parsed.apply(lambda item: item[1])

    df["condition_std"] = df["condition"].apply(normalize_condition)
    df["category_std"] = df["category"].apply(normalize_category)
    df["shipping_type"] = df["shipping_cost_num"].apply(assign_shipping_type)
    df["total_cost"] = df["current_price_num"].fillna(0) + df["shipping_cost_num"].fillna(0)
    df["crawl_date"] = df["crawl_time"].apply(lambda value: date_from_iso(str(value)) if value else None)
    df["price_bucket"] = df["total_cost"].apply(build_price_bucket)

    df, duplicate_removed_count = deduplicate_within_batch(df)
    df = attach_listing_key(df)
    df = attach_outlier_flag(df)
    df = attach_low_price_high_shipping_flag(df)
    df = validate_dataframe(df)

    write_dataframe(df, cleaned_output_file)

    history_before = pd.read_csv(history_file) if Path(history_file).exists() else pd.DataFrame()
    monitor_df = build_monitor_changes(current_df=df, history_df=history_before)
    write_dataframe(monitor_df, monitor_output_file)

    history_df = update_cleaned_history(df, history_file)

    quality_summary = pd.DataFrame(
        [
            {
                "crawl_batch_id": df["crawl_batch_id"].iloc[0],
                "raw_count": len(raw_df),
                "cleaned_count": len(df),
                "valid_count": int(df["is_valid_record"].sum()),
                "invalid_count": int((~df["is_valid_record"]).sum()),
                "duplicate_removed_count": duplicate_removed_count,
                "missing_item_id_count": int(df["item_id"].isna().sum() + df["item_id"].eq("").sum()),
                "price_parse_failed_count": int(df["price_parse_status"].eq("parse_failed").sum()),
                "shipping_parse_failed_count": int(df["shipping_parse_status"].eq("parse_failed").sum()),
                "condition_missing_count": int(df["condition"].isna().sum()),
            }
        ]
    )
    write_dataframe(quality_summary, quality_output_file)

    return {
        "raw_df": raw_df,
        "cleaned_df": df,
        "quality_df": quality_summary,
        "monitor_df": monitor_df,
        "history_df": history_df,
    }
