"""Checks that would have caught the errors in the 2024 version."""

import csv
import hashlib

import pandas as pd
import pytest

from src import clean, quality, windows

RAW_SHA256 = "e17e71d169eaa77a1043ed0fb1a9f94cbf8752c4950b06645df99763dfab2dde"


@pytest.fixture(scope="module")
def raw():
    return clean.load_raw()


@pytest.fixture(scope="module")
def sites():
    return clean.load_sites()


@pytest.fixture(scope="module")
def hourly():
    return clean.load_clean()[0]


@pytest.fixture(scope="module")
def assessed(hourly):
    return quality.assess(hourly)


# Source data


def test_raw_file_is_unchanged():
    assert hashlib.sha256(clean.RAW.read_bytes()).hexdigest() == RAW_SHA256


def test_every_source_column_is_mapped_once(raw, sites):
    assert sorted(sites["source_column"]) == sorted(raw.columns)
    assert sites.loc[sites["role"] == "total", "site_id"].is_unique


# Cleaning


def test_totals_equal_the_sum_of_directions(raw, sites):
    assert set(clean.direction_mismatches(raw, sites).values()) == {0}


def test_no_cyclist_is_counted_twice(hourly):
    """v1 reported 5,614,428 because it added totals and directions together."""
    assert hourly.sum().sum() == 2_807_214


def test_missing_readings_stay_missing(raw, sites, hourly):
    """v1 filled every blank with zero."""
    for site_id, column in sites[sites["role"] == "total"].set_index("site_id")["source_column"].items():
        real_rows = clean.drop_clock_change_row(raw)[column]
        assert hourly[site_id].isna().sum() == real_rows.isna().sum()
    assert hourly["north_strand_sb"].isna().all()


def test_peaks_are_not_clipped(raw, hourly):
    assert hourly["grove_road"].max() == raw["Grove Road Totem"].max() == 802


def test_clock_change_row_is_removed_without_losing_data(raw, hourly):
    assert hourly.index.is_unique
    assert len(hourly) == len(raw) - 1
    assert hourly.loc["2023-03-26 02:00", "grove_road"] == 9


def test_repeated_rows_with_data_raise_an_error(raw):
    repeated = pd.concat([raw, raw.iloc[[100]]])
    with pytest.raises(ValueError):
        clean.drop_clock_change_row(repeated)


# Quality gate


def test_counter_statuses(assessed):
    table, _ = assessed
    assert table["status"].value_counts().to_dict() == {"accepted": 6, "rejected": 4, "part-year": 2}
    assert table["reason"].str.len().gt(0).all()


def test_all_zero_days_are_treated_as_missing(assessed):
    _, usable = assessed
    assert usable.loc["2023-05-10":"2023-05-16", "charleville_mall"].isna().all()


def test_only_accepted_counters_reach_the_results(assessed):
    table, _ = assessed
    accepted = set(table.index[table["status"] == "accepted"])
    for name in ["timing_table", "option_comparison", "holdout_check"]:
        assert set(pd.read_csv(clean.ROOT / f"outputs/{name}.csv")["site_id"]) == accepted


# Analysis


def test_incomplete_days_and_holidays_are_left_out(assessed):
    _, usable = assessed
    daily = windows.window_exposure(usable, clean.load_holidays())
    assert pd.isna(daily.loc["2023-05-09", "pebble_beach"])  # outage from 01:00 to 14:00
    assert pd.Timestamp("2023-12-25") not in daily.index


def test_decision_rule_can_say_no_clear_difference():
    """Identical demand every day must not produce advice."""
    hours = pd.date_range("2023-01-02", "2023-12-31 23:00", freq="h")
    flat = pd.DataFrame({"flat": 10.0}, index=hours)
    daily = windows.window_exposure(flat, pd.DatetimeIndex([]))
    assert windows.recommend(windows.compare(daily, "flat")) == ("No clear difference", "")


def test_decision_rule_finds_a_real_difference():
    hours = pd.date_range("2023-01-02", "2023-12-31 23:00", freq="h")
    values = [20.0 if t.day_of_week >= 5 else 10.0 for t in hours]
    daily = windows.window_exposure(pd.DataFrame({"busy": values}, index=hours), pd.DatetimeIndex([]))
    assert windows.recommend(windows.compare(daily, "busy")) == ("Weekday", "Saturday and Sunday")


def test_exposure_matches_a_separate_calculation():
    """Recalculate from the raw CSV without pandas or any pipeline code."""
    from datetime import date, datetime

    columns = {
        "grove_road": "Grove Road Totem",
        "james_larkin_rd": "Clontarf - James Larkin Rd",
        "pebble_beach": "Clontarf - Pebble Beach Carpark",
        "griffith_clare": "Griffith Avenue (Clare Rd Side)",
        "richmond_in": "Richmond Street Inbound",
        "richmond_out": "Richmond Street Outbound",
    }
    with open(clean.HOLIDAYS) as f:
        holidays = {date.fromisoformat(row["date"]) for row in csv.DictReader(f)}
    published = pd.read_csv(clean.ROOT / "outputs/timing_table.csv").set_index("site_id")
    for site, column in columns.items():
        days = {}
        with open(clean.RAW) as f:
            for row in csv.DictReader(f):
                t = datetime.strptime(row["Time"], "%d/%m/%Y %H:%M")
                if 10 <= t.hour < 16 and t.date() not in holidays:
                    reading = float(row[column]) if row[column] else float("nan")
                    days[t.date()] = days.get(t.date(), 0) + reading
        for name, wanted in [("weekday", range(5)), ("saturday", [5]), ("sunday", [6])]:
            values = [v for d, v in days.items() if d.weekday() in wanted and v == v]
            assert published.loc[site, f"{name}_passes"] == pytest.approx(sum(values) / len(values), abs=1e-3)
