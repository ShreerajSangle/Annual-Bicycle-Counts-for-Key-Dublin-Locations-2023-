# Verification checklist

For Shreeraj to complete by hand. Fill in what happened, including anything that fails.

## 1. Match the official source
- [ ] Open the [official dataset](https://data.gov.ie/en_GB/dataset/dublin-city-centre-cycle-counts) and download the full-year 2023 file.
- [ ] Confirm the licence shown there. The README says Creative Commons Attribution 4.0.
- [ ] In [`source_check.csv`](source_check.csv), copy the official value for each of the 50 rows into `official_value`.
- [ ] Result: ___ of 50 match. Date checked: ______

## 2. Recalculate three numbers in a spreadsheet
Use the raw file and the holiday list in `data/reference/`. Take hours 10:00 to 15:00 inclusive (six rows a day), add them up per day, then average.
- [ ] Grove Road, weekdays: mine ______, published 631
- [ ] Clontarf, James Larkin Rd, Sundays: mine ______, published 642
- [ ] Richmond Street outbound, Sundays: mine ______, published 253

## 3. Decide the judgement calls
- [ ] Is 10% the right threshold? Decision and reason: ______
- [ ] Is 10:00 to 16:00 realistic? Check the council's current roadworks directions: ______

## 4. Make it yours
- [ ] Rewrite "Draft recommendation" in [`brief.md`](brief.md).
- [ ] Rewrite [`case_study.md`](case_study.md) in your own words.
- [ ] Explain aloud why weeks, not days, are resampled for the intervals.

## 5. Ask someone else to run it
- [ ] Give one person only the README. Did it work first time? What went wrong? ______

When sections 1 to 4 are done, remove the draft notices.
