# Feature availability at the prediction index

The leakage gate checks only the timestamp columns you declare. Use the time
a feature became available, which may differ from the time of measurement.
The cohort definition gate checks column presence separately.

```bash
python scripts/gates/leakage_gate.py --train train.csv --test test.csv \
  --time-col index_at --temporal-feature-cols result_at,scan_at --report leakage.json
```

For the DAG runner set `"index_time_col": "index_at"` and
`"temporal_feature_cols": ["result_at", "scan_at"]` in the request.
Omit the latter to keep the existing split ordering checks alone.
Provide timestamps at the same precision. Naive times use UTC, a date alone
means midnight, and numeric timestamps use epoch seconds.

A feature timestamp strictly later than the index produces a
`post_index_feature` warning. Equal timestamps are allowed. Missing feature
columns and incomplete, invalid or non-finite pairs produce
`temporal_feature_unchecked`. Missing index columns still fail the existing
time check. The report gives counts per split and feature, without row
identifiers or individual feature values. Inspect `summary.feature_times`.

Warnings are advisory by default in the standalone command. With `--strict`
(the DAG default) warnings fail the gate. Review timestamp precision and
missing data before enabling this check in a strict workflow.
