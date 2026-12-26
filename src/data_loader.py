"""Loading spreadsheet files (CSV / Excel) and detecting column types."""
from __future__ import annotations

import io
from dataclasses import dataclass, field

import pandas as pd

SUPPORTED_EXTENSIONS = (".csv", ".xlsx", ".xls")


@dataclass
class ColumnTypes:
    numeric: list[str] = field(default_factory=list)
    categorical: list[str] = field(default_factory=list)
    datetime: list[str] = field(default_factory=list)
    text: list[str] = field(default_factory=list)


def list_excel_sheets(file_bytes: bytes) -> list[str]:
    """Return sheet names of an Excel workbook."""
    return pd.ExcelFile(io.BytesIO(file_bytes)).sheet_names


def load_file(file_bytes: bytes, filename: str, sheet: str | None = None) -> pd.DataFrame:
    """Read an uploaded CSV/Excel file into a DataFrame."""
    name = filename.lower()
    if name.endswith(".csv"):
        # Try common encodings so files exported from Excel on Windows also work.
        for enc in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                df = pd.read_csv(io.BytesIO(file_bytes), encoding=enc, sep=None, engine="python")
                break
            except UnicodeDecodeError:
                continue
        else:  # pragma: no cover
            raise ValueError("Could not decode the CSV file.")
    elif name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet or 0)
    else:
        raise ValueError(f"Unsupported file type. Use one of: {', '.join(SUPPORTED_EXTENSIONS)}")

    if df.empty:
        raise ValueError("The file contains no data rows.")
    df.columns = [str(c).strip() for c in df.columns]
    df = df.dropna(how="all").dropna(axis=1, how="all")
    return parse_dates(df)


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert text columns that look like dates into datetime columns."""
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        sample = df[col].dropna().astype(str).head(200)
        if sample.empty:
            continue
        # Skip columns that are plainly numeric strings.
        if pd.to_numeric(sample, errors="coerce").notna().mean() > 0.9:
            continue
        parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
        if parsed.notna().mean() >= 0.9:
            df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")
    return df


def detect_column_types(df: pd.DataFrame, max_categories: int = 50) -> ColumnTypes:
    """Classify columns as numeric, categorical, datetime or free text."""
    types = ColumnTypes()
    for col in df.columns:
        s = df[col]
        if pd.api.types.is_bool_dtype(s):
            types.categorical.append(col)
        elif pd.api.types.is_numeric_dtype(s):
            types.numeric.append(col)
        elif pd.api.types.is_datetime64_any_dtype(s):
            types.datetime.append(col)
        else:
            n_unique = s.nunique(dropna=True)
            if n_unique <= max_categories or n_unique <= 0.05 * len(s):
                types.categorical.append(col)
            else:
                types.text.append(col)
    return types

