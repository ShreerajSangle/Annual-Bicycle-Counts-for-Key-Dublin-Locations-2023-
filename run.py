"""Rebuild every number and chart: python run.py"""

import re

import pandas as pd

from src import audit_v1, charts, clean, quality, windows

OUT = clean.ROOT / "outputs"
DOCS_WITH_TABLES = ["README.md", "docs/brief.md", "docs/validation_log.md"]


def save(table, name):
    table.to_csv(OUT / f"{name}.csv", index=False, float_format="%.4f", lineterminator="\n")


def markdown(table):
    lines = ["| " + " | ".join(table.columns) + " |", "|" + "---|" * len(table.columns)]
    return "\n".join(lines + ["| " + " | ".join(map(str, row)) + " |" for row in table.to_numpy()])


def fill_tables(tables):
    """Write result tables between markers, so documents cannot drift from outputs."""
    for name in DOCS_WITH_TABLES:
        path = clean.ROOT / name
        if not path.exists():
            continue
        text = path.read_text()
        for key, table in tables.items():
            pattern = rf"(<!-- {key}:start -->\n).*?(<!-- {key}:end -->)"
            text = re.sub(pattern, lambda m: m[1] + markdown(table) + "\n" + m[2], text, flags=re.S)
        path.write_text(text)


def main():
    (OUT / "charts").mkdir(parents=True, exist_ok=True)
    hourly, site_map = clean.load_clean()
    raw, holidays = clean.load_raw(), clean.load_holidays()
    names = site_map.drop_duplicates("site_id").set_index("site_id")["site_name"]

    # 1. Which counters can be trusted?
    table, usable = quality.assess(hourly)
    silent = quality.silent_directions(raw, site_map)
    table.insert(0, "site_name", names)
    table["note"] = [
        f"Records one direction only ({silent[s]}bound is always zero)" if s in silent else ""
        for s in table.index
    ]
    accepted = list(table.index[table["status"] == "accepted"])

    # 2. Which timing exposes the fewest cyclists?
    daily = windows.window_exposure(usable, holidays)
    comparisons, advice = windows.timing(daily, accepted)
    sensitivity = windows.sensitivity(usable, holidays, accepted)
    advice.insert(1, "site_name", advice["site_id"].map(names))
    advice["evidence"] = advice["site_id"].map(windows.evidence_strength(comparisons, sensitivity))
    relative = windows.relative_to_weekday(daily, accepted)
    profile = windows.hourly_profile(usable, holidays, accepted)

    # 3. Save everything the documents quote.
    save(table.reset_index(), "quality_table")
    save(advice, "timing_table")
    save(comparisons, "option_comparison")
    save(relative, "relative_to_weekday")
    save(windows.weekend_ratio(daily, accepted), "weekend_ratio")
    save(windows.by_quarter(daily, accepted), "weekend_ratio_by_quarter")
    save(sensitivity, "window_sensitivity")
    save(windows.holdout(daily, accepted), "holdout_check")
    save(windows.blanket_rules(advice), "blanket_rules")
    save(windows.peak_share(usable, holidays, accepted), "peak_share")
    save(
        windows.sensor_shift(usable, holidays, "pebble_beach", "james_larkin_rd", "2023-05-09"),
        "pebble_beach_shift",
    )
    save(profile, "hourly_profile")
    save(audit_v1.audit(hourly), "v1_audit")

    charts.timing_chart(relative, names, OUT / "charts/timing.png")
    charts.profile_chart(profile, names, ["grove_road", "james_larkin_rd"], OUT / "charts/hourly_profile.png")
    charts.availability_chart(hourly, table, names, OUT / "charts/availability.png")

    shown = pd.DataFrame(
        {
            "Site": advice["site_name"],
            **{f"{o} passes": advice[f"{o.lower()}_passes"].map("{:.0f}".format) for o in windows.OPTIONS},
            "Fewest cyclists exposed": advice["recommended"],
            "Clearly busier": advice["avoid"].replace("", "–"),
            "Evidence": advice["evidence"],
        }
    )
    status = pd.DataFrame(
        {
            "Counter": table["site_name"],
            "Status": table["status"].str.capitalize(),
            "Why": table["reason"] + table["note"].map(lambda n: f". {n}" if n else ""),
        }
    )
    fill_tables({"timing-table": shown, "quality-table": status})
    print(shown.to_string(index=False))


if __name__ == "__main__":
    main()
