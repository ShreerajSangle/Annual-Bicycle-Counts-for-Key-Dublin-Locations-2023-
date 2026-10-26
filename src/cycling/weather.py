"""Daily weather for Dublin from Open-Meteo's historical archive (no API key).

Not yet exercised against the live API (blocked in the build sandbox) and not wired
into the forecast. Check Open-Meteo's terms of use before publishing the dashboard.
"""

from __future__ import annotations

import pandas as pd
import requests

URL = "https://archive-api.open-meteo.com/v1/archive"
DUBLIN = {"latitude": 53.3498, "longitude": -6.2603}
DAILY = ["temperature_2m_mean", "precipitation_sum", "wind_speed_10m_max"]


def fetch_daily(start: str, end: str) -> pd.DataFrame:
    params = {
        **DUBLIN,
        "start_date": start,
        "end_date": end,
        "daily": ",".join(DAILY),
        "timezone": "Europe/Dublin",
    }
    r = requests.get(URL, params=params, timeout=60)
    r.raise_for_status()
    d = r.json()["daily"]
    out = pd.DataFrame(d).rename(columns={"time": "date"})
    out["date"] = pd.to_datetime(out["date"])
    return out.set_index("date")
