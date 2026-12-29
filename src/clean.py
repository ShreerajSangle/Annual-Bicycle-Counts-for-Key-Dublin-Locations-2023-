"""Load the raw counts and return one trustworthy total per counter per hour.

Three rules, each fixing an error in the 2024 coursework version:
  1. A blank stays blank. Missing data is not "zero cyclists".
  2. Only the site total is used. Totals already include both directions.
  3. High counts are kept. Rush hour is real demand, not an outlier.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/cycle-counts-1-jan-31-december-2023.csv"
SITES = ROOT / "data/reference/sites.csv"
HOLIDAYS = ROOT / "data/reference/holidays_2023.csv"


def load_raw(path=RAW):
    """Raw file with a parsed time index. Values are untouched."""
    raw = pd.read_csv(path)
    raw["Time"] = pd.to_datetime(raw["Time"], format="%d/%m/%Y %H:%M")
    return raw.set_index("Time")


def load_sites(path=SITES):
    return pd.read_csv(path)


def load_holidays(path=HOLIDAYS):
    return pd.DatetimeIndex(pd.read_csv(path, parse_dates=["date"])["date"])


def drop_clock_change_row(raw):
    """Remove the blank row the source adds when clocks go forward.

    On 26 March 2023 the hour 01:00-02:00 did not exist. The file fills the gap
    with an all-blank row labelled 02:00, just before the real 02:00 row.
    Only all-blank rows with a repeated label are dropped.
    """
    phantom = raw.index.duplicated(keep=False) & raw.isna().all(axis=1).to_numpy()
    cleaned = raw[~phantom]
    if cleaned.index.has_duplicates:
        raise ValueError("Repeated timestamps that contain data: check the source file")
    return cleaned


def direction_mismatches(raw, sites):
    """Hours where a counter's total differs from the sum of its directions."""
    result = {}
    for site_id, group in sites.groupby("site_id", sort=False):
        directions = group.loc[group["role"] == "direction", "source_column"]
        if directions.empty:
            continue
        total = raw[group.loc[group["role"] == "total", "source_column"].item()]
        summed = raw[list(directions)].sum(axis=1, min_count=len(directions))
        agree = (total == summed) | (total.isna() & summed.isna())
        result[site_id] = int((~agree).sum())
    return result


def site_totals(raw, sites):
    """One column per counter, using the total only."""
    totals = sites[sites["role"] == "total"]
    return raw[list(totals["source_column"])].set_axis(list(totals["site_id"]), axis=1)


def load_clean():
    """Hourly totals: one row per real hour, one column per counter."""
    sites = load_sites()
    raw = drop_clock_change_row(load_raw())
    unmapped = set(raw.columns) ^ set(sites["source_column"])
    if unmapped:
        raise ValueError(f"sites.csv does not match the raw file: {unmapped}")
    return site_totals(raw, sites), sites
