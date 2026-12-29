# Case study: from a flawed model to a usable answer

> **Draft.** Shreeraj to rewrite in their own words before publishing.

## The problem

Works on cycle routes disrupt people cycling. "Do it at the weekend" sounds considerate, but it assumes every route is a commuter route. I used Dublin's 2023 hourly counts to ask when works would meet the fewest cyclists at each counter.

There was no client. I assumed the reader is someone who schedules works, and wrote down [what they would need](requirements.md).

## Where it started

The first version was 2024 coursework with an ARIMA forecast, a classifier and a random forest. It reported 94.5% accuracy and an R² of 1.00. When I audited it, none of that held up:

| What I had done | What it caused |
|---|---|
| Added site totals to their own directions | Every cyclist counted twice: 5.6 million passes instead of 2.8 million |
| Filled blanks with zero | 37,300 blank cells became "no cyclists" |
| Clipped "outliers" | 11% of Grove Road's passes removed, mostly the rush hour |
| Dropped the hour, then kept one row per day | A "daily" forecast built on midnight, under 1% of the volume |
| Predicted a total from its own parts | A perfect score that meant nothing |

The forecast also lost to repeating the last week (error of 45.6 against 35.0), and always guessing "busy" matched the classifier's accuracy. I removed all the models. None of them helped anyone decide anything.

## What I did instead

1. **Set the decision first:** weekday, Saturday or Sunday, and how big a difference is worth acting on.
2. **Tested the counters.** Six of twelve were usable all year. I rejected four and set aside two that covered part of the year.
3. **Compared the options** by average passes from 10:00 to 16:00, with intervals.
4. **Tried to break the result** with unused weeks, other windows, each quarter, and a separate recalculation.

## What I found

Clontarf is about twice as busy on weekend days as on weekdays, so weekend works there are the wrong choice. At the city counters Sunday is quietest, but by a modest margin. The [decision brief](brief.md) has the full table.

The less obvious result is about blanket rules. Sunday is the lowest option at four of six counters, yet it is the *worst* single rule, because its one failure is so large. Weekday off-peak is rarely the best option in the city, but it never misses by more than 25%.

## What I would not claim

Nobody has used this. It measures how many cyclists would pass, not delay, safety or money. The Griffith Avenue result is weak, and one year may not be typical.

## What would change my mind

- Other years showing a different pattern at Clontarf.
- Evidence that weekend works are much cheaper or safer.
- A scheduler telling me that a 10% difference would never affect a decision.

## Next

Apply the same rule, unchanged, to 2022, 2024 and 2025.
