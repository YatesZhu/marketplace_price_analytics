"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import json
from pathlib import Path
from typing import Any

import pandas as pd
import yaml


def ensure_dir(path: str | Path) -> Path:
    """
    Ensure the directory exists and return it as a Path.
    """
    path_obj = Path(path)
    path_obj.mkdir(parents=True, exist_ok=True)
    return path_obj


def read_yaml(path: str | Path) -> dict[str, Any]:
    """
    Load a YAML file as a dictionary.
    """
    with open(path, "r", encoding="utf-8") as file:
        data = yaml.safe_load(file)
    return data or {}


def write_json(data: Any, path: str | Path) -> None:
    """
    Write JSON to disk using UTF-8 encoding.
    """
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def read_jsonl(path: str | Path) -> pd.DataFrame:
    """
    Read a JSONL file into a DataFrame.
    """
    path_obj = Path(path)
    if not path_obj.exists() or path_obj.stat().st_size == 0:
        return pd.DataFrame()
    return pd.read_json(path_obj, lines=True)


def write_dataframe(df: pd.DataFrame, path: str | Path, index: bool = False) -> None:
    """
    Write a DataFrame to CSV using UTF-8 with BOM for spreadsheet compatibility.
    """
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=index, encoding="utf-8-sig")


def find_latest_matching_file(directory: str | Path, pattern: str) -> Path | None:
    """
    Return the most recently modified file that matches a pattern.
    """
    directory_path = Path(directory)
    candidates = sorted(directory_path.glob(pattern), key=lambda item: item.stat().st_mtime, reverse=True)
    return candidates[0] if candidates else None


def list_matching_files(directory: str | Path, pattern: str) -> list[Path]:
    """
    Return a sorted list of matching files.
    """
    directory_path = Path(directory)
    return sorted(directory_path.glob(pattern))
