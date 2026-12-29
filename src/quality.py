"""Decide which counters can be trusted, and say why.

Thresholds were chosen after looking at how the 12 counters separate. They are
judgements, not standards, so they are named here where they can be challenged.
"""

import pandas as pd

MIN_COVERAGE = 0.90  # share of hours with a usable reading, for full-year use
MAX_DAYTIME_ZEROS = 0.10  # share of 07:00-19:00 readings that are zero
DAYTIME = range(7, 19)


def blank_dead_days(hourly):
    """Treat a whole day of zeros as a failed counter, not an empty road."""
    daily = hourly.resample("D").sum(min_count=1)
    dead = daily.eq(0)
    mask = dead.reindex(hourly.index.normalize()).set_axis(hourly.index)
    return hourly.mask(mask), dead.sum()


def silent_directions(raw, sites):
    """Counters with readings whose second direction is always zero."""
    silent = {}
    for site_id, group in sites.groupby("site_id", sort=False):
        sums = raw[list(group["source_column"])].sum()
        if sums.iloc[0] > 0 and sums.eq(0).any():
            silent[site_id] = sums.index[sums.eq(0)][0].rsplit(" ", 1)[-1].lower()
    return silent


def assess(hourly):
    """Return (table with a status and reason per counter, usable hourly data)."""
    usable, dead_days = blank_dead_days(hourly)
    daytime = usable[usable.index.hour.isin(DAYTIME)]
    rows = []
    for site in hourly:
        reported, series = hourly[site], usable[site]
        coverage = series.notna().mean()
        zeros = daytime[site].dropna().eq(0).mean()
        if reported.notna().sum() == 0:
            status, reason = "rejected", "No readings at all"
        elif reported.sum() == 0:
            status, reason = "rejected", "Reports zero for the whole year"
        elif zeros > MAX_DAYTIME_ZEROS:
            status, reason = (
                "rejected",
                f"Zero in {zeros:.0%} of daytime hours: under-counting or barely used, cannot tell which",
            )
        elif coverage < MIN_COVERAGE:
            last = series.last_valid_index()
            ends_early = (hourly.index[-1] - last).days >= 7
            status = "part-year"
            reason = (
                f"Usable readings stop on {last.day} {last:%B}"
                if ends_early
                else f"Only {coverage:.0%} of hours are usable"
            )
        else:
            status, reason = "accepted", "Passes all checks"
        rows.append(
            {
                "site_id": site,
                "status": status,
                "reason": reason,
                "hours_reported_pct": round(100 * reported.notna().mean(), 1),
                "all_zero_days": int(dead_days[site]),
                "usable_hours_pct": round(100 * coverage, 1),
                "daytime_zero_pct": round(100 * zeros, 1) if pd.notna(zeros) else None,
                "total_passes": int(reported.sum()),
            }
        )
    return pd.DataFrame(rows).set_index("site_id"), usable
