#!/usr/bin/env python3
"""Run the documented 10 percent change rule on a tiny synthetic example.

This is the whole threshold rule behind the APEC Jobs Ops Pack's live
workflow, rewritten in about 30 lines of Python. It exists so a buyer can see
how little code the core rule takes before paying for the worksheet, sample
rows, Notion blueprint and playbook on Gumroad.

Usage:
  python3 example_change_rule.py
  python3 example_change_rule.py --csv path/to/rows.csv

CSV columns: id, entity_name, metric_value, currency, captured_at
"""
from __future__ import annotations

import argparse
import csv
import io
from collections import defaultdict
from pathlib import Path

MINIMUM_PERCENT = 10.0
EXAMPLE_CSV = """id,entity_name,metric_value,currency,captured_at
demo-1,Synthetic example,100,USD,2026-12-01T09:00:00Z
demo-1,Synthetic example,110,USD,2026-12-02T09:00:00Z
demo-1,Synthetic example,82,USD,2026-12-03T09:00:00Z
"""


def flag_changes(rows: list[dict]) -> list[dict]:
    series: dict[tuple[str, str], dict[str, float]] = defaultdict(dict)
    for row in rows:
        row_id = str(row.get("id") or "").strip()
        currency = str(row.get("currency") or "").strip()
        captured_at = str(row.get("captured_at") or "").strip()
        value = float(row["metric_value"])
        if not row_id or not currency or not captured_at or value <= 0:
            raise ValueError("Each row needs id, currency, captured_at and a positive metric_value")
        points = series[(row_id, currency)]
        if captured_at in points and points[captured_at] != value:
            raise ValueError(f"Conflicting values at {captured_at} for {row_id}")
        points[captured_at] = value
    out: list[dict] = []
    for (row_id, currency), points in series.items():
        ordered = sorted(points.items())
        for (prev_time, previous), (time, value) in zip(ordered, ordered[1:]):
            change = 100.0 * (value - previous) / previous
            if abs(change) >= MINIMUM_PERCENT:
                out.append({
                    "id": row_id,
                    "currency": currency,
                    "previous_at": prev_time,
                    "captured_at": time,
                    "previous": previous,
                    "value": value,
                    "change_percent": round(change, 2),
                })
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="optional CSV with id, entity_name, metric_value, currency, captured_at")
    args = parser.parse_args(argv)
    text = args.csv.read_text(encoding="utf-8") if args.csv else EXAMPLE_CSV
    rows = list(csv.DictReader(io.StringIO(text)))
    flagged = flag_changes(rows)
    print(f"Checked {len(rows)} rows; flagged {len(flagged)} change(s) at {MINIMUM_PERCENT:g}% or more.")
    for row in flagged:
        print(
            f"{row['id']} {row['currency']}: {row['previous']:g} -> {row['value']:g} "
            f"({row['change_percent']:+g}%) at {row['captured_at']}"
        )
    if not args.csv:
        expected = [
            ("demo-1", 100.0, 110.0, 10.0),
            ("demo-1", 110.0, 82.0, -25.45),
        ]
        actual = [(r["id"], r["previous"], r["value"], r["change_percent"]) for r in flagged]
        if actual != expected:
            print("FAIL: example output does not match the documented +10% and -25.45% flags")
            return 1
        print("PASS: example matches the documented +10% and -25.45% flags")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
