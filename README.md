# When should works on Dublin's cycle routes happen?

[![checks](https://github.com/ShreerajSangle/Annual-Bicycle-Counts-for-Key-Dublin-Locations-2023-/actions/workflows/checks.yml/badge.svg?branch=claude/inspiring-heisenberg-zpwcbe)](https://github.com/ShreerajSangle/Annual-Bicycle-Counts-for-Key-Dublin-Locations-2023-/actions/workflows/checks.yml)

**An independent case study using Dublin City Council's 2023 hourly cycle counts.**

> **Status: draft.** The analysis is complete and tested. The final wording of the recommendation and a hand recalculation are [still open](docs/verify_checklist.md).

## The answer

There is no single best time. At Clontarf, daytime works at the weekend would meet **about twice as many cyclists** as on a weekday. At the city counters, Sunday is usually the quietest day, but the difference is much smaller.

If only one rule is possible, **weekdays between 10:00 and 16:00** is the safest: at worst it exposes 25% more cyclists than a site's best option. "Always Sunday" is up to 143% worse.

![Saturday and Sunday cyclist passes compared with weekdays at six counters](outputs/charts/timing.png)

## Timing by site

Average cyclist passes between 10:00 and 16:00, public holidays excluded:

<!-- timing-table:start -->
| Site | Weekday passes | Saturday passes | Sunday passes | Fewest cyclists exposed | Clearly busier | Evidence |
|---|---|---|---|---|---|---|
| Clontarf, James Larkin Rd | 264 | 496 | 642 | Weekday | Saturday and Sunday | Firm |
| Clontarf, Pebble Beach | 356 | 679 | 851 | Weekday | Saturday and Sunday | Firm |
| Griffith Ave, Clare Rd side | 96 | 78 | 78 | Saturday or Sunday | Weekday | Weak |
| Grove Road | 631 | 571 | 519 | Saturday or Sunday | Weekday | Moderate |
| Richmond St inbound | 412 | 446 | 367 | Sunday | Weekday and Saturday | Moderate |
| Richmond St outbound | 317 | 312 | 253 | Sunday | Weekday and Saturday | Firm |
<!-- timing-table:end -->

**Evidence** is *Firm* when the advice is the same for three different working windows and every interval clears the 10% threshold, *Weak* when at least one window shows no clear difference, and *Moderate* in between. The full rule is in the [requirements](docs/requirements.md).

**Read next:** [decision brief](docs/brief.md) (2 pages) · [case study](docs/case_study.md) · [how it was checked](docs/validation_log.md)

## Can the data be trusted?

Partly. Only 6 of 12 counters worked well enough all year. Some removed counters report zero instead of leaving a blank, which makes a missing counter look like an empty road.

![Daily status of the twelve counters in 2023](outputs/charts/availability.png)

## Limits

- Counts are **passes, not people**, and exposure is not delay or danger.
- The results cover **six counters in one year**. They say nothing about other roads.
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

On Windows, activate with `.venv\Scripts\activate`. `run.py` rebuilds every table and chart in `outputs/`, and the tables in this page and the brief.

## What is here

| Path | Contents |
|---|---|
| `run.py`, `src/` | The pipeline: clean, check counters, compare timings, draw charts |
| `tests/` | Checks on the data, cleaning and decision rule |
| `data/raw/` | The original file, unchanged |
| `data/reference/` | Which column belongs to which counter; 2023 public holidays |
| `outputs/` | Every number quoted in the documents |
| `docs/` | Requirements, brief, case study, checks |
| `archive/` | The 2024 coursework notebook and what was wrong with it |

## Origin and credit

This began as college coursework in December 2024. I audited it, found errors that invalidated its results, and rebuilt it around a decision. [What went wrong](archive/coursework-2024/README.md) is documented. Code and first drafts were written with AI assistance.

Data: [Cycle Counts, Dublin City Council and the National Transport Authority](https://data.gov.ie/en_GB/dataset/dublin-city-centre-cycle-counts), licensed under Creative Commons Attribution 4.0.
