#!/usr/bin/env python3
"""SaaS onboarding and billing review CLI and local read-only JSON API.

Reads first-invoices-paid and billing observations (CSV or JSON), validates
every row, groups readings by id and unit, compares consecutive readings and
flags changes at or above a threshold in either direction. A second command
reconciles onboarding invoices by stage and separates open invoice-check totals
by currency. A third resolves a 2-column time budget workbook. Zero
dependencies, Python 3.9+.
"""
from __future__ import annotations

import argparse
import ast
import csv
import io
import json
import math
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import parse_qs, unquote, urlparse

VERSION = "1.0.0"
TOOL_NAME = "billingops"
PRODUCT_NAME = "SaaS Onboarding & Billing Ops Pack"
PRODUCT_TITLE = "SaaS onboarding and billing review for n8n (manual kit)"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/iaftw"
REPO_URL = "https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack"
ATTRIBUTION_URL = (
    PRODUCT_URL
    + "?utm_source=cli_report&utm_medium=oss_starter&utm_campaign=oss-saas-onboarding-billing-ops-pack"
)
DEFAULT_PACK_PRICE_USD = Decimal("89")

REQUIRED_COLUMNS = ("id", "metric_value", "captured_at")
ALIASES: Dict[str, Tuple[str, ...]] = {
    "id": (
        "id",
        "series_id",
        "record_id",
        "cohort_id",
        "channel_id",
        "entity_id",
        "invoice_id",
    ),
    "entity_name": (
        "entity_name",
        "name",
        "label",
        "title",
        "entity",
        "cohort_name",
        "account_name",
    ),
    "metric_value": (
        "metric_value",
        "value",
        "metric",
        "invoices",
        "first_invoices_paid",
        "paid_invoices",
        "count",
        "amount",
    ),
    "unit": ("unit", "metric_unit", "measure"),
    "currency": ("currency", "curr", "currency_code"),
    "captured_at": (
        "captured_at",
        "timestamp",
        "captured",
        "date",
        "time",
        "snapshot_date",
        "snapshot_at",
        "recorded_at",
        "billed_at",
    ),
}
FLAG_COLUMNS = (
    "id",
    "entity_name",
    "metric_value",
    "unit",
    "captured_at",
    "previous",
    "change_percent",
)

RECONCILE_REQUIRED_COLUMNS = ("id", "account", "amount", "currency", "stage")
RECONCILE_ALIASES: Dict[str, Tuple[str, ...]] = {
    "id": ("id", "invoice_id", "onboarding_id", "record_id"),
    "account": ("account", "account_name", "customer", "company", "entity_name"),
    "amount": ("amount", "invoice_amount", "metric_value", "total", "value"),
    "currency": ("currency", "curr", "currency_code"),
    "stage": ("stage", "billing_stage", "status", "onboarding_stage"),
    "expected_review": ("expected_review", "expected_amount", "expected"),
}
STAGE_CANONICAL: Dict[str, str] = {
    "reconciled": "Reconciled",
    "provisioning": "Provisioning",
    "invoice check": "Invoice Check",
    "invoice_check": "Invoice Check",
    "invoice-check": "Invoice Check",
}
STAGE_ORDER = ("Invoice Check", "Provisioning", "Reconciled")
RECONCILE_FLAG_ORDER = (
    "invoice_check",
    "provisioning_open",
    "duplicate_account",
    "expected_mismatch",
)
CELL_REF = re.compile(r"\$?([A-Z]+)\$?(\d+)")
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")


class InputError(Exception):
    """Raised when input data or a workbook cannot be processed without guessing."""


def attribution() -> Dict[str, Any]:
    return {
        "product": PRODUCT_TITLE,
        "pack": PRODUCT_NAME,
        "price_usd": "89.00",
        "starter_repo": REPO_URL,
        "paid_pack_url": ATTRIBUTION_URL,
    }


def normalize_header(name: Any) -> str:
    text = "" if name is None else str(name)
    text = text.strip().lstrip("\ufeff").lower()
    text = re.sub(r"[\s\-/]+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text.strip("_")


def canonical_for_header(
    name: Any, aliases: Optional[Dict[str, Tuple[str, ...]]] = None
) -> Optional[str]:
    norm = normalize_header(name)
    mapping = aliases if aliases is not None else ALIASES
    for canonical, candidates in mapping.items():
        if norm in candidates:
            return canonical
    return None


def parse_decimal(raw: Any, field: str, line_no: int, *, allow_zero: bool = False) -> Decimal:
    text = "" if raw is None else str(raw).strip()
    if not text:
        raise InputError(f"Line {line_no}: missing {field}")
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise InputError(f"Line {line_no}: invalid {field} {text!r}") from exc
    if not value.is_finite():
        raise InputError(f"Line {line_no}: non-finite {field} {text!r}")
    if allow_zero:
        if value < 0:
            raise InputError(f"Line {line_no}: {field} must be >= 0 (got {text!r})")
    else:
        if value <= 0:
            raise InputError(f"Line {line_no}: {field} must be > 0 (got {text!r})")
    return value


def format_decimal(value: Decimal, *, places: Optional[int] = None) -> str:
    if places is not None:
        quant = Decimal("1") if places == 0 else Decimal("1." + "0" * places)
        q = value.quantize(quant, rounding=ROUND_HALF_UP)
        if q == 0:
            q = Decimal("0").quantize(quant)
        return format(q, "f")
    normalized = value.normalize()
    text = format(normalized, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in ("-0", ""):
        return "0"
    return text


def format_pct(value: Decimal) -> str:
    q = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if q == 0:
        return "0.00%"
    sign = "+" if q > 0 else ""
    return f"{sign}{q:.2f}%"


def parse_timestamp(raw: Any, line_no: int) -> Tuple[datetime, str]:
    text = "" if raw is None else str(raw).strip()
    if not text:
        raise InputError(f"Line {line_no}: missing captured_at")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise InputError(
            f"Line {line_no}: captured_at must include timezone (ISO 8601 UTC, got {text!r})"
        )
    iso_text = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
    try:
        dt = datetime.fromisoformat(iso_text)
    except ValueError as exc:
        raise InputError(f"Line {line_no}: invalid captured_at {text!r}") from exc
    if dt.tzinfo is None:
        raise InputError(
            f"Line {line_no}: captured_at must include timezone (naive timestamp {text!r})"
        )
    dt_utc = dt.astimezone(timezone.utc)
    if dt_utc.microsecond:
        canonical = dt_utc.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    else:
        canonical = dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    return dt_utc, canonical


def read_raw_rows(source: str) -> Tuple[List[Dict[str, Any]], List[int]]:
    if source == "-":
        raw_text = sys.stdin.read()
        is_json = raw_text.lstrip().startswith(("[", "{"))
    else:
        path = Path(source)
        if not path.is_file():
            raise InputError(f"Input file not found: {source}")
        raw_text = path.read_text(encoding="utf-8")
        is_json = path.suffix.lower() == ".json" or raw_text.lstrip().startswith(("[", "{"))

    if not raw_text.strip():
        raise InputError("Input is empty")

    if is_json:
        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise InputError(f"Invalid JSON input: {exc}") from exc
        if isinstance(payload, dict):
            for key in ("observations", "rows", "records", "invoices", "items", "data"):
                if isinstance(payload.get(key), list):
                    payload = payload[key]
                    break
        if not isinstance(payload, list):
            raise InputError("JSON input must be an array of objects or wrap one in rows/observations/items/data")
        rows: List[Dict[str, Any]] = []
        lines: List[int] = []
        for idx, item in enumerate(payload, start=1):
            if not isinstance(item, dict):
                raise InputError(f"Record {idx}: expected JSON object")
            rows.append(item)
            lines.append(idx)
        return rows, lines

    reader = csv.DictReader(io.StringIO(raw_text))
    if not reader.fieldnames:
        raise InputError("CSV input has no header row")
    rows = []
    lines = []
    for line_no, row in enumerate(reader, start=2):
        if None in row and row[None]:
            raise InputError(f"Line {line_no}: extra columns found beyond header")
        if all((v is None or str(v).strip() == "") for v in row.values()):
            continue
        rows.append(row)
        lines.append(line_no)
    return rows, lines


def load_observations(source: str) -> Tuple[List[Dict[str, Any]], int]:
    raw_rows, line_nos = read_raw_rows(source)
    if not raw_rows:
        raise InputError("No observation rows found")

    first_keys = list(raw_rows[0].keys())
    header_map: Dict[str, str] = {}
    for key in first_keys:
        canon = canonical_for_header(key, ALIASES)
        if canon and canon not in header_map:
            header_map[canon] = key

    missing = [col for col in REQUIRED_COLUMNS if col not in header_map]
    if missing:
        raise InputError(f"Missing required column(s): {', '.join(missing)}")
    if "unit" not in header_map and "currency" not in header_map:
        raise InputError("Missing required unit or currency column")

    seen: Dict[Tuple[str, str, str], Tuple[Decimal, int]] = {}
    observations: List[Dict[str, Any]] = []
    duplicates_skipped = 0

    for row, line_no in zip(raw_rows, line_nos):
        mapped: Dict[str, Any] = {}
        for key, value in row.items():
            canon = canonical_for_header(key, ALIASES)
            if canon and canon not in mapped:
                mapped[canon] = value

        series_id = str(mapped.get("id") or "").strip()
        if not series_id:
            raise InputError(f"Line {line_no}: missing id")

        entity_name = str(mapped.get("entity_name") or "").strip() or series_id
        metric_value = parse_decimal(mapped.get("metric_value"), "metric_value", line_no, allow_zero=False)

        raw_unit = str(mapped.get("unit") or "").strip()
        raw_currency = str(mapped.get("currency") or "").strip()
        if raw_unit:
            unit = raw_unit
        elif raw_currency:
            unit = raw_currency.upper()
            if not CURRENCY_RE.fullmatch(unit):
                raise InputError(f"Line {line_no}: invalid currency {raw_currency!r} (expected 3-letter code)")
        else:
            raise InputError(f"Line {line_no}: missing unit or currency")

        dt_utc, captured_at = parse_timestamp(mapped.get("captured_at"), line_no)
        dedupe_key = (series_id, unit, captured_at)
        if dedupe_key in seen:
            prev_val, prev_line = seen[dedupe_key]
            if prev_val == metric_value:
                duplicates_skipped += 1
                continue
            raise InputError(
                f"Line {line_no}: conflicting metric_value for ({series_id}, {unit}, {captured_at}): "
                f"{format_decimal(metric_value)} vs line {prev_line} value {format_decimal(prev_val)}"
            )
        seen[dedupe_key] = (metric_value, line_no)
        observations.append(
            {
                "id": series_id,
                "entity_name": entity_name,
                "metric_value": metric_value,
                "metric_value_str": format_decimal(metric_value),
                "unit": unit,
                "captured_at": captured_at,
                "_dt": dt_utc,
                "_line": line_no,
            }
        )

    observations.sort(key=lambda item: (item["id"], item["unit"], item["_dt"]))
    return observations, duplicates_skipped


def review_observations(
    observations: Sequence[Dict[str, Any]],
    *,
    threshold: Decimal = Decimal("10"),
    duplicates_skipped: int = 0,
) -> Dict[str, Any]:
    if threshold <= 0 or not threshold.is_finite():
        raise InputError("threshold must be a positive finite number")

    grouped: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for obs in observations:
        grouped.setdefault((obs["id"], obs["unit"]), []).append(obs)

    series_list: List[Dict[str, Any]] = []
    all_comparisons: List[Dict[str, Any]] = []
    material_flags: List[Dict[str, Any]] = []

    for (series_id, unit), items in sorted(grouped.items()):
        items_sorted = sorted(items, key=lambda x: x["_dt"])
        series_flags = 0
        for prev, curr in zip(items_sorted, items_sorted[1:]):
            prev_val: Decimal = prev["metric_value"]
            curr_val: Decimal = curr["metric_value"]
            pct = ((curr_val - prev_val) / prev_val * Decimal("100")).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            if pct > 0:
                direction = "increase"
            elif pct < 0:
                direction = "decrease"
            else:
                direction = "flat"
            is_material = abs(pct) >= threshold
            record = {
                "id": series_id,
                "entity_name": curr["entity_name"],
                "metric_value": format_decimal(curr_val),
                "unit": unit,
                "captured_at": curr["captured_at"],
                "previous": format_decimal(prev_val),
                "previous_captured_at": prev["captured_at"],
                "change_percent": format_decimal(pct),
                "change_percent_num": float(pct),
                "direction": direction,
                "material": is_material,
            }
            all_comparisons.append(record)
            if is_material:
                series_flags += 1
                material_flags.append(record)

        series_list.append(
            {
                "id": series_id,
                "entity_name": items_sorted[-1]["entity_name"],
                "unit": unit,
                "observations": len(items_sorted),
                "comparisons": max(len(items_sorted) - 1, 0),
                "material_changes": series_flags,
                "first_captured_at": items_sorted[0]["captured_at"],
                "latest_captured_at": items_sorted[-1]["captured_at"],
                "first_value": format_decimal(items_sorted[0]["metric_value"]),
                "latest_value": format_decimal(items_sorted[-1]["metric_value"]),
            }
        )

    increases = [c for c in material_flags if c["direction"] == "increase"]
    decreases = [c for c in material_flags if c["direction"] == "decrease"]
    top_inc = max(increases, key=lambda c: Decimal(c["change_percent"]), default=None)
    top_dec = min(decreases, key=lambda c: Decimal(c["change_percent"]), default=None)

    public_obs = [
        {
            "id": o["id"],
            "entity_name": o["entity_name"],
            "metric_value": o["metric_value_str"],
            "unit": o["unit"],
            "captured_at": o["captured_at"],
        }
        for o in observations
    ]

    summary = {
        "threshold_percent": format_decimal(threshold),
        "observations": len(observations),
        "series": len(series_list),
        "comparisons": len(all_comparisons),
        "material_changes": len(material_flags),
        "within_threshold": len(all_comparisons) - len(material_flags),
        "duplicates_skipped": duplicates_skipped,
        "increases": len(increases),
        "decreases": len(decreases),
        "top_increase": (
            f"{top_inc['id']} {format_pct(Decimal(top_inc['change_percent']))}"
            if top_inc
            else None
        ),
        "top_decrease": (
            f"{top_dec['id']} {format_pct(Decimal(top_dec['change_percent']))}"
            if top_dec
            else None
        ),
    }

    return {
        "generated_by": f"{TOOL_NAME} {VERSION}",
        "summary": summary,
        "series": series_list,
        "flags": material_flags,
        "comparisons": all_comparisons,
        "observations": public_obs,
        "attribution": attribution(),
    }


def render_review_markdown(report: Dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# SaaS Onboarding & Billing Change Review",
        "",
        f"- Threshold: {s['threshold_percent']}%",
        f"- Observations: {s['observations']}",
        f"- Series: {s['series']}",
        f"- Comparisons: {s['comparisons']}",
        f"- Material changes: {s['material_changes']}",
        f"- Within threshold: {s['within_threshold']}",
        f"- Duplicate observations skipped: {s['duplicates_skipped']}",
        f"- Increases: {s['increases']}, decreases: {s['decreases']}",
    ]
    if s["top_increase"]:
        lines.append(f"- Top increase: {s['top_increase']}")
    if s["top_decrease"]:
        lines.append(f"- Top decrease: {s['top_decrease']}")
    lines.append("")
    if report["flags"]:
        lines.extend(
            [
                "| ID | Entity | Unit | Captured at | Previous | Metric value | Change % |",
                "| --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for row in report["flags"]:
            pct_str = format_pct(Decimal(row["change_percent"]))
            lines.append(
                f"| {row['id']} | {row['entity_name']} | {row['unit']} | "
                f"{row['captured_at']} | {row['previous']} | {row['metric_value']} | {pct_str} |"
            )
    else:
        lines.append("No material changes at or above threshold.")
    lines.append("")
    return "\n".join(lines)


def write_flags_csv(path: Path, flags: Sequence[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(FLAG_COLUMNS), lineterminator="\n")
        writer.writeheader()
        for row in flags:
            writer.writerow({col: row[col] for col in FLAG_COLUMNS})


def load_reconcile_rows(source: str) -> List[Dict[str, Any]]:
    raw_rows, line_nos = read_raw_rows(source)
    if not raw_rows:
        raise InputError("No onboarding invoice rows found")

    first_keys = list(raw_rows[0].keys())
    header_map: Dict[str, str] = {}
    for key in first_keys:
        canon = canonical_for_header(key, RECONCILE_ALIASES)
        if canon and canon not in header_map:
            header_map[canon] = key

    missing = [col for col in RECONCILE_REQUIRED_COLUMNS if col not in header_map]
    if missing:
        raise InputError(f"Missing required column(s): {', '.join(missing)}")

    seen_ids: Dict[str, int] = {}
    rows: List[Dict[str, Any]] = []
    for row, line_no in zip(raw_rows, line_nos):
        mapped: Dict[str, Any] = {}
        for key, value in row.items():
            canon = canonical_for_header(key, RECONCILE_ALIASES)
            if canon and canon not in mapped:
                mapped[canon] = value

        inv_id = str(mapped.get("id") or "").strip()
        if not inv_id:
            raise InputError(f"Line {line_no}: missing id")
        if inv_id in seen_ids:
            raise InputError(f"Line {line_no}: duplicate id {inv_id!r} (first seen on line {seen_ids[inv_id]})")
        seen_ids[inv_id] = line_no

        account = str(mapped.get("account") or "").strip()
        if not account:
            raise InputError(f"Line {line_no}: missing account")

        amount = parse_decimal(mapped.get("amount"), "amount", line_no, allow_zero=False)
        currency = str(mapped.get("currency") or "").strip().upper()
        if not CURRENCY_RE.fullmatch(currency):
            raise InputError(f"Line {line_no}: invalid currency {currency!r} (expected 3-letter code)")

        raw_stage = str(mapped.get("stage") or "").strip()
        stage = STAGE_CANONICAL.get(raw_stage.lower())
        if not stage:
            raise InputError(
                f"Line {line_no}: unknown stage {raw_stage!r} (expected Reconciled, Provisioning or Invoice Check)"
            )

        expected_raw = mapped.get("expected_review")
        expected_review: Optional[Decimal] = None
        if expected_raw is not None and str(expected_raw).strip() != "":
            expected_review = parse_decimal(expected_raw, "expected_review", line_no, allow_zero=True)

        rows.append(
            {
                "id": inv_id,
                "account": account,
                "amount": amount,
                "currency": currency,
                "stage": stage,
                "expected_review": expected_review,
            }
        )
    return rows


def reconcile_invoices(rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    account_counts: Dict[str, int] = {}
    for row in rows:
        key = row["account"].lower()
        account_counts[key] = account_counts.get(key, 0) + 1

    stage_counts: Dict[str, int] = {stage: 0 for stage in STAGE_ORDER}
    flag_counts: Dict[str, int] = {flag: 0 for flag in RECONCILE_FLAG_ORDER}
    review_totals_by_currency: Dict[str, Decimal] = {}
    provisioning_totals_by_currency: Dict[str, Decimal] = {}
    reconciled_totals_by_currency: Dict[str, Decimal] = {}

    results: List[Dict[str, Any]] = []
    mismatches = 0

    for row in rows:
        stage = row["stage"]
        amount: Decimal = row["amount"]
        currency = row["currency"]
        stage_counts[stage] += 1

        needs_review = stage == "Invoice Check"
        review_amount = amount if needs_review else Decimal("0")

        if stage == "Invoice Check":
            review_totals_by_currency[currency] = (
                review_totals_by_currency.get(currency, Decimal("0")) + amount
            )
        elif stage == "Provisioning":
            provisioning_totals_by_currency[currency] = (
                provisioning_totals_by_currency.get(currency, Decimal("0")) + amount
            )
        else:
            reconciled_totals_by_currency[currency] = (
                reconciled_totals_by_currency.get(currency, Decimal("0")) + amount
            )

        flags: List[str] = []
        if needs_review:
            flags.append("invoice_check")
        if stage == "Provisioning":
            flags.append("provisioning_open")
        if account_counts[row["account"].lower()] > 1:
            flags.append("duplicate_account")
        if row["expected_review"] is not None and row["expected_review"] != review_amount:
            flags.append("expected_mismatch")
            mismatches += 1
        for flag in flags:
            flag_counts[flag] += 1

        results.append(
            {
                "id": row["id"],
                "account": row["account"],
                "amount": format_decimal(amount),
                "currency": currency,
                "stage": stage,
                "review_amount": format_decimal(review_amount),
                "needs_review": needs_review,
                "expected_review": (
                    format_decimal(row["expected_review"])
                    if row["expected_review"] is not None
                    else ""
                ),
                "flags": ",".join(flags),
            }
        )

    def _fmt_totals(totals: Dict[str, Decimal]) -> Dict[str, str]:
        return {curr: format_decimal(val) for curr, val in sorted(totals.items())}

    summary = {
        "records": len(results),
        "invoice_check_count": stage_counts["Invoice Check"],
        "provisioning_count": stage_counts["Provisioning"],
        "reconciled_count": stage_counts["Reconciled"],
        "expected_mismatches": mismatches,
        "review_totals_by_currency": _fmt_totals(review_totals_by_currency),
        "provisioning_totals_by_currency": _fmt_totals(provisioning_totals_by_currency),
        "reconciled_totals_by_currency": _fmt_totals(reconciled_totals_by_currency),
        "flags": {k: v for k, v in flag_counts.items() if v > 0},
    }

    return {
        "generated_by": f"{TOOL_NAME} {VERSION}",
        "summary": summary,
        "records": results,
        "attribution": attribution(),
    }


def render_reconcile_markdown(report: Dict[str, Any]) -> str:
    s = report["summary"]
    queue_parts = [
        f"{curr} {Decimal(val):,.0f}" if "." not in val else f"{curr} {Decimal(val):,.2f}"
        for curr, val in s["review_totals_by_currency"].items()
    ]
    queue_line = ", ".join(queue_parts) if queue_parts else "none"
    lines = [
        "# SaaS Onboarding Invoice Reconciliation",
        "",
        f"- Records reviewed: {s['records']}",
        f"- Invoice Check: {s['invoice_check_count']}",
        f"- Provisioning: {s['provisioning_count']}",
        f"- Reconciled: {s['reconciled_count']}",
        f"- Open invoice checks by currency: {queue_line}",
        f"- Expected review mismatches: {s['expected_mismatches']}",
        "",
        "| ID | Account | Amount | Currency | Stage | Review amount | Flags |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["records"]:
        lines.append(
            f"| {row['id']} | {row['account']} | {row['amount']} | {row['currency']} | "
            f"{row['stage']} | {row['review_amount']} | {row['flags']} |"
        )
    lines.append("")
    return "\n".join(lines)


def write_reconcile_csv(path: Path, records: Sequence[Dict[str, Any]]) -> None:
    cols = ("id", "account", "amount", "currency", "stage", "review_amount", "flags")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(cols), lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow({col: row[col] for col in cols})


def _safe_eval_expr(expr: str) -> Decimal:
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        raise InputError(f"Invalid formula syntax: {expr!r}") from exc

    def _eval_node(node: ast.AST) -> Decimal:
        if isinstance(node, ast.Expression):
            return _eval_node(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return Decimal(str(node.value))
        if isinstance(node, ast.UnaryOp):
            operand = _eval_node(node.operand)
            if isinstance(node.op, ast.UAdd):
                return operand
            if isinstance(node.op, ast.USub):
                return -operand
            raise InputError(f"Unsupported unary operator in formula: {expr!r}")
        if isinstance(node, ast.BinOp):
            left = _eval_node(node.left)
            right = _eval_node(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                if right == 0:
                    raise InputError("Division by zero in workbook formula")
                return left / right
            raise InputError(f"Unsupported operator in formula: {expr!r}")
        raise InputError(f"Unsupported expression in formula: {expr!r}")

    return _eval_node(tree)


def resolve_budget_workbook(
    source: str,
    *,
    overrides: Optional[Dict[str, Decimal]] = None,
    pack_price_usd: Decimal = DEFAULT_PACK_PRICE_USD,
) -> Dict[str, Any]:
    path = Path(source)
    if not path.is_file():
        raise InputError(f"Workbook file not found: {source}")
    raw_text = path.read_text(encoding="utf-8")
    rows = list(csv.reader(io.StringIO(raw_text)))
    if len(rows) < 2:
        raise InputError("Workbook must have a header row and at least one data row")

    overrides = overrides or {}
    cells: Dict[str, str] = {}
    name_to_cell: Dict[str, str] = {}
    ordered_names: List[str] = []

    for row_idx, row in enumerate(rows, start=1):
        if len(row) < 2:
            continue
        col_a = row[0].strip()
        col_b = row[1].strip()
        cells[f"A{row_idx}"] = col_a
        cells[f"B{row_idx}"] = col_b
        if row_idx >= 2 and col_a:
            key = normalize_header(col_a)
            name_to_cell[key] = f"B{row_idx}"
            ordered_names.append(key)

    for key, val in overrides.items():
        norm_key = normalize_header(key)
        if norm_key not in name_to_cell:
            raise InputError(f"Unknown override key {key!r} (available: {', '.join(ordered_names)})")
        cells[name_to_cell[norm_key]] = format_decimal(val)

    cache: Dict[str, Decimal] = {}
    visiting: set[str] = set()

    def _resolve_cell(ref: str) -> Decimal:
        if ref in cache:
            return cache[ref]
        if ref in visiting:
            raise InputError(f"Circular formula reference at {ref}")
        if ref not in cells:
            raise InputError(f"Unknown cell reference {ref}")
        visiting.add(ref)
        raw = cells[ref]
        if raw.startswith("="):
            expr = raw[1:]

            def _sub(match: re.Match[str]) -> str:
                target = f"{match.group(1)}{match.group(2)}"
                return format(_resolve_cell(target), "f")

            expanded = CELL_REF.sub(_sub, expr)
            value = _safe_eval_expr(expanded)
        else:
            try:
                value = Decimal(raw)
            except InvalidOperation as exc:
                raise InputError(f"Cell {ref} is not numeric: {raw!r}") from exc
            if not value.is_finite():
                raise InputError(f"Cell {ref} is not finite: {raw!r}")
        visiting.remove(ref)
        cache[ref] = value
        return value

    values: Dict[str, str] = {}
    numeric_values: Dict[str, Decimal] = {}
    for name in ordered_names:
        val = _resolve_cell(name_to_cell[name])
        numeric_values[name] = val
        values[name] = format_decimal(val, places=2) if name == "net_usd" else format_decimal(val)

    monthly_reviews = numeric_values.get("monthly_reviews", Decimal("0"))
    minutes_saved = numeric_values.get("minutes_saved", Decimal("0"))
    hourly_cost = numeric_values.get("hourly_cost_usd", Decimal("0"))
    monthly_expenses = numeric_values.get("monthly_expenses_usd", Decimal("0"))
    hours_saved = (monthly_reviews * minutes_saved / Decimal("60")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    labor_savings = (hours_saved * hourly_cost).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    net_monthly = numeric_values.get("net_usd", labor_savings - monthly_expenses).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    payback_days: Optional[str] = None
    first_year_net: Optional[str] = None
    if net_monthly > 0:
        payback = (pack_price_usd / net_monthly * Decimal("30")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        payback_days = format_decimal(payback, places=2)
        first_year_net = format_decimal(
            (net_monthly * Decimal("12") - pack_price_usd), places=2
        )

    return {
        "generated_by": f"{TOOL_NAME} {VERSION}",
        "inputs": values,
        "summary": {
            "hours_saved_per_month": format_decimal(hours_saved, places=2),
            "labor_savings_usd": format_decimal(labor_savings, places=2),
            "monthly_expenses_usd": format_decimal(monthly_expenses, places=2),
            "net_monthly_usd": format_decimal(net_monthly, places=2),
            "pack_price_usd": format_decimal(pack_price_usd, places=2),
            "payback_days": payback_days,
            "first_year_net_usd": first_year_net,
        },
        "attribution": attribution(),
    }


def render_budget_markdown(report: Dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# SaaS Onboarding & Billing Time Budget",
        "",
        f"- Hours saved per month: {s['hours_saved_per_month']}",
        f"- Labor savings per month: ${s['labor_savings_usd']}",
        f"- Monthly expenses: ${s['monthly_expenses_usd']}",
        f"- Net monthly savings: ${s['net_monthly_usd']}",
        f"- Pack price (one-time): ${s['pack_price_usd']}",
        f"- Payback days: {s['payback_days'] if s['payback_days'] is not None else 'n/a'}",
        f"- First-year net: ${s['first_year_net_usd']}" if s["first_year_net_usd"] is not None else "- First-year net: n/a",
        "",
    ]
    return "\n".join(lines)


def schema_document() -> Dict[str, Any]:
    return {
        "tool": TOOL_NAME,
        "version": VERSION,
        "review_required_columns": list(REQUIRED_COLUMNS) + ["unit|currency"],
        "review_aliases": {k: list(v) for k, v in ALIASES.items()},
        "reconcile_required_columns": list(RECONCILE_REQUIRED_COLUMNS),
        "reconcile_stages": list(STAGE_ORDER),
        "flag_columns": list(FLAG_COLUMNS),
        "routes": [
            "GET /health",
            "GET /schema",
            "GET /summary",
            "GET /observations",
            "GET /observations/{id}",
            "GET /series",
            "GET /changes",
        ],
        "attribution": attribution(),
    }


def build_http_server(
    report: Dict[str, Any], host: str = "127.0.0.1", port: int = 8765
) -> ThreadingHTTPServer:
    class BillingOpsHandler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, payload: Any) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt: str, *args: Any) -> None:  # pragma: no cover
            return

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            qs = parse_qs(parsed.query)

            if path == "/health":
                self._send_json(
                    200,
                    {
                        "status": "ok",
                        "tool": TOOL_NAME,
                        "version": VERSION,
                        "observations": report["summary"]["observations"],
                        "material_changes": report["summary"]["material_changes"],
                    },
                )
                return

            if path == "/schema":
                self._send_json(200, schema_document())
                return

            if path == "/summary":
                self._send_json(
                    200,
                    {
                        "generated_by": report["generated_by"],
                        "summary": report["summary"],
                        "attribution": report["attribution"],
                    },
                )
                return

            if path == "/series":
                self._send_json(
                    200,
                    {
                        "count": len(report["series"]),
                        "series": report["series"],
                    },
                )
                return

            if path == "/observations":
                items = list(report["observations"])
                id_filter = qs.get("id", [None])[0]
                unit_filter = qs.get("unit", [None])[0]
                limit_raw = qs.get("limit", [None])[0]
                if id_filter:
                    items = [x for x in items if x["id"] == id_filter]
                if unit_filter:
                    items = [x for x in items if x["unit"].lower() == unit_filter.lower()]
                if limit_raw is not None:
                    try:
                        limit = int(limit_raw)
                        if limit < 0:
                            raise ValueError
                    except ValueError:
                        self._send_json(400, {"error": "limit must be a non-negative integer"})
                        return
                    items = items[:limit]
                self._send_json(200, {"count": len(items), "observations": items})
                return

            if path.startswith("/observations/"):
                target_id = unquote(path[len("/observations/") :])
                items = [x for x in report["observations"] if x["id"] == target_id]
                if not items:
                    self._send_json(404, {"error": f"Series id not found: {target_id}"})
                    return
                changes = [x for x in report["comparisons"] if x["id"] == target_id]
                self._send_json(
                    200,
                    {
                        "id": target_id,
                        "count": len(items),
                        "observations": items,
                        "comparisons": changes,
                    },
                )
                return

            if path == "/changes":
                items = list(report["comparisons"])
                id_filter = qs.get("id", [None])[0]
                unit_filter = qs.get("unit", [None])[0]
                direction_filter = qs.get("direction", [None])[0]
                material_filter = qs.get("material", [None])[0]
                if id_filter:
                    items = [x for x in items if x["id"] == id_filter]
                if unit_filter:
                    items = [x for x in items if x["unit"].lower() == unit_filter.lower()]
                if direction_filter:
                    items = [x for x in items if x["direction"] == direction_filter.lower()]
                if material_filter is not None:
                    want = material_filter.lower() in ("1", "true", "yes")
                    items = [x for x in items if bool(x["material"]) is want]
                self._send_json(200, {"count": len(items), "changes": items})
                return

            self._send_json(404, {"error": f"Unknown route: {path}"})

    return ThreadingHTTPServer((host, port), BillingOpsHandler)


def scaffold_workspace(target_dir: Path, *, force: bool = False) -> List[str]:
    examples_dir = Path(__file__).resolve().parent / "examples"
    files = (
        "self_serve_signups_sample.csv",
        "sample_observations.csv",
        "pack_schema_sample.csv",
        "onboarding_worksheet.csv",
        "time_budget_template.csv",
    )
    target_dir.mkdir(parents=True, exist_ok=True)
    written: List[str] = []
    for name in files:
        src = examples_dir / name
        if not src.is_file():
            raise InputError(f"Missing bundled example file: {src}")
        dst = target_dir / name
        if dst.exists() and not force:
            raise InputError(f"Refusing to overwrite existing file without --force: {dst}")
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        written.append(str(dst))
    return written


def _parse_overrides(raw_items: Sequence[str]) -> Dict[str, Decimal]:
    result: Dict[str, Decimal] = {}
    for item in raw_items:
        if "=" not in item:
            raise InputError(f"Invalid --set argument {item!r} (expected key=value)")
        key, raw_val = item.split("=", 1)
        key = key.strip()
        try:
            val = Decimal(raw_val.strip())
        except InvalidOperation as exc:
            raise InputError(f"Invalid numeric value for --set {item!r}") from exc
        if not val.is_finite():
            raise InputError(f"Non-finite value for --set {item!r}")
        result[key] = val
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME,
        description="Zero-dependency CLI and local JSON API for SaaS onboarding and billing review.",
    )
    parser.add_argument("--version", action="version", version=f"{TOOL_NAME} {VERSION}")
    sub = parser.add_subparsers(dest="command")

    p_review = sub.add_parser(
        "review",
        help="Compare consecutive billing observations by id and unit and flag material changes.",
    )
    p_review.add_argument("input", help="CSV/JSON path or '-' for stdin")
    p_review.add_argument("--threshold", default="10", help="Inclusive percent change threshold (default: 10)")
    p_review.add_argument("--csv", dest="csv_path", help="Write material flags CSV")
    p_review.add_argument("--md", dest="md_path", help="Write Markdown summary")
    p_review.add_argument("--json", dest="json_path", help="Write JSON report")
    p_review.add_argument("--quiet", action="store_true", help="Suppress stdout summary")

    p_rec = sub.add_parser(
        "reconcile",
        help="Reconcile onboarding invoices by stage and separate open invoice checks by currency.",
    )
    p_rec.add_argument("input", help="CSV/JSON path or '-' for stdin")
    p_rec.add_argument("--csv", dest="csv_path", help="Write reconciled rows CSV")
    p_rec.add_argument("--md", dest="md_path", help="Write Markdown reconciliation summary")
    p_rec.add_argument("--json", dest="json_path", help="Write JSON reconciliation report")
    p_rec.add_argument("--quiet", action="store_true", help="Suppress stdout summary")

    p_budget = sub.add_parser(
        "budget",
        help="Evaluate a 2-column time budget workbook with optional --set overrides.",
    )
    p_budget.add_argument("input", help="Path to 2-column CSV workbook")
    p_budget.add_argument("--set", dest="overrides", action="append", default=[], help="Override key=value")
    p_budget.add_argument("--pack-price", default=str(DEFAULT_PACK_PRICE_USD), help="One-time pack price in USD (default: 89)")
    p_budget.add_argument("--md", dest="md_path", help="Write Markdown summary")
    p_budget.add_argument("--json", dest="json_path", help="Write JSON report")
    p_budget.add_argument("--quiet", action="store_true", help="Suppress stdout summary")

    p_serve = sub.add_parser(
        "serve",
        help="Serve reviewed observations and flags from a local read-only JSON API on 127.0.0.1.",
    )
    p_serve.add_argument("input", help="CSV/JSON observations file")
    p_serve.add_argument("--port", type=int, default=8765, help="Local TCP port (default: 8765)")
    p_serve.add_argument("--threshold", default="10", help="Inclusive percent change threshold (default: 10)")

    p_scaf = sub.add_parser("scaffold", help="Copy bundled example CSV files into a workspace directory.")
    p_scaf.add_argument("directory", help="Destination directory")
    p_scaf.add_argument("--force", action="store_true", help="Overwrite existing files")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1

    try:
        if args.command == "review":
            threshold = parse_decimal(args.threshold, "threshold", 0, allow_zero=False)
            observations, dupes = load_observations(args.input)
            report = review_observations(observations, threshold=threshold, duplicates_skipped=dupes)
            md = render_review_markdown(report)
            if args.csv_path:
                write_flags_csv(Path(args.csv_path), report["flags"])
            if args.md_path:
                p = Path(args.md_path)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(md, encoding="utf-8")
            if args.json_path:
                p = Path(args.json_path)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            if not args.quiet:
                sys.stdout.write(md)
            return 0

        if args.command == "reconcile":
            rows = load_reconcile_rows(args.input)
            report = reconcile_invoices(rows)
            md = render_reconcile_markdown(report)
            if args.csv_path:
                write_reconcile_csv(Path(args.csv_path), report["records"])
            if args.md_path:
                p = Path(args.md_path)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(md, encoding="utf-8")
            if args.json_path:
                p = Path(args.json_path)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            if not args.quiet:
                sys.stdout.write(md)
            return 0

        if args.command == "budget":
            overrides = _parse_overrides(args.overrides)
            pack_price = parse_decimal(args.pack_price, "pack_price", 0, allow_zero=False)
            report = resolve_budget_workbook(args.input, overrides=overrides, pack_price_usd=pack_price)
            md = render_budget_markdown(report)
            if args.md_path:
                p = Path(args.md_path)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(md, encoding="utf-8")
            if args.json_path:
                p = Path(args.json_path)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            if not args.quiet:
                sys.stdout.write(md)
            return 0

        if args.command == "serve":
            threshold = parse_decimal(args.threshold, "threshold", 0, allow_zero=False)
            observations, dupes = load_observations(args.input)
            report = review_observations(observations, threshold=threshold, duplicates_skipped=dupes)
            server = build_http_server(report, host="127.0.0.1", port=args.port)
            sys.stdout.write(f"Listening on http://127.0.0.1:{server.server_address[1]}\n")
            sys.stdout.flush()
            try:
                server.serve_forever()
            except KeyboardInterrupt:  # pragma: no cover
                pass
            finally:
                server.server_close()
            return 0

        if args.command == "scaffold":
            written = scaffold_workspace(Path(args.directory), force=args.force)
            for item in written:
                sys.stdout.write(f"{item}\n")
            return 0

    except InputError as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
