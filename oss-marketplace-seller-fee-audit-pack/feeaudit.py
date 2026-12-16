#!/usr/bin/env python3
"""Marketplace Seller Fee & Margin Audit Pack free starter: audit a settlement CSV.

Zero-dependency Python 3.9+ CLI and local read-only JSON API. Reads a seller
settlement export, validates every row, computes total marketplace fees, fee
rate, net revenue, net profit, net margin and per-unit profit, flags SKUs that
need an operator's attention, and writes an enriched CSV, a Markdown summary
or JSON.

The paid Marketplace Seller Fee & Margin Audit Pack adds the 800-row sample
dataset, an importable 3-node n8n workflow, a Notion workspace blueprint, an
ROI calculator and a setup playbook:
https://benthepythondev.gumroad.com/l/zsrqge
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

VERSION = "1.0.0"
SERVICE = "marketplace-fee-audit"
GUMROAD = "https://benthepythondev.gumroad.com/l/zsrqge"
REPO = "https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter"
DOCS = "https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter#readme"

REQUIRED_COLUMNS = (
    "sku_id",
    "marketplace",
    "product_name",
    "units",
    "gross_revenue",
    "marketplace_fees",
    "fulfillment_fees",
)
MONEY_COLUMNS = (
    "gross_revenue",
    "marketplace_fees",
    "fulfillment_fees",
    "other_fees",
    "cogs",
    "ad_spend",
    "shipping_cost",
    "returns_refunds",
)
DEFAULT_ZERO_COLUMNS = ("other_fees", "ad_spend", "shipping_cost", "returns_refunds")

FLAG_ORDER = (
    "negative_margin",
    "thin_margin",
    "high_fee_rate",
    "high_take_rate",
    "high_ad_rate",
    "high_return_rate",
    "missing_cogs",
)

SCORED_COLUMNS = list(REQUIRED_COLUMNS) + [
    "other_fees",
    "cogs",
    "ad_spend",
    "shipping_cost",
    "returns_refunds",
    "captured_at",
    "total_fees",
    "fee_rate_pct",
    "net_revenue",
    "total_cost",
    "net_profit",
    "net_margin_pct",
    "profit_per_unit",
    "take_rate_pct",
    "ad_rate_pct",
    "return_rate_pct",
    "verdict",
    "flags",
]

INPUT_SCHEMA = {
    "type": "object",
    "required": list(REQUIRED_COLUMNS),
    "properties": {
        "sku_id": {"type": "string", "description": "Unique seller SKU identifier. Duplicates are rejected."},
        "marketplace": {"type": "string", "description": "Sales channel, for example Amazon, eBay, Etsy, Walmart or TikTok Shop."},
        "product_name": {"type": "string", "description": "Human readable product name."},
        "units": {"type": "integer", "minimum": 1, "description": "Units sold in the settlement period."},
        "gross_revenue": {"type": "number", "exclusiveMinimum": 0, "description": "Gross product revenue in USD before fees and refunds."},
        "marketplace_fees": {"type": "number", "minimum": 0, "description": "Referral, commission and marketplace fees charged in USD."},
        "fulfillment_fees": {"type": "number", "minimum": 0, "description": "Fulfillment, pick and pack, or marketplace shipping fees in USD."},
        "other_fees": {"type": "number", "minimum": 0, "description": "Storage, subscription or other platform fees in USD. Optional, defaults to 0."},
        "cogs": {"type": "number", "minimum": 0, "description": "Cost of goods sold in USD. Optional; blank adds missing_cogs and leaves profit blank."},
        "ad_spend": {"type": "number", "minimum": 0, "description": "Advertising spend in USD. Optional, defaults to 0."},
        "shipping_cost": {"type": "number", "minimum": 0, "description": "Seller-funded outbound shipping in USD. Optional, defaults to 0."},
        "returns_refunds": {"type": "number", "minimum": 0, "description": "Refunds and return costs in USD. Optional, defaults to 0."},
        "captured_at": {"type": "string", "format": "date", "description": "Settlement period date (YYYY-MM-DD). Optional."},
    },
    "additionalProperties": True,
}

OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "Scored marketplace seller SKU row",
    "type": "object",
    "required": list(REQUIRED_COLUMNS) + [
        "total_fees",
        "fee_rate_pct",
        "net_revenue",
        "take_rate_pct",
        "verdict",
        "flags",
    ],
    "properties": {
        "sku_id": {"type": "string"},
        "marketplace": {"type": "string"},
        "product_name": {"type": "string"},
        "units": {"type": "integer"},
        "gross_revenue": {"type": "number"},
        "marketplace_fees": {"type": "number"},
        "fulfillment_fees": {"type": "number"},
        "other_fees": {"type": "number"},
        "cogs": {"type": ["number", "null"]},
        "ad_spend": {"type": "number"},
        "shipping_cost": {"type": "number"},
        "returns_refunds": {"type": "number"},
        "captured_at": {"type": ["string", "null"]},
        "total_fees": {"type": "number"},
        "fee_rate_pct": {"type": "number"},
        "net_revenue": {"type": "number"},
        "total_cost": {"type": ["number", "null"]},
        "net_profit": {"type": ["number", "null"]},
        "net_margin_pct": {"type": ["number", "null"]},
        "profit_per_unit": {"type": ["number", "null"]},
        "take_rate_pct": {"type": "number"},
        "ad_rate_pct": {"type": "number"},
        "return_rate_pct": {"type": "number"},
        "verdict": {"type": "string", "enum": ["loss", "thin", "healthy", "missing_cogs"]},
        "flags": {"type": "array", "items": {"type": "string"}},
    },
    "additionalProperties": True,
}


class ValidationError(ValueError):
    """Raised when the settlement CSV cannot be audited safely."""


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _pct(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def _json_number(value: Decimal | None):
    if value is None:
        return None
    if value == 0:
        return 0
    return float(value)


def _parse_decimal(raw: str | None, field: str, line: int, *, allow_blank: bool = False):
    text = (raw or "").strip()
    if text == "":
        if allow_blank:
            return None
        raise ValidationError(f"line {line}: {field} is required")
    cleaned = text.replace("$", "").replace(",", "").strip()
    if cleaned.startswith("(") and cleaned.endswith(")"):
        cleaned = "-" + cleaned[1:-1]
    try:
        value = Decimal(cleaned)
    except InvalidOperation:
        raise ValidationError(f"line {line}: {field} is not a valid number: {text!r}")
    if not value.is_finite():
        raise ValidationError(f"line {line}: {field} must be a finite number")
    return value


def _parse_units(raw: str | None, line: int) -> int:
    value = _parse_decimal(raw, "units", line)
    if value != value.to_integral_value():
        raise ValidationError(f"line {line}: units must be a whole number")
    units = int(value)
    if units < 1:
        raise ValidationError(f"line {line}: units must be at least 1")
    return units


def _validate_date(raw: str | None, line: int):
    text = (raw or "").strip()
    if text == "":
        return None
    try:
        date.fromisoformat(text)
    except ValueError:
        raise ValidationError(f"line {line}: captured_at must be YYYY-MM-DD")
    return text


def parse_rows(reader: csv.DictReader) -> list[dict]:
    if not reader.fieldnames:
        raise ValidationError("csv has no header row")
    fields = [name.strip() for name in reader.fieldnames]
    missing = [name for name in REQUIRED_COLUMNS if name not in fields]
    if missing:
        raise ValidationError("missing required columns: " + ", ".join(missing))
    rows = []
    seen = set()
    for raw in reader:
        line = reader.line_num
        row = {key.strip(): (raw.get(key) or "").strip() for key in raw if key is not None}
        sku_id = row.get("sku_id", "")
        if not sku_id:
            raise ValidationError(f"line {line}: sku_id is required")
        if sku_id in seen:
            raise ValidationError(f"line {line}: duplicate sku_id: {sku_id}")
        seen.add(sku_id)
        marketplace = row.get("marketplace", "")
        if not marketplace:
            raise ValidationError(f"line {line}: marketplace is required")
        product_name = row.get("product_name", "")
        if not product_name:
            raise ValidationError(f"line {line}: product_name is required")
        units = _parse_units(row.get("units"), line)
        gross = _parse_decimal(row.get("gross_revenue"), "gross_revenue", line)
        if gross <= 0:
            raise ValidationError(f"line {line}: gross_revenue must be greater than 0")
        fees = _parse_decimal(row.get("marketplace_fees"), "marketplace_fees", line)
        fulfillment = _parse_decimal(row.get("fulfillment_fees"), "fulfillment_fees", line)
        for name, value in (("marketplace_fees", fees), ("fulfillment_fees", fulfillment)):
            if value < 0:
                raise ValidationError(f"line {line}: {name} must be 0 or more")
        optional = {}
        for name in ("other_fees", "cogs", "ad_spend", "shipping_cost", "returns_refunds"):
            value = _parse_decimal(row.get(name), name, line, allow_blank=True)
            if value is not None and value < 0:
                raise ValidationError(f"line {line}: {name} must be 0 or more")
            if value is None and name in DEFAULT_ZERO_COLUMNS:
                value = Decimal("0")
            optional[name] = value
        rows.append({
            "sku_id": sku_id,
            "marketplace": marketplace,
            "product_name": product_name,
            "units": units,
            "gross_revenue": gross,
            "marketplace_fees": fees,
            "fulfillment_fees": fulfillment,
            "other_fees": optional["other_fees"],
            "cogs": optional["cogs"],
            "ad_spend": optional["ad_spend"],
            "shipping_cost": optional["shipping_cost"],
            "returns_refunds": optional["returns_refunds"],
            "captured_at": _validate_date(row.get("captured_at"), line),
            "raw": row,
        })
    if not rows:
        raise ValidationError("csv has no data rows")
    return rows


def score_rows(
    rows: list[dict],
    *,
    thin_margin: Decimal = Decimal("10.0"),
    fee_rate: Decimal = Decimal("15.0"),
    take_rate: Decimal = Decimal("20.0"),
    ad_rate: Decimal = Decimal("15.0"),
    return_rate: Decimal = Decimal("5.0"),
):
    scored = []
    by_marketplace: dict[str, list[dict]] = {}
    for r in rows:
        gross = r["gross_revenue"]
        total_fees = r["marketplace_fees"] + r["fulfillment_fees"] + r["other_fees"]
        fee_rate_value = total_fees / gross * Decimal(100)
        net_revenue = gross - total_fees - r["returns_refunds"]
        take_rate_value = (total_fees + r["returns_refunds"]) / gross * Decimal(100)
        ad_rate_value = r["ad_spend"] / gross * Decimal(100)
        return_rate_value = r["returns_refunds"] / gross * Decimal(100)
        if r["cogs"] is None:
            total_cost = None
            net_profit = None
            net_margin = None
            profit_per_unit = None
            verdict = "missing_cogs"
        else:
            total_cost = r["cogs"] + r["ad_spend"] + r["shipping_cost"]
            net_profit = net_revenue - total_cost
            net_margin = net_profit / gross * Decimal(100)
            profit_per_unit = net_profit / Decimal(r["units"])
            if net_profit < 0:
                verdict = "loss"
            elif net_margin < thin_margin:
                verdict = "thin"
            else:
                verdict = "healthy"
        flags = []
        if net_margin is not None:
            if net_profit < 0:
                flags.append("negative_margin")
            elif net_margin < thin_margin:
                flags.append("thin_margin")
        if fee_rate_value >= fee_rate:
            flags.append("high_fee_rate")
        if take_rate_value >= take_rate:
            flags.append("high_take_rate")
        if r["ad_spend"] > 0 and ad_rate_value >= ad_rate:
            flags.append("high_ad_rate")
        if r["returns_refunds"] > 0 and return_rate_value >= return_rate:
            flags.append("high_return_rate")
        if r["cogs"] is None:
            flags.append("missing_cogs")
        flags = [f for f in FLAG_ORDER if f in flags]
        csv_row = dict(r["raw"])
        csv_row.update({
            "sku_id": r["sku_id"],
            "marketplace": r["marketplace"],
            "product_name": r["product_name"],
            "units": str(r["units"]),
            "gross_revenue": str(_money(gross)),
            "marketplace_fees": str(_money(r["marketplace_fees"])),
            "fulfillment_fees": str(_money(r["fulfillment_fees"])),
            "other_fees": str(_money(r["other_fees"])),
            "cogs": "" if r["cogs"] is None else str(_money(r["cogs"])),
            "ad_spend": str(_money(r["ad_spend"])),
            "shipping_cost": str(_money(r["shipping_cost"])),
            "returns_refunds": str(_money(r["returns_refunds"])),
            "captured_at": r["captured_at"] or "",
            "total_fees": str(_money(total_fees)),
            "fee_rate_pct": str(_pct(fee_rate_value)),
            "net_revenue": str(_money(net_revenue)),
            "total_cost": "" if total_cost is None else str(_money(total_cost)),
            "net_profit": "" if net_profit is None else str(_money(net_profit)),
            "net_margin_pct": "" if net_margin is None else str(_pct(net_margin)),
            "profit_per_unit": "" if profit_per_unit is None else str(_money(profit_per_unit)),
            "take_rate_pct": str(_pct(take_rate_value)),
            "ad_rate_pct": str(_pct(ad_rate_value)),
            "return_rate_pct": str(_pct(return_rate_value)),
            "verdict": verdict,
            "flags": ",".join(flags),
        })
        json_row = {
            "sku_id": r["sku_id"],
            "marketplace": r["marketplace"],
            "product_name": r["product_name"],
            "units": r["units"],
            "gross_revenue": _json_number(_money(gross)),
            "marketplace_fees": _json_number(_money(r["marketplace_fees"])),
            "fulfillment_fees": _json_number(_money(r["fulfillment_fees"])),
            "other_fees": _json_number(_money(r["other_fees"])),
            "cogs": None if r["cogs"] is None else _json_number(_money(r["cogs"])),
            "ad_spend": _json_number(_money(r["ad_spend"])),
            "shipping_cost": _json_number(_money(r["shipping_cost"])),
            "returns_refunds": _json_number(_money(r["returns_refunds"])),
            "captured_at": r["captured_at"],
            "total_fees": _json_number(_money(total_fees)),
            "fee_rate_pct": _json_number(_pct(fee_rate_value)),
            "net_revenue": _json_number(_money(net_revenue)),
            "total_cost": None if total_cost is None else _json_number(_money(total_cost)),
            "net_profit": None if net_profit is None else _json_number(_money(net_profit)),
            "net_margin_pct": None if net_margin is None else _json_number(_pct(net_margin)),
            "profit_per_unit": None if profit_per_unit is None else _json_number(_money(profit_per_unit)),
            "take_rate_pct": _json_number(_pct(take_rate_value)),
            "ad_rate_pct": _json_number(_pct(ad_rate_value)),
            "return_rate_pct": _json_number(_pct(return_rate_value)),
            "verdict": verdict,
            "flags": flags,
        }
        entry = {"csv": csv_row, "json": json_row}
        scored.append(entry)
        by_marketplace.setdefault(r["marketplace"], []).append(json_row)

    flag_counts = {flag: 0 for flag in FLAG_ORDER}
    for s in scored:
        for flag in s["json"]["flags"]:
            flag_counts[flag] += 1
    flag_counts = {k: v for k, v in flag_counts.items() if v}

    gross_total = sum((r["gross_revenue"] for r in rows), Decimal(0))
    fees_total = sum((r["marketplace_fees"] + r["fulfillment_fees"] + r["other_fees"] for r in rows), Decimal(0))
    net_revenue_total = sum(
        (r["gross_revenue"] - (r["marketplace_fees"] + r["fulfillment_fees"] + r["other_fees"]) - r["returns_refunds"] for r in rows),
        Decimal(0),
    )
    profit_rows = [s["json"] for s in scored if s["json"]["net_profit"] is not None]
    profit_gross = sum((Decimal(str(s["gross_revenue"])) for s in profit_rows), Decimal(0))
    net_profit_total = sum((Decimal(str(s["net_profit"])) for s in profit_rows), Decimal(0))
    blended_fee_rate = fees_total / gross_total * Decimal(100) if gross_total else Decimal(0)
    blended_margin = net_profit_total / profit_gross * Decimal(100) if profit_gross else None

    markets = []
    for marketplace in sorted(by_marketplace):
        mrows = by_marketplace[marketplace]
        mgross = sum((Decimal(str(s["gross_revenue"])) for s in mrows), Decimal(0))
        mfees = sum((Decimal(str(s["total_fees"])) for s in mrows), Decimal(0))
        scored_m = [s for s in mrows if s["net_profit"] is not None]
        mprofit_gross = sum((Decimal(str(s["gross_revenue"])) for s in scored_m), Decimal(0))
        mprofit = sum((Decimal(str(s["net_profit"])) for s in scored_m), Decimal(0))
        markets.append({
            "marketplace": marketplace,
            "skus": len(mrows),
            "gross_revenue": float(_money(mgross)),
            "total_fees": float(_money(mfees)),
            "fee_rate_pct": float(_pct(mfees / mgross * Decimal(100))) if mgross else None,
            "net_profit": float(_money(mprofit)) if scored_m else None,
            "net_margin_pct": float(_pct(mprofit / mprofit_gross * Decimal(100))) if mprofit_gross else None,
            "loss_skus": sum(1 for s in scored_m if Decimal(str(s["net_profit"])) < 0),
        })

    worst = sorted(
        profit_rows,
        key=lambda s: (Decimal(str(s["net_margin_pct"])), s["sku_id"]),
    )[:5]
    best = sorted(
        profit_rows,
        key=lambda s: (-Decimal(str(s["net_margin_pct"])), s["sku_id"]),
    )[:5]
    summary = {
        "skus_scored": len(scored),
        "marketplaces_covered": len(by_marketplace),
        "total_gross_revenue": float(_money(gross_total)),
        "total_fees": float(_money(fees_total)),
        "blended_fee_rate_pct": float(_pct(blended_fee_rate)),
        "total_net_revenue": float(_money(net_revenue_total)),
        "profit_rows_scored": len(profit_rows),
        "rows_missing_cogs": len(scored) - len(profit_rows),
        "total_net_profit": float(_money(net_profit_total)),
        "blended_net_margin_pct": None if blended_margin is None else float(_pct(blended_margin)),
        "flag_counts": flag_counts,
        "marketplace_summary": markets,
        "worst_margin_skus": [
            {
                "sku_id": s["sku_id"],
                "marketplace": s["marketplace"],
                "product_name": s["product_name"],
                "net_profit": s["net_profit"],
                "net_margin_pct": s["net_margin_pct"],
                "verdict": s["verdict"],
            }
            for s in worst
        ],
        "best_margin_skus": [
            {
                "sku_id": s["sku_id"],
                "marketplace": s["marketplace"],
                "product_name": s["product_name"],
                "net_profit": s["net_profit"],
                "net_margin_pct": s["net_margin_pct"],
                "verdict": s["verdict"],
            }
            for s in best
        ],
    }
    return scored, summary


def _fmt_money(value) -> str:
    return ("-$" if value < 0 else "$") + f"{abs(value):,.2f}"


def render_markdown(summary: dict) -> str:
    lines = [
        "# Marketplace seller fee and margin audit summary",
        "",
        f"- SKUs audited: {summary['skus_scored']}",
        f"- Marketplaces covered: {summary['marketplaces_covered']}",
        f"- Gross revenue: {_fmt_money(summary['total_gross_revenue'])}",
        f"- Total marketplace and fulfillment fees: {_fmt_money(summary['total_fees'])}",
        f"- Blended fee rate: {summary['blended_fee_rate_pct']:.1f}%",
        f"- Net revenue after fees and refunds: {_fmt_money(summary['total_net_revenue'])}",
        f"- Net profit (rows with COGS): {_fmt_money(summary['total_net_profit'])}",
    ]
    if summary["blended_net_margin_pct"] is None:
        lines.append("- Blended net margin: n/a")
    else:
        lines.append(f"- Blended net margin: {summary['blended_net_margin_pct']:.1f}%")
    lines.append(f"- Rows missing COGS: {summary['rows_missing_cogs']}")
    lines += ["", "## Flags", ""]
    if summary["flag_counts"]:
        for flag, count in summary["flag_counts"].items():
            lines.append(f"- {flag}: {count}")
    else:
        lines.append("- None at the current thresholds.")
    lines += [
        "",
        "## Marketplaces",
        "",
        "| Marketplace | SKUs | Gross revenue | Fees | Fee rate | Net profit | Net margin | Loss SKUs |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for m in summary["marketplace_summary"]:
        margin = "n/a" if m["net_margin_pct"] is None else f"{m['net_margin_pct']:.1f}%"
        profit = "n/a" if m["net_profit"] is None else _fmt_money(m["net_profit"])
        lines.append(
            f"| {m['marketplace']} | {m['skus']} | {_fmt_money(m['gross_revenue'])} | "
            f"{_fmt_money(m['total_fees'])} | {m['fee_rate_pct']:.1f}% | {profit} | {margin} | {m['loss_skus']} |"
        )
    if summary["worst_margin_skus"]:
        lines += ["", "## Lowest margin SKUs", ""]
        for s in summary["worst_margin_skus"]:
            lines.append(
                f"- {s['sku_id']} ({s['product_name']}, {s['marketplace']}): "
                f"{_fmt_money(s['net_profit'])} profit, {s['net_margin_pct']:.1f}% margin, {s['verdict']}"
            )
    if summary["best_margin_skus"]:
        lines += ["", "## Highest margin SKUs", ""]
        for s in summary["best_margin_skus"]:
            lines.append(
                f"- {s['sku_id']} ({s['product_name']}, {s['marketplace']}): "
                f"{_fmt_money(s['net_profit'])} profit, {s['net_margin_pct']:.1f}% margin, {s['verdict']}"
            )
    lines += ["", "Rows are scored from the CSV you supplied. Sample rows are fictional."]
    return "\n".join(lines) + "\n"


def load_csv(path: str | Path, **opts):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        rows = parse_rows(reader)
    return score_rows(rows, **opts)


def write_csv(path: str | Path, scored: list[dict]) -> None:
    p = Path(path)
    if p.parent and str(p.parent) not in ("", "."):
        p.parent.mkdir(parents=True, exist_ok=True)
    columns = list(SCORED_COLUMNS)
    extras = []
    for s in scored:
        for key in s["csv"]:
            if key not in columns and key not in extras:
                extras.append(key)
    columns += extras
    with open(p, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for s in scored:
            writer.writerow(s["csv"])


def write_text(path: str | Path, text: str) -> None:
    p = Path(path)
    if p.parent and str(p.parent) not in ("", "."):
        p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def build_json(scored: list[dict], summary: dict) -> dict:
    return {"summary": summary, "count": len(scored), "skus": [s["json"] for s in scored]}


def make_handler(scored: list[dict], summary: dict):
    class Handler(BaseHTTPRequestHandler):
        server_version = SERVICE + "/" + VERSION

        def log_message(self, fmt, *args):
            return

        def _send(self, status: int, payload: dict) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):  # noqa: N802
            path = urlparse(self.path).path.rstrip("/") or "/"
            if path == "/health":
                return self._send(200, {"status": "ok", "service": SERVICE, "version": VERSION})
            if path == "/schema":
                return self._send(200, {"input_schema": INPUT_SCHEMA, "output_schema": OUTPUT_SCHEMA})
            if path == "/summary":
                return self._send(200, summary)
            if path == "/skus":
                return self._send(200, {"count": len(scored), "skus": [s["json"] for s in scored]})
            if path.startswith("/skus/"):
                sku_id = unquote(path[len("/skus/"):])
                for s in scored:
                    if s["json"]["sku_id"] == sku_id:
                        return self._send(200, s["json"])
                return self._send(404, {"error": "not_found", "sku_id": sku_id})
            return self._send(404, {"error": "not_found", "path": path})

    return Handler


def serve_csv(path: str | Path, host: str = "127.0.0.1", port: int = 8766, **opts):
    scored, summary = load_csv(path, **opts)
    server = ThreadingHTTPServer((host, port), make_handler(scored, summary))
    print(f"Serving {len(scored)} SKUs on http://{host}:{port} (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def _opts(args) -> dict:
    return {
        "thin_margin": Decimal(str(args.thin_margin)),
        "fee_rate": Decimal(str(args.fee_rate)),
        "take_rate": Decimal(str(args.take_rate)),
        "ad_rate": Decimal(str(args.ad_rate)),
        "return_rate": Decimal(str(args.return_rate)),
    }


def _threshold_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--thin-margin", default="10.0", help="Net margin percent below which a row gets thin_margin (default 10.0)")
    parser.add_argument("--fee-rate", default="15.0", help="Total fee rate percent at or above which a row gets high_fee_rate (default 15.0)")
    parser.add_argument("--take-rate", default="20.0", help="Fees plus refunds percent at or above which a row gets high_take_rate (default 20.0)")
    parser.add_argument("--ad-rate", default="15.0", help="Ad spend percent at or above which a row gets high_ad_rate (default 15.0)")
    parser.add_argument("--return-rate", default="5.0", help="Refunds percent at or above which a row gets high_return_rate (default 5.0)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="feeaudit.py",
        description="Audit a marketplace seller settlement CSV: fees, fee rate, net revenue, net profit, net margin and flags. Run 'feeaudit.py serve <csv>' for the local HTTP API.",
    )
    parser.add_argument("csv_path", nargs="?", help="Marketplace settlement CSV to audit")
    parser.add_argument("--csv", dest="csv_out", help="Write the enriched SKU table")
    parser.add_argument("--md", dest="md_out", help="Write the Markdown summary")
    parser.add_argument("--json", dest="json_out", help="Write scored SKUs and summary as JSON")
    _threshold_args(parser)
    parser.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary")
    return parser


def build_serve_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="feeaudit.py serve", description="Serve scored marketplace SKUs from a local read-only HTTP API.")
    parser.add_argument("csv_path", help="Marketplace settlement CSV to serve")
    parser.add_argument("--port", type=int, default=8766, help="Port (default 8766)")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default 127.0.0.1)")
    _threshold_args(parser)
    return parser


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "serve":
        args = build_serve_parser().parse_args(argv[1:])
        try:
            serve_csv(args.csv_path, host=args.host, port=args.port, **_opts(args))
        except ValidationError as exc:
            print(f"Invalid CSV: {exc}", file=sys.stderr)
            return 2
        except OSError as exc:
            print(f"Cannot serve: {exc}", file=sys.stderr)
            return 1
        return 0
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.csv_path:
        parser.print_help(sys.stderr)
        return 2
    try:
        scored, summary = load_csv(args.csv_path, **_opts(args))
    except ValidationError as exc:
        print(f"Invalid CSV: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"Cannot read CSV: {exc}", file=sys.stderr)
        return 2
    if args.csv_out:
        write_csv(args.csv_out, scored)
    if args.json_out:
        write_text(args.json_out, json.dumps(build_json(scored, summary), indent=2) + "\n")
    md = render_markdown(summary)
    if args.md_out:
        write_text(args.md_out, md)
    if not args.quiet:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
