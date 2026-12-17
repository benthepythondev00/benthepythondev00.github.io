# Sample observations for the Tech Stack Detector Ops Pack

The landing page ships a 12-row synthetic sample in the same five-column schema as the paid 600-row CSV.

- File: `sample_observations.csv`
- Header: `id,entity_name,metric_value,currency,captured_at`
- Records: 4 synthetic ids, 3 observations each, all USD
- Expected flags at `minimumPercent = 10`: 8 (2 per id)
- Expected changes: `expected_changes.json`

The ids follow the 100, 110, 82 pattern from the exact pack ZIP. The workflow flags `+10%` and `-25.45%` for each id. Tested with the exact workflow Code node on 2026-12-17.
