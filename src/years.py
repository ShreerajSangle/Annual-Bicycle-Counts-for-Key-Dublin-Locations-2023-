"""Does the 2023 advice hold in other years?

The labels below were committed, together with outputs/recommendations_2023.csv,
before any other year was analysed.
"""

import pandas as pd

from src import clean, quality, windows

OTHER_YEARS = [2022, 2024, 2025]
HELD = "Held"
PARTLY = "Partly held"
NO_DIFFERENCE = "No clear difference"
REVERSED = "Reversed"
NOT_TESTABLE = "Not testable"


def split(options, joiner):
    return options.split(joiner) if options else []


def outcome(quietest_2023, advice_2023, advice, busier):
    """Label one counter in one year.

    quietest_2023  the option with the fewest passes in 2023
    advice_2023    recommended option(s) in 2023, e.g. "Saturday or Sunday"
    advice, busier the same rule applied to the other year
    """
    if not busier:
        return NO_DIFFERENCE
    if quietest_2023 in split(busier, " and "):
        return REVERSED
    if advice == advice_2023:
        return HELD
    return PARTLY


def check_year(year, frozen, holidays):
    """Apply the unchanged quality checks and decision rule to another year."""
    hourly, site_map = clean.load_clean(year)
    names = site_map.drop_duplicates("site_id").set_index("site_id")["site_name"]
    table, usable = quality.assess(hourly)
    daily = windows.window_exposure(usable, holidays)
    testable = [s for s in frozen["site_id"] if table.loc[s, "status"] == "accepted"]
    _, advice = windows.timing(daily, testable)
    advice = advice.set_index("site_id")
    rows = []
    for row in frozen.itertuples():
        result = {
            "year": year,
            "site_id": row.site_id,
            "site_name": names[row.site_id],
            "advice_2023": row.advice_2023,
        }
        if row.site_id in testable:
            found = advice.loc[row.site_id]
            result |= {
                "label": outcome(row.quietest_2023, row.advice_2023, found["recommended"], found["avoid"]),
                "reason": "",
                **found[["weekday_passes", "saturday_passes", "sunday_passes", "recommended", "avoid"]],
            }
        else:
            result |= {"label": NOT_TESTABLE, "reason": table.loc[row.site_id, "reason"]}
        rows.append(result)
    table = table.reset_index()
    table.insert(0, "site_name", table["site_id"].map(names))
    table.insert(0, "year", year)
    relative = windows.relative_to_weekday(daily, testable)
    relative.insert(0, "year", year)
    return pd.DataFrame(rows), table, relative


def check_all(frozen, holidays):
    results = [check_year(year, frozen, holidays) for year in OTHER_YEARS]
    return [pd.concat(parts, ignore_index=True) for parts in zip(*results)]


def standing(checks):
    """Turn the yearly labels into how far each site's advice can be relied on."""
    rows = []
    for site, group in checks.groupby("site_id", sort=False):
        labels = group.loc[group["label"] != NOT_TESTABLE, "label"]
        if REVERSED in set(labels):
            result = "Withdrawn"
        elif (labels == HELD).sum() >= 2:
            result = "Firm"
        elif labels.empty:
            result = "Untested"
        else:
            result = "Conditional"
        rows.append(
            {
                "site_id": site,
                "years_testable": len(labels),
                "years_held": int((labels == HELD).sum()),
                "standing": result,
            }
        )
    return pd.DataFrame(rows)


def blanket_by_year(checks, base_advice):
    """Worst case of each one-size-fits-all rule in every year, over testable counters."""
    base = base_advice.assign(year=clean.BASE_YEAR)
    tested = checks[checks["label"] != NOT_TESTABLE]
    both = pd.concat([base, tested], ignore_index=True)
    rows = []
    for year, group in both.groupby("year"):
        extra = windows.blanket_rules(group).drop(columns="site_id")
        rows.append({"year": year, "counters": len(group), **extra.max().add_prefix("worst_")})
    return pd.DataFrame(rows)


def consistent_advice(base_advice, checks):
    """What held at each counter in every year that could be tested, 2023 included.

    quietest_every_year  options never clearly busier than the quietest one
    busier_every_year    options clearly busier every time
    """
    tested = checks[checks["label"] != NOT_TESTABLE]
    rows = []
    for site, group in pd.concat([base_advice, tested]).groupby("site_id", sort=False):
        busier = [set(split(value, " and ")) for value in group["avoid"].fillna("")]
        ever, always = set.union(*busier), set.intersection(*busier)
        rows.append(
            {
                "site_id": site,
                "years_tested": len(group),
                "quietest_every_year": " or ".join(o for o in windows.OPTIONS if o not in ever),
                "busier_every_year": " and ".join(o for o in windows.OPTIONS if o in always),
            }
        )
    return pd.DataFrame(rows)
