import numpy as np
import pandas as pd
import pytest

from src import cleaning
from src.stats import cancel_rate, lead_band, wilson_interval


def frame(**columns):
    return pd.DataFrame(columns)


def test_null_agent_and_company_become_a_category():
    df = frame(agent=[9.0, np.nan, "NULL"], company=[np.nan, 40.0, "NULL"])
    out, log = cleaning.label_no_agent_company(df)
    assert out["agent"].tolist() == ["9", "none", "none"]
    assert out["company"].tolist() == ["none", "40", "none"]
    assert (log["rows_affected"], log["cells_changed"]) == (3, 4)


def test_children_and_country_fills_do_not_modify_the_input():
    df = frame(children=[2.0, np.nan], country=["GBR", None])
    out, _ = cleaning.fill_children(df)
    out, log = cleaning.fill_country(out)
    assert out["children"].tolist() == [2, 0]
    assert out["country"].tolist() == ["GBR", "Unknown"]
    assert log["cells_changed"] == 1
    assert df["children"].isna().sum() == 1 and df["country"].isna().sum() == 1


def test_undefined_meal_is_self_catering():
    out, log = cleaning.merge_undefined_meal(frame(meal=["BB", "Undefined", "SC"]))
    assert out["meal"].tolist() == ["BB", "SC", "SC"]
    assert log["cells_changed"] == 1


def test_only_rows_with_no_guests_are_dropped():
    df = frame(adults=[0, 0, 2], children=[0, 1, 0], babies=[0, 0, 0])
    out, log = cleaning.drop_zero_guest_rows(df)
    assert out.index.tolist() == [1, 2]
    assert (log["rows_before"], log["rows_after"]) == (3, 2)


def test_impossible_adr_is_blanked_but_the_row_stays():
    out, log = cleaning.blank_impossible_adr(frame(adr=[-6.38, 0.0, 510.0, 5400.0]))
    assert out["adr"].isna().tolist() == [True, False, False, True]
    assert log["rows_after"] == 4


def test_exact_duplicates_keep_one_copy():
    out, log = cleaning.drop_exact_duplicates(frame(a=[1, 1, 2], b=[3, 3, 3]))
    assert len(out) == 2 and log["rows_affected"] == 1


def test_wilson_interval_brackets_the_rate():
    low, high = wilson_interval(0, 10)
    assert low == pytest.approx(0) and 0.2 < high < 0.35
    low, high = wilson_interval(50, 100)
    assert low == pytest.approx(0.404, abs=0.001) and high == pytest.approx(0.596, abs=0.001)


def test_cancel_rate_and_lead_bands():
    df = frame(g=["a", "a", "b"], is_canceled=[1, 0, 1])
    table = cancel_rate(df, "g")
    assert table.loc["a", "n"] == 2 and table.loc["a", "rate"] == 0.5
    assert lead_band(pd.Series([0, 7, 8, 365, 366])).astype(str).tolist() == [
        "0-7", "0-7", "8-30", "181-365", "366+"
    ]


@pytest.fixture(scope="module")
def raw():
    return cleaning.load_raw()


def test_real_file_is_cleaned_as_documented(raw):
    assert raw.shape == (119390, 32)
    out, log = cleaning.clean(raw)
    changed = dict(zip(log["step"], log["rows_affected"]))
    assert changed["children: missing -> 0"] == 4
    assert changed["country: missing -> 'Unknown'"] == 488
    assert changed["drop rows with zero guests"] == 180
    assert changed["adr: negative or extreme -> missing"] == 2
    assert len(out) == 119390 - 180
    assert out.drop(columns="adr").isna().sum().sum() == 0
    assert out["adr"].isna().sum() == 2
    assert not (out["meal"] == "Undefined").any()


def test_deduplication_lowers_the_headline_rate(raw):
    kept, _ = cleaning.clean(raw)
    deduplicated, _ = cleaning.clean(raw, deduplicate=True)
    assert kept["is_canceled"].mean() == pytest.approx(0.3708, abs=0.001)
    assert deduplicated["is_canceled"].mean() < 0.29
