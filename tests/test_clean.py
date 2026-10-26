import pandas as pd
import pytest

from cycling.clean import map_columns, tidy
from cycling.config import RAW_DIR
from cycling.features import core_counters, daily_by_counter, network_daily

RAW = pd.read_csv(RAW_DIR / "cycle-counts-1-jan-31-december-2023.csv")


@pytest.fixture(scope="module")
def long():
    return tidy(RAW)


def test_every_column_maps():
    m = map_columns([c for c in RAW.columns if c != "Time"])
    assert len(m) == RAW.shape[1] - 1


def test_headers_with_new_notes_still_map():
    cols = [
        "Charleville Mall (Reinstalled 2026)",
        "Charleville Mall (Reinstalled 2026) North Cyclist",
        "Charleville Mall (Reinstalled 2026) South Cyclist",
    ]
    m = map_columns(cols)
    assert {v[0] for v in m.values()} == {"charleville_mall"}
    assert sorted(v[1] for v in m.values()) == ["direction", "direction", "total"]


def test_unknown_column_fails_loudly():
    with pytest.raises(ValueError, match="Unmapped"):
        map_columns(["Brand New Counter"])


def test_parent_equals_sum_of_children(long):
    """The coursework's Total_Cyclists summed parent + children, counting everyone twice."""
    for cid in ["clontarf_james_larkin", "grove_road", "richmond_inbound"]:
        c = long[long["counter_id"] == cid]
        parent = c[c["level"] == "total"].set_index("timestamp")["count"]
        kids = c[c["level"] == "direction"].groupby("timestamp")["count"].sum(min_count=1)
        pd.testing.assert_series_equal(parent, kids.reindex(parent.index), check_names=False)


def test_missing_stays_missing(long):
    c = long[(long["counter_id"] == "charleville_mall") & (long["level"] == "total")]
    assert c["count"].isna().mean() > 0.6
    assert c["count"].min() >= 0


def test_no_duplicate_timestamps(long):
    t = long[(long["counter_id"] == "grove_road") & (long["level"] == "total")]
    assert t["timestamp"].is_unique


def test_core_total_is_not_double_counted(long):
    core = core_counters(long)
    assert "charleville_mall" not in core and "drumcondra_outbound" not in core
    total = network_daily(daily_by_counter(long), core).sum()
    naive = RAW.drop(columns="Time").sum().sum()
    assert 2.6e6 < total < 2.8e6
    assert naive / total > 2  # what the original notebook reported
