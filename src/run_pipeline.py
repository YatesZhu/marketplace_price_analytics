"""Command-line entry point for the marketplace price analytics pipeline.

This script is part of the production workflow and is intended to be run from the project root.
"""


import argparse
import re
from pathlib import Path

from src.common.constants import PROJECT_ROOT
from src.common.io_utils import ensure_dir, find_latest_matching_file, list_matching_files, read_yaml
from src.common.logger import get_logger
from src.processing.clean_listings import clean_raw_file


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Clean raw crawl output and build data layers.")
    parser.add_argument("--batch-id", dest="batch_id", default=None, help="Optional batch id to process.")
    return parser


def _extract_batch_id_from_raw_name(path: Path) -> str:
    match = re.match(r"(.+?)_\d{2}_.+\.jsonl$", path.name)
    if not match:
        raise ValueError(f"Could not infer batch id from raw file name: {path.name}")
    return match.group(1)


def main() -> None:
    parser = build_argument_parser()
    args = parser.parse_args()

    logger = get_logger("run_pipeline", PROJECT_ROOT / "logs" / "pipeline.log")
    config = read_yaml(PROJECT_ROOT / "configs" / "base.yaml")

    raw_dir = PROJECT_ROOT / config["output"]["raw_dir"]
    cleaned_dir = ensure_dir(PROJECT_ROOT / config["output"]["cleaned_dir"])
    quality_dir = ensure_dir(PROJECT_ROOT / config["output"]["quality_dir"])
    monitor_dir = ensure_dir(PROJECT_ROOT / config["output"]["monitor_dir"])

    history_file = PROJECT_ROOT / config["history"]["cleaned_history_file"]

    if args.batch_id:
        # Process one explicit batch when a batch id is supplied; otherwise use the latest batch.
        raw_files = list_matching_files(raw_dir, f"{args.batch_id}_*.jsonl")
    else:
        latest = find_latest_matching_file(raw_dir, "*.jsonl")
        if latest is None:
            raise FileNotFoundError("No raw JSONL files found.")
        batch_id = _extract_batch_id_from_raw_name(latest)
        raw_files = list_matching_files(raw_dir, f"{batch_id}_*.jsonl")

        if not raw_files:
            raw_files = [latest]

    logger.info("pipeline_input_files=%s", [str(path) for path in raw_files])

    for raw_file in raw_files:
        batch_prefix = raw_file.stem
        cleaned_output = cleaned_dir / f"cleaned_listings_{batch_prefix}.csv"
        raw_csv_output = raw_dir / f"raw_listings_{batch_prefix}.csv"
        quality_output = quality_dir / f"data_quality_summary_{batch_prefix}.csv"
        monitor_output = monitor_dir / f"monitor_price_changes_{batch_prefix}.csv"

        clean_raw_file(
            raw_file=raw_file,
            cleaned_output_file=cleaned_output,
            raw_csv_output_file=raw_csv_output,
            quality_output_file=quality_output,
            history_file=history_file,
            monitor_output_file=monitor_output,
        )
        logger.info("pipeline_complete file=%s", raw_file)


if __name__ == "__main__":
    main()
