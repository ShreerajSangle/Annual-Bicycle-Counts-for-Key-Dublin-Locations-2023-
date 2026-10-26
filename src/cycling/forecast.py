"""Daily forecasting with an honest baseline.

The coursework fitted ARIMA on the wrong series and scored models on a target that
was the sum of their own inputs. Here every model is scored out-of-sample, on a
time-ordered rolling origin, against seasonal-naive.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.exponential_smoothing.ets import ETSModel

SEASON = 7


def seasonal_naive(train: pd.Series, horizon: int) -> np.ndarray:
    last = train.dropna().to_numpy()[-SEASON:]
    return np.resize(last, horizon)


def ets_forecast(train: pd.Series, horizon: int, alpha: float = 0.2) -> pd.DataFrame:
    """Additive-error, additive-seasonal ETS with a (1-alpha) prediction interval."""
    y = train.asfreq("D").interpolate(limit=3).dropna()
    fit = ETSModel(y, error="add", trend=None, seasonal="add", seasonal_periods=SEASON).fit(disp=False)
    frame = fit.get_prediction(start=len(y), end=len(y) + horizon - 1).summary_frame(alpha=alpha)
    frame.index = pd.date_range(y.index[-1] + pd.Timedelta(days=1), periods=horizon, freq="D")
    return frame.rename(columns={"mean": "forecast", "pi_lower": "lower", "pi_upper": "upper"})[
        ["forecast", "lower", "upper"]
    ]


def rolling_origin_eval(
    series: pd.Series, horizon: int = 14, n_folds: int = 8, step: int = 14
) -> pd.DataFrame:
    """MAE / MAPE for each model over `n_folds` forecast origins, newest data last."""
    series = series.asfreq("D")
    rows = []
    for k in range(n_folds, 0, -1):
        cut = len(series) - horizon - (k - 1) * step
        train, test = series.iloc[:cut], series.iloc[cut : cut + horizon]
        if len(train) < 3 * SEASON or test.isna().all():
            continue
        preds = {
            "seasonal_naive": seasonal_naive(train, horizon),
            "ets_weekly": ets_forecast(train, horizon)["forecast"].to_numpy(),
        }
        for name, p in preds.items():
            m = test.notna().to_numpy()
            err = np.abs(test.to_numpy()[m] - p[m])
            rows.append(
                {"fold": k, "model": name, "mae": err.mean(), "mape": (err / test.to_numpy()[m]).mean() * 100}
            )
    res = pd.DataFrame(rows)
    return res.groupby("model", as_index=False)[["mae", "mape"]].mean()
