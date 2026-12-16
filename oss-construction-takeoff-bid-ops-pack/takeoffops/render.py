"""Markdown, table, JSON and CSV rendering for takeoffops output."""

from __future__ import annotations

import csv
import io
import json
from typing import Dict, Iterable, List, Sequence


def money(value: float, currency: str = "USD") -> str:
    amount = f"{abs(float(value)):,.2f}"
    sign = "-" if float(value) < 0 else ""
    return f"{sign}${amount}" if currency == "USD" else f"{sign}{currency} {amount}"


def pct(value: float) -> str:
    return f"{float(value):.2f}%"


def pct_or_na(value) -> str:
    return "n/a" if value is None else pct(value)


def json_text(data) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def markdown_table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def unicode_table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> str:
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))

    def line(values: Sequence[object]) -> str:
        return "  ".join(str(v).ljust(widths[i]) for i, v in enumerate(values)).rstrip()

    out = [line(headers), "  ".join("-" * w for w in widths)]
    out.extend(line(row) for row in rows)
    return "\n".join(out)


def rows_csv(rows: Sequence[Dict[str, object]], columns: Sequence[str]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(columns), extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: "" if row.get(key) is None else row.get(key) for key in columns})
    return buffer.getvalue()


def deadlines_table(result: Dict[str, object], limit: int = 20) -> str:
    rows = result["rows"][:limit]
    if not rows:
        return f"No active bid deadlines overdue or due within {result['window_days']} days of {result['as_of']}.\n"
    currency = result["currency"]
    table = unicode_table(
        ["ID", "Project / scope", "Stage", "Due", "Days", "Urgency", "Value", "Estimator"],
        [
            [
                row["id"],
                row["entity_name"],
                row["stage"],
                row["due_date"],
                row["days_left"],
                row["urgency"],
                money(row["metric_value"], currency),
                row["estimator"] or "-",
            ]
            for row in rows
        ],
    )
    footer = f"\n{result['count']} deadline(s) / {money(result['value'], currency)} as of {result['as_of']}"
    if result["count"] > len(rows):
        footer += f" (showing first {len(rows)})"
    return table + "\n" + footer + "\n"


def takeoff_table(result: Dict[str, object], limit: int = 20) -> str:
    currency = result["currency"]
    rows = result["rows"][:limit]
    if not rows:
        return "No bids to check.\n"
    table = unicode_table(
        ["ID", "Project / scope", "Flag", "Estimated", "Takeoff cost", "Margin", "Margin %"],
        [
            [
                row["id"],
                row["entity_name"],
                row["flag"],
                money(row["metric_value"], currency),
                "-" if row["takeoff_cost"] is None else money(row["takeoff_cost"], currency),
                "-" if row["margin"] is None else money(row["margin"], currency),
                "-" if row["margin_pct"] is None else pct(row["margin_pct"]),
            ]
            for row in rows
        ],
    )
    summary = (
        f"\nCovered: {result['covered_count']} bids, takeoff cost {money(result['total_takeoff_cost'], currency)}, "
        f"margin {money(result['total_margin'], currency)} ({pct_or_na(result['margin_pct'])}). "
        f"Missing breakdown: {result['missing_count']}. Negative margin: {result['negative_margin_count']}."
    )
    return table + summary + "\n"


def pipeline_markdown(result: Dict[str, object]) -> str:
    currency = result["currency"]
    stage_rows = [
        [row["stage"], row["count"], money(row["value"], currency)] for row in result["stage_breakdown"]
    ]
    lines = [
        f"# Construction bid pipeline report ({result['as_of']})",
        "",
        "## Summary",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Active bids", result["active_bids"]],
                ["Active bid value", money(result["active_value"], currency)],
                ["Weighted pipeline", money(result["weighted_pipeline"], currency)],
                [
                    f"Due in {result['due_soon_days']} days",
                    f"{result['due_soon_count']} bids / {money(result['due_soon_value'], currency)}",
                ],
                ["Overdue submissions", f"{result['overdue_count']} bids / {money(result['overdue_value'], currency)}"],
                ["Awarded", f"{result['awarded_count']} bids / {money(result['awarded_value'], currency)}"],
                ["Lost", f"{result['lost_count']} bids / {money(result['lost_value'], currency)}"],
                ["Win rate (decided bids)", pct_or_na(result["win_rate_pct"])],
                ["Active bids without takeoff breakdown", result["missing_takeoff_count"]],
            ],
        ),
        "",
        "## Stage breakdown",
        "",
        markdown_table(["Stage", "Bids", "Value"], stage_rows),
        "",
        "## How the numbers are calculated",
        "",
        "- Active bids are rows with stage `invited`, `takeoff` or `submitted`.",
        "- Weighted pipeline sums each active bid's estimated value multiplied by its probability: the row's `probability_pct` when set, otherwise the stage default from `bid-config.json`.",
        "- Overdue submissions are active bids with a `due_date` before the as-of date. Due-soon bids fall between the as-of date and the due-soon window from the config.",
        "- Win rate is awarded bids divided by awarded plus lost bids; it is blank when no bid is decided yet.",
        "- Takeoff margin compares `takeoff_qty * unit_cost` to the bid's estimated value for rows that carry a breakdown.",
        "- This report is generated locally from the CSV you supply. No data leaves your machine.",
        "",
    ]
    return "\n".join(lines)
