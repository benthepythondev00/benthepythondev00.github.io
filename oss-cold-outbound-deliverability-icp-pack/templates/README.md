# outboundops starter workspace

Files in this folder:

- `leads.csv`: 24 fictional leads for checking the schema and hygiene rules
- `domains.csv`: 5 fictional sending domains with 30-day volume and auth status
- `icp-config.json`: editable ICP targets, weights and tier cutoffs
- `suppressions.txt`: example email and domain suppression entries

Run the checks from the pack folder:

```bash
python3 -m outboundops validate leads.csv --domains domains.csv
python3 -m outboundops deliverability domains.csv
python3 -m outboundops clean leads.csv --suppressions suppressions.txt
python3 -m outboundops icp leads.csv --suppressions suppressions.txt
python3 -m outboundops plan leads.csv domains.csv --suppressions suppressions.txt --as-of 2026-12-16
```

Replace `leads.csv` and `domains.csv` with your own data. Keep the column names from the README.
