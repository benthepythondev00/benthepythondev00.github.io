"""Human and machine output formats for marginop."""

from __future__ import annotations

import csv
import io
import json
from decimal import Decimal
from typing import Any, Dict, Iterable, List, Optional

from .core import format_money, format_pct

SKU_COLUMNS = [
    "sku",
    "product_title",
    "variant_title",
    "status",
    "price",
    "unit_cost",
    "quantity",
    "gross_margin_usd",
    "gross_margin_pct",
    "markup_pct",
    "retail_value_usd",
    "inventory_cost_usd",
    "margin_value_usd",
    "below_map",
    "map_price",
    "flag",
    "price_to_target_usd",
    "potential_margin_gain_usd",
    "action",
]


def _plain(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {key: _plain(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_plain(item) for item in value]
    return value


def json_text(payload: Dict[str, Any]) -> str:
    return json.dumps(_plain(payload), indent=2, sort_keys=True) + "\n"


def _cell(value: Any) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def audit_markdown(result: Dict[str, Any], symbol: str = "$") -> str:
    m = result["metrics"]
    lines: List[str] = []
    lines.append("# Shopify Plus margin and SKU audit")
    lines.append("")
    lines.append(
        f"Target gross margin: {format_pct(Decimal(str(m['target_margin_pct'])))} | "
        f"Low-stock threshold: {m['low_stock_threshold']} units"
    )
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("| --- | --- |")
    lines.append(f"| SKUs audited | {m['total_skus']} |")
    lines.append(f"| Active / draft / archived | {m['active_skus']} / {m['draft_skus']} / {m['archived_skus']} |")
    lines.append(f"| Units on hand | {m['total_units']:,} |")
    lines.append(f"| Retail value | {format_money(m['retail_value_usd'], symbol)} |")
    lines.append(f"| Inventory cost | {format_money(m['inventory_cost_usd'], symbol)} |")
    lines.append(f"| Gross margin value | {format_money(m['gross_margin_value_usd'], symbol)} |")
    lines.append(f"| Blended margin | {format_pct(m['blended_margin_pct'])} |")
    lines.append(f"| Negative margin SKUs | {m['negative_margin_skus']} |")
    lines.append(f"| Below target margin SKUs | {m['below_target_skus']} |")
    lines.append(f"| Below MAP SKUs | {m['below_map_skus']} |")
    lines.append(f"| Out of stock SKUs | {m['out_of_stock_skus']} |")
    lines.append(f"| Low stock SKUs | {m['low_stock_skus']} |")
    lines.append(f"| Zero price SKUs | {m['zero_price_skus']} |")
    lines.append(f"| Flagged SKUs | {m['flagged_skus']} |")
    lines.append(
        f"| Price rise to hit target on below-target SKUs | {format_money(m['potential_margin_gain_usd'], symbol)} |"
    )
    lines.append("")
    lines.append("## Flagged SKUs")
    lines.append("")
    flagged = result.get("flagged_skus", [])
    if not flagged:
        lines.append("No SKU crossed a margin, MAP or stock threshold.")
    else:
        lines.append("| SKU | Product / variant | Price | Cost | Margin | Margin % | Qty | Flag | Action |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for item in flagged:
            name = item["product_title"] + (f" / {item['variant_title']}" if item["variant_title"] else "")
            lines.append(
                "| "
                + " | ".join(
                    [
                        _cell(item["sku"]),
                        _cell(name),
                        format_money(item["price"], symbol),
                        format_money(item["unit_cost"], symbol),
                        format_money(item["gross_margin_usd"], symbol),
                        format_pct(item["gross_margin_pct"]),
                        str(item["quantity"]),
                        _cell(item["flag"]),
                        _cell(item["action"]),
                    ]
                )
                + " |"
            )
    lines.append("")
    lines.append("## Formulas")
    lines.append("")
    lines.append("- Gross margin per unit = price minus unit cost.")
    lines.append("- Gross margin % = gross margin divided by price, shown as n/a when price is 0.")
    lines.append("- Inventory cost = unit cost multiplied by quantity on hand.")
    lines.append("- Retail value = price multiplied by quantity on hand.")
    lines.append("- Target price = unit cost divided by (1 minus target margin %).")
    lines.append("- Below MAP is true when a map_price is present and price is lower.")
    lines.append("")
    return "\n".join(lines)


def skus_csv(items: Iterable[Dict[str, Any]]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=SKU_COLUMNS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for item in items:
        row = {}
        for column in SKU_COLUMNS:
            value = item.get(column)
            if isinstance(value, Decimal):
                if column.endswith("_pct"):
                    value = "" if value is None else f"{value:.1f}"
                else:
                    value = f"{value:.2f}"
            elif isinstance(value, bool):
                value = "yes" if value else "no"
            elif value is None:
                value = ""
            row[column] = value
        writer.writerow(row)
    return buffer.getvalue()


def skus_markdown(items: Iterable[Dict[str, Any]], symbol: str = "$") -> str:
    items = list(items)
    lines = [
        "| SKU | Product | Price | Cost | Margin | Margin % | Qty | Flag |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for item in items:
        name = item["product_title"] + (f" / {item['variant_title']}" if item["variant_title"] else "")
        lines.append(
            "| "
            + " | ".join(
                [
                    _cell(item["sku"]),
                    _cell(name),
                    format_money(item["price"], symbol),
                    format_money(item["unit_cost"], symbol),
                    format_money(item["gross_margin_usd"], symbol),
                    format_pct(item["gross_margin_pct"]),
                    str(item["quantity"]),
                    _cell(item["flag"]),
                ]
            )
            + " |"
        )
    return "\n".join(lines) + "\n"
