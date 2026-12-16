# Construction bid pipeline report (2026-12-15)

## Summary

| Metric | Value |
| --- | --- |
| Active bids | 16 |
| Active bid value | $7,957,500.00 |
| Weighted pipeline | $2,316,025.00 |
| Due in 7 days | 7 bids / $3,260,000.00 |
| Overdue submissions | 4 bids / $2,310,000.00 |
| Awarded | 2 bids / $526,000.00 |
| Lost | 2 bids / $244,500.00 |
| Win rate (decided bids) | 50.00% |
| Active bids without takeoff breakdown | 2 |

## Stage breakdown

| Stage | Bids | Value |
| --- | --- | --- |
| invited | 5 | $1,983,000.00 |
| takeoff | 6 | $3,606,500.00 |
| submitted | 5 | $2,368,000.00 |
| awarded | 2 | $526,000.00 |
| lost | 2 | $244,500.00 |

## How the numbers are calculated

- Active bids are rows with stage `invited`, `takeoff` or `submitted`.
- Weighted pipeline sums each active bid's estimated value multiplied by its probability: the row's `probability_pct` when set, otherwise the stage default from `bid-config.json`.
- Overdue submissions are active bids with a `due_date` before the as-of date. Due-soon bids fall between the as-of date and the due-soon window from the config.
- Win rate is awarded bids divided by awarded plus lost bids; it is blank when no bid is decided yet.
- Takeoff margin compares `takeoff_qty * unit_cost` to the bid's estimated value for rows that carry a breakdown.
- This report is generated locally from the CSV you supply. No data leaves your machine.
