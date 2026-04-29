"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px


PERCENTILE_FOR_DISPLAY = 0.99

# Extremely high listing prices can stretch axes; P99 clipping keeps charts readable.


def _write_figure(fig, path: str | Path) -> None:
    path_obj = Path(path)
    path_obj.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(path_obj, include_plotlyjs="cdn")


def _positive_numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    series = pd.to_numeric(df[column], errors="coerce").dropna()
    return series[series >= 0]


def _display_max(df: pd.DataFrame, column: str, fallback: float = 1.0) -> float:
    series = _positive_numeric_series(df, column)
    if series.empty:
        return fallback
    value = float(series.quantile(PERCENTILE_FOR_DISPLAY))
    return max(value, fallback)


def export_price_distribution(cleaned_df: pd.DataFrame, path: str | Path) -> None:
    chart_df = cleaned_df.copy()
    x_max = _display_max(chart_df, "total_cost")
    plot_df = chart_df[pd.to_numeric(chart_df["total_cost"], errors="coerce") <= x_max].copy()

    fig = px.histogram(
        plot_df,
        x="total_cost",
        nbins=60,
        title="Total Cost Distribution (display clipped at P99)",
    )
    fig.update_xaxes(range=[0, x_max])
    _write_figure(fig, path)


def export_category_boxplot(cleaned_df: pd.DataFrame, path: str | Path) -> None:
    chart_df = cleaned_df.copy()
    y_max = _display_max(chart_df, "total_cost")
    plot_df = chart_df[pd.to_numeric(chart_df["total_cost"], errors="coerce") <= y_max].copy()

    fig = px.box(
        plot_df,
        x="category_std",
        y="total_cost",
        title="Total Cost by Category (display clipped at P99)",
    )
    fig.update_yaxes(range=[0, y_max])
    _write_figure(fig, path)


def export_condition_compare(condition_df: pd.DataFrame, path: str | Path) -> None:
    fig = px.bar(
        condition_df,
        x="condition_std",
        y="avg_total_cost",
        title="Average Total Cost by Condition",
    )
    _write_figure(fig, path)


def export_shipping_scatter(cleaned_df: pd.DataFrame, path: str | Path) -> None:
    chart_df = cleaned_df.copy()
    x_max = _display_max(chart_df, "current_price_num")
    y_max = _display_max(chart_df, "shipping_cost_num")
    plot_df = chart_df[
        (pd.to_numeric(chart_df["current_price_num"], errors="coerce") <= x_max)
        & (pd.to_numeric(chart_df["shipping_cost_num"], errors="coerce") <= y_max)
    ].copy()

    fig = px.scatter(
        plot_df,
        x="current_price_num",
        y="shipping_cost_num",
        color="search_keyword",
        hover_data=["product_title", "condition_std"],
        title="Item Price vs Shipping Cost (display clipped at P99)",
    )
    fig.update_xaxes(range=[0, x_max])
    fig.update_yaxes(range=[0, y_max])
    _write_figure(fig, path)


def export_monitor_direction(direction_df: pd.DataFrame, path: str | Path) -> None:
    fig = px.bar(
        direction_df,
        x="change_direction",
        y="item_count",
        title="Repeated Listing Change Direction",
    )
    _write_figure(fig, path)
