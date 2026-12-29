# Requirements: timing works on Dublin's cycle routes

**Type of work:** independent case study on open data. There is no client, and Dublin City Council has not reviewed or endorsed it.

## Problem

Planned works on cycle routes disrupt people cycling. A single rule for the whole city, such as "do it at the weekend", assumes that every route has the same rhythm.

**Decision to support:** at each monitored site, should planned daytime works be scheduled on a weekday, a Saturday or a Sunday so that the fewest cyclists are exposed?

| | |
|---|---|
| Intended user | Someone who schedules or approves works, such as a roadworks or active-travel coordinator (assumed, not interviewed) |
| Affected | People cycling past the works |
| Current practice | Unknown. The comparison is with simple blanket rules, not with what the council does today |

## Questions

1. Which counters are reliable enough to use?
2. How does cycling vary by hour and type of day at each site?
3. Which timing exposes the fewest cyclists at each site?
4. How certain is that, and does it hold across seasons and working windows?
5. Where would a blanket rule do worst?

## Options compared

Weekday, Saturday and Sunday, each 10:00 to 16:00. Public holidays are left out of all three.

The 10:00 to 16:00 window is an **assumption** (daytime, outside both weekday peaks). The council's current permitted hours still need checking, so 09:00 to 15:00 and 10:00 to 14:00 are tested too.

## Measure

**Exposure:** the average number of cyclist passes in the window on a day of that type. It counts passes, not individual people, and it does not measure delay, danger or inconvenience.

## Decision rule

1. Find the option with the lowest exposure at the site.
2. Another option is **clearly worse** only if both are true:
   - choosing the lowest option instead would expose at least **10%** fewer cyclists;
   - the 95% interval for that comparison excludes "no difference".
3. Recommend the lowest option and any option that is not clearly worse. Advise against the rest.
4. If nothing is clearly worse, report **"no clear difference"**. That is a valid result.

The 10% threshold is a judgement about what is worth rescheduling for. A real user should set it.

**When this was written:** after a first exploratory look at the 2023 data, but before the final pipeline was built, so 2023 is not a blind test. Shreeraj approved the rule unchanged on 29 December 2026.

## Test on other years

The rule is applied unchanged to 2022, 2024 and 2025. These labels, and the [2023 advice](../outputs/recommendations_2023.csv), were fixed before any of those years was analysed. Only their column names and gaps had been looked at.

| Label | Meaning |
|---|---|
| Held | The rule gives the same advice as 2023 |
| Partly held | 2023's quietest day is still recommended, but the full advice differs |
| No clear difference | No option is clearly worse that year, so the 2023 advice is not confirmed |
| Reversed | 2023's quietest day is now clearly worse than another option |
| Not testable | The counter fails the same quality checks, or its direction cannot be confirmed |

Advice is then called **firm** if it held in at least two years and was never reversed, **conditional** if results are mixed or only one year could be tested, and is **withdrawn or rewritten** if any year reversed it.

## In scope and out of scope

| In scope | Out of scope |
|---|---|
| Counters that pass the quality checks | Roads without a counter |
| Relative exposure by timing | Delay, safety, cost, noise, contractor availability |
| 2023, checked against 2022, 2024 and 2025 | Citywide cycling levels and trends |
| Daytime works lasting a day or less | Where to build cycle lanes; causes of any pattern |

## Done when

- Every counter is accepted, marked part-year or rejected, with a reason.
- Every accepted site has a recommendation or "no clear difference".
- Someone can reproduce the outputs using only the README.
