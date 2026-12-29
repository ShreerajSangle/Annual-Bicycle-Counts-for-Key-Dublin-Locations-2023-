# 2024 coursework version

`main.ipynb` is kept as it was submitted in December 2024. **Do not use its results.** The data file has moved, so it will not run from this folder.

| Problem | Evidence |
|---|---|
| Counted every cyclist twice | 5,614,428 passes instead of 2,807,214 |
| Turned missing readings into zeros | 37,300 blank cells filled |
| Removed real peaks as outliers | 11% of Grove Road's passes; 60% of Charleville Mall's |
| Built a "daily" forecast from midnight only | 0.8% of its own total volume |
| Looked for a yearly pattern in hourly rows | The period was set to 365, which is 365 hours, not a year |
| Forecast worse than a simple baseline | Error of 45.6, against 35.0 for repeating the last week |
| Classifier learned nothing | 94.5% accuracy, the same as always guessing "busy" |
| Leaked the answer into the inputs | Random forest R² 0.97 and TPOT R² 1.00, predicting a total from its own parts |

The measured figures are reproduced by [`src/audit_v1.py`](../../src/audit_v1.py) and saved in [`outputs/v1_audit.csv`](../../outputs/v1_audit.csv).
