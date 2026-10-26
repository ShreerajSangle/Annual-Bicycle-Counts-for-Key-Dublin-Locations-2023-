# Methodology and what changed from the coursework

## Decisions
| Topic | Decision | Why |
|---|---|---|
| Unit of analysis | Counter total columns (`level=total`); direction columns kept separately | Parent == sum of children, so summing both counts every cyclist twice |
| Missing values | Kept as NaN; a day with fewer than 20 reported hours is NaN | An offline counter is not zero cyclists |
| Network total | Sum over "core" counters: at least 95% hourly coverage and not all-zero (7 in 2023) | A changing counter set would create fake trends |
| Outliers | Not clipped | Rush-hour peaks are the signal; clipping flattened them |
| Timestamps | Kept as local clock time. The duplicated 26/03/2023 02:00 row (an empty placeholder plus a real row) is resolved by keeping the row with more data | The hourly profile peaks at 08:00 in both winter and summer, so the file is local time |
| Forecast target | Daily network total | Hourly is noisy; daily matches planning use |
| Evaluation | Rolling origin, 14-day horizon, vs seasonal-naive | Avoids leakage and random splits on time series |

## Problems found in the original notebook (`archive/coursework-2024/main.ipynb`)
1. `Total_Cyclists` summed all columns: about 2.06x double counting (5.61M vs 2.71M).
2. `fillna(0)` turned offline counters into zeros (Charleville 62.8% null).
3. IQR clipping applied to every column, including hourly counts.
4. `Time` was cut to the date, then duplicates were dropped keeping the first row per day, so ARIMA ran on 365 midnight readings.
5. `seasonal_decompose(period=365)` ran on hourly rows, so the period was 365 hours, not a year.
6. Random Forest R² 0.97 and TPOT R² 1.00 were target leakage: the target is the sum of the features (TPOT's best pipeline was a linear `RidgeCV`).
7. The ARIMA "classifier" scored 94.5% by predicting "high" every time (confusion matrix `[[0,4],[0,69]]`), equal to the majority-class baseline.
8. The report mentions weather and weekday analyses that the notebook does not contain.

## Counter dictionary
See `config/counters.yml`. Counters reporting only zeros (Drumcondra Outbound, North Strand N/B) or nothing (North Strand S/B) are flagged on the Counters page and excluded from totals.
