import numpy as np
import pandas as pd
import pytest

pytest.importorskip("statsmodels", reason="needs app/requirements.txt")

from src import features, forecast  # noqa: E402


def weekly_series(n=200, noise=5.0, seed=0):
    rng = np.random.default_rng(seed)
    days = pd.date_range("2023-01-01", periods=n, freq="D")
    base = np.tile([100, 120, 125, 130, 110, 60, 50], n // 7 + 1)[:n]
    return pd.Series(base + rng.normal(0, noise, n), index=days)


def test_baseline_repeats_last_week():
    series = weekly_series(noise=0)
    assert np.allclose(forecast.repeat_last_week(series, 14), series.iloc[-7:].tolist() * 2)


def test_scores_come_from_unseen_days():
    scores = forecast.score(weekly_series(), folds=4)
    assert set(scores) == {"repeat_last_week", "weekly_model"}
    assert all(error > 0 for error in scores.values())  # a perfect score would mean leakage


@pytest.mark.parametrize("year", [2022, 2023, 2024, 2025])
def test_published_scores_can_be_reproduced(year):
    published = pd.read_csv(forecast.SCORES).query("year == @year").set_index("site_id")
    data = features.load_year(year)
    assert list(published.index) == data.accepted
    daily = features.daily_passes(data.hourly[data.accepted])
    for site, row in published.iterrows():
        scores = forecast.score(daily[site])
        assert scores["repeat_last_week"] == pytest.approx(row["repeat_last_week"], abs=0.06)
        assert scores["weekly_model"] == pytest.approx(row["weekly_model"], rel=0.01)
        assert (scores["weekly_model"] < scores["repeat_last_week"]) == row["model_better"]
