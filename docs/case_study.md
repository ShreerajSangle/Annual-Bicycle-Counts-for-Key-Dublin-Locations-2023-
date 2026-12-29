# Case study: from a flawed model to a usable answer

> **Draft.** Shreeraj to rewrite in their own words before publishing.

## The problem

Works on cycle routes disrupt people cycling. "Do it at the weekend" sounds considerate, but it assumes every route is a commuter route. I used Dublin's hourly counts to ask when works would meet the fewest cyclists at each counter.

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

The forecast also lost to repeating the last week (error of 45.6 against 35.0), and always guessing "busy" matched the classifier's accuracy. I removed all of these models. None of them helped anyone decide anything.

## What I did instead

1. **Set the decision first:** weekday, Saturday or Sunday, and how big a difference is worth acting on.
2. **Tested the counters.** Six of twelve were usable all year. I rejected four and set aside two that covered part of the year.
3. **Compared the options** by average passes from 10:00 to 16:00, with intervals.
4. **Tried to break the result.** I fixed the 2023 advice, then applied the same rule to 2022, 2024 and 2025.
5. **Built a dashboard** so that anyone can look up a counter and see the evidence.

I kept one small forecast in the dashboard, to do properly what the coursework got wrong. It is scored only on days it has not seen, and it beat repeating the last week in all 24 counter-years. The advice does not depend on it.

## What I found

Between 10:00 and 16:00, Clontarf is about twice as busy on weekend days as on weekdays, so weekend works there would meet far more cyclists. At the city counters Sunday is usually quietest, but by a modest margin. The [decision brief](brief.md) has the full table.

The advice was never reversed in another year. Ten of 14 usable tests gave identical advice. The other four changed the detail: at Richmond Street inbound, Sunday's advantage over weekdays fell below my threshold, so I withdrew that part and kept only "avoid Saturday".

I was also wrong about Griffith Avenue. I had labelled it weak from 2023 alone, and it then held in both years that could be tested.

The less obvious result is about blanket rules. In 2023 Sunday was the lowest option at four of six counters, yet it is the *worst* single rule, because its one failure is so large. Weekday off-peak is rarely the best option in the city, but its worst miss in any year was about 26%.

## What I would not claim

Nobody has used this. It measures how many cyclists would pass, not delay, safety or money. Only three counters could be tested in 2025, and weather has not been separated out.

## What would change my mind

- Clontarf's weekend pattern disappearing on dry days or in new data.
- Evidence that weekend works are much cheaper or safer.
- A scheduler telling me that a 10% difference would never affect a decision.

## Next

Check how much of the pattern is weather, and ask someone who schedules works whether this would change a decision.
