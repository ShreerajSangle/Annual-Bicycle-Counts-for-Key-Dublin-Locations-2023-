# Dublin Cycling Dashboard

An interactive dashboard of hourly bicycle counts from Dublin City Council's automatic counters. It started as an MSc coursework notebook and was rebuilt as a small data product: tidy pipeline, tests, scheduled refresh, and an honest forecast.

![Overview](docs/screenshots/overview.png)

> **Live demo:** not deployed yet. See [Deploy](#deploy) (about 5 minutes on Streamlit Community Cloud).

## What the data shows (2023, 7 always-reporting counters)

- **2.71M cycle trips counted.** Grove Road alone carries about 36% of them.
- **Commuter city.** Volume peaks at 08:00 and 17:00. A weekend day sees about 32% fewer trips than a weekday.
- **Tidal flow on Richmond St.** Inbound dominates the morning peak and outbound the evening peak; inbound is about 15% higher over the year.
- **Forecast beats the naive baseline, modestly.** A weekly-seasonal ETS model has 16% lower MAE than "same as last week" (1,473 vs 1,761 trips/day) on rolling-origin tests. With a single year of data it cannot learn yearly seasonality or bank holidays.

| Rhythms | Direction | Data health | Forecast |
|---|---|---|---|
| ![](docs/screenshots/rhythms.png) | ![](docs/screenshots/direction.png) | ![](docs/screenshots/data-health.png) | ![](docs/screenshots/forecast.png) |

## What makes it more than a notebook

- **Missing is not zero.** Counters go offline (Charleville Mall after May 2023, Drumcondra Inbound after July). They are tracked on a Data health page and excluded from totals instead of being filled with 0.
- **Each cyclist counted once.** The raw file has a total column plus direction columns per counter. A test asserts parent equals sum of children, and totals use one level only.
- **Schema-proof ingestion.** Raw headers are mapped to stable counter IDs through `config/counters.yml` by prefix, so notes added to headers in later years do not break the pipeline; unknown columns fail loudly.
- **Honest modelling.** Forecasts are scored out-of-sample on a rolling origin against a seasonal-naive baseline.
- **Automated.** A daily GitHub Actions job fetches the yearly CSVs, rebuilds Parquet, runs tests, and commits only if data changed; failures open an issue.

## Architecture

```
data.gov.ie yearly CSVs ──► ingest.py ──► clean.py (tidy, map, dedupe) ──► data/processed/hourly_YYYY.parquet
        (daily cron)                                                             │
                                                                                 ▼
                                                 features.py / forecast.py ──► Streamlit app (app/)
```

## Run locally

```bash
pip install -r requirements-dev.txt
make data    # build Parquet from data/raw/
make app     # http://localhost:8501
make test
```

## Deploy

1. Make the repo public and push.
2. On [Streamlit Community Cloud](https://streamlit.io/cloud), create an app from this repo with main file `app/Overview.py`.
3. The refresh workflow commits new Parquet to the repo, and the app picks it up within an hour (cached with a 1 hour TTL).

## Data

Dublin City Council, *Cycle Counts DCC*, via [data.gov.ie](https://data.gov.ie/dataset/dublin-city-centre-cycle-counts), licensed CC BY 4.0. The repo ships the 2023 file; `python -m cycling.ingest` downloads other years.

## Status and known gaps

- **Only 2023 is loaded.** Multi-year ingest (2019 onwards) and weather enrichment are written (`ingest.py`, `weather.py`) but **have not been run against the live sources**; the build environment could not reach those hosts. Expect to verify column names for other years.
- No map yet: counter coordinates come from the DCC location file, which is not fetched yet (`lat`/`lon` in `config/counters.yml` are empty).
- Public-holiday and event effects are not modelled.

## Repo map

| Path | What |
|---|---|
| `app/` | Streamlit pages |
| `src/cycling/` | ingest, clean, features, forecast, weather |
| `config/counters.yml` | counter metadata and header prefixes |
| `tests/` | pytest: mapping, double counting, forecasting leakage |
| `docs/methodology.md` | decisions and what changed from the coursework |
| `archive/` | the original coursework notebook, unchanged |

## Author

Shreeraj Sangle, MSc Artificial Intelligence, National College of Ireland.
