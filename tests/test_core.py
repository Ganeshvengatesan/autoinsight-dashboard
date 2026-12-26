import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import analysis, charts, cleaning, data_loader, report  # noqa: E402


@pytest.fixture
def df():
    return pd.DataFrame({
        "date": pd.date_range("2024-01-01", periods=10, freq="D"),
        "region": ["A", "B"] * 5,
        "sales": [10, 20, 30, 40, 50, 60, 70, 80, 90, 1000],
        "qty": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    })


def test_load_csv_and_detect_types():
    csv = b"Date,City,Amount\n2024-01-01,X,5\n2024-01-02,Y,7\n2024-01-03,X,9\n"
    df = data_loader.load_file(csv, "t.csv")
    types = data_loader.detect_column_types(df)
    assert types.datetime == ["Date"]
    assert types.categorical == ["City"]
    assert types.numeric == ["Amount"]


def test_load_excel_roundtrip(df):
    data = report.to_excel_bytes({"Sheet1": df})
    assert data_loader.list_excel_sheets(data) == ["Sheet1"]
    loaded = data_loader.load_file(data, "x.xlsx")
    assert len(loaded) == 10


def test_unsupported_file():
    with pytest.raises(ValueError):
        data_loader.load_file(b"abc", "file.txt")


def test_cleaning_duplicates_and_missing():
    d = pd.DataFrame({"a": [1, 1, np.nan, 4], "b": ["x", "x", "y", None]})
    out, log = cleaning.clean_data(d, drop_duplicates=True, missing_strategy="Fill with mean")
    assert len(out) == 3
    assert out["a"].isna().sum() == 0
    assert out["b"].isna().sum() == 0
    assert log


def test_cleaning_drop_rows():
    d = pd.DataFrame({"a": [1, np.nan, 3]})
    out, _ = cleaning.clean_data(d, missing_strategy="Drop rows")
    assert len(out) == 2


def test_outliers(df):
    out, lo, hi = analysis.detect_outliers(df, "sales")
    assert list(out["sales"]) == [1000]


def test_group_and_timeseries(df):
    g = analysis.group_aggregate(df, "region", "qty", "Sum")
    assert g.iloc[0, 1] == 30  # B: 2+4+6+8+10
    ts = analysis.time_series(df, "date", "qty", "W", "Sum")
    assert ts["qty"].sum() == 55


def test_insights_and_report(df):
    ins = analysis.generate_insights(df, ["sales", "qty"], ["region"], ["date"])
    assert any("correlation" in i.lower() for i in ins)
    figs = [charts.histogram(df, "sales"), charts.bar(df, "region", "sales"), charts.pie(df, "region"),
            charts.heatmap(analysis.correlation_matrix(df, ["sales", "qty"])), charts.line(df, "date", "qty"),
            charts.scatter(df, "qty", "sales"), charts.box(df, "sales", "region")]
    html = report.build_html_report("T", analysis.dataset_overview(df), ins,
                                    {"Num": analysis.numeric_summary(df, ["sales"])}, figs).decode()
    assert "<html>" in html and "Key insights" in html
