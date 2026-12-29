"""Checks that would have caught the errors in the 2024 version."""

import csv
import hashlib

import pandas as pd
import pytest

from src import clean, quality, windows, years

RAW_SHA256 = {
    2022: "357701a09ef81fb7bf3380879ab723558b8db91e1d1d43a0de7349fb79e25710",
    2023: "e17e71d169eaa77a1043ed0fb1a9f94cbf8752c4950b06645df99763dfab2dde",
    2024: "3802e41ba90ffa6d330d4f4c7dc5d4e67aba66a0bdc0e533bd3618a62920f36a",
    2025: "2e7bd3a9716b0a46e15a6b75ad37c809c690efc2f0cbda84b4c0dc86ebb42916",
}
YEARS = sorted(RAW_SHA256)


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


@pytest.mark.parametrize("year", YEARS)
def test_raw_files_are_unchanged(year):
    assert hashlib.sha256(clean.RAW_FILES[year].read_bytes()).hexdigest() == RAW_SHA256[year]


@pytest.mark.parametrize("year", YEARS)
def test_every_source_column_is_mapped_once(year):
    raw, sites = clean.load_raw(year), clean.load_sites(year)
    assert sorted(sites["source_column"]) == sorted(raw.columns)
    assert sites.loc[sites["role"] == "total", "site_id"].is_unique


# Cleaning


@pytest.mark.parametrize("year", YEARS)
def test_totals_equal_the_sum_of_directions(year):
    assert set(clean.direction_mismatches(clean.load_raw(year), clean.load_sites(year)).values()) == {0}


@pytest.mark.parametrize("year", YEARS)
def test_one_clock_change_row_is_removed_each_year(year):
    raw, (hourly, _) = clean.load_raw(year), clean.load_clean(year)
    assert len(raw) - len(hourly) == 1 and hourly.index.is_unique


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


@pytest.mark.parametrize(
    "year, output", [(2023, "timing_table"), (2022, "year_check"), (2024, "year_check"), (2025, "year_check")]
)
def test_exposure_matches_a_separate_calculation(year, output):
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
    if year == 2022:
        columns |= {
            "richmond_in": "Richmond Street Cyclists 2 ",
            "richmond_out": "Richmond Street Cyclists 1",
        }
    with open(clean.HOLIDAYS) as f:
        holidays = {date.fromisoformat(row["date"]) for row in csv.DictReader(f)}
    published = pd.read_csv(clean.ROOT / f"outputs/{output}.csv")
    if "year" in published:
        published = published[(published["year"] == year) & (published["label"] != years.NOT_TESTABLE)]
    published = published.set_index("site_id")
    assert len(published) >= 3
    for site in published.index:
        days = {}
        with open(clean.RAW_FILES[year], encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                t = datetime.strptime(row["Time"], "%d/%m/%Y %H:%M")
                if 10 <= t.hour < 16 and t.date() not in holidays:
                    reading = float(row[columns[site]]) if row[columns[site]] else float("nan")
                    days[t.date()] = days.get(t.date(), 0) + reading
        for name, wanted in [("weekday", range(5)), ("saturday", [5]), ("sunday", [6])]:
            values = [v for d, v in days.items() if d.weekday() in wanted and v == v]
            assert published.loc[site, f"{name}_passes"] == pytest.approx(sum(values) / len(values), abs=1e-3)


# Other years


def test_holidays_are_complete():
    holidays = clean.load_holidays()
    assert holidays.is_unique
    assert pd.Timestamp("2022-03-18") in holidays  # one-off day of remembrance
    assert pd.Timestamp("2022-02-07") not in holidays  # St Brigid's Day began in 2023
    for year in YEARS:
        mondays = [d for d in holidays if d.year == year and d.day_of_week == 0]
        assert {5, 6, 8, 10} <= {d.month for d in mondays}


@pytest.mark.parametrize(
    "quietest, advice_2023, advice, busier, expected",
    [
        ("Weekday", "Weekday", "Weekday", "Saturday and Sunday", years.HELD),
        ("Sunday", "Saturday or Sunday", "Sunday", "Weekday and Saturday", years.PARTLY),
        ("Sunday", "Sunday", "Weekday or Sunday", "Saturday", years.PARTLY),
        ("Weekday", "Weekday", "Sunday", "Weekday and Saturday", years.REVERSED),
        ("Sunday", "Sunday", "No clear difference", "", years.NO_DIFFERENCE),
    ],
)
def test_outcome_labels(quietest, advice_2023, advice, busier, expected):
    assert years.outcome(quietest, advice_2023, advice, busier) == expected


def test_failed_counters_are_never_counted_as_held():
    checks = pd.read_csv(clean.ROOT / "outputs/year_check.csv")
    status = pd.read_csv(clean.ROOT / "outputs/year_quality.csv").set_index(["year", "site_id"])["status"]
    for row in checks.itertuples():
        assert (row.label == years.NOT_TESTABLE) == (status[row.year, row.site_id] != "accepted")


def test_one_reversal_is_enough_to_withdraw_advice():
    checks = pd.DataFrame({"site_id": "a", "label": [years.HELD, years.HELD, years.REVERSED]})
    assert years.standing(checks)["standing"].item() == "Withdrawn"


def test_frozen_advice_matches_the_2023_results():
    frozen = pd.read_csv(clean.ROOT / "outputs/recommendations_2023.csv").set_index("site_id")["advice_2023"]
    current = pd.read_csv(clean.ROOT / "outputs/timing_table.csv").set_index("site_id")["recommended"]
    assert frozen.to_dict() == current.to_dict()
