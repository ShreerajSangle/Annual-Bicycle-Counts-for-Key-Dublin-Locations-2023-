# Validation log

## Which counters were used in 2023

<!-- quality-table:start -->
| Counter | Status | Why |
|---|---|---|
| Charleville Mall | Part-year | Usable readings stop on 9 May |
| Clontarf, James Larkin Rd | Accepted | Passes all checks |
| Clontarf, Pebble Beach | Accepted | Passes all checks |
| Drumcondra inbound | Part-year | Usable readings stop on 18 July |
| Drumcondra outbound | Rejected | Reports zero for the whole year |
| Griffith Ave, Clare Rd side | Accepted | Passes all checks. Records one direction only (northbound is always zero) |
| Griffith Ave, lane side | Rejected | Zero in 28% of daytime hours: under-counting or barely used, cannot tell which. Records one direction only (northbound is always zero) |
| Grove Road | Accepted | Passes all checks |
| North Strand Rd northbound | Rejected | Reports zero for the whole year |
| North Strand Rd southbound | Rejected | No readings at all |
| Richmond St inbound | Accepted | Passes all checks |
| Richmond St outbound | Accepted | Passes all checks |
<!-- quality-table:end -->

**Rules:** at least 90% of hours usable, and zeros in no more than 10% of daytime hours (07:00 to 19:00). A full day of zeros is treated as a fault. I set these limits after looking at the data. They are not sensitive: accepted counters have at least 99.8% usable hours and at most 0.4% daytime zeros, while the counter rejected for zeros has 28%.

## Checks

| Check | Method | Result |
|---|---|---|
| Raw files unchanged | Checksums of all four files tested on every run | Pass |
| Totals consistent | Hourly total compared with the sum of directions | 0 mismatches in any year |
| No double counting | Grand total from site totals only | 2,807,214 passes. The old version gave 5,614,428 |
| Blanks preserved | Missing cells compared before and after cleaning | Pass |
| Clock change | One empty row labelled 02:00 removed each March | 8,759 real rows remain in 2023 |
| Separate calculation | Exposure recalculated without the pipeline for every usable counter in all four years | Matches |
| Rule can say "no difference" | Identical demand every day fed in | Gives no advice, as it should |
| Unused weeks | Advice from odd weeks tested on even weeks | Direction held at 6 of 6; saving still 10% or more at 4 of 6 |
| Match with official source | Whole 2023 file compared with the [official download](https://data.smartdublin.ie/dataset/d26ce6c0-2e1c-4b72-8fbd-cb9f9cbbc118/resource/d3dc292c-1612-4474-8218-c0bbddce77b0/download/cycle-counts-1-jan-31-december-2023.csv) by script, 29 December 2026 | Identical, byte for byte |
| Other years | 2023 advice fixed in a commit, then the same rule applied to 2022, 2024 and 2025 | 10 of 14 identical, 4 partly held, 0 reversed |
| Dashboard agrees with the brief | Accepted counters compared for all four years | Same counters |
| Dashboard opens | Every page opened in every year | No errors |
| Forecast scores | Recalculated on every test run | Match the published file |
| Rebuilt on another machine | GitHub reruns the tests and compares every table on each push | See the badge in the README |
| Reproduced by another person | README only | **Not done yet** |

## Known issues

- **Pebble Beach may have changed on 9 May.** After a 14-hour gap, its daytime count moved from 1.22 to 1.41 times its neighbour at James Larkin Road. The cause is unknown. Weekday works still win on both sides of the date: weekend exposure was 2.5 times the weekday level before and 2.0 times after.
- **October clock change.** The repeated hour appears once in each file. Whether the source merged or dropped the extra hour is unknown. It falls outside every works window.
- **Griffith Avenue, Clare Road side** records one direction only.
- **Consistency is not accuracy.** These checks show that the file agrees with itself, not that sensors counted every cyclist.
- **The 2023 robustness labels** in `outputs/timing_table.csv` were defined after seeing the 2023 results. The labels used for other years were fixed beforehand.
- **2022 Richmond Street directions were inferred** from weekday peaks. The [evidence](../data/raw/SOURCES.md) is recorded with the raw files.
- **The 90% rule excluded Griffith Avenue in 2022 (84% usable) and Grove Road in 2025 (82%)**. The limit was not relaxed to gain more results.
