[![make.fun · u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08) [![rank](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/kerjadare-sudo/makefun-vibration-trend/rank.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08) [![reward](https://make.fun/badge/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08/kerjadare-sudo/makefun-vibration-trend/reward.svg)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08?utm_source=github&utm_medium=readme&utm_campaign=u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)

# Vibration Trend Classification and Onset Estimation

Classifies a vibration-amplitude time series and estimates the onset of any change: `sustained_rise`, `step_stable`, `spike_recovery`, `no_change`, or `insufficient_data` (rules A/B/C). Works in log-amplitude space: it separates low inactive (floor) readings from active ones, removes isolated sensor glitches, fits flat+flat and flat+linear change-point models with prefix sums, and locates the onset from the slope change, verified against the series' own rise rate. Handles uneven sampling, gaps, restart transients, recurring operating levels, and daily/weekly cycles. Standard library only, deterministic, and fast (a 30,000-reading case runs in milliseconds).

## Run

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

Each `*.in` file (one JSON line `{"timestamps": [...], "values": [...]}`) produces a matching `*.out` file with one JSON line `{"label": ..., "onset_time": ...}` (`onset_time` is `null` for `no_change` and `insufficient_data`).
