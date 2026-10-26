import numpy as np
import pandas as pd

from cycling.forecast import rolling_origin_eval, seasonal_naive


def _weekly_series(n=200, noise=5.0, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2023-01-01", periods=n, freq="D")
    base = np.tile([100, 120, 125, 130, 110, 60, 50], n // 7 + 1)[:n]
    return pd.Series(base + rng.normal(0, noise, n), index=idx)


def test_seasonal_naive_repeats_last_week():
    s = _weekly_series(noise=0)
    assert np.allclose(seasonal_naive(s, 14), s.iloc[-7:].tolist() * 2)


def test_eval_scores_every_model_out_of_sample():
    res = rolling_origin_eval(_weekly_series(), horizon=14, n_folds=4)
    assert set(res["model"]) == {"seasonal_naive", "ets_weekly"}
    assert (res["mae"] > 0).all()  # nonzero error: no leakage-style perfect scores
