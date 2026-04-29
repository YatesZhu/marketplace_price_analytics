"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import pandas as pd


def attach_listing_key(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create a monitoring key using item_id when available, otherwise the item_url.
    """
    df = df.copy()
    df["listing_key"] = df["item_id"].astype("object").where(df["item_id"].notna(), pd.NA)
    df["listing_key"] = df["listing_key"].replace("", pd.NA)
    missing_mask = df["listing_key"].isna()
    df.loc[missing_mask, "listing_key"] = df.loc[missing_mask, "item_url"].astype("object")
    return df


def attach_outlier_flag(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flag total_cost outliers using the IQR rule within each search keyword.
    """
    df = df.copy()
    df["is_price_outlier"] = False

    for keyword, group in df.groupby("search_keyword", dropna=False):
        values = group["total_cost"].dropna()
        if len(values) < 4:
            continue
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (
            (df["search_keyword"] == keyword)
            & df["total_cost"].notna()
            & ((df["total_cost"] < lower) | (df["total_cost"] > upper))
        )
        df.loc[mask, "is_price_outlier"] = True

    return df


def attach_low_price_high_shipping_flag(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flag listings where the item price is below the keyword median, but shipping
    cost is above the keyword 75th percentile.
    """
    df = df.copy()
    df["is_low_price_high_shipping"] = False

    for keyword, group in df.groupby("search_keyword", dropna=False):
        price_median = group["current_price_num"].dropna().median()
        shipping_p75 = group["shipping_cost_num"].dropna().quantile(0.75)
        if pd.isna(price_median) or pd.isna(shipping_p75):
            continue

        mask = (
            (df["search_keyword"] == keyword)
            & df["current_price_num"].notna()
            & df["shipping_cost_num"].notna()
            & (df["current_price_num"] < price_median)
            & (df["shipping_cost_num"] > shipping_p75)
        )
        df.loc[mask, "is_low_price_high_shipping"] = True

    return df
