# When should works on Dublin's cycle routes happen?

[![checks](https://github.com/ShreerajSangle/Annual-Bicycle-Counts-for-Key-Dublin-Locations-2023-/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/ShreerajSangle/Annual-Bicycle-Counts-for-Key-Dublin-Locations-2023-/actions/workflows/checks.yml)

**An independent case study using Dublin's open hourly cycle counts, 2022 to 2025.**

> **Status: draft.** The analysis is complete and tested. The final wording of the recommendation and a hand recalculation are [still open](docs/verify_checklist.md).

## The answer

There is no single best time. At Clontarf, daytime works at the weekend would meet **about twice as many cyclists** as on a weekday, in all four years tested. At the city counters, Sunday is usually the quietest day, but the difference is much smaller.

If only one rule is possible, **weekdays between 10:00 and 16:00** is the safest. Its worst case in any year was about 26% more cyclists than a site's best option. For "always Sunday", the worst case was between 112% and 153%.

![Saturday and Sunday cyclist passes compared with weekdays at six counters](outputs/charts/timing.png)

## Timing by site

Average cyclist passes between 10:00 and 16:00 in 2023, public holidays excluded:

<!-- timing-table:start -->
| Site | Weekday passes | Saturday passes | Sunday passes | Fewest cyclists exposed | Clearly busier | Held in other years | Evidence |
|---|---|---|---|---|---|---|---|
| Clontarf, James Larkin Rd | 264 | 496 | 642 | Weekday | Saturday and Sunday | 3 of 3 | Firm |
| Clontarf, Pebble Beach | 356 | 679 | 851 | Weekday | Saturday and Sunday | 3 of 3 | Firm |
| Griffith Ave, Clare Rd side | 96 | 78 | 78 | Saturday or Sunday | Weekday | 2 of 2 | Firm |
| Grove Road | 631 | 571 | 519 | Saturday or Sunday | Weekday | 0 of 2 | Conditional |
| Richmond St inbound | 412 | 446 | 367 | Sunday | Weekday and Saturday | 0 of 2 | Conditional |
| Richmond St outbound | 317 | 312 | 253 | Sunday | Weekday and Saturday | 2 of 2 | Firm |
<!-- timing-table:end -->

I fixed this advice first, then applied the same rule to 2022, 2024 and 2025. **It was never reversed.** Of 14 usable counter-years, 10 gave identical advice and 4 agreed on the quietest day but not on the full advice.

*Firm* means identical advice in at least two other years and no reversal. *Conditional* means the results were mixed. Griffith Avenue is firm only for windows that include 15:00 to 16:00. The full rule is in the [requirements](docs/requirements.md).

## Explore it yourself

A dashboard shows the advice for each counter, the evidence behind it, and how cycling varies by hour, season and direction. It uses the same accepted counters as the brief.

![Dashboard page showing the works-timing advice for Grove Road](docs/screenshots/works-timing.png)

It also tests a simple two-week forecast. The model had a lower error than repeating the last week in all 24 counter-years tested. The timing advice does not use it.

**Read next:** [decision brief](docs/brief.md) (2 pages) · [case study](docs/case_study.md) · [how it was checked](docs/validation_log.md) · [metrics](docs/metrics.md)

## Can the data be trusted?

Partly. In 2023 only 6 of 12 counters worked well enough all year. Some removed counters report zero instead of leaving a blank, which makes a missing counter look like an empty road.

![Daily status of the twelve counters in 2023](outputs/charts/availability.png)

## Limits

- Counts are **passes, not people**, and exposure is not delay or danger.
- The results cover **six counters**, and only three of them had usable data in 2025. They say nothing about other roads.
- The 10:00 to 16:00 window and the 10% threshold are **my assumptions**.
- Cost, noise and permitted working hours are not in the data.
- No council has reviewed or used this work.

## Run it yourself

Needs Python 3.12 or later. From the project folder:

```bash
python -m venv .venv && source .venv/bin/activate
```
```bash
pip install -r requirements.txt
```
```bash
python run.py
```
```bash
pytest
```

To open the dashboard, which needs a few more packages:

```bash
pip install -r app/requirements.txt
```
```bash
streamlit run app/Overview.py
```

On Windows, activate with `.venv\Scripts\activate`. `run.py` rebuilds every table and chart in `outputs/`, and the tables in this page and the brief.

## What is here

| Path | Contents |
|---|---|
| `run.py`, `src/` | The pipeline: clean, check counters, compare timings, draw charts |
| `app/` | The dashboard. [How it works](docs/methodology.md) |
| `tests/` | Checks on the data, cleaning, decision rule and dashboard |
| `data/raw/` | The official files, unchanged, with [sources](data/raw/SOURCES.md) |
| `data/reference/` | Which column belongs to which counter; public holidays |
| `outputs/` | Every number quoted in the documents |
| `docs/` | Requirements, brief, case study, checks |
| `archive/` | The 2024 coursework notebook and what was wrong with it |

## Origin and credit

This began as college coursework in December 2024. I audited it, found errors that invalidated its results, and rebuilt it around a decision. [What went wrong](archive/coursework-2024/README.md) is documented.

Data: [Cycle Counts, Dublin City Council and the National Transport Authority](https://data.gov.ie/en_GB/dataset/dublin-city-centre-cycle-counts), licensed under Creative Commons Attribution 4.0. Code: [MIT licence](LICENSE).
