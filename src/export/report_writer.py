"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""

from pathlib import Path

import pandas as pd


def _safe_int(value: object) -> int:
    try:
        if pd.isna(value):
            return 0
        return int(value)
    except Exception:
        return 0


def _safe_float(value: object) -> float:
    try:
        if pd.isna(value):
            return 0.0
        return float(value)
    except Exception:
        return 0.0


def write_summary_report(
    path: str | Path,
    overview_df: pd.DataFrame,
    quality_df: pd.DataFrame,
    category_df: pd.DataFrame,
    keyword_df: pd.DataFrame,
    monitor_direction_df: pd.DataFrame,
) -> None:
    """Write a concise markdown summary for portfolio-style project deliverables."""
    path_obj = Path(path)
    path_obj.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    lines.append("# Marketplace Price Analytics Summary / public marketplace 价格分析摘要")
    lines.append("")
    lines.append("This report summarizes the latest crawl batch for public public marketplace listings. / 本报告汇总最近一次 public marketplace 公开商品采集批次。")
    lines.append("")

    if not overview_df.empty:
        row = overview_df.iloc[0]
        lines.append("## Batch Overview / 批次总览")
        lines.append("")
        lines.append(f"- Crawl batch id: `{row['crawl_batch_id']}`")
        lines.append(f"- Item count: {_safe_int(row.get('item_count'))}")
        lines.append(f"- Average total cost: {_safe_float(row.get('avg_total_cost')):.2f}")
        lines.append(f"- Median total cost: {_safe_float(row.get('median_total_cost')):.2f}")
        lines.append("")

    if not quality_df.empty:
        raw_count = _safe_int(quality_df['raw_count'].sum()) if 'raw_count' in quality_df else 0
        cleaned_count = _safe_int(quality_df['cleaned_count'].sum()) if 'cleaned_count' in quality_df else 0
        valid_count = _safe_int(quality_df['valid_count'].sum()) if 'valid_count' in quality_df else 0
        duplicate_removed_count = _safe_int(quality_df['duplicate_removed_count'].sum()) if 'duplicate_removed_count' in quality_df else 0
        covered_keywords = _safe_int(quality_df['covered_keywords'].sum()) if 'covered_keywords' in quality_df else len(quality_df)

        lines.append("## Data Quality / 数据质量")
        lines.append("")
        lines.append(f"- Raw count: {raw_count}")
        lines.append(f"- Cleaned count: {cleaned_count}")
        lines.append(f"- Valid count: {valid_count}")
        lines.append(f"- Duplicate removed count: {duplicate_removed_count}")
        lines.append(f"- Covered keywords: {covered_keywords}")
        lines.append("")

    if not category_df.empty:
        row = category_df.sort_values("item_count", ascending=False).iloc[0]
        lines.append("## Category Highlight / 类目亮点")
        lines.append("")
        lines.append(
            f"- Top category by record count: **{row['category_std']}** with {_safe_int(row.get('item_count'))} listings "
            f"and average total cost of {_safe_float(row.get('avg_total_cost')):.2f}."
        )
        lines.append("")

    if not keyword_df.empty:
        lines.append("## Market Snapshot / 市场快照")
        lines.append("")
        for _, row in keyword_df.sort_values("item_count", ascending=False).head(5).iterrows():
            lines.append(
                f"- `{row['search_keyword']}`: {_safe_int(row.get('item_count'))} items, "
                f"median total cost {_safe_float(row.get('median_total_cost')):.2f}, "
                f"free shipping ratio {_safe_float(row.get('free_shipping_ratio')):.2%}."
            )
        lines.append("")

    if not monitor_direction_df.empty and _safe_int(monitor_direction_df.get('item_count', pd.Series(dtype=int)).sum()) > 0:
        lines.append("## Optional Repeated Listing Comparison / 可选重复 listing 对比")
        lines.append("")
        lines.append("- Price movement is reported only for listings that appeared in more than one crawl batch.")
        for _, row in monitor_direction_df.iterrows():
            lines.append(f"- {row['change_direction']}: {_safe_int(row.get('item_count'))}")
        lines.append("")

    path_obj.write_text("\n".join(lines), encoding="utf-8")


def write_business_notes(
    path: str | Path,
    keyword_df: pd.DataFrame,
    shipping_df: pd.DataFrame,
    outlier_df: pd.DataFrame,
) -> None:
    """Write a lightweight markdown file with business-facing takeaways."""
    path_obj = Path(path)
    path_obj.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    lines.append("# Business Notes / 业务说明")
    lines.append("")
    lines.append("## Competitor Pricing Structure / 竞品价格结构")
    lines.append("")

    if not keyword_df.empty:
        for _, row in keyword_df.head(5).iterrows():
            lines.append(
                f"- `{row['search_keyword']}` has {_safe_int(row.get('item_count'))} listings, "
                f"median total cost {_safe_float(row.get('median_total_cost')):.2f}, "
                f"and free shipping ratio {_safe_float(row.get('free_shipping_ratio')):.2%}."
            )
    else:
        lines.append("- No keyword summary available.")

    lines.append("")
    lines.append("## Shipping-Inclusive Pricing Analysis / 含运费价格分析")
    lines.append("")

    if not shipping_df.empty:
        for _, row in shipping_df.head(5).iterrows():
            lines.append(
                f"- `{row['search_keyword']}` has average shipping {_safe_float(row.get('avg_shipping')):.2f} "
                f"and {_safe_int(row.get('low_price_high_shipping_count'))} low-price/high-shipping listings."
            )
    else:
        lines.append("- No shipping summary available.")

    lines.append("")
    lines.append("## Outlier Review / 异常值检查")
    lines.append("")

    if not outlier_df.empty:
        lines.append(
            f"- {len(outlier_df)} outlier listings were flagged. "
            "Review these before using mean-based benchmarks."
        )
    else:
        lines.append("- No price outliers were flagged in this batch.")

    path_obj.write_text("\n".join(lines), encoding="utf-8")
