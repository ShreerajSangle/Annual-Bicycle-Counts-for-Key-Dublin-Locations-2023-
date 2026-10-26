"""Download the Dublin City Council yearly cycle-count CSVs from data.gov.ie.

Not yet exercised against the live site (the build sandbox could not reach
data.gov.ie). Resource discovery uses the standard CKAN `package_show` call;
verify on first run with `python -m cycling.ingest --list`.
"""

from __future__ import annotations

import argparse
import hashlib
import re

import requests

from .config import RAW_DIR

CKAN = "https://data.gov.ie/api/3/action/package_show"
DATASET_ID = "dublin-city-centre-cycle-counts"


def list_year_resources() -> dict[int, str]:
    """Return {year: csv_url} for every yearly cycle-count CSV in the dataset."""
    r = requests.get(CKAN, params={"id": DATASET_ID}, timeout=30)
    r.raise_for_status()
    out = {}
    for res in r.json()["result"]["resources"]:
        if (res.get("format") or "").upper() != "CSV":
            continue
        m = re.search(r"(20\d{2})", f"{res.get('name', '')} {res.get('url', '')}")
        if m and "location" not in res.get("name", "").lower():
            out[int(m.group(1))] = res["url"]
    return out


def fetch_year(year: int, url: str, raw_dir=RAW_DIR) -> bool:
    """Download one year. Returns True if the file on disk changed."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    target = raw_dir / f"cycle-counts-{year}.csv"
    body = requests.get(url, timeout=120)
    body.raise_for_status()
    new = hashlib.sha256(body.content).hexdigest()
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == new:
        return False
    target.write_bytes(body.content)
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true", help="only print the resources found")
    ap.add_argument("--years", type=int, nargs="*", help="limit to these years (default: all)")
    args = ap.parse_args()
    found = list_year_resources()
    if args.list:
        for y, u in sorted(found.items()):
            print(y, u)
    else:
        for y, u in sorted(found.items()):
            if not args.years or y in args.years:
                print(y, "changed" if fetch_year(y, u) else "unchanged")
