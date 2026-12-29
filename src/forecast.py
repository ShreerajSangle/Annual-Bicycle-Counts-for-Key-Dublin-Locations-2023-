"""A daily forecast for one counter, scored against a simple baseline.

The coursework forecast lost to repeating the last week. This one is scored on days it has
not seen, over several start dates, and is only worth using where it beats that baseline.
The timing advice does not use it.

Rebuild the scores with: python -m src.forecast
"""

import numpy as np
import pandas as pd
from statsmodels.tsa.exponential_smoothing.ets import ETSModel

from src import clean, features

SEASON = 7
HORIZON = 14
SCORES = clean.ROOT / "outputs/forecast_check.csv"


def repeat_last_week(train, horizon=HORIZON):
    return np.resize(train.dropna().to_numpy()[-SEASON:], horizon)


def ets_forecast(train, horizon=HORIZON, alpha=0.2):
    """Weekly exponential smoothing with a (1 - alpha) prediction interval."""
    y = train.asfreq("D").interpolate(limit=3).dropna()
    fit = ETSModel(y, error="add", trend=None, seasonal="add", seasonal_periods=SEASON).fit(disp=False)
    frame = fit.get_prediction(start=len(y), end=len(y) + horizon - 1).summary_frame(alpha=alpha)
    frame.index = pd.date_range(y.index[-1] + pd.Timedelta(days=1), periods=horizon, freq="D")
    return frame.rename(columns={"mean": "forecast", "pi_lower": "lower", "pi_upper": "upper"})[
        ["forecast", "lower", "upper"]
    ]


def score(series, horizon=HORIZON, folds=8):
    """Average absolute error of each method over the last `folds` two-week periods."""
    series = series.asfreq("D")
    errors = {"repeat_last_week": [], "weekly_model": []}
    for k in range(folds, 0, -1):
        cut = len(series) - k * horizon
        train, test = series.iloc[:cut], series.iloc[cut : cut + horizon]
        if len(train) < 3 * SEASON or test.isna().all():
            continue
        errors["repeat_last_week"].append((test - repeat_last_week(train, horizon)).abs().mean())
        errors["weekly_model"].append((test - ets_forecast(train, horizon)["forecast"]).abs().mean())
    return {name: float(np.mean(values)) for name, values in errors.items()}


def score_all():
    """Score every accepted counter in every year."""
    rows = []
    for year in sorted(clean.RAW_FILES):
        data = features.load_year(year)
        daily = features.daily_passes(data.hourly[data.accepted])
        for site in data.accepted:
            result = score(daily[site])
            better = result["weekly_model"] < result["repeat_last_week"]
            rows.append({"year": year, "site_id": site, **result, "model_better": better})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    table = score_all()
    table.to_csv(SCORES, index=False, float_format="%.1f", lineterminator="\n")
    print(table.round(1).to_string(index=False))
    print(f"\nModel beats repeating last week in {table['model_better'].sum()} of {len(table)}")
