from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
COUNTERS_FILE = ROOT / "config" / "counters.yml"


def load_counters() -> list[dict]:
    with open(COUNTERS_FILE, encoding="utf-8") as f:
        return yaml.safe_load(f)["counters"]
