"""Cleaning steps for the hotel booking demand data.

Every step takes a DataFrame and returns ``(new_frame, log_entry)`` without touching
its input, so the notebook can show exactly what each decision changed.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAW_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "hotels.csv.gz"

# Values above this are treated as data-entry errors. The second highest ADR in the file
# is 510, the highest is 5400, so any threshold in between gives the same result.
ADR_CEILING = 1000.0

GUEST_COLUMNS = ["adults", "children", "babies"]


def load_raw(path: str | Path = RAW_PATH) -> pd.DataFrame:
    """Read the raw CSV. pandas already turns the strings 'NULL' and 'NA' into NaN."""
    # low_memory=False: infer each column's type from the whole file, not chunk by chunk.
    return pd.read_csv(path, low_memory=False)


def _entry(step: str, before: pd.DataFrame, after: pd.DataFrame, rows: int, cells: int) -> dict:
    return {
        "step": step,
        "rows_affected": int(rows),
        "cells_changed": int(cells),
        "rows_before": len(before),
        "rows_after": len(after),
    }


def label_no_agent_company(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """NULL agent/company means "there was none": make it a category, do not impute.

    The IDs become strings because they are labels; their mean or order means nothing.
    """
    out = df.copy()
    cells = 0
    changed_rows = pd.Series(False, index=df.index)
    for column in ["agent", "company"]:
        numbers = pd.to_numeric(out[column], errors="coerce")  # also handles literal "NULL"
        missing = numbers.isna()
        out[column] = numbers.astype("Int64").astype("string").fillna("none")
        cells += missing.sum()
        changed_rows |= missing
    return out, _entry("agent/company: NULL -> 'none'", df, out, changed_rows.sum(), cells)


def fill_children(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """The few truly missing child counts become 0, by far the most common value."""
    out = df.copy()
    numbers = pd.to_numeric(out["children"], errors="coerce")
    missing = numbers.isna()
    out["children"] = numbers.fillna(0).astype(int)
    return out, _entry("children: missing -> 0", df, out, missing.sum(), missing.sum())


def fill_country(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Unknown country stays visibly unknown instead of being merged into the mode (PRT)."""
    out = df.copy()
    missing = out["country"].isna() | out["country"].isin(["NULL", ""])
    out.loc[missing, "country"] = "Unknown"
    return out, _entry("country: missing -> 'Unknown'", df, out, missing.sum(), missing.sum())


def merge_undefined_meal(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """The data dictionary defines both 'Undefined' and 'SC' as "no meal package"."""
    out = df.copy()
    undefined = out["meal"] == "Undefined"
    out.loc[undefined, "meal"] = "SC"
    return out, _entry("meal: 'Undefined' -> 'SC'", df, out, undefined.sum(), undefined.sum())


def drop_zero_guest_rows(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """A booking for nobody is not a stay anyone could cancel or keep."""
    empty = df[GUEST_COLUMNS].sum(axis=1) == 0
    out = df.loc[~empty].copy()
    return out, _entry("drop rows with zero guests", df, out, empty.sum(), 0)


def blank_impossible_adr(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Blank only the price: the rest of the row, including the outcome, is still usable."""
    out = df.copy()
    bad = (out["adr"] < 0) | (out["adr"] > ADR_CEILING)
    out.loc[bad, "adr"] = np.nan
    return out, _entry("adr: negative or extreme -> missing", df, out, bad.sum(), bad.sum())


def drop_exact_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Keep one copy of each identical row. Used only for the sensitivity check."""
    repeated = df.duplicated()
    out = df.loc[~repeated].copy()
    return out, _entry("drop exact duplicate rows", df, out, repeated.sum(), 0)


def add_arrival_date(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    text = (
        out["arrival_date_year"].astype(str)
        + "-" + out["arrival_date_month"]
        + "-" + out["arrival_date_day_of_month"].astype(str)
    )
    out["arrival_date"] = pd.to_datetime(text, format="%Y-%B-%d")
    return out


DEFAULT_STEPS = (
    label_no_agent_company,
    fill_children,
    fill_country,
    merge_undefined_meal,
    drop_zero_guest_rows,
    blank_impossible_adr,
)


def clean(df: pd.DataFrame, deduplicate: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run all steps and return ``(clean_frame, log)``.

    Identical rows are kept by default: the file has no booking ID, and a travel agent
    booking a block of rooms produces identical rows that are all real bookings.
    """
    steps = DEFAULT_STEPS + ((drop_exact_duplicates,) if deduplicate else ())
    log = []
    for step in steps:
        df, entry = step(df)
        log.append(entry)
    return add_arrival_date(df), pd.DataFrame(log)
