"""Command-line entry point for the marketplace price analytics pipeline.

This script is part of the production workflow and is intended to be run from the project root.
"""


import argparse
import re
from pathlib import Path

import pandas as pd

from src.analysis.category_analysis import build_category_summary
from src.analysis.condition_analysis import build_condition_summary
from src.analysis.keyword_analysis import build_keyword_summary
from src.analysis.monitor_analysis import build_monitor_direction_summary
from src.analysis.outlier_analysis import build_outlier_table
from src.analysis.overview_analysis import build_overview_summary
from src.analysis.price_analysis import build_price_bucket_summary
from src.analysis.shipping_analysis import build_shipping_summary
from src.common.constants import PROJECT_ROOT
from src.common.io_utils import ensure_dir, find_latest_matching_file, list_matching_files, write_dataframe, read_yaml
from src.common.logger import get_logger
from src.export.export_charts import (
    export_category_boxplot,
    export_condition_compare,
    export_monitor_direction,
    export_price_distribution,
    export_shipping_scatter,
)
from src.export.export_excel import export_excel_report
from src.export.report_writer import write_business_notes, write_summary_report


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate mart tables, charts, Excel, and markdown reports.")
    parser.add_argument("--cleaned-file", dest="cleaned_file", default=None, help="Optional cleaned CSV file.")
    parser.add_argument("--batch-id", dest="batch_id", default=None, help="Optional crawl batch id to aggregate across targets.")
    return parser


def _extract_batch_id_from_cleaned_name(path: Path) -> str:
    match = re.match(r"cleaned_listings_(.+?)_\d{2}_.+", path.stem)
    if not match:
        raise ValueError(f"Could not infer batch id from cleaned file name: {path.name}")
    return match.group(1)


def _load_batch_frames(batch_id: str, cleaned_dir: Path, quality_dir: Path, monitor_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    cleaned_files = list_matching_files(cleaned_dir, f"cleaned_listings_{batch_id}_*.csv")
    if not cleaned_files:
        raise FileNotFoundError(f"No cleaned CSV files found for batch_id={batch_id}")

    cleaned_frames = [pd.read_csv(path) for path in cleaned_files]
    cleaned_df = pd.concat(cleaned_frames, ignore_index=True)

    quality_frames = []
    monitor_frames = []
    for cleaned_path in cleaned_files:
        suffix = cleaned_path.stem.replace("cleaned_listings_", "")
        quality_path = quality_dir / f"data_quality_summary_{suffix}.csv"
        monitor_path = monitor_dir / f"monitor_price_changes_{suffix}.csv"

        if quality_path.exists():
            quality_frames.append(pd.read_csv(quality_path))
        if monitor_path.exists():
            monitor_frames.append(pd.read_csv(monitor_path))

    quality_df = pd.concat(quality_frames, ignore_index=True) if quality_frames else pd.DataFrame()
    monitor_df = pd.concat(monitor_frames, ignore_index=True) if monitor_frames else pd.DataFrame()
    return cleaned_df, quality_df, monitor_df


def main() -> None:
    parser = build_argument_parser()
    args = parser.parse_args()

    logger = get_logger("run_analysis", PROJECT_ROOT / "logs" / "analysis.log")
    config = read_yaml(PROJECT_ROOT / "configs" / "base.yaml")

    cleaned_dir = PROJECT_ROOT / config["output"]["cleaned_dir"]
    mart_dir = ensure_dir(PROJECT_ROOT / config["output"]["mart_dir"])
    charts_dir = ensure_dir(PROJECT_ROOT / config["output"]["charts_dir"])
    excel_dir = ensure_dir(PROJECT_ROOT / config["output"]["excel_dir"])

    monitor_dir = PROJECT_ROOT / config["output"]["monitor_dir"]
    quality_dir = PROJECT_ROOT / config["output"]["quality_dir"]

    cleaned_file = Path(args.cleaned_file) if args.cleaned_file else find_latest_matching_file(cleaned_dir, "cleaned_listings_*.csv")
    if cleaned_file is None and not args.batch_id:
        raise FileNotFoundError("No cleaned CSV files found.")

    if args.batch_id:
        batch_suffix = args.batch_id
        cleaned_df, quality_df, monitor_df = _load_batch_frames(args.batch_id, cleaned_dir, quality_dir, monitor_dir)
    elif cleaned_file is not None and re.match(r"cleaned_listings_.+?_\d{2}_.+", cleaned_file.stem):
        batch_suffix = _extract_batch_id_from_cleaned_name(cleaned_file)
        cleaned_df, quality_df, monitor_df = _load_batch_frames(batch_suffix, cleaned_dir, quality_dir, monitor_dir)
    else:
        cleaned_df = pd.read_csv(cleaned_file)
        batch_suffix = cleaned_file.stem.replace("cleaned_listings_", "")

        quality_file = quality_dir / f"data_quality_summary_{batch_suffix}.csv"
        monitor_file = monitor_dir / f"monitor_price_changes_{batch_suffix}.csv"

        quality_df = pd.read_csv(quality_file) if quality_file.exists() else pd.DataFrame()
        monitor_df = pd.read_csv(monitor_file) if monitor_file.exists() else pd.DataFrame()

    overview_df = build_overview_summary(cleaned_df)
    # Build batch-level mart tables before exporting charts and reports.
    category_df = build_category_summary(cleaned_df)
    condition_df = build_condition_summary(cleaned_df)
    keyword_df = build_keyword_summary(cleaned_df)
    price_bucket_df = build_price_bucket_summary(cleaned_df)
    shipping_df = build_shipping_summary(cleaned_df)
    outlier_df = build_outlier_table(cleaned_df, top_n=20)
    monitor_direction_df = build_monitor_direction_summary(monitor_df)

    write_dataframe(overview_df, mart_dir / f"mart_overview_summary_{batch_suffix}.csv")
    write_dataframe(category_df, mart_dir / f"mart_category_summary_{batch_suffix}.csv")
    write_dataframe(condition_df, mart_dir / f"mart_condition_summary_{batch_suffix}.csv")
    write_dataframe(keyword_df, mart_dir / f"mart_keyword_summary_{batch_suffix}.csv")
    write_dataframe(price_bucket_df, mart_dir / f"mart_price_bucket_summary_{batch_suffix}.csv")
    write_dataframe(shipping_df, mart_dir / f"mart_shipping_summary_{batch_suffix}.csv")
    write_dataframe(outlier_df, mart_dir / f"mart_outlier_listings_{batch_suffix}.csv")

    export_price_distribution(cleaned_df, charts_dir / f"price_distribution_{batch_suffix}.html")
    export_category_boxplot(cleaned_df, charts_dir / f"category_boxplot_{batch_suffix}.html")
    export_condition_compare(condition_df, charts_dir / f"condition_compare_{batch_suffix}.html")
    export_shipping_scatter(cleaned_df, charts_dir / f"shipping_scatter_{batch_suffix}.html")
    export_monitor_direction(monitor_direction_df, charts_dir / f"price_change_direction_{batch_suffix}.html")

    excel_file = excel_dir / f"marketplace_price_analytics_report_{batch_suffix}.xlsx"
    export_excel_report(
        excel_file,
        {
            "cleaned_data": cleaned_df,
            "data_quality_summary": quality_df,
            "overview_summary": overview_df,
            "category_summary": category_df,
            "condition_summary": condition_df,
            "keyword_summary": keyword_df,
            "price_bucket_summary": price_bucket_df,
            "shipping_summary": shipping_df,
            "price_changes": monitor_df,
            "outlier_listings": outlier_df,
        },
    )

    write_summary_report(
        PROJECT_ROOT / "reports" / f"summary_report_{batch_suffix}.md",
        overview_df=overview_df,
        quality_df=quality_df,
        category_df=category_df,
        keyword_df=keyword_df,
        monitor_direction_df=monitor_direction_df,
    )
    write_business_notes(
        PROJECT_ROOT / "reports" / f"business_notes_{batch_suffix}.md",
        keyword_df=keyword_df,
        shipping_df=shipping_df,
        outlier_df=outlier_df,
    )

    logger.info("analysis_complete batch=%s cleaned_file=%s", batch_suffix, cleaned_file)


if __name__ == "__main__":
    main()
