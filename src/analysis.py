"""Statistical analysis and automatic insight generation."""
from __future__ import annotations

import numpy as np
import pandas as pd

AGGREGATIONS = {"Sum": "sum", "Mean": "mean", "Median": "median", "Count": "count", "Min": "min", "Max": "max"}


def dataset_overview(df: pd.DataFrame) -> dict:
    return {
        "rows": len(df),
        "columns": df.shape[1],
        "missing_cells": int(df.isna().sum().sum()),
        "missing_pct": round(float(df.isna().mean().mean() * 100), 2) if df.size else 0.0,
        "duplicates": int(df.duplicated().sum()),
        "memory_kb": round(df.memory_usage(deep=True).sum() / 1024, 1),
    }


def numeric_summary(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Descriptive statistics including skewness and kurtosis."""
    if not cols:
        return pd.DataFrame()
    desc = df[cols].describe().T
    desc["median"] = df[cols].median()
    desc["skewness"] = df[cols].skew()
    desc["kurtosis"] = df[cols].kurtosis()
    desc["missing"] = df[cols].isna().sum()
    return desc.round(3)


def categorical_summary(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    rows = []
    for c in cols:
        vc = df[c].value_counts(dropna=True)
        rows.append({
            "column": c,
            "unique": int(df[c].nunique()),
            "most_frequent": vc.index[0] if not vc.empty else None,
            "frequency": int(vc.iloc[0]) if not vc.empty else 0,
            "missing": int(df[c].isna().sum()),
        })
    return pd.DataFrame(rows).set_index("column") if rows else pd.DataFrame()


def missing_values(df: pd.DataFrame) -> pd.DataFrame:
    m = pd.DataFrame({"missing": df.isna().sum(), "percent": (df.isna().mean() * 100).round(2)})
    return m[m["missing"] > 0].sort_values("missing", ascending=False)


def correlation_matrix(df: pd.DataFrame, cols: list[str], method: str = "pearson") -> pd.DataFrame:
    if len(cols) < 2:
        return pd.DataFrame()
    return df[cols].corr(method=method).round(3)


def group_aggregate(df: pd.DataFrame, group_col: str, value_col: str, agg: str) -> pd.DataFrame:
    func = AGGREGATIONS[agg]
    out = df.groupby(group_col, dropna=False)[value_col].agg(func).reset_index()
    out.columns = [group_col, f"{agg} of {value_col}"]
    return out.sort_values(out.columns[1], ascending=False).reset_index(drop=True)


def time_series(df: pd.DataFrame, date_col: str, value_col: str, freq: str, agg: str) -> pd.DataFrame:
    func = AGGREGATIONS[agg]
    s = df.dropna(subset=[date_col]).set_index(date_col)[value_col].resample(freq).agg(func)
    return s.reset_index()


def detect_outliers(df: pd.DataFrame, col: str) -> tuple[pd.DataFrame, float, float]:
    """IQR (Tukey) outlier detection. Returns (outlier rows, lower bound, upper bound)."""
    s = df[col].dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return df[(df[col] < lo) | (df[col] > hi)], float(lo), float(hi)


def generate_insights(df: pd.DataFrame, numeric: list[str], categorical: list[str], datetime: list[str]) -> list[str]:
    """Produce plain-language findings about the dataset."""
    insights: list[str] = []
    ov = dataset_overview(df)
    insights.append(f"The dataset has **{ov['rows']:,} rows** and **{ov['columns']} columns**.")

    if ov["missing_cells"]:
        mv = missing_values(df)
        insights.append(
            f"**{ov['missing_cells']:,} missing values** ({ov['missing_pct']}% of cells); "
            f"the column with most gaps is **{mv.index[0]}** ({mv['percent'].iloc[0]}%)."
        )
    else:
        insights.append("There are **no missing values**.")
    if ov["duplicates"]:
        insights.append(f"Found **{ov['duplicates']} duplicate rows**.")

    for c in numeric[:5]:
        s = df[c].dropna()
        if s.empty:
            continue
        skew = s.skew()
        shape = "roughly symmetric" if abs(skew) < 0.5 else ("right-skewed" if skew > 0 else "left-skewed")
        n_out = len(detect_outliers(df, c)[0])
        insights.append(
            f"**{c}** ranges from {s.min():,.2f} to {s.max():,.2f} (mean {s.mean():,.2f}); "
            f"distribution is {shape}" + (f", with {n_out} outlier(s)." if n_out else ".")
        )

    if len(numeric) >= 2:
        corr = df[numeric].corr().abs()
        corr = corr.mask(np.eye(len(corr), dtype=bool), 0)
        if corr.notna().any().any() and corr.max().max() > 0:
            a, b = corr.stack().idxmax()
            r = df[numeric].corr().loc[a, b]
            strength = "strong" if abs(r) >= 0.7 else "moderate" if abs(r) >= 0.4 else "weak"
            insights.append(f"Strongest correlation: **{a}** and **{b}** (r = {r:.2f}, {strength}, {'positive' if r > 0 else 'negative'}).")

    for c in categorical[:3]:
        vc = df[c].value_counts(normalize=True)
        if not vc.empty:
            insights.append(f"In **{c}**, the most common value is **{vc.index[0]}** ({vc.iloc[0] * 100:.1f}% of rows).")

    if datetime and numeric:
        d, v = datetime[0], numeric[0]
        ts = df.dropna(subset=[d]).sort_values(d)
        if len(ts) > 3:
            insights.append(f"Data spans **{ts[d].min():%d %b %Y}** to **{ts[d].max():%d %b %Y}**.")
            half = len(ts) // 2
            first, second = ts[v].iloc[:half].mean(), ts[v].iloc[half:].mean()
            if first:
                change = (second - first) / abs(first) * 100
                trend = "increased" if change > 0 else "decreased"
                insights.append(f"Average **{v}** {trend} by **{abs(change):.1f}%** from the first half of the period to the second.")
    return insights

