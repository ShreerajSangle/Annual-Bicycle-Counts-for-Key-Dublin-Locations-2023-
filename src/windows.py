"""Compare weekday, Saturday and Sunday works windows at each site.

Implements the decision rule in docs/requirements.md.
"""

import numpy as np
import pandas as pd

OPTIONS = ["Weekday", "Saturday", "Sunday"]
BASE_WINDOW = (10, 16)
OTHER_WINDOWS = [(9, 15), (10, 14)]
MIN_REDUCTION = 0.10  # smallest cut in exposure treated as worth acting on
RESAMPLES = 5000
SEED = 2023


def day_types(days, holidays):
    """Weekday, Saturday or Sunday; public holidays are left blank."""
    names = np.select([days.day_of_week < 5, days.day_of_week == 5], OPTIONS[:2], OPTIONS[2])
    return pd.Series(names, index=days).mask(days.isin(holidays))


def window_exposure(hourly, holidays, window=BASE_WINDOW):
    """Passes inside the window per day. Days with any missing hour are left out."""
    start, end = window
    inside = hourly[(hourly.index.hour >= start) & (hourly.index.hour < end)]
    daily = inside.resample("D").sum(min_count=end - start)
    daily["day_type"] = day_types(daily.index, holidays)
    return daily.dropna(subset=["day_type"])


def mean_exposure(daily, site):
    return daily.groupby("day_type")[site].mean().reindex(OPTIONS)


def resampled_means(daily, site, resamples=RESAMPLES, seed=SEED):
    """Bootstrap means per option, drawing whole weeks.

    Neighbouring days share weather and school terms, so treating them as
    independent would make the intervals too narrow.
    """
    week = daily.index.to_period("W-SUN")
    grouped = daily.groupby([week, "day_type"])[site]
    sums = grouped.sum().unstack().reindex(columns=OPTIONS).fillna(0).to_numpy()
    counts = grouped.count().unstack().reindex(columns=OPTIONS).fillna(0).to_numpy()
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(sums), size=(resamples, len(sums)))
    return sums[draws].sum(axis=1) / counts[draws].sum(axis=1)


def compare(daily, site):
    """Each option against the lowest-exposure option at one site."""
    means = mean_exposure(daily, site)
    lowest = means.idxmin()
    boot = pd.DataFrame(resampled_means(daily, site), columns=OPTIONS)
    rows = []
    for option in OPTIONS:
        saving = 1 - means[lowest] / means[option]
        low, high = np.percentile(1 - boot[lowest] / boot[option], [2.5, 97.5])
        rows.append(
            {
                "site_id": site,
                "option": option,
                "days": int(daily.loc[daily["day_type"] == option, site].count()),
                "mean_passes": means[option],
                "saving_if_lowest_used": saving,
                "ci_low": low,
                "ci_high": high,
                "clearly_worse": bool(option != lowest and saving >= MIN_REDUCTION and low > 0),
            }
        )
    return pd.DataFrame(rows)


def recommend(comparison):
    """Turn one site's comparison into advice."""
    worse = list(comparison.loc[comparison["clearly_worse"], "option"])
    fine = [o for o in OPTIONS if o not in worse]
    if not worse:
        return "No clear difference", ""
    return " or ".join(fine), " and ".join(worse)


def timing(daily, sites):
    """Full comparison plus one line of advice per site."""
    comparisons, advice = [], []
    for site in sites:
        comparison = compare(daily, site)
        comparisons.append(comparison)
        means = comparison.set_index("option")["mean_passes"]
        fine, avoid = recommend(comparison)
        advice.append(
            {
                "site_id": site,
                **{f"{o.lower()}_passes": means[o] for o in OPTIONS},
                "recommended": fine,
                "avoid": avoid,
                "largest_saving_pct": 100 * (1 - means.min() / means.max()),
            }
        )
    return pd.concat(comparisons, ignore_index=True), pd.DataFrame(advice)


def weekend_ratio(daily, sites, resamples=RESAMPLES, seed=SEED):
    """Average weekend day divided by average weekday, with a 95% interval."""
    week = daily.index.to_period("W-SUN")
    weekend = daily["day_type"].ne("Weekday")
    rng = np.random.default_rng(seed)
    rows = []
    for site in sites:
        grouped = daily.groupby([week, weekend])[site]
        sums = grouped.sum().unstack().fillna(0).to_numpy()
        counts = grouped.count().unstack().fillna(0).to_numpy()
        draws = rng.integers(0, len(sums), size=(resamples, len(sums)))
        means = sums[draws].sum(axis=1) / counts[draws].sum(axis=1)
        point = sums.sum(axis=0) / counts.sum(axis=0)
        low, high = np.percentile(means[:, 1] / means[:, 0], [2.5, 97.5])
        rows.append(
            {"site_id": site, "weekend_to_weekday": point[1] / point[0], "ci_low": low, "ci_high": high}
        )
    return pd.DataFrame(rows)


def by_quarter(daily, sites):
    """Weekend-to-weekday ratio in each quarter."""
    weekend = daily["day_type"].ne("Weekday")
    means = daily.groupby([daily.index.quarter, weekend])[list(sites)].mean()
    ratio = means.xs(True, level=1) / means.xs(False, level=1)
    return ratio.T.rename(columns=lambda q: f"Q{q}").rename_axis("site_id").reset_index()


def holdout(daily, sites):
    """Derive advice from odd weeks, then check it on even weeks.

    Advice holds if, in the unused weeks, every option to avoid still has higher
    exposure than every recommended option. The stricter column asks whether the
    saving over the lowest option is still at least MIN_REDUCTION.
    """
    odd = daily.index.isocalendar().week.to_numpy() % 2 == 1
    rows = []
    for site in sites:
        fine, avoid = recommend(compare(daily[odd], site))
        unused = mean_exposure(daily[~odd], site)
        if avoid:
            avoided = unused[avoid.split(" and ")].min()
            held = avoided > unused[fine.split(" or ")].max()
            result = "held" if held else "did not hold"
            strict = "yes" if 1 - unused.min() / avoided >= MIN_REDUCTION else "no"
        else:
            result, strict = "no advice to test", ""
        rows.append(
            {
                "site_id": site,
                "advice_from_odd_weeks": fine,
                "avoid": avoid,
                **{f"even_weeks_{o.lower()}": unused[o] for o in OPTIONS},
                "result": result,
                "saving_still_10pct": strict,
            }
        )
    return pd.DataFrame(rows)


def sensitivity(hourly, holidays, sites):
    """Does the advice change if the working window changes?"""
    rows = []
    for window in [BASE_WINDOW, *OTHER_WINDOWS]:
        _, advice = timing(window_exposure(hourly, holidays, window), sites)
        for row in advice.itertuples():
            rows.append(
                {
                    "site_id": row.site_id,
                    "window": f"{window[0]:02d}:00-{window[1]:02d}:00",
                    "recommended": row.recommended,
                    "avoid": row.avoid,
                }
            )
    return pd.DataFrame(rows)


def evidence_strength(comparisons, sensitivity_table):
    """Label how far each site's advice can be leaned on.

    Firm:     same advice in every window, and every interval stays above the threshold.
    Weak:     at least one window shows no clear difference.
    Moderate: anything in between.
    """
    labels = {}
    for site, rows in sensitivity_table.groupby("site_id", sort=False):
        worse = comparisons[(comparisons["site_id"] == site) & comparisons["clearly_worse"]]
        if rows["avoid"].eq("").any():
            labels[site] = "Weak"
        elif rows["recommended"].nunique() == 1 and (worse["ci_low"] >= MIN_REDUCTION).all():
            labels[site] = "Firm"
        else:
            labels[site] = "Moderate"
    return labels


def relative_to_weekday(daily, sites):
    """Saturday and Sunday exposure as a multiple of the weekday level."""
    rows = []
    for site in sites:
        means = mean_exposure(daily, site)
        boot = pd.DataFrame(resampled_means(daily, site), columns=OPTIONS)
        for option in OPTIONS[1:]:
            low, high = np.percentile(boot[option] / boot["Weekday"], [2.5, 97.5])
            rows.append(
                {
                    "site_id": site,
                    "option": option,
                    "multiple_of_weekday": means[option] / means["Weekday"],
                    "ci_low": low,
                    "ci_high": high,
                }
            )
    return pd.DataFrame(rows)


def blanket_rules(advice):
    """Extra exposure from one rule everywhere, relative to each site's best option."""
    table = advice.set_index("site_id")[[f"{o.lower()}_passes" for o in OPTIONS]]
    extra = 100 * (table.div(table.min(axis=1), axis=0) - 1)
    extra.columns = [f"always_{o.lower()}_extra_pct" for o in OPTIONS]
    return extra.reset_index()


def peak_share(hourly, holidays, sites):
    """Share of weekday passes between 07:00-10:00 and 16:00-19:00."""
    types = day_types(hourly.index.normalize().unique(), holidays)
    weekdays = hourly[types.reindex(hourly.index.normalize()).eq("Weekday").to_numpy()]
    peak = weekdays.index.hour.isin([7, 8, 9, 16, 17, 18])
    share = 100 * weekdays.loc[peak, list(sites)].sum() / weekdays[list(sites)].sum()
    return share.rename("weekday_peak_share_pct").rename_axis("site_id").reset_index()


def hourly_profile(hourly, holidays, sites):
    """Average passes per hour of day, by type of day."""
    types = day_types(hourly.index.normalize().unique(), holidays)
    kind = types.reindex(hourly.index.normalize()).to_numpy()
    profile = hourly[list(sites)].groupby([kind, hourly.index.hour]).mean()
    return profile.rename_axis(["day_type", "hour"]).reset_index()


def sensor_shift(hourly, holidays, site, reference, date):
    """Compare a site with its neighbour, and its own ratio, before and after a date."""
    daily = window_exposure(hourly, holidays)
    cut = pd.Timestamp(date)
    rows = []
    for label, part in [("before", daily[daily.index < cut]), ("after", daily[daily.index > cut])]:
        weekend = part["day_type"].ne("Weekday")
        rows.append(
            {
                "period": label,
                "days": int(part[site].count()),
                "count_vs_neighbour": (part[site] / part[reference]).median(),
                "weekend_to_weekday": part.loc[weekend, site].mean() / part.loc[~weekend, site].mean(),
            }
        )
    return pd.DataFrame(rows)
