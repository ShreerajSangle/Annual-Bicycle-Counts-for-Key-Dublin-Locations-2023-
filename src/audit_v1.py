"""Measure what went wrong in the 2024 coursework notebook.

Repeats its cleaning steps on the same raw file so that every error quoted in
the case study can be traced to a number.
"""

import json
import re

import numpy as np
import pandas as pd

from src.clean import RAW, ROOT

NOTEBOOK = ROOT / "archive/coursework-2024/main.ipynb"


def clip_outliers(column):
    q1, q3 = column.quantile([0.25, 0.75])
    spread = 1.5 * (q3 - q1)
    return column.clip(q1 - spread, q3 + spread)


def reported_by_notebook(pattern):
    """Read a printed result from the saved notebook output."""
    cells = json.loads(NOTEBOOK.read_text())["cells"]
    printed = "".join("".join(o.get("text", [])) for c in cells for o in c.get("outputs", []))
    return float(re.search(pattern, printed).group(1))


def rmse(actual, predicted):
    return float(np.sqrt(np.mean((np.asarray(actual) - np.asarray(predicted)) ** 2)))


def audit(clean_hourly):
    raw = pd.read_csv(RAW)
    counts = raw.drop(columns="Time")
    v1_total = counts.fillna(0).sum(axis=1)
    correct_total = clean_hourly.sum().sum()
    clipped = counts.fillna(0).apply(clip_outliers)
    lost = 100 * (1 - clipped.sum() / counts.sum())
    grove = "Grove Road Totem"
    charleville = counts.columns[0]

    # v1 dropped the hour, then kept the first row per date: midnight only.
    first_rows = ~raw["Time"].str[:10].duplicated()
    series = clip_outliers(v1_total)[first_rows].to_numpy()
    train, test = series[:292], series[292:]
    last_week = np.resize(train[-7:], len(test))

    rows = [
        ("v1 total passes", v1_total.sum(), "Site totals plus their directional parts"),
        ("Correct total passes", correct_total, "Site totals only"),
        ("Double counting factor", v1_total.sum() / correct_total, "1.0 is correct"),
        ("Blank cells turned into zero", counts.isna().sum().sum(), "Should be 0"),
        ("Grove Road passes removed by outlier clipping (%)", lost[grove], "Should be 0"),
        ("Charleville Mall passes removed by outlier clipping (%)", lost[charleville], "Should be 0"),
        (
            "Share of v1 volume used by its 'daily' forecast (%)",
            100 * v1_total[first_rows].sum() / v1_total.sum(),
            "Midnight rows only",
        ),
        (
            "v1 ARIMA forecast error (RMSE)",
            reported_by_notebook(r"\(RMSE\): ([\d.]+)"),
            "Read from the archived notebook",
        ),
        (
            "Error from repeating the last training week (RMSE)",
            rmse(test, last_week),
            "Same series and split",
        ),
        (
            "v1 classifier accuracy (%)",
            reported_by_notebook(r"Accuracy: ([\d.]+)%"),
            "Read from the archived notebook",
        ),
        ("Accuracy from always guessing 'busy' (%)", 100 * np.mean(test > 40), "Same threshold and split"),
    ]
    return pd.DataFrame(rows, columns=["measure", "value", "note"])
