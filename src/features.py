"""Views of the counts used by the dashboard.

Cleaning and quality rules come from clean.py and quality.py, so the dashboard and the
decision brief always accept the same counters. Counters are never added together: one
cyclist can pass several of them.
"""

from dataclasses import dataclass

import pandas as pd

from src import clean, quality

DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


@dataclass
class Year:
    """One year of counts after the quality checks."""

    hourly: pd.DataFrame  # usable passes: one row per hour, one column per counter
    directions: pd.DataFrame  # the same hours, columns are (site_id, direction)
    table: pd.DataFrame  # status and reason for each counter
    names: dict  # site_id -> site name

    @property
    def accepted(self):
        return list(self.table.index[self.table["status"] == "accepted"])


def load_year(year):
    hourly, sites = clean.load_clean(year)
    table, usable = quality.assess(hourly)
    names = sites.drop_duplicates("site_id").set_index("site_id")["site_name"]
    table.insert(0, "site_name", names)
    raw = clean.drop_clock_change_row(clean.load_raw(year))
    return Year(usable, direction_counts(raw, sites), table, names.to_dict())


def direction_counts(raw, sites):
    """One column per counter and direction, leaving out directions that are always zero."""
    rows = sites[sites["role"] == "direction"]
    labels = [(r.site_id, r.source_column.rsplit(" ", 1)[-1].capitalize()) for r in rows.itertuples()]
    counts = raw[list(rows["source_column"])].set_axis(pd.MultiIndex.from_tuples(labels), axis=1)
    return counts.loc[:, counts.sum() > 0]


def daily_passes(hourly):
    """Passes per day. A day with any missing hour is left out rather than under-counted."""
    days = hourly.resample("D")
    return days.sum().where(days.count().eq(days.size(), axis=0))


def weekday_hour_profile(series):
    """Average passes for each day of the week (rows) and hour (columns)."""
    profile = series.groupby([series.index.day_of_week, series.index.hour]).mean().unstack()
    return profile.set_axis(DAY_NAMES, axis=0)


def usable_share_by_month(hourly):
    """Share of hours with a usable reading, per counter and month."""
    return hourly.notna().groupby(hourly.index.to_period("M")).mean()
