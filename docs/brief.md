# Decision brief: timing daytime works on cycle routes

> **Draft.** Independent case study. Not commissioned or reviewed by any council. The recommendation wording is not final.

**For:** anyone scheduling or approving planned works on a monitored cycle route.
**Question:** should daytime works happen on a weekday, a Saturday or a Sunday to expose the fewest cyclists?

## In short

- **Clontarf: use weekdays.** Weekend works would meet 1.8 to 2.5 times as many cyclists, in every year from 2022 to 2025.
- **Richmond Street and Grove Road: Sunday is quietest**, but only by 34 to 114 passes a day compared with a weekday. Weigh that against cost and noise.
- **Richmond Street inbound: avoid Saturdays.** They were clearly busier in all three years with data.
- **If one rule must cover everywhere, use weekdays from 10:00 to 16:00.**

## Timing by site

Average cyclist passes, 10:00 to 16:00, 2023:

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

![Hourly demand at Grove Road and Clontarf](../outputs/charts/hourly_profile.png)

The pattern points to different kinds of trip. Grove Road has sharp weekday peaks at commuting times, which a 10:00 to 16:00 window avoids. Clontarf is busiest late on weekend mornings, inside the window.

## Would the 2023 advice have worked in other years?

I fixed the 2023 advice first, then applied the same rule to three other years.

<!-- years-table:start -->
| Site | 2022 | 2024 | 2025 |
|---|---|---|---|
| Clontarf, James Larkin Rd | Held | Held | Held |
| Clontarf, Pebble Beach | Held | Held | Held |
| Griffith Ave, Clare Rd side | Not testable (only 84% of hours are usable) | Held | Held |
| Grove Road | Partly held | Partly held | Not testable (usable readings stop on 29 October) |
| Richmond St inbound | Partly held | Partly held | Not testable (usable readings stop on 3 January) |
| Richmond St outbound | Held | Held | Not testable (only 62% of hours are usable) |
<!-- years-table:end -->

![Saturday and Sunday relative to weekdays, by counter and year](../outputs/charts/years.png)

**Never reversed.** 10 of 14 usable counter-years gave identical advice. The four "partly held" results changed the detail:

- **Grove Road:** Sunday was quietest and weekdays clearly busier every year. Saturday counted as equally quiet only in 2023, so the advice narrows to Sunday.
- **Richmond Street inbound:** Sunday beat weekdays by 11% in 2023, but by only 8.5% in 2022 and 2024. That is under the threshold, so treat weekday and Sunday as equal and avoid Saturday.

## Options compared

The worst extra exposure each blanket rule causes at any usable counter, compared with that counter's best option:

| Rule for every site | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| **Always weekday** | +21% | +25% | +23% | +26% |
| Always Saturday | +104% | +91% | +109% | +81% |
| Always Sunday | +132% | +143% | +153% | +112% |

Choosing by site avoids all of this, but needs a lookup table and a working counter. The 2025 column covers three counters only.

## Draft recommendation

1. **Schedule Clontarf works on weekdays**, 10:00 to 16:00.
2. **Keep weekdays as the default elsewhere.** Consider Sunday at Grove Road and Richmond Street outbound only if weekend working adds little cost or noise.
3. **Avoid Saturdays at Richmond Street inbound.**
4. **Publish removed counters as blank, not zero.** Two counters reported zero for all of 2023, which could be misread as no cyclists.

## Where this is weakest

- **Griffith Avenue** gave the same advice each time, but in 2023 the difference disappeared for windows ending at 14:00 or 15:00. The gap was also small, about 18 passes a day, and the counter records one direction only.
- **2025** could test only three of the six counters.
- **The two Clontarf counters** are about 1.8 km apart on the same coast road. They are not independent evidence, and their counts must not be added.

## What this cannot tell you

- How long cyclists are delayed, or whether works are safe.
- What weekend work costs, or which hours are permitted.
- How much of the pattern is due to weather.
- What happens on roads with no working counter.

## Next steps

1. Confirm permitted working hours with the council's current roadworks directions.
2. Ask someone who schedules works whether a 10% difference would change a decision.
3. Compare dry days only, to see how much is weather.

*Every figure comes from the files in [`outputs/`](../outputs). Counter checks are in the [validation log](validation_log.md).*
