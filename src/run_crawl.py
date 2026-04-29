"""Command-line entry point for the marketplace price analytics pipeline.

This script is part of the production workflow and is intended to be run from the project root.
"""


import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from src.common.constants import PROJECT_ROOT
from src.common.io_utils import ensure_dir, read_yaml
from src.common.logger import get_logger
from src.common.time_utils import batch_id_now
from src.fallback.live_brave_capture import capture_live_brave_results


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run marketplace crawl for all configured targets.")
    parser.add_argument("--batch-id", dest="batch_id", default=None, help="Optional crawl batch id.")
    parser.add_argument("--live-brave", action="store_true", help="Attach to a live Brave instance via CDP instead of Scrapy.")
    parser.add_argument("--debug-url", dest="debug_url", default="http://127.0.0.1:9222", help="CDP URL for the live Brave instance.")
    return parser


def main() -> None:
    parser = build_argument_parser()
    args = parser.parse_args()

    logger = get_logger("run_crawl", PROJECT_ROOT / "logs" / "crawl.log")

    base_config = read_yaml(PROJECT_ROOT / "configs" / "base.yaml")
    targets_config = read_yaml(PROJECT_ROOT / "configs" / "crawl_targets.yaml")

    raw_dir = ensure_dir(PROJECT_ROOT / base_config["output"]["raw_dir"])
    ensure_dir(PROJECT_ROOT / base_config["output"]["html_snapshot_dir"])
    ensure_dir(PROJECT_ROOT / base_config["output"]["failed_pages_dir"])

    batch_id = args.batch_id or batch_id_now(timezone_name=base_config["defaults"]["timezone"])
    # One crawl batch groups all configured keywords from the same run.
    logger.info("crawl_batch_id=%s", batch_id)

    pythonpath = str(PROJECT_ROOT.parent)

    for index, target in enumerate(targets_config.get("targets", []), start=1):
        target_payload = dict(target)
        target_payload["crawl_batch_id"] = batch_id
        target_payload["timezone"] = base_config["defaults"]["timezone"]

        keyword_slug = target["keyword"].replace(" ", "_").replace("/", "_")
        output_file = raw_dir / f"{batch_id}_{index:02d}_{keyword_slug}.jsonl"

        logger.info("Running target=%s output=%s", target["keyword"], output_file)

        if args.live_brave:
            # Live Brave uses an already-rendered browser page when direct retrieval is unstable.
            rows = capture_live_brave_results(
                debug_url=args.debug_url,
                base_search_url=base_config["site"]["base_search_url"],
                keyword=target["keyword"],
                category=target.get("category"),
                sold_only=bool(target.get("sold_only", False)),
                page_size=int(base_config["crawling"]["page_size"]),
                sort=target.get("sort", "best_match"),
                crawl_batch_id=batch_id,
                timezone=base_config["defaults"]["timezone"],
                output_file=output_file,
                max_pages=int(target.get("max_pages", 1)),
            )
            logger.info("live_brave_rows=%s target=%s", len(rows), target["keyword"])
            if not rows:
                raise RuntimeError(f"Live Brave capture returned no rows for target={target['keyword']}")
            continue

        command = [
            sys.executable,
            "-m",
            "scrapy",
            "crawl",
            "marketplace_search",
            "-a",
            f"target_json={json.dumps(target_payload)}",
            "-a",
            f"base_search_url={base_config['site']['base_search_url']}",
            "-a",
            f"page_size={base_config['crawling']['page_size']}",
            "-a",
            f"save_html_snapshot={str(base_config['crawling']['save_html_snapshot']).lower()}",
            "-a",
            f"use_playwright_fallback={str(base_config['crawling']['use_playwright_fallback']).lower()}",
            "-a",
            f"html_snapshot_dir={PROJECT_ROOT / base_config['output']['html_snapshot_dir']}",
            "-a",
            f"failed_pages_dir={PROJECT_ROOT / base_config['output']['failed_pages_dir']}",
            "-s",
            f"CONCURRENT_REQUESTS={base_config['crawling']['concurrent_requests']}",
            "-s",
            f"DOWNLOAD_DELAY={base_config['crawling']['download_delay_seconds']}",
            "-s",
            f"RANDOMIZE_DOWNLOAD_DELAY={str(base_config['crawling']['randomize_download_delay']).lower()}",
            "-s",
            f"DOWNLOAD_TIMEOUT={base_config['crawling']['timeout_seconds']}",
            "-s",
            f"RETRY_TIMES={base_config['crawling']['retry_times']}",
            "-s",
            f"AUTOTHROTTLE_ENABLED={str(base_config['crawling']['autothrottle_enabled']).lower()}",
            "-s",
            f"AUTOTHROTTLE_START_DELAY={base_config['crawling']['autothrottle_start_delay']}",
            "-s",
            f"AUTOTHROTTLE_MAX_DELAY={base_config['crawling']['autothrottle_max_delay']}",
            "-s",
            f"USER_AGENT={base_config['crawling']['user_agent']}",
            "-O",
            str(output_file),
        ]

        result = subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            env={**os.environ, "PYTHONPATH": pythonpath},
            capture_output=True,
            text=True,
            check=False,
        )

        if result.stdout:
            logger.info(result.stdout)
        if result.stderr:
            logger.warning(result.stderr)

        if result.returncode != 0:
            raise RuntimeError(f"Scrapy crawl failed for target={target['keyword']}")

    logger.info("Crawl finished for batch_id=%s", batch_id)


if __name__ == "__main__":
    main()
