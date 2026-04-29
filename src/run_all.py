"""Command-line entry point for the marketplace price analytics pipeline.

This script is part of the production workflow and is intended to be run from the project root.
"""

import argparse
import subprocess
import sys

from src.common.constants import PROJECT_ROOT
from src.common.logger import get_logger


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the full marketplace analytics pipeline.")
    parser.add_argument("--live-brave", action="store_true", help="Use the browser-attached crawl path for run_crawl.")
    parser.add_argument("--debug-url", dest="debug_url", default="http://127.0.0.1:9222", help="CDP URL for the live Brave instance.")
    parser.add_argument("--batch-id", dest="batch_id", default=None, help="Optional crawl batch id.")
    return parser


def main() -> None:
    args = build_argument_parser().parse_args()
    logger = get_logger("run_all", PROJECT_ROOT / "logs" / "pipeline.log")

    crawl_command = [sys.executable, "-m", "src.run_crawl"]
    # Forward the selected crawl mode to run_crawl, then run processing and analysis.
    if args.live_brave:
        crawl_command.append("--live-brave")
        if args.debug_url:
            crawl_command.extend(["--debug-url", args.debug_url])
    if args.batch_id:
        crawl_command.extend(["--batch-id", args.batch_id])

    commands = [
        crawl_command,
        [sys.executable, "-m", "src.run_pipeline"],
        [sys.executable, "-m", "src.run_analysis"],
    ]

    for command in commands:
        logger.info("running_command=%s", " ".join(command))
        result = subprocess.run(command, cwd=PROJECT_ROOT, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"Command failed: {' '.join(command)}")

    logger.info("run_all_complete")


if __name__ == "__main__":
    main()
