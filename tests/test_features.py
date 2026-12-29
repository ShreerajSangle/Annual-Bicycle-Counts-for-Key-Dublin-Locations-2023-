"""The dashboard must agree with the decision brief."""

import pandas as pd
import pytest

from src import clean, features, years

OUT = clean.ROOT / "outputs"
YEARS = sorted(clean.RAW_FILES)


@pytest.fixture(scope="module")
def loaded():
    return {year: features.load_year(year) for year in YEARS}


@pytest.mark.parametrize("year", YEARS)
def test_dashboard_accepts_the_same_counters_as_the_brief(loaded, year):
    base = pd.read_csv(OUT / "quality_table.csv").assign(year=clean.BASE_YEAR)
    published = pd.concat([base, pd.read_csv(OUT / "year_quality.csv")])
    published = published[(published["year"] == year) & (published["status"] == "accepted")]
    assert loaded[year].accepted == list(published["site_id"])


@pytest.mark.parametrize("year", YEARS)
def test_directions_add_up_to_the_counter_total(loaded, year):
    data = loaded[year]
    for site in data.accepted:
        summed = data.directions[site].sum(axis=1, min_count=1)
        pd.testing.assert_series_equal(
            summed.where(data.hourly[site].notna()), data.hourly[site], check_names=False, check_dtype=False
        )


def test_days_with_a_missing_hour_are_left_out():
    hours = pd.date_range("2023-01-02", periods=48, freq="h")
    counts = pd.DataFrame({"a": 1.0}, index=hours)
    counts.iloc[30] = None
    daily = features.daily_passes(counts)["a"]
    assert daily.iloc[0] == 24
    assert pd.isna(daily.iloc[1])


def test_clock_change_day_is_kept(loaded):
    """26 March 2023 really has 23 hours, so it is complete."""
    daily = features.daily_passes(loaded[2023].hourly)
    assert pd.notna(daily.loc["2023-03-26", "grove_road"])


def test_silent_directions_are_not_offered(loaded):
    directions = loaded[2023].directions.columns
    assert len([d for site, d in directions if site == "griffith_clare"]) == 1
    assert len([d for site, d in directions if site == "grove_road"]) == 2


def test_consistent_advice():
    base = pd.read_csv(OUT / "timing_table.csv")
    checks = pd.read_csv(OUT / "year_check.csv")
    advice = years.consistent_advice(base, checks).set_index("site_id")
    assert advice.loc["james_larkin_rd", "busier_every_year"] == "Saturday and Sunday"
    assert advice.loc["james_larkin_rd", "years_tested"] == 4
    assert advice.loc["grove_road", "quietest_every_year"] == "Sunday"
    assert advice.loc["richmond_in", "busier_every_year"] == "Saturday"


def test_consistent_advice_can_be_empty():
    """If years disagree completely, nothing is recommended."""
    base = pd.DataFrame([{"site_id": "a", "avoid": "Saturday and Sunday"}])
    checks = pd.DataFrame([{"site_id": "a", "avoid": "Weekday", "label": years.REVERSED}])
    row = years.consistent_advice(base, checks).iloc[0]
    assert row["quietest_every_year"] == ""
    assert row["busier_every_year"] == ""
