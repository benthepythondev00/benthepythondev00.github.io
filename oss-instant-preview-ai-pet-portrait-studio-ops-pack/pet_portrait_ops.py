#!/usr/bin/env python3
"""pet_portrait_ops: zero-dependency CLI and local JSON API for pet portrait print-readiness triage.

Free MIT open-source starter for the Instant-Preview AI Pet Portrait Studio Ops Pack ($79 one-time):
https://benthepythondev.gumroad.com/l/lnempj

Evaluates explicit pixel dimensions against target print sizes and minimum PPI.
Routes orders into print_ready, insufficient_resolution, or manual_review.
Never infers blur, lighting, color profile, or aesthetic quality.
"""

from __future__ import annotations

import argparse
import ast
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import operator
from pathlib import Path
import re
import sys
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

__version__ = "2.0.0"

QUALITY_NOTE = "Pixel dimensions only; no visual or print quality inferred."
DEFAULT_MIN_PPI = Decimal("300")
DEFAULT_PACK_PRICE_USD = Decimal("79.00")
REPO_URL = "https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack"
PAID_PACK_URL = (
    "https://benthepythondev.gumroad.com/l/lnempj"
    "?utm_source=cli_report&utm_medium=oss_starter"
    "&utm_campaign=oss-instant-preview-ai-pet-portrait-studio-ops-pack"
)
BUYER_GUIDE_URL = (
    "https://benthepythondev00.github.io/packs/"
    "print-ready-pet-portrait-resolution-check-workflow-template/"
)

STANDARD_PRINT_SIZES: tuple[tuple[str, Decimal, Decimal], ...] = (
    ("5x7 in", Decimal("5"), Decimal("7")),
    ("8x10 in", Decimal("8"), Decimal("10")),
    ("11x14 in", Decimal("11"), Decimal("14")),
    ("12x16 in", Decimal("12"), Decimal("16")),
    ("16x20 in", Decimal("16"), Decimal("20")),
    ("18x24 in", Decimal("18"), Decimal("24")),
    ("24x36 in", Decimal("24"), Decimal("36")),
)

NOTION_VIEW_MAP = {
    "print_ready": "Print-Ready Queue",
    "insufficient_resolution": "Undersized Orders",
    "manual_review": "Manual Review",
}

COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "order_id": ("order_id", "order", "id", "job_id", "print_order_id", "sku_order_id"),
    "image_present": ("image_present", "has_image", "image_uploaded", "file_present", "present"),
    "image_width_px": ("image_width_px", "width_px", "pixel_width", "img_width", "image_w"),
    "image_height_px": ("image_height_px", "height_px", "pixel_height", "img_height", "image_h"),
    "print_width_in": ("print_width_in", "print_w_in", "target_width_in", "width_in", "frame_width_in"),
    "print_height_in": ("print_height_in", "print_h_in", "target_height_in", "height_in", "frame_height_in"),
    "min_ppi": ("min_ppi", "required_ppi", "required_min_ppi", "target_ppi", "min_dpi", "dpi"),
}

REQUIRED_COLUMNS = (
    "order_id",
    "image_present",
    "image_width_px",
    "image_height_px",
    "print_width_in",
    "print_height_in",
    "min_ppi",
)

TRUE_VALUES = {"true", "1", "yes", "y"}
FALSE_VALUES = {"false", "0", "no", "n"}

SAFE_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
SAFE_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class InputValidationError(ValueError):
    """Raised when an input file or CLI argument fails validation."""


def normalize_header(name: str) -> str:
    cleaned = name.strip().lstrip("\ufeff").lower()
    cleaned = re.sub(r"[\s\-/]+", "_", cleaned)
    return re.sub(r"_+", "_", cleaned).strip("_")


def round_half_up(value: Decimal, places: int = 2) -> Decimal:
    quant = Decimal("1") if places == 0 else Decimal("1." + ("0" * places))
    return value.quantize(quant, rounding=ROUND_HALF_UP)


def decimal_to_number(value: Decimal | None) -> int | float | None:
    if value is None:
        return None
    normalized = value.normalize()
    if normalized == normalized.to_integral():
        return int(normalized)
    return float(round_half_up(value, 2))


def parse_positive_decimal(raw: Any, field: str, line_no: int | None = None) -> Decimal:
    prefix = f"Line {line_no}: " if line_no is not None else ""
    if raw is None:
        raise InputValidationError(f"{prefix}{field} is required and must be a positive number.")
    text = str(raw).strip().replace(",", "")
    if not text:
        raise InputValidationError(f"{prefix}{field} is required and must be a positive number.")
    try:
        val = Decimal(text)
    except InvalidOperation as exc:
        raise InputValidationError(f"{prefix}{field} has invalid number {raw!r}.") from exc
    if not val.is_finite() or val <= 0:
        raise InputValidationError(f"{prefix}{field} must be a positive finite number, got {raw!r}.")
    return val


def parse_optional_pixel_dimension(raw: Any, field: str, line_no: int | None = None) -> Decimal | None:
    if raw is None:
        return None
    text = str(raw).strip().replace(",", "")
    if not text or text.lower() in {"null", "none", "nan"}:
        return None
    prefix = f"Line {line_no}: " if line_no is not None else ""
    try:
        val = Decimal(text)
    except InvalidOperation as exc:
        raise InputValidationError(f"{prefix}{field} has invalid pixel dimension {raw!r}.") from exc
    if not val.is_finite():
        raise InputValidationError(f"{prefix}{field} must be finite, got {raw!r}.")
    if val <= 0:
        return None
    return val


def parse_bool_flag(raw: Any, field: str, line_no: int | None = None) -> bool:
    prefix = f"Line {line_no}: " if line_no is not None else ""
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, (int, float)) and raw in (0, 1):
        return bool(raw)
    if raw is None:
        raise InputValidationError(f"{prefix}{field} must be true/false or 1/0.")
    text = str(raw).strip().lower()
    if text in TRUE_VALUES:
        return True
    if text in FALSE_VALUES:
        return False
    raise InputValidationError(f"{prefix}{field} must be true/false or 1/0, got {raw!r}.")


def evaluate_order(
    *,
    order_id: str,
    image_present: bool,
    image_width_px: Decimal | None,
    image_height_px: Decimal | None,
    print_width_in: Decimal,
    print_height_in: Decimal,
    min_ppi: Decimal,
) -> dict[str, Any]:
    """Apply the exact V2 print-readiness rule to a single order."""
    oid = order_id.strip()
    if not oid:
        raise InputValidationError("order_id must be a non-empty string.")
    if print_width_in <= 0 or print_height_in <= 0 or min_ppi <= 0:
        raise InputValidationError("print_width_in, print_height_in, and min_ppi must be positive.")

    required_width_px = int(math.ceil(float(print_width_in * min_ppi)))
    required_height_px = int(math.ceil(float(print_height_in * min_ppi)))

    if (
        not image_present
        or image_width_px is None
        or image_height_px is None
        or image_width_px <= 0
        or image_height_px <= 0
    ):
        return {
            "order_id": oid,
            "image_present": bool(image_present),
            "image_width_px": decimal_to_number(image_width_px),
            "image_height_px": decimal_to_number(image_height_px),
            "print_width_in": decimal_to_number(print_width_in),
            "print_height_in": decimal_to_number(print_height_in),
            "print_status": "manual_review",
            "reason": "absent_image",
            "notion_view": NOTION_VIEW_MAP["manual_review"],
            "effective_ppi": None,
            "required_min_ppi": decimal_to_number(min_ppi),
            "ppi_deficit": None,
            "orientation_mode": None,
            "required_width_px": required_width_px,
            "required_height_px": required_height_px,
            "quality_note": QUALITY_NOTE,
        }

    direct_ppi = min(image_width_px / print_width_in, image_height_px / print_height_in)
    rotated_ppi = min(image_width_px / print_height_in, image_height_px / print_width_in)
    if direct_ppi >= rotated_ppi:
        best_ppi = direct_ppi
        orientation_mode = "direct"
    else:
        best_ppi = rotated_ppi
        orientation_mode = "rotated"

    effective_ppi_dec = round_half_up(best_ppi, 2)
    ready = effective_ppi_dec >= min_ppi
    status = "print_ready" if ready else "insufficient_resolution"
    reason = "meets_dimension_threshold" if ready else "below_minimum_ppi"
    deficit = Decimal("0") if ready else round_half_up(min_ppi - effective_ppi_dec, 2)

    return {
        "order_id": oid,
        "image_present": True,
        "image_width_px": decimal_to_number(image_width_px),
        "image_height_px": decimal_to_number(image_height_px),
        "print_width_in": decimal_to_number(print_width_in),
        "print_height_in": decimal_to_number(print_height_in),
        "print_status": status,
        "reason": reason,
        "notion_view": NOTION_VIEW_MAP[status],
        "effective_ppi": decimal_to_number(effective_ppi_dec),
        "required_min_ppi": decimal_to_number(min_ppi),
        "ppi_deficit": decimal_to_number(deficit),
        "orientation_mode": orientation_mode,
        "required_width_px": required_width_px,
        "required_height_px": required_height_px,
        "quality_note": QUALITY_NOTE,
    }


def workflow_output_item(result: dict[str, Any]) -> dict[str, Any]:
    """Return the exact 6-field V2 n8n workflow output shape."""
    return {
        "order_id": result["order_id"],
        "print_status": result["print_status"],
        "reason": result["reason"],
        "effective_ppi": result["effective_ppi"],
        "required_min_ppi": result["required_min_ppi"],
        "quality_note": result["quality_note"],
    }


def resolve_column_map(fieldnames: list[str] | None) -> dict[str, str]:
    if not fieldnames:
        raise InputValidationError("Input CSV is missing a header row.")
    normalized_to_actual: dict[str, str] = {}
    for raw in fieldnames:
        norm = normalize_header(raw)
        if norm and norm not in normalized_to_actual:
            normalized_to_actual[norm] = raw

    resolved: dict[str, str] = {}
    missing: list[str] = []
    for canonical in REQUIRED_COLUMNS:
        match = None
        for alias in COLUMN_ALIASES[canonical]:
            if alias in normalized_to_actual:
                match = normalized_to_actual[alias]
                break
        if match is None:
            missing.append(canonical)
        else:
            resolved[canonical] = match

    if missing:
        raise InputValidationError(
            f"Missing required column(s): {', '.join(missing)}. "
            f"Expected headers covering: {', '.join(REQUIRED_COLUMNS)}."
        )
    return resolved


def load_raw_rows(path: Path) -> list[tuple[int, dict[str, Any]]]:
    if not path.is_file():
        raise InputValidationError(f"Input file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".json":
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise InputValidationError(f"Invalid JSON in {path}: {exc}") from exc
        if isinstance(payload, dict) and isinstance(payload.get("orders"), list):
            records = payload["orders"]
        elif isinstance(payload, list):
            records = payload
        else:
            raise InputValidationError("JSON input must be a list of order objects or {\"orders\": [...]}.")
        if not records:
            raise InputValidationError("Input JSON contains zero orders.")
        rows: list[tuple[int, dict[str, Any]]] = []
        for idx, item in enumerate(records, start=1):
            if not isinstance(item, dict):
                raise InputValidationError(f"Record {idx}: expected JSON object.")
            normalized = {normalize_header(str(k)): v for k, v in item.items()}
            mapped: dict[str, Any] = {}
            missing: list[str] = []
            for canonical in REQUIRED_COLUMNS:
                found = False
                for alias in COLUMN_ALIASES[canonical]:
                    if alias in normalized:
                        mapped[canonical] = normalized[alias]
                        found = True
                        break
                if not found:
                    missing.append(canonical)
            if missing:
                raise InputValidationError(
                    f"Record {idx}: missing required field(s): {', '.join(missing)}."
                )
            rows.append((idx, mapped))
        return rows

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        col_map = resolve_column_map(reader.fieldnames)
        rows = []
        for line_no, raw_row in enumerate(reader, start=2):
            if not any((v or "").strip() for v in raw_row.values()):
                continue
            mapped = {canonical: raw_row.get(actual) for canonical, actual in col_map.items()}
            rows.append((line_no, mapped))
        if not rows:
            raise InputValidationError("Input CSV contains zero data rows.")
        return rows


def triage_file(path: Path) -> dict[str, Any]:
    raw_rows = load_raw_rows(path)
    seen_specs: dict[str, tuple[Any, ...]] = {}
    duplicates_skipped = 0
    results: list[dict[str, Any]] = []

    for line_no, row in raw_rows:
        order_id = str(row["order_id"] or "").strip()
        if not order_id:
            raise InputValidationError(f"Line {line_no}: order_id must not be blank.")
        image_present = parse_bool_flag(row["image_present"], "image_present", line_no)
        width_px = parse_optional_pixel_dimension(row["image_width_px"], "image_width_px", line_no)
        height_px = parse_optional_pixel_dimension(row["image_height_px"], "image_height_px", line_no)
        print_w = parse_positive_decimal(row["print_width_in"], "print_width_in", line_no)
        print_h = parse_positive_decimal(row["print_height_in"], "print_height_in", line_no)
        min_ppi = parse_positive_decimal(row["min_ppi"], "min_ppi", line_no)

        fingerprint = (image_present, width_px, height_px, print_w, print_h, min_ppi)
        if order_id in seen_specs:
            if seen_specs[order_id] == fingerprint:
                duplicates_skipped += 1
                continue
            raise InputValidationError(
                f"Line {line_no}: conflicting duplicate order_id {order_id!r} with different dimensions or specs."
            )
        seen_specs[order_id] = fingerprint

        results.append(
            evaluate_order(
                order_id=order_id,
                image_present=image_present,
                image_width_px=width_px,
                image_height_px=height_px,
                print_width_in=print_w,
                print_height_in=print_h,
                min_ppi=min_ppi,
            )
        )

    print_ready = [r for r in results if r["print_status"] == "print_ready"]
    undersized = [r for r in results if r["print_status"] == "insufficient_resolution"]
    manual_review = [r for r in results if r["print_status"] == "manual_review"]
    rotated = [r for r in results if r["orientation_mode"] == "rotated"]
    ppi_values = [Decimal(str(r["effective_ppi"])) for r in results if r["effective_ppi"] is not None]
    avg_ppi = (
        decimal_to_number(round_half_up(sum(ppi_values) / Decimal(len(ppi_values)), 2))
        if ppi_values
        else None
    )
    min_observed_ppi = decimal_to_number(min(ppi_values)) if ppi_values else None
    max_observed_ppi = decimal_to_number(max(ppi_values)) if ppi_values else None

    total = len(results)
    ready_rate_pct = (
        decimal_to_number(round_half_up(Decimal(len(print_ready)) * Decimal("100") / Decimal(total), 2))
        if total
        else 0
    )

    worst_undersized = None
    if undersized:
        worst = max(undersized, key=lambda r: (r["ppi_deficit"] or 0, r["order_id"]))
        worst_undersized = {
            "order_id": worst["order_id"],
            "effective_ppi": worst["effective_ppi"],
            "required_min_ppi": worst["required_min_ppi"],
            "ppi_deficit": worst["ppi_deficit"],
        }

    return {
        "tool": "pet_portrait_ops",
        "version": __version__,
        "input_file": path.name,
        "summary": {
            "rows_read": len(raw_rows),
            "orders_reviewed": total,
            "duplicates_skipped": duplicates_skipped,
            "print_ready": len(print_ready),
            "insufficient_resolution": len(undersized),
            "manual_review": len(manual_review),
            "ready_rate_pct": ready_rate_pct,
            "rotated_to_fit": len(rotated),
            "avg_effective_ppi": avg_ppi,
            "min_effective_ppi": min_observed_ppi,
            "max_effective_ppi": max_observed_ppi,
            "worst_undersized": worst_undersized,
            "notion_views": {
                "Print-Ready Queue": len(print_ready),
                "Undersized Orders": len(undersized),
                "Manual Review": len(manual_review),
            },
        },
        "orders": results,
        "workflow_output": [workflow_output_item(r) for r in results],
        "quality_note": QUALITY_NOTE,
        "attribution": {
            "product_name": "Instant-Preview AI Pet Portrait Studio Ops Pack",
            "price_usd": "79.00",
            "paid_pack_url": PAID_PACK_URL,
            "buyer_guide_url": BUYER_GUIDE_URL,
            "starter_repo": REPO_URL,
        },
    }


def compute_print_matrix(
    width_px: Decimal,
    height_px: Decimal,
    min_ppi: Decimal = DEFAULT_MIN_PPI,
) -> dict[str, Any]:
    rows = []
    ready_sizes = []
    for label, pw, ph in STANDARD_PRINT_SIZES:
        res = evaluate_order(
            order_id=label,
            image_present=True,
            image_width_px=width_px,
            image_height_px=height_px,
            print_width_in=pw,
            print_height_in=ph,
            min_ppi=min_ppi,
        )
        rows.append(
            {
                "size_label": label,
                "print_width_in": res["print_width_in"],
                "print_height_in": res["print_height_in"],
                "print_status": res["print_status"],
                "effective_ppi": res["effective_ppi"],
                "required_min_ppi": res["required_min_ppi"],
                "ppi_deficit": res["ppi_deficit"],
                "orientation_mode": res["orientation_mode"],
            }
        )
        if res["print_status"] == "print_ready":
            ready_sizes.append(label)
    return {
        "image_width_px": decimal_to_number(width_px),
        "image_height_px": decimal_to_number(height_px),
        "required_min_ppi": decimal_to_number(min_ppi),
        "print_ready_sizes": ready_sizes,
        "largest_print_ready_size": ready_sizes[-1] if ready_sizes else None,
        "sizes": rows,
        "quality_note": QUALITY_NOTE,
    }


def _eval_safe_expr(node: ast.AST, cells: dict[str, Decimal]) -> Decimal:
    if isinstance(node, ast.Expression):
        return _eval_safe_expr(node.body, cells)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return Decimal(str(node.value))
    if isinstance(node, ast.Name):
        ref = node.id.upper()
        if ref not in cells:
            raise InputValidationError(f"Unknown cell reference {ref!r} in formula.")
        return cells[ref]
    if isinstance(node, ast.UnaryOp) and type(node.op) in SAFE_UNARY_OPS:
        return SAFE_UNARY_OPS[type(node.op)](_eval_safe_expr(node.operand, cells))
    if isinstance(node, ast.BinOp) and type(node.op) in SAFE_BINARY_OPS:
        left = _eval_safe_expr(node.left, cells)
        right = _eval_safe_expr(node.right, cells)
        if isinstance(node.op, ast.Div) and right == 0:
            raise InputValidationError("Division by zero in calculator formula.")
        return SAFE_BINARY_OPS[type(node.op)](left, right)
    raise InputValidationError(f"Unsupported formula expression: {ast.dump(node)}")


def evaluate_budget_csv(
    path: Path,
    overrides: dict[str, Decimal] | None = None,
    pack_price_usd: Decimal = DEFAULT_PACK_PRICE_USD,
) -> dict[str, Any]:
    if not path.is_file():
        raise InputValidationError(f"Calculator CSV not found: {path}")
    overrides = overrides or {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    if len(rows) < 2:
        raise InputValidationError("Calculator CSV must include a header row and at least one parameter row.")

    header = [normalize_header(c) for c in rows[0]]
    expected_prefix = ["section", "parameter", "default_value"]
    if header[:3] != expected_prefix:
        raise InputValidationError(
            "Calculator CSV must start with columns: section,parameter,default_value"
        )

    cells: dict[str, Decimal] = {}
    values_by_param: dict[str, Decimal] = {}
    evaluated_rows: list[dict[str, Any]] = []
    used_overrides: set[str] = set()

    for row_idx, row in enumerate(rows[1:], start=2):
        if not any(cell.strip() for cell in row):
            continue
        section = row[0].strip() if len(row) > 0 else ""
        param = row[1].strip() if len(row) > 1 else ""
        raw_val = row[2].strip() if len(row) > 2 else ""
        notes = row[3].strip() if len(row) > 3 else ""
        cell_ref = f"C{row_idx}"
        norm_param = normalize_header(param)

        if norm_param in overrides:
            val = overrides[norm_param]
            used_overrides.add(norm_param)
        elif raw_val.startswith("="):
            expr = raw_val[1:].strip()
            try:
                tree = ast.parse(expr, mode="eval")
            except SyntaxError as exc:
                raise InputValidationError(f"Line {row_idx}: invalid formula {raw_val!r}.") from exc
            val = _eval_safe_expr(tree, cells)
        else:
            try:
                val = Decimal(raw_val.replace(",", ""))
            except InvalidOperation as exc:
                raise InputValidationError(f"Line {row_idx}: invalid numeric value {raw_val!r}.") from exc

        cells[cell_ref] = val
        values_by_param[norm_param] = val
        evaluated_rows.append(
            {
                "cell": cell_ref,
                "section": section,
                "parameter": param,
                "formula_or_raw": raw_val,
                "value": decimal_to_number(round_half_up(val, 2)),
                "notes": notes,
            }
        )

    unknown = sorted(set(overrides.keys()) - used_overrides)
    if unknown:
        raise InputValidationError(f"Unknown --set parameter(s): {', '.join(unknown)}.")

    hours_saved = values_by_param.get("hours_saved_per_month", Decimal("0"))
    net_monthly = values_by_param.get("net_monthly_savings_usd", Decimal("0"))
    payback_days = None
    if net_monthly > 0:
        payback_days = decimal_to_number(round_half_up(pack_price_usd / (net_monthly / Decimal("30")), 2))
    first_year_net = decimal_to_number(round_half_up(net_monthly * Decimal("12") - pack_price_usd, 2))

    return {
        "tool": "pet_portrait_ops",
        "version": __version__,
        "input_file": path.name,
        "pack_price_usd": decimal_to_number(round_half_up(pack_price_usd, 2)),
        "hours_saved_per_month": decimal_to_number(round_half_up(hours_saved, 2)),
        "net_monthly_savings_usd": decimal_to_number(round_half_up(net_monthly, 2)),
        "payback_days": payback_days,
        "first_year_net_usd": first_year_net,
        "rows": evaluated_rows,
        "attribution": {
            "product_name": "Instant-Preview AI Pet Portrait Studio Ops Pack",
            "price_usd": "79.00",
            "paid_pack_url": PAID_PACK_URL,
            "starter_repo": REPO_URL,
        },
    }


def write_triage_csv(path: Path, orders: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "order_id",
        "print_status",
        "reason",
        "notion_view",
        "effective_ppi",
        "required_min_ppi",
        "ppi_deficit",
        "orientation_mode",
        "image_width_px",
        "image_height_px",
        "print_width_in",
        "print_height_in",
        "required_width_px",
        "required_height_px",
        "quality_note",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for item in orders:
            writer.writerow({k: "" if item.get(k) is None else item.get(k) for k in fieldnames})


def render_triage_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        f"# Pet Portrait Print-Readiness Triage Summary ({report['input_file']})",
        "",
        f"- Orders reviewed: {s['orders_reviewed']} (rows read: {s['rows_read']}, exact duplicates skipped: {s['duplicates_skipped']})",
        f"- Print-Ready Queue (`print_ready`): {s['print_ready']} ({s['ready_rate_pct']}%)",
        f"- Undersized Orders (`insufficient_resolution`): {s['insufficient_resolution']}",
        f"- Manual Review (`manual_review`): {s['manual_review']}",
        f"- Rotated orientation fits: {s['rotated_to_fit']}",
        f"- Effective PPI (orders with images): avg {s['avg_effective_ppi']}, min {s['min_effective_ppi']}, max {s['max_effective_ppi']}",
        "",
        "| order_id | print_status | reason | notion_view | effective_ppi | required_min_ppi | orientation |",
        "| --- | --- | --- | --- | ---: | ---: | --- |",
    ]
    for item in report["orders"]:
        ppi = "null" if item["effective_ppi"] is None else str(item["effective_ppi"])
        orient = item["orientation_mode"] or "n/a"
        lines.append(
            f"| {item['order_id']} | {item['print_status']} | {item['reason']} | "
            f"{item['notion_view']} | {ppi} | {item['required_min_ppi']} | {orient} |"
        )
    lines.extend(
        [
            "",
            f"> Note: {report['quality_note']}",
            "",
            f"Free MIT starter: {REPO_URL}",
            f"Paid n8n + 450-row V2 Ops Pack ($79 one-time): {PAID_PACK_URL}",
        ]
    )
    return "\n".join(lines) + "\n"


def render_budget_markdown(budget: dict[str, Any]) -> str:
    payback = "n/a" if budget["payback_days"] is None else f"{budget['payback_days']} days"
    lines = [
        f"# Pet Portrait Studio Ops ROI Summary ({budget['input_file']})",
        "",
        f"- Pack price: ${budget['pack_price_usd']}",
        f"- Hours saved per month: {budget['hours_saved_per_month']}",
        f"- Net monthly savings: ${budget['net_monthly_savings_usd']}",
        f"- Payback period: {payback}",
        f"- First-year net savings: ${budget['first_year_net_usd']}",
        "",
        "| Cell | Section | Parameter | Value | Notes |",
        "| --- | --- | --- | ---: | --- |",
    ]
    for row in budget["rows"]:
        lines.append(
            f"| {row['cell']} | {row['section']} | {row['parameter']} | {row['value']} | {row['notes']} |"
        )
    return "\n".join(lines) + "\n"


def schema_payload() -> dict[str, Any]:
    return {
        "tool": "pet_portrait_ops",
        "version": __version__,
        "required_columns": list(REQUIRED_COLUMNS),
        "column_aliases": {k: list(v) for k, v in COLUMN_ALIASES.items()},
        "statuses": {
            "print_ready": {
                "reason": "meets_dimension_threshold",
                "notion_view": "Print-Ready Queue",
                "rule": "image_present is true, positive width/height px, max(direct_ppi, rotated_ppi) >= min_ppi",
            },
            "insufficient_resolution": {
                "reason": "below_minimum_ppi",
                "notion_view": "Undersized Orders",
                "rule": "image_present is true, positive width/height px, max(direct_ppi, rotated_ppi) < min_ppi",
            },
            "manual_review": {
                "reason": "absent_image",
                "notion_view": "Manual Review",
                "rule": "image_present is false or image_width_px / image_height_px missing or non-positive",
            },
        },
        "quality_note": QUALITY_NOTE,
    }


def make_http_server(report: dict[str, Any], host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    orders_by_id = {item["order_id"]: item for item in report["orders"]}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, code: int, payload: dict[str, Any], extra_headers: dict[str, str] | None = None) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            if extra_headers:
                for k, v in extra_headers.items():
                    self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _method_not_allowed(self) -> None:
            self._send_json(
                405,
                {"error": "method_not_allowed", "allowed": ["GET"]},
                extra_headers={"Allow": "GET"},
            )

        def do_POST(self) -> None:  # noqa: N802
            self._method_not_allowed()

        def do_PUT(self) -> None:  # noqa: N802
            self._method_not_allowed()

        def do_DELETE(self) -> None:  # noqa: N802
            self._method_not_allowed()

        def do_PATCH(self) -> None:  # noqa: N802
            self._method_not_allowed()

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            route = parsed.path.rstrip("/") or "/"
            qs = parse_qs(parsed.query)

            if route == "/health":
                self._send_json(
                    200,
                    {
                        "status": "ok",
                        "tool": "pet_portrait_ops",
                        "version": __version__,
                        "orders_loaded": report["summary"]["orders_reviewed"],
                    },
                )
                return

            if route == "/schema":
                self._send_json(200, schema_payload())
                return

            if route == "/summary":
                self._send_json(
                    200,
                    {
                        "input_file": report["input_file"],
                        "summary": report["summary"],
                        "quality_note": report["quality_note"],
                        "attribution": report["attribution"],
                    },
                )
                return

            if route == "/queues":
                queues: dict[str, list[dict[str, Any]]] = {
                    "Print-Ready Queue": [],
                    "Undersized Orders": [],
                    "Manual Review": [],
                }
                for item in report["orders"]:
                    queues[item["notion_view"]].append(item)
                self._send_json(
                    200,
                    {
                        "counts": {k: len(v) for k, v in queues.items()},
                        "queues": queues,
                        "quality_note": QUALITY_NOTE,
                    },
                )
                return

            if route == "/orders":
                items = list(report["orders"])
                status_filter = (qs.get("status") or [None])[0]
                if status_filter:
                    if status_filter not in NOTION_VIEW_MAP:
                        self._send_json(
                            400,
                            {
                                "error": "invalid_status",
                                "allowed": sorted(NOTION_VIEW_MAP.keys()),
                            },
                        )
                        return
                    items = [o for o in items if o["print_status"] == status_filter]

                reason_filter = (qs.get("reason") or [None])[0]
                if reason_filter:
                    items = [o for o in items if o["reason"] == reason_filter]

                view_filter = (qs.get("notion_view") or [None])[0]
                if view_filter:
                    items = [o for o in items if o["notion_view"] == view_filter]

                limit_raw = (qs.get("limit") or [None])[0]
                if limit_raw is not None:
                    try:
                        limit = int(limit_raw)
                        if limit < 1:
                            raise ValueError("limit must be >= 1")
                    except ValueError:
                        self._send_json(400, {"error": "invalid_limit", "detail": "limit must be a positive integer"})
                        return
                    items = items[:limit]

                self._send_json(200, {"count": len(items), "orders": items})
                return

            if route.startswith("/orders/"):
                oid = unquote(route[len("/orders/") :])
                if oid in orders_by_id:
                    self._send_json(200, orders_by_id[oid])
                else:
                    self._send_json(404, {"error": "order_not_found", "order_id": oid})
                return

            if route == "/check":
                try:
                    order_id = (qs.get("order_id") or ["ADHOC-1"])[0]
                    present_raw = (qs.get("image_present") or ["true"])[0]
                    image_present = parse_bool_flag(present_raw, "image_present")
                    width_px = parse_optional_pixel_dimension((qs.get("width_px") or [None])[0], "width_px")
                    height_px = parse_optional_pixel_dimension((qs.get("height_px") or [None])[0], "height_px")
                    print_w = parse_positive_decimal((qs.get("print_width_in") or [None])[0], "print_width_in")
                    print_h = parse_positive_decimal((qs.get("print_height_in") or [None])[0], "print_height_in")
                    min_ppi = parse_positive_decimal((qs.get("min_ppi") or ["300"])[0], "min_ppi")
                    result = evaluate_order(
                        order_id=order_id,
                        image_present=image_present,
                        image_width_px=width_px,
                        image_height_px=height_px,
                        print_width_in=print_w,
                        print_height_in=print_h,
                        min_ppi=min_ppi,
                    )
                except InputValidationError as exc:
                    self._send_json(400, {"error": "invalid_query", "detail": str(exc)})
                    return
                self._send_json(200, result)
                return

            self._send_json(404, {"error": "not_found", "path": route})

    return ThreadingHTTPServer((host, port), Handler)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pet_portrait_ops",
        description=(
            "Zero-dependency CLI and local JSON API for pet portrait print-readiness triage "
            "(pixel dimensions vs target print size and minimum PPI)."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_triage = sub.add_parser("triage", help="Validate and classify a CSV or JSON batch of print orders.")
    p_triage.add_argument("input", type=Path, help="Path to CSV or JSON print orders file.")
    p_triage.add_argument("--csv", type=Path, help="Write detailed triage CSV report.")
    p_triage.add_argument("--md", type=Path, help="Write Markdown summary report.")
    p_triage.add_argument("--json", type=Path, help="Write JSON triage report.")
    p_triage.add_argument("--workflow-json", type=Path, help="Write exact 6-field V2 n8n workflow output JSON.")
    p_triage.add_argument("--quiet", action="store_true", help="Suppress stdout summary.")
    p_triage.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 when any order is insufficient_resolution or manual_review.",
    )

    p_check = sub.add_parser("check", help="Evaluate a single portrait order from CLI flags.")
    p_check.add_argument("--order-id", default="ORD-CHECK", help="Order identifier.")
    p_check.add_argument("--image-present", default="true", help="true or false (default: true).")
    p_check.add_argument("--width-px", default=None, help="Image pixel width.")
    p_check.add_argument("--height-px", default=None, help="Image pixel height.")
    p_check.add_argument("--print-width-in", required=True, help="Target print width in inches.")
    p_check.add_argument("--print-height-in", required=True, help="Target print height in inches.")
    p_check.add_argument("--min-ppi", default="300", help="Minimum required PPI (default: 300).")
    p_check.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_matrix = sub.add_parser("matrix", help="Check one image resolution across standard print frame sizes.")
    p_matrix.add_argument("--width-px", required=True, help="Image pixel width.")
    p_matrix.add_argument("--height-px", required=True, help="Image pixel height.")
    p_matrix.add_argument("--min-ppi", default="300", help="Minimum required PPI (default: 300).")
    p_matrix.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_budget = sub.add_parser("budget", help="Resolve the studio ROI calculator CSV and payback period.")
    p_budget.add_argument("input", type=Path, help="Path to calculator CSV.")
    p_budget.add_argument(
        "--set",
        action="append",
        default=[],
        metavar="PARAM=VALUE",
        help="Override a calculator parameter (repeatable).",
    )
    p_budget.add_argument("--pack-price", default="79", help="Pack price in USD for payback math (default: 79).")
    p_budget.add_argument("--json", type=Path, help="Write JSON ROI report.")
    p_budget.add_argument("--md", type=Path, help="Write Markdown ROI report.")
    p_budget.add_argument("--quiet", action="store_true", help="Suppress stdout summary.")

    p_serve = sub.add_parser("serve", help="Serve triaged print orders over a local read-only JSON API.")
    p_serve.add_argument("input", type=Path, help="Path to CSV or JSON print orders file.")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1).")
    p_serve.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765).")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "triage":
            report = triage_file(args.input)
            if args.csv:
                write_triage_csv(args.csv, report["orders"])
            if args.md:
                args.md.parent.mkdir(parents=True, exist_ok=True)
                args.md.write_text(render_triage_markdown(report), encoding="utf-8")
            if args.json:
                args.json.parent.mkdir(parents=True, exist_ok=True)
                args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            if args.workflow_json:
                args.workflow_json.parent.mkdir(parents=True, exist_ok=True)
                args.workflow_json.write_text(
                    json.dumps(report["workflow_output"], indent=2) + "\n", encoding="utf-8"
                )
            if not args.quiet:
                print(render_triage_markdown(report), end="")
            if args.strict and (
                report["summary"]["insufficient_resolution"] > 0
                or report["summary"]["manual_review"] > 0
            ):
                return 1
            return 0

        if args.command == "check":
            res = evaluate_order(
                order_id=args.order_id,
                image_present=parse_bool_flag(args.image_present, "image_present"),
                image_width_px=parse_optional_pixel_dimension(args.width_px, "width_px"),
                image_height_px=parse_optional_pixel_dimension(args.height_px, "height_px"),
                print_width_in=parse_positive_decimal(args.print_width_in, "print_width_in"),
                print_height_in=parse_positive_decimal(args.print_height_in, "print_height_in"),
                min_ppi=parse_positive_decimal(args.min_ppi, "min_ppi"),
            )
            if args.json:
                print(json.dumps(res, indent=2))
            else:
                print(
                    f"{res['order_id']}: {res['print_status']} ({res['reason']}) | "
                    f"effective_ppi={res['effective_ppi']} required={res['required_min_ppi']} | "
                    f"queue={res['notion_view']}"
                )
            return 0 if res["print_status"] == "print_ready" else 1

        if args.command == "matrix":
            width_px = parse_positive_decimal(args.width_px, "width_px")
            height_px = parse_positive_decimal(args.height_px, "height_px")
            min_ppi = parse_positive_decimal(args.min_ppi, "min_ppi")
            mat = compute_print_matrix(width_px, height_px, min_ppi)
            if args.json:
                print(json.dumps(mat, indent=2))
            else:
                print(
                    f"Image {mat['image_width_px']}x{mat['image_height_px']} px at min {mat['required_min_ppi']} PPI "
                    f"(largest print_ready: {mat['largest_print_ready_size'] or 'none'}):"
                )
                for row in mat["sizes"]:
                    print(
                        f"  {row['size_label']:8s} -> {row['print_status']:23s} "
                        f"({row['effective_ppi']} PPI, {row['orientation_mode']})"
                    )
            return 0

        if args.command == "budget":
            overrides: dict[str, Decimal] = {}
            for item in args.set:
                if "=" not in item:
                    raise InputValidationError(f"Invalid --set entry {item!r}; expected PARAM=VALUE.")
                key, raw_val = item.split("=", 1)
                try:
                    overrides[normalize_header(key)] = Decimal(raw_val.strip().replace(",", ""))
                except InvalidOperation as exc:
                    raise InputValidationError(f"Invalid numeric value for --set {item!r}.") from exc
            pack_price = parse_positive_decimal(args.pack_price, "pack_price")
            budget = evaluate_budget_csv(args.input, overrides=overrides, pack_price_usd=pack_price)
            if args.json:
                args.json.parent.mkdir(parents=True, exist_ok=True)
                args.json.write_text(json.dumps(budget, indent=2) + "\n", encoding="utf-8")
            if args.md:
                args.md.parent.mkdir(parents=True, exist_ok=True)
                args.md.write_text(render_budget_markdown(budget), encoding="utf-8")
            if not args.quiet:
                print(render_budget_markdown(budget), end="")
            return 0

        if args.command == "serve":
            report = triage_file(args.input)
            server = make_http_server(report, host=args.host, port=args.port)
            print(
                f"Serving {report['summary']['orders_reviewed']} triaged orders on "
                f"http://{args.host}:{args.port} (press Ctrl+C to stop)"
            )
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                server.server_close()
            return 0

    except InputValidationError as exc:
        print(f"Validation error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
