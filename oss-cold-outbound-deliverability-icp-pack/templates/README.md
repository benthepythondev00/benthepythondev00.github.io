# Outbound delivery review workspace

Files in this folder:

- `partner_cohort.csv`: 4 fictional hard-bounce readings for partner cohort 1 (20, 24, 24, 18), the same series shown in the paid kit.
- `expected_flags.csv`: the two material changes at the 10 percent threshold (+20.00% and -25.00%).

Review the sample and compare the flags:

```bash
python3 ../outbound_review.py review partner_cohort.csv --min-percent 10 --csv review.csv --md summary.md --json review.json
```

Expected summary:

- Observations: 4
- Series: 1
- Changes reviewed: 3
- Material changes (abs >= 10%): 2
- Within threshold: 1
- Baselines: 1

Replace `partner_cohort.csv` with your own export. Required columns are `id`, `metric_value` and `captured_at`. Optional columns are `entity_name`, `unit` and `currency`. Extra columns are preserved.

For a local API server:

```bash
python3 ../outbound_review.py serve partner_cohort.csv --port 8765
```

The CLI computes only from the CSV you supply. It does not send email, connect to an ESP, scrape or verify SPF, DKIM or DMARC records.
