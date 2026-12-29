# Validation log

## Which counters were used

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
| Raw file unchanged | Checksum tested on every run | Pass |
| Totals consistent | Hourly total compared with the sum of directions | 0 mismatches across the 10 counters with directions |
| No double counting | Grand total from site totals only | 2,807,214 passes. The old version gave 5,614,428 |
| Blanks preserved | Missing cells compared before and after cleaning | Pass |
| Clock change | One empty row labelled 02:00 on 26 March removed | 8,759 real rows remain |
| Separate calculation | Exposure at all six counters recalculated without the pipeline | Matches |
| Rule can say "no difference" | Identical demand every day fed in | Gives no advice, as it should |
| Unused weeks | Advice from odd weeks tested on even weeks | Direction held at 6 of 6; saving still 10% or more at 4 of 6 |
| Match with official source | Whole 2023 file compared with the [official download](https://data.smartdublin.ie/dataset/d26ce6c0-2e1c-4b72-8fbd-cb9f9cbbc118/resource/d3dc292c-1612-4474-8218-c0bbddce77b0/download/cycle-counts-1-jan-31-december-2023.csv) by script, 29 December 2026 | Identical, byte for byte |
| Reproduced by another person | README only | **Not done yet** |

## Known issues

- **Pebble Beach may have changed on 9 May.** After a 14-hour gap, its daytime count moved from 1.22 to 1.41 times its neighbour at James Larkin Road. The cause is unknown. Weekday works still win on both sides of the date: weekend exposure was 2.5 times the weekday level before and 2.0 times after.
- **October clock change.** The repeated hour on 29 October appears once. Whether the source merged or dropped the extra hour is unknown. It falls outside every works window.
- **Griffith Avenue, Clare Road side** records one direction only.
- **Consistency is not accuracy.** These checks show that the file agrees with itself, not that sensors counted every cyclist.
- **Evidence labels were defined after seeing the results.** They describe robustness and are not a formal test.
