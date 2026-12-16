"""Output helpers for returnops: money formatting, Markdown, tables and CSV."""

from __future__ import annotations

import csv
import io
import json
from typing import Dict, Iterable, List, Sequence

SKU_COLUMNS = [
    "sku",
    "product_name",
    "units_sold",
    "gross_revenue",
    "returns",
    "returned_units",
    "units_return_rate_pct",
    "refunded_amount",
    "recovered_total",
    "net_margin_leak",
    "leak_ratio_pct",
    "top_reason",
    "flags",
]
QUEUE_COLUMNS = [
    "return_id",
    "order_id",
    "sku",
    "product_name",
    "reason",
    "requested_at",
    "received_at",
    "days_open",
    "exposure",
    "priority",
    "action",
    "next_step",
]


def _money(value: float) -> str:
    return f"${value:,.2f}"


def _pct(value: float) -> str:
    return f"{value:.2f}%"


def json_text(data: object) -> str:
    return json.dumps(data, indent=2) + "\n"


def _table(headers: Sequence[str], rows: Iterable[Sequence[str]]) -> str:
    materialized = [list(row) for row in rows]
    widths = [len(str(header)) for header in headers]
    for row in materialized:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(str(cell)))
    def line(cells: Sequence[str]) -> str:
        return "  ".join(str(cell).ljust(widths[index]) for index, cell in enumerate(cells)).rstrip()
    output = [line(headers), "  ".join("-" * width for width in widths)]
    output.extend(line(row) for row in materialized)
    return "\n".join(output) + "\n"


def analysis_markdown(result: Dict[str, object]) -> str:
    metrics = result["metrics"]
    lines = [
        "# E-commerce returns and margin recovery report",
        "",
        f"As of {result['as_of']}. All amounts in the order currency.",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Order lines | {metrics['order_lines']} |",
        f"| Units sold | {metrics['units_sold']} |",
        f"| Gross revenue | {_money(metrics['gross_revenue'])} |",
        f"| Returns | {metrics['returns']} rows / {metrics['returned_units']} units |",
        f"| Units return rate | {_pct(metrics['units_return_rate_pct'])} |",
        f"| Refunded amount | {_money(metrics['refunded_amount'])} |",
        f"| Revenue return rate | {_pct(metrics['revenue_return_rate_pct'])} |",
        f"| Return shipping | {_money(metrics['return_shipping'])} |",
        f"| Restocking fees | {_money(metrics['restocking_fees'])} |",
        f"| Resale recovered | {_money(metrics['resale_recovered'])} |",
        f"| Recovered total | {_money(metrics['recovered_total'])} |",
        f"| Gross return cost | {_money(metrics['gross_return_cost'])} |",
        f"| Net margin leak | {_money(metrics['net_margin_leak'])} |",
        f"| Recovery rate | {_pct(metrics['recovery_rate_pct'])} |",
        f"| Average net loss per return | {_money(metrics['average_net_loss_per_return'])} |",
        f"| Open returns | {metrics['open_returns']} |",
        f"| Open refund exposure | {_money(metrics['open_refund_exposure'])} |",
        f"| High-return SKUs | {metrics['high_return_skus']} |",
        f"| High-leak SKUs | {metrics['high_leak_skus']} |",
        "",
        "## SKU recovery ranking",
        "",
        "| SKU | Product | Units sold | Returned | Return rate | Refunded | Recovered | Net margin leak | Leak ratio | Flags |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in result["by_sku"]:
        flags = ", ".join(row["flags"]) if row["flags"] else "none"
        lines.append(
            f"| {row['sku']} | {row['product_name']} | {row['units_sold']} | {row['returned_units']} | "
            f"{_pct(row['units_return_rate_pct'])} | {_money(row['refunded_amount'])} | "
            f"{_money(row['recovered_total'])} | {_money(row['net_margin_leak'])} | "
            f"{_pct(row['leak_ratio_pct'])} | {flags} |"
        )
    lines.extend(
        [
            "",
            "## Return reasons",
            "",
            "| Reason | Returns | Returned units | Refunded | Recovered | Net margin leak |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in result["by_reason"]:
        lines.append(
            f"| {row['reason']} | {row['returns']} | {row['returned_units']} | "
            f"{_money(row['refunded_amount'])} | {_money(row['recovered_total'])} | {_money(row['net_margin_leak'])} |"
        )
    lines.extend(
        [
            "",
            "## Dispositions",
            "",
            "| Disposition | Returns | Returned units | Recovered | Net margin leak |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in result["by_disposition"]:
        lines.append(
            f"| {row['disposition']} | {row['returns']} | {row['returned_units']} | "
            f"{_money(row['recovered_total'])} | {_money(row['net_margin_leak'])} |"
        )
    lines.extend(
        [
            "",
            "## Formulas",
            "",
            "- Gross return cost = refund_amount + return_shipping",
            "- Recovered total = restocking_fee + resale_value",
            "- Net margin leak = gross return cost - recovered total",
            "- Units return rate = returned units / units sold",
            "- Leak ratio = net margin leak / gross revenue for the SKU",
            "- Recovery rate = recovered total / gross return cost",
            "",
        ]
    )
    return "\n".join(lines)


def sku_table(rows: List[Dict[str, object]]) -> str:
    body = []
    for row in rows:
        flags = ",".join(row["flags"]) if row["flags"] else "-"
        body.append(
            [
                row["sku"],
                row["product_name"][:28],
                str(row["returned_units"]),
                f"{row['units_return_rate_pct']:.2f}%",
                _money(row["refunded_amount"]),
                _money(row["net_margin_leak"]),
                flags,
            ]
        )
    return _table(
        ["SKU", "Product", "Ret", "Return%", "Refunded", "Net leak", "Flags"],
        body,
    )


def queue_table(rows: List[Dict[str, object]]) -> str:
    if not rows:
        return "No open returns or pending dispositions.\n"
    body = []
    for row in rows:
        body.append(
            [
                row["return_id"],
                row["sku"],
                str(row["days_open"]),
                _money(row["exposure"]),
                _money(row["priority"]),
                row["action"],
            ]
        )
    return _table(["Return", "SKU", "Days", "Exposure", "Priority", "Action"], body)


def rows_csv(rows: List[Dict[str, object]], columns: Sequence[str]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(columns), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        rendered = {}
        for key in columns:
            value = row.get(key)
            if value is None:
                rendered[key] = ""
            elif isinstance(value, list):
                rendered[key] = ";".join(str(item) for item in value)
            else:
                rendered[key] = value
        writer.writerow(rendered)
    return buffer.getvalue()
