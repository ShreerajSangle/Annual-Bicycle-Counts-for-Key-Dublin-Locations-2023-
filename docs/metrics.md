# Metrics

Three groups that should not be mixed: what the analysis measures, how good the work is, and what it has changed in the real world.

**Status:** *Measured* · *Needs more work* · *Not measurable* with the data available.

## 1. What the analysis measures

| Metric | How it is calculated | Compared with | Result | Caveat | Status |
|---|---|---|---|---|---|
| Cyclist exposure | Average passes per day, 10:00 to 16:00 | Weekdays at the same counter | 78 to 851 passes, by site and day type (2023) | Passes, not people; not delay or risk | Measured |
| Weekend to weekday ratio | Average weekend day ÷ average weekday | 1.0 means no difference | 2.15 to 2.16 at Clontarf; 0.81 to 0.99 in the city (2023) | Public holidays left out | Measured |
| Cost of a blanket rule | Extra passes compared with each site's best option; worst site shown | The best option at that site | Weekday +25%, Saturday +91%, Sunday +143% (2023) | Possible, not achieved | Measured |
| Commuter share | Weekday passes 07:00–10:00 and 16:00–19:00 ÷ all weekday passes | Other counters | 46% to 60% (2023) | Time of day only; trip purpose is unknown | Measured |

Sources: [`timing_table.csv`](../outputs/timing_table.csv), [`weekend_ratio.csv`](../outputs/weekend_ratio.csv), [`blanket_rules.csv`](../outputs/blanket_rules.csv), [`peak_share.csv`](../outputs/peak_share.csv).

## 2. How good the work is

| Metric | How it is calculated | Before or target | Result | Caveat | Status |
|---|---|---|---|---|---|
| Double counting | Reported total ÷ correct total | 2.0 in the 2024 version | 1.0 | Fixes my own error | Measured |
| Blanks turned into zeros | Blank cells filled with zero | 37,300 in the 2024 version | 0 | Zeros already in the source are checked separately | Measured |
| Usable counters | Accepted ÷ all counters | No published figure | 6 of 12 (2023) | Depends on limits I chose | Measured |
| Match with official source | File comparison | Identical | Identical, byte for byte (2023) | Checks the copy, not the sensors | Measured |
| Internal consistency | Hours where total ≠ sum of directions | 0 | 0 in all four years | Not proof of sensor accuracy | Measured |
| Holds in unused weeks | Advice from odd weeks tested on even weeks | 6 of 6 | Direction 6 of 6; saving of 10% or more 4 of 6 | Same year | Measured |
| Holds in other years | Usable counter-years with identical advice | 14 of 14 | 10 of 14; 4 partly held; 0 reversed | Only three counters in 2025 | Measured |
| Forecast error | Average daily error over eight unseen two-week periods | Repeating the last week | Lower in 24 of 24 counter-years, by 4% to 29% | A side test; the advice does not use it | Measured |
| Rebuilds automatically | Tables compared after a rebuild on GitHub | No differences | See the badge in the README | Charts are not compared | Measured |
| Hand recalculation | Three figures repeated in a spreadsheet | 3 of 3 | – | Needs a person | Needs more work |
| Reproduced by someone else | One person using only the README | Works first time | – | Record failures too | Needs more work |

Sources: [`v1_audit.csv`](../outputs/v1_audit.csv), [`quality_table.csv`](../outputs/quality_table.csv), [`holdout_check.csv`](../outputs/holdout_check.csv), [`year_check.csv`](../outputs/year_check.csv), [`forecast_check.csv`](../outputs/forecast_check.csv).

## 3. Real-world impact: none measured, none claimed

| Metric | What it would take | Status |
|---|---|---|
| Cyclists spared disruption | Someone uses the table, with counts before, during and after works | Not measurable |
| Less delay or better safety | Timing on site, incident records and comparison sites | Not measurable |
| Planner time or cost saved | A real user and their current process | Not measurable |

## Reporting a weak result

Say what happened, what it means, what it does not mean, and what comes next. An example from this project:

> **What happened:** at Richmond Street inbound, Sunday was 11% quieter than weekdays in 2023, but only 8.5% quieter in 2022 and 2024.
> **What it means:** the difference is not reliably above the 10% threshold, so Sunday is no longer recommended over weekdays.
> **What it does not mean:** that timing never matters there. Saturday was clearly busier every year.
> **Next:** ask a real user whether 8.5% would matter to them.
