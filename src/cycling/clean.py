"""Turn a raw Dublin City Council wide CSV into a tidy hourly long table.

Design rules (see docs/methodology.md):
- Missing stays missing. A counter that is offline is not "zero cyclists".
- Each raw column is mapped to a counter via the config prefix, never by string-munging
  the header, so renamed/annotated headers in later years still map.
- A counter's total column and its direction columns are kept apart (`level`) so they
  cannot be summed together by accident.
"""

from __future__ import annotations

import pandas as pd

from .config import load_counters

DIRECTIONS = {"north", "south", "east", "west", "in", "out"}
LONG_COLUMNS = ["timestamp", "counter_id", "level", "direction", "count"]


def map_columns(columns: list[str], counters: list[dict] | None = None) -> dict[str, tuple[str, str, str]]:
    """Map raw header -> (counter_id, level, direction). Raises on unmapped columns."""
    counters = counters or load_counters()
    # longest prefix first so a long prefix wins over a shorter one it contains
    ordered = sorted(counters, key=lambda c: len(c["prefix"]), reverse=True)
    by_counter: dict[str, list[str]] = {}
    unmapped = []
    for col in columns:
        match = next((c for c in ordered if col.startswith(c["prefix"])), None)
        if match is None:
            unmapped.append(col)
        else:
            by_counter.setdefault(match["id"], []).append(col)
    if unmapped:
        raise ValueError(f"Unmapped columns (add to config/counters.yml): {unmapped}")

    mapping = {}
    for cid, cols in by_counter.items():
        parent = min(cols, key=len) if len(cols) > 1 else None
        for col in cols:
            tokens = [t for t in col.split() if t.lower() != "cyclist"]
            last = tokens[-1].lower()
            if col == parent or (parent is None):
                mapping[col] = (cid, "total", "total")
            elif last in DIRECTIONS:
                mapping[col] = (cid, "direction", last)
            else:
                raise ValueError(f"Cannot read direction of column: {col!r}")
    return mapping


def tidy(raw: pd.DataFrame, time_col: str = "Time") -> pd.DataFrame:
    """Wide raw frame -> long frame with columns LONG_COLUMNS (NaN preserved)."""
    mapping = map_columns([c for c in raw.columns if c != time_col])
    df = raw.copy()
    df["timestamp"] = pd.to_datetime(df[time_col], dayfirst=True, errors="raise")
    df = df.drop(columns=[time_col])

    # Clock-change artifact: 26/03/2023 02:00 appears twice, once as an all-empty
    # placeholder. Keep the row with the most data per timestamp.
    df["_filled"] = df.drop(columns="timestamp").notna().sum(axis=1)
    df = df.sort_values(["timestamp", "_filled"]).drop_duplicates("timestamp", keep="last")
    df = df.drop(columns="_filled").sort_values("timestamp")

    long = df.melt(id_vars="timestamp", var_name="raw", value_name="count")
    meta = long["raw"].map(mapping)
    long["counter_id"] = meta.map(lambda m: m[0])
    long["level"] = meta.map(lambda m: m[1])
    long["direction"] = meta.map(lambda m: m[2])
    long["count"] = pd.to_numeric(long["count"], errors="coerce")
    long = long[LONG_COLUMNS].sort_values(["counter_id", "level", "direction", "timestamp"])
    for c in ("counter_id", "level", "direction"):
        long[c] = long[c].astype("category")
    return long.reset_index(drop=True)
