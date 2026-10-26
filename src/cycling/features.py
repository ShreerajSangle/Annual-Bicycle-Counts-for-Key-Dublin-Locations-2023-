"""Aggregations on the tidy hourly table. All of them respect missingness."""

from __future__ import annotations

import pandas as pd

MIN_HOURS_PER_DAY = 20  # a day with fewer reported hours is treated as missing, not low


def totals(long: pd.DataFrame) -> pd.DataFrame:
    return long[long["level"] == "total"]


def daily_by_counter(long: pd.DataFrame) -> pd.DataFrame:
    """One row per (date, counter_id): count, n_hours. Incomplete days become NaN."""
    t = totals(long).copy()
    t["date"] = t["timestamp"].dt.normalize()
    g = t.groupby(["date", "counter_id"], observed=True)["count"]
    out = pd.DataFrame({"count": g.sum(min_count=1), "n_hours": g.count()}).reset_index()
    out.loc[out["n_hours"] < MIN_HOURS_PER_DAY, "count"] = float("nan")
    return out


def counter_summary(long: pd.DataFrame) -> pd.DataFrame:
    """Coverage and volume per counter, over whatever period `long` covers."""
    t = totals(long)
    g = t.groupby("counter_id", observed=True)["count"]
    s = pd.DataFrame(
        {
            "hours": g.size(),
            "reported_hours": g.count(),
            "total": g.sum(min_count=1),
        }
    )
    s["coverage"] = s["reported_hours"] / s["hours"]
    last = t.dropna(subset=["count"]).groupby("counter_id", observed=True)["timestamp"].max()
    s["last_reported"] = last
    return s.reset_index()


def core_counters(long: pd.DataFrame, min_coverage: float = 0.95) -> list[str]:
    """Counters that report almost always and are not stuck at zero."""
    s = counter_summary(long)
    ok = s[(s["coverage"] >= min_coverage) & (s["total"].fillna(0) > 0)]
    return sorted(ok["counter_id"].astype(str))


def network_daily(daily: pd.DataFrame, core: list[str]) -> pd.Series:
    """Daily total over a fixed counter set; NaN when any of them is missing that day."""
    d = daily[daily["counter_id"].isin(core)]
    wide = d.pivot(index="date", columns="counter_id", values="count")
    return wide.sum(axis=1, min_count=len(core)).rename("network_total")


def hour_weekday_profile(long: pd.DataFrame, counter_ids: list[str]) -> pd.DataFrame:
    t = totals(long)
    t = t[t["counter_id"].isin(counter_ids)].dropna(subset=["count"])
    ts = t["timestamp"]
    out = t.assign(hour=ts.dt.hour, weekday=ts.dt.dayofweek)
    return out.groupby(["weekday", "hour"], observed=True)["count"].sum().unstack("hour")
