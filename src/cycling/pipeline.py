"""Build processed Parquet from raw yearly CSVs: `python -m cycling.pipeline`."""

from __future__ import annotations

import re

import pandas as pd

from .clean import tidy
from .config import PROCESSED_DIR, RAW_DIR


def year_of(path) -> int:
    m = re.search(r"(20\d{2})", path.name)
    if not m:
        raise ValueError(f"No year in file name: {path.name}")
    return int(m.group(1))


def build(raw_dir=RAW_DIR, out_dir=PROCESSED_DIR) -> list:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for csv in sorted(raw_dir.glob("cycle-counts-*.csv")):
        long = tidy(pd.read_csv(csv))
        target = out_dir / f"hourly_{year_of(csv)}.parquet"
        long.to_parquet(target, index=False, compression="zstd")
        written.append(target)
    return written


def load_hourly(out_dir=PROCESSED_DIR) -> pd.DataFrame:
    files = sorted(out_dir.glob("hourly_*.parquet"))
    if not files:
        raise FileNotFoundError("No processed data. Run `python -m cycling.pipeline` first.")
    return pd.concat((pd.read_parquet(f) for f in files), ignore_index=True)


if __name__ == "__main__":
    for p in build():
        print("wrote", p)
