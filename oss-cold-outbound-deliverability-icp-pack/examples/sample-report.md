# Outbound delivery review

- Observations: 12
- Series: 5
- Changes reviewed: 7
- Material changes (abs >= 10%): 3
- Within threshold: 4
- Baselines: 5
- Duplicate observations skipped: 1
- Units: complaints, hard_bounces, soft_bounces
- Date range: 2026-12-01T09:00:00Z to 2026-12-20T09:00:00Z
- Largest increase: send.brightpath.example hard_bounces +20.00% (2026-12-05T09:00:00Z)
- Largest decrease: send.brightpath.example hard_bounces -8.33% (2026-12-15T09:00:00Z)

## Flagged changes

| id | entity_name | unit | captured_at | metric_value | previous_metric_value | change_percent | direction |
| --- | --- | --- | --- | --- | --- | --- | --- |
| send.brightpath.example | Brightpath sender | hard_bounces | 2026-12-05T09:00:00Z | 24 | 20 | 20.00 | up |
| send.newco.example | New Co sender | soft_bounces | 2026-12-17T09:00:00Z | 72 | 60 | 20.00 | up |
| send.brightpath.example | Brightpath sender | hard_bounces | 2026-12-20T09:00:00Z | 25 | 22 | 13.64 | up |
