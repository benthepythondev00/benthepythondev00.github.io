# Starter workspace

Files in this folder:

- `orders.csv`: one row per order line with `order_id`, `sku`, `product_name`, `units_sold`, `gross_revenue` and `shipped_at`.
- `returns.csv`: one row per return with `return_id`, `order_id`, `sku`, `reason`, `requested_at`, `received_at`, `quantity`, `refund_amount`, `return_shipping`, `restocking_fee`, `resale_value` and `disposition`.
- `recovery-config.json`: thresholds for `high_return` and `high_leak` SKU flags and the aging window used by `queue`.

Run the checks from the starter repository:

```bash
python3 -m returnops validate orders.csv returns.csv --as-of 2026-12-15
python3 -m returnops analyze orders.csv returns.csv --as-of 2026-12-15
python3 -m returnops sku orders.csv returns.csv --as-of 2026-12-15
python3 -m returnops queue orders.csv returns.csv --as-of 2026-12-15
```

Replace both CSV files with your own export using the same column names. Amounts must use one currency.
