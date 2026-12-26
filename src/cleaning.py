"""Data-cleaning operations selectable from the dashboard."""
from __future__ import annotations

import pandas as pd

MISSING_STRATEGIES = ("Keep as is", "Drop rows", "Fill with mean", "Fill with median", "Fill with mode / most frequent")


def clean_data(
    df: pd.DataFrame,
    drop_duplicates: bool = True,
    missing_strategy: str = "Keep as is",
    trim_text: bool = True,
) -> tuple[pd.DataFrame, list[str]]:
    """Apply the chosen cleaning steps and return (clean_df, log of actions)."""
    df = df.copy()
    log: list[str] = []

    if trim_text:
        for col in df.select_dtypes(include=["object", "string"]).columns:
            df[col] = df[col].apply(lambda v: v.strip() if isinstance(v, str) else v)
            df[col] = df[col].replace("", pd.NA)

    if drop_duplicates:
        before = len(df)
        df = df.drop_duplicates()
        removed = before - len(df)
        if removed:
            log.append(f"Removed {removed} duplicate row(s).")

    missing_total = int(df.isna().sum().sum())
    if missing_total and missing_strategy != "Keep as is":
        if missing_strategy == "Drop rows":
            before = len(df)
            df = df.dropna()
            log.append(f"Dropped {before - len(df)} row(s) containing missing values.")
        else:
            for col in df.columns[df.isna().any()]:
                s = df[col]
                if missing_strategy == "Fill with mean" and pd.api.types.is_numeric_dtype(s):
                    df[col] = s.fillna(s.mean())
                elif missing_strategy == "Fill with median" and pd.api.types.is_numeric_dtype(s):
                    df[col] = s.fillna(s.median())
                else:
                    mode = s.mode(dropna=True)
                    if not mode.empty:
                        df[col] = s.fillna(mode.iloc[0])
            log.append(f"Filled {missing_total - int(df.isna().sum().sum())} missing value(s) ({missing_strategy.lower()}).")

    return df.reset_index(drop=True), log

