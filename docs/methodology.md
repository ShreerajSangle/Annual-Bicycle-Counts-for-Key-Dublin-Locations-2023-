# How the dashboard works

The dashboard in `app/` uses the same cleaning and quality code as the [decision brief](brief.md). A test fails if the two ever accept different counters.

| Topic | Rule | Why |
|---|---|---|
| Counters offered | Only those accepted by the [quality checks](validation_log.md) that year | A faulty counter would mislead |
| Adding counters together | Never done | One cyclist can pass several counters |
| Missing hours | Left out. A day needs every hour to count | A missing hour is not zero cyclists |
| High counts | Kept | Rush hour is real |
| Works timing page | Reads the published results in [`outputs/`](../outputs) | The page cannot disagree with the brief |
| Weekends | Overview, direction and forecast pages include public holidays. Works timing and the hourly chart leave them out | The decision rule excludes holidays |

## Works timing page

- **Quietest in every year tested:** never clearly busier than the quietest option in any year with usable data.
- **Clearly busier every year:** failed the [decision rule](requirements.md#decision-rule) in every one of those years.

## Forecast page

A weekly exponential smoothing model predicts two weeks of daily passes at one counter. It is scored over the last eight two-week periods of each year, using only earlier days, against repeating the last week. Scores are in [`forecast_check.csv`](../outputs/forecast_check.csv). Rebuild them with `python -m src.forecast`.

It does not know about public holidays or weather, and each year is treated separately. It is a test of method, not a live forecast.
