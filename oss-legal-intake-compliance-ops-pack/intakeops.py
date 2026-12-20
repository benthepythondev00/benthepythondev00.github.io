#!/usr/bin/env python3
"""Legal intake backlog review CLI and local read-only JSON API.

Reads pending-review observations (CSV or JSON), validates every row, groups
readings by id and unit, compares consecutive readings and flags changes at or
above a threshold in either direction. A second command routes incomplete
matter intake submissions from the worksheet rule. A third resolves a raw-grid
time budget workbook. Zero dependencies, Python 3.9+.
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
from urllib.parse import unquote, urlparse

VERSION = "1.0.0"
TOOL_NAME = "intakeops"
PRODUCT_NAME = "Legal Intake & Compliance Ops Pack"
PRODUCT_TITLE = "Legal intake backlog review for n8n (manual kit)"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/umnkgs"
REPO_URL = "https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack"
ATTRIBUTION_URL = (
    PRODUCT_URL
    + "?utm_source=cli_report&utm_medium=oss_starter&utm_campaign=oss-legal-intake-compliance-ops-pack"
)

REQUIRED_COLUMNS = ("id", "metric_value", "captured_at")
ALIASES: Dict[str, Tuple[str, ...]] = {
    "id": ("id", "series_id", "record_id", "intake_team_id", "queue_id", "entity_id"),
    "entity_name": (
        "entity_name",
        "name",
        "label",
        "title",
        "entity",
        "team_name",
    ),
    "metric_value": (
        "metric_value",
        "value",
        "metric",
        "pending_reviews",
        "cases",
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

ROUTE_REQUIRED_COLUMNS = (
    "submission",
    "matter_ref",
    "duplicate",
    "form_complete",
    "owner_assigned",
)
ROUTE_ALIASES: Dict[str, Tuple[str, ...]] = {
    "submission": ("submission", "submission_id", "intake_id", "case_id"),
    "matter_ref": (
        "matter_ref",
        "matter_reference",
        "matter",
        "matter_id",
        "matter_number",
    ),
    "duplicate": ("duplicate", "is_duplicate", "duplicate_flag"),
    "form_complete": (
        "form_complete",
        "complete_form",
        "form_done",
        "intake_form_complete",
    ),
    "owner_assigned": ("owner_assigned", "has_owner", "owner_set", "assigned"),
    "expected_queue": ("expected_queue", "expected_route", "expected"),
}
QUEUE_ORDER = ("Duplicate", "Form", "Assign", "Review")
ROUTE_FLAG_ORDER = (
    "duplicate_submission",
    "incomplete_form",
    "unassigned_owner",
    "shared_matter",
    "expected_mismatch",
)
CELL_REF = re.compile(r"\$?([A-Z]+)\$?(\d+)")


class InputError(Exception):
    """Raised when input or a workbook cannot be processed without guessing."""


def attribution() -> Dict[str, Any]:
    return {
        "product": PRODUCT_TITLE,
        "pack": PRODUCT_NAME,
        "price_usd": "129.00",
        "starter_repo": REPO_URL,
        "paid_pack_url": ATTRIBUTION_URL,
    }


def normalize_header(name: Any) -> str:
    text = "" if name is None else str(name)
    text = text.strip().lstrip("\ufeff").lower()
    text = re.sub(r"[\s\-/]+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text.strip("_")


def canonical_for_header(name: Any, aliases: Optional[Dict[str, Tuple[str, ...]]] = None) -> Optional[str]:
    normalized = normalize_header(name)
    table = aliases or ALIASES
    for canonical, accepted in table.items():
        if normalized in accepted:
            return canonical
    return None


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def parse_timestamp(value: Any, field: str, line_no: int) -> Tuple[datetime, str]:
    text = _text(value)
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        try:
            parsed = datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError as exc:
            raise InputError(
                f"Line {line_no}: {field} must be an ISO 8601 date or timestamp, got {text!r}"
            ) from exc
        return parsed, text
    raw = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise InputError(
            f"Line {line_no}: {field} must be an ISO 8601 timestamp, got {text!r}"
        ) from exc
    if parsed.tzinfo is None:
        raise InputError(
            f"Line {line_no}: {field} must include a time zone, got {text!r}"
        )
    return parsed.astimezone(timezone.utc), text


def parse_positive_decimal(value: Any, field: str, line_no: int) -> Decimal:
    text = _text(value)
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    cleaned = text.replace(",", "")
    if cleaned.startswith("$"):
        cleaned = cleaned[1:].strip()
    try:
        number = Decimal(cleaned)
    except InvalidOperation as exc:
        raise InputError(
            f"Line {line_no}: {field} must be a positive number, got {text!r}"
        ) from exc
    if not number.is_finite() or number <= 0:
        raise InputError(
            f"Line {line_no}: {field} must be a positive number, got {text!r}"
        )
    return number


def parse_threshold(value: Any) -> Decimal:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise InputError(f"threshold must be a number, got {value!r}") from exc
    if not number.is_finite() or number < 0:
        raise InputError(f"threshold must be zero or greater, got {value!r}")
    return number


def round2(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def compact_decimal(value: Decimal) -> str:
    text = format(value.normalize(), "f")
    if text == "-0":
        return "0"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def json_number(value: Any) -> Any:
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)
    if isinstance(value, float):
        if value == int(value):
            return int(value)
        return value
    return value


def md_number(value: Any) -> str:
    if isinstance(value, int):
        return f"{value:,}"
    number = float(value)
    if number == int(number):
        return f"{int(number):,}"
    return f"{number:,.2f}".rstrip("0").rstrip(".")


def md_percent(value: Any) -> str:
    number = float(value)
    sign = "+" if number > 0 else ""
    return f"{sign}{number:.2f}%"


def read_input_text(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    target = Path(path)
    if not target.is_file():
        raise InputError(f"Input file not found: {path}")
    try:
        return target.read_text(encoding="utf-8")
    except OSError as exc:
        raise InputError(f"Cannot read {path}: {exc}") from exc


def _rows_from_json(text: str, path: str) -> List[Tuple[int, Dict[str, Any]]]:
    if path.lower().endswith((".jsonl", ".ndjson")):
        rows: List[Tuple[int, Dict[str, Any]]] = []
        for line_no, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                item = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise InputError(f"Line {line_no}: invalid JSON: {exc.msg}") from exc
            if not isinstance(item, dict):
                raise InputError(f"Line {line_no}: each JSONL row must be an object")
            rows.append((line_no, item))
        return rows
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(f"Invalid JSON input: {exc.msg}") from exc
    if isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict):
        items = None
        for key in ("rows", "observations", "submissions", "data", "items"):
            if isinstance(payload.get(key), list):
                items = payload[key]
                break
        if items is None:
            items = [payload]
    else:
        raise InputError("JSON input must be a list or an object with a rows array")
    rows = []
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise InputError(f"Line {index}: each JSON row must be an object")
        rows.append((index, item))
    return rows


def _rows_from_csv(text: str) -> Tuple[List[str], List[Tuple[int, List[str]]]]:
    reader = csv.reader(io.StringIO(text))
    header: Optional[List[str]] = None
    data: List[Tuple[int, List[str]]] = []
    for row in reader:
        if not row or all(cell.strip() == "" for cell in row):
            continue
        if header is None:
            header = row
            continue
        data.append((reader.line_num, row))
    if header is None:
        raise InputError("Input file is empty")
    return header, data


def _parse_table(
    path: str,
    aliases: Dict[str, Tuple[str, ...]],
    required: Sequence[str],
    empty_message: str,
) -> List[Tuple[int, Dict[str, Any]]]:
    text = read_input_text(path)
    if text.strip() == "":
        raise InputError("Input is empty")
    lower_path = path.lower()
    first = text.lstrip()[:1]
    is_json = lower_path.endswith((".json", ".jsonl", ".ndjson")) or first in ("{", "[")
    if is_json:
        raw_rows = _rows_from_json(text, path)
        if not raw_rows:
            raise InputError(empty_message)
        parsed: List[Tuple[int, Dict[str, Any]]] = []
        seen: Optional[set] = None
        for line_no, raw_row in raw_rows:
            mapped: Dict[str, Any] = {}
            for key, value in raw_row.items():
                canonical = canonical_for_header(key, aliases)
                if canonical is None:
                    continue
                if canonical in mapped:
                    raise InputError(
                        f"Line {line_no}: duplicate column mapping for {canonical}"
                    )
                mapped[canonical] = value
            if seen is None:
                seen = set(mapped)
            parsed.append((line_no, mapped))
        present = set(seen or ())
        missing = [column for column in required if column not in present]
        if missing:
            raise InputError("Missing required column(s): " + ", ".join(missing))
        return parsed
    header, data = _rows_from_csv(text)
    if len(data) == 0:
        raise InputError(empty_message)
    mapping: Dict[str, int] = {}
    for index, name in enumerate(header):
        canonical = canonical_for_header(name, aliases)
        if canonical is None:
            continue
        if canonical in mapping:
            raise InputError(f"Duplicate column mapping for {canonical}")
        mapping[canonical] = index
    missing = [column for column in required if column not in mapping]
    if missing:
        raise InputError("Missing required column(s): " + ", ".join(missing))
    parsed = []
    for line_no, row in data:
        if len(row) != len(header):
            raise InputError(
                f"Line {line_no}: expected {len(header)} columns, got {len(row)}"
            )
        mapped = {
            canonical: row[index]
            for canonical, index in mapping.items()
            if index < len(row)
        }
        parsed.append((line_no, mapped))
    return parsed


def parse_observations(path: str) -> Tuple[List[Dict[str, Any]], int]:
    rows = _parse_table(
        path, ALIASES, REQUIRED_COLUMNS, "Input has a header row but no observations"
    )
    observations: List[Dict[str, Any]] = []
    grouped: Dict[Tuple[str, str], Dict[datetime, Dict[str, Any]]] = {}
    series_entity: Dict[Tuple[str, str], str] = {}
    duplicates_skipped = 0
    for line_no, row in rows:
        row_id = _text(row.get("id"))
        if row_id == "":
            raise InputError(f"Line {line_no}: id is required")
        entity_name = _text(row.get("entity_name"))
        if entity_name == "":
            entity_name = row_id
        unit = _text(row.get("unit"))
        if unit == "":
            unit = _text(row.get("currency")).upper()
        if unit == "":
            unit = "default"
        metric_value = parse_positive_decimal(row.get("metric_value"), "metric_value", line_no)
        captured_dt, captured_text = parse_timestamp(row.get("captured_at"), "captured_at", line_no)
        key = (row_id, unit)
        existing_entity = series_entity.get(key)
        if existing_entity is None:
            series_entity[key] = entity_name
        elif existing_entity != entity_name:
            raise InputError(
                f"Line {line_no}: entity_name changed inside series {row_id} ({unit})"
            )
        observation = {
            "line": line_no,
            "id": row_id,
            "entity_name": entity_name,
            "metric_value": metric_value,
            "unit": unit,
            "captured_at": captured_text,
            "captured_dt": captured_dt,
        }
        points = grouped.setdefault(key, {})
        existing = points.get(captured_dt)
        if existing is not None:
            if existing["metric_value"] == metric_value and existing["entity_name"] == entity_name:
                duplicates_skipped += 1
                continue
            raise InputError(
                f"Line {line_no}: conflicting metric_value for {row_id} ({unit}) at {captured_text}"
            )
        points[captured_dt] = observation
        observations.append(observation)
    if not observations:
        raise InputError("Input has no observations")
    return observations, duplicates_skipped


def build_review(
    observations: List[Dict[str, Any]],
    duplicates_skipped: int = 0,
    threshold: float = 10.0,
) -> Dict[str, Any]:
    threshold_dec = parse_threshold(threshold)
    grouped: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for observation in observations:
        grouped.setdefault((observation["id"], observation["unit"]), []).append(observation)

    all_changes: List[Dict[str, Any]] = []
    material_changes: List[Dict[str, Any]] = []
    series_list: List[Dict[str, Any]] = []
    for row_id, unit in sorted(grouped):
        readings = sorted(grouped[(row_id, unit)], key=lambda item: item["captured_dt"])
        series_changes = 0
        for index in range(1, len(readings)):
            previous = readings[index - 1]
            current = readings[index]
            raw_change = (
                (current["metric_value"] - previous["metric_value"])
                / previous["metric_value"]
                * Decimal(100)
            )
            rounded = round2(raw_change)
            direction = "increase" if raw_change > 0 else "decrease" if raw_change < 0 else "flat"
            change = {
                "id": current["id"],
                "entity_name": current["entity_name"],
                "metric_value": json_number(current["metric_value"]),
                "unit": unit,
                "captured_at": current["captured_at"],
                "previous": json_number(previous["metric_value"]),
                "change_percent": json_number(rounded),
                "direction": direction,
                "summary": (
                    f"{current['id']} {md_percent(json_number(rounded))} "
                    f"({previous['captured_at']} -> {current['captured_at']})"
                ),
            }
            all_changes.append(change)
            if abs(raw_change) >= threshold_dec:
                material_changes.append(change)
                series_changes += 1
        first = readings[0]
        last = readings[-1]
        series_change = round2(
            (last["metric_value"] - first["metric_value"])
            / first["metric_value"]
            * Decimal(100)
        )
        series_list.append(
            {
                "id": row_id,
                "entity_name": first["entity_name"],
                "unit": unit,
                "readings": len(readings),
                "comparisons": len(readings) - 1,
                "flag_count": series_changes,
                "first_captured_at": first["captured_at"],
                "last_captured_at": last["captured_at"],
                "first_metric_value": json_number(first["metric_value"]),
                "last_metric_value": json_number(last["metric_value"]),
                "change_percent": json_number(series_change),
            }
        )

    increases = [change for change in material_changes if change["direction"] == "increase"]
    decreases = [change for change in material_changes if change["direction"] == "decrease"]
    top_increase = None
    if increases:
        top = max(increases, key=lambda item: float(item["change_percent"]))
        top_increase = {
            "id": top["id"],
            "entity_name": top["entity_name"],
            "unit": top["unit"],
            "captured_at": top["captured_at"],
            "change_percent": top["change_percent"],
        }
    top_decrease = None
    if decreases:
        bottom = min(decreases, key=lambda item: float(item["change_percent"]))
        top_decrease = {
            "id": bottom["id"],
            "entity_name": bottom["entity_name"],
            "unit": bottom["unit"],
            "captured_at": bottom["captured_at"],
            "change_percent": bottom["change_percent"],
        }
    summary = {
        "observations": len(observations),
        "series": len(series_list),
        "comparisons": len(all_changes),
        "material_changes": len(material_changes),
        "within_threshold": len(all_changes) - len(material_changes),
        "duplicates_skipped": duplicates_skipped,
        "increases": len(increases),
        "decreases": len(decreases),
        "top_increase": top_increase,
        "top_decrease": top_decrease,
    }
    return {
        "generated_by": f"{TOOL_NAME} {VERSION}",
        "product": PRODUCT_TITLE,
        "threshold_percent": json_number(threshold_dec),
        "summary": summary,
        "series": series_list,
        "changes": material_changes,
        "all_changes": all_changes,
        "observations": observations,
        "attribution": attribution(),
    }


def review_file(path: str, threshold: float = 10.0) -> Dict[str, Any]:
    observations, duplicates = parse_observations(path)
    return build_review(observations, duplicates_skipped=duplicates, threshold=threshold)


def report_for_json(report: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "generated_by": report["generated_by"],
        "product": report["product"],
        "threshold_percent": report["threshold_percent"],
        "summary": report["summary"],
        "series": report["series"],
        "changes": report["changes"],
        "attribution": report["attribution"],
    }


def flags_csv_text(changes: Sequence[Dict[str, Any]]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(FLAG_COLUMNS)
    for change in changes:
        writer.writerow(
            [
                change["id"],
                change["entity_name"],
                compact_decimal(Decimal(str(change["metric_value"]))),
                change["unit"],
                change["captured_at"],
                compact_decimal(Decimal(str(change["previous"]))),
                compact_decimal(Decimal(str(change["change_percent"]))),
            ]
        )
    return buffer.getvalue()


def render_markdown(report: Dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Legal Intake Backlog Change Review",
        "",
        f"- Threshold: {compact_decimal(Decimal(str(report['threshold_percent'])))}%",
        f"- Observations: {summary['observations']}",
        f"- Series: {summary['series']}",
        f"- Comparisons: {summary['comparisons']}",
        f"- Material changes: {summary['material_changes']}",
        f"- Within threshold: {summary['within_threshold']}",
        f"- Duplicate observations skipped: {summary['duplicates_skipped']}",
        f"- Increases: {summary['increases']}, decreases: {summary['decreases']}",
    ]
    top_up = summary["top_increase"]
    top_down = summary["top_decrease"]
    if top_up:
        lines.append(
            f"- Top increase: {top_up['id']} {md_percent(top_up['change_percent'])}"
        )
    else:
        lines.append("- Top increase: none")
    if top_down:
        lines.append(
            f"- Top decrease: {top_down['id']} {md_percent(top_down['change_percent'])}"
        )
    else:
        lines.append("- Top decrease: none")
    lines.append("")
    changes = report["changes"]
    if not changes:
        lines.append("No material changes at or above the threshold.")
        return "\n".join(lines) + "\n"
    lines.append("| ID | Entity | Unit | Captured at | Previous | Metric value | Change % |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- |")
    for change in changes:
        lines.append(
            "| {id} | {entity} | {unit} | {captured} | {previous} | {value} | {percent} |".format(
                id=change["id"],
                entity=change["entity_name"],
                unit=change["unit"],
                captured=change["captured_at"],
                previous=md_number(change["previous"]),
                value=md_number(change["metric_value"]),
                percent=md_percent(change["change_percent"]),
            )
        )
    return "\n".join(lines) + "\n"


def parse_route_flag(value: Any, field: str, line_no: int) -> int:
    text = _text(value).lower()
    if text in ("1", "true", "yes", "y"):
        return 1
    if text in ("0", "false", "no", "n"):
        return 0
    raise InputError(f"Line {line_no}: {field} must be 0 or 1, got {_text(value)!r}")


def route_queue(duplicate: int, form_complete: int, owner_assigned: int) -> str:
    if duplicate == 1:
        return "Duplicate"
    if form_complete == 0:
        return "Form"
    if owner_assigned == 0:
        return "Assign"
    return "Review"


def parse_route_rows(path: str) -> List[Dict[str, Any]]:
    rows = _parse_table(
        path, ROUTE_ALIASES, ROUTE_REQUIRED_COLUMNS, "Input has a header row but no submissions"
    )
    parsed: List[Dict[str, Any]] = []
    seen_submissions: set = set()
    for line_no, row in rows:
        submission = _text(row.get("submission"))
        if submission == "":
            raise InputError(f"Line {line_no}: submission is required")
        if submission in seen_submissions:
            raise InputError(f"Line {line_no}: duplicate submission id {submission}")
        seen_submissions.add(submission)
        matter_ref = _text(row.get("matter_ref"))
        if matter_ref == "":
            raise InputError(f"Line {line_no}: matter_ref is required")
        duplicate = parse_route_flag(row.get("duplicate"), "duplicate", line_no)
        form_complete = parse_route_flag(row.get("form_complete"), "form_complete", line_no)
        owner_assigned = parse_route_flag(row.get("owner_assigned"), "owner_assigned", line_no)
        expected_queue = _text(row.get("expected_queue"))
        if expected_queue and expected_queue not in QUEUE_ORDER:
            raise InputError(
                f"Line {line_no}: expected_queue must be one of {', '.join(QUEUE_ORDER)}"
            )
        queue = route_queue(duplicate, form_complete, owner_assigned)
        flags: List[str] = []
        if duplicate == 1:
            flags.append("duplicate_submission")
        if form_complete == 0:
            flags.append("incomplete_form")
        if owner_assigned == 0:
            flags.append("unassigned_owner")
        if expected_queue and expected_queue != queue:
            flags.append("expected_mismatch")
        parsed.append(
            {
                "line": line_no,
                "submission": submission,
                "matter_ref": matter_ref,
                "duplicate": duplicate,
                "form_complete": form_complete,
                "owner_assigned": owner_assigned,
                "queue": queue,
                "expected_queue": expected_queue,
                "flags": flags,
            }
        )
    if not parsed:
        raise InputError("Input has no submissions")
    return parsed


def build_route(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    matter_order: List[str] = []
    matter_submissions: Dict[str, List[str]] = {}
    for row in rows:
        ref = row["matter_ref"]
        if ref not in matter_submissions:
            matter_order.append(ref)
            matter_submissions[ref] = []
        matter_submissions[ref].append(row["submission"])
    matters = [
        {
            "matter_ref": ref,
            "count": len(matter_submissions[ref]),
            "submissions": list(matter_submissions[ref]),
            "shared": len(matter_submissions[ref]) > 1,
        }
        for ref in matter_order
    ]
    shared_refs = {item["matter_ref"] for item in matters if item["shared"]}
    output_rows: List[Dict[str, Any]] = []
    queue_counts = {queue: 0 for queue in QUEUE_ORDER}
    for row in rows:
        flags = list(row["flags"])
        if row["matter_ref"] in shared_refs and "shared_matter" not in flags:
            if "expected_mismatch" in flags:
                flags.insert(flags.index("expected_mismatch"), "shared_matter")
            else:
                flags.append("shared_matter")
        queue_counts[row["queue"]] += 1
        output_rows.append(
            {
                "line": row["line"],
                "submission": row["submission"],
                "matter_ref": row["matter_ref"],
                "duplicate": row["duplicate"],
                "form_complete": row["form_complete"],
                "owner_assigned": row["owner_assigned"],
                "queue": row["queue"],
                "expected_queue": row["expected_queue"],
                "flags": flags,
            }
        )
    summary = {
        "submissions": len(rows),
        "matters": len(matters),
        "shared_matters": len(shared_refs),
        "queues": queue_counts,
        "duplicate_submissions": sum(1 for row in rows if row["duplicate"] == 1),
        "incomplete_forms": sum(1 for row in rows if row["form_complete"] == 0),
        "unassigned_owners": sum(1 for row in rows if row["owner_assigned"] == 0),
        "expected_checked": sum(1 for row in rows if row["expected_queue"]),
        "expected_mismatches": sum(
            1
            for row in rows
            if row["expected_queue"] and row["expected_queue"] != row["queue"]
        ),
    }
    return {
        "generated_by": f"{TOOL_NAME} {VERSION}",
        "product": PRODUCT_TITLE,
        "summary": summary,
        "matters": matters,
        "rows": output_rows,
        "attribution": attribution(),
    }


def route_file(path: str) -> Dict[str, Any]:
    rows = parse_route_rows(path)
    return build_route(rows)


def route_report_for_json(report: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "generated_by": report["generated_by"],
        "product": report["product"],
        "summary": report["summary"],
        "matters": report["matters"],
        "rows": report["rows"],
        "attribution": report["attribution"],
    }


def routes_csv_text(report: Dict[str, Any]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(
        [
            "submission",
            "matter_ref",
            "duplicate",
            "form_complete",
            "owner_assigned",
            "queue",
            "expected_queue",
            "flags",
        ]
    )
    for row in report["rows"]:
        writer.writerow(
            [
                row["submission"],
                row["matter_ref"],
                row["duplicate"],
                row["form_complete"],
                row["owner_assigned"],
                row["queue"],
                row["expected_queue"],
                ",".join(row["flags"]),
            ]
        )
    return buffer.getvalue()


def render_route_markdown(report: Dict[str, Any]) -> str:
    summary = report["summary"]
    queues = summary["queues"]
    lines = [
        "# Legal Intake Backlog Routing",
        "",
        f"- Submissions: {summary['submissions']}",
        f"- Matters: {summary['matters']}",
        f"- Shared matters: {summary['shared_matters']}",
        (
            "- Queues: "
            f"Duplicate {queues['Duplicate']}, Form {queues['Form']}, "
            f"Assign {queues['Assign']}, Review {queues['Review']}"
        ),
        f"- Duplicate submissions: {summary['duplicate_submissions']}",
        f"- Incomplete forms: {summary['incomplete_forms']}",
        f"- Unassigned owners: {summary['unassigned_owners']}",
        f"- Expected queue checks: {summary['expected_checked']}",
        f"- Expected queue mismatches: {summary['expected_mismatches']}",
        "",
        "| Submission | Matter | Duplicate | Form complete | Owner assigned | Queue | Flags |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            "| {submission} | {matter} | {duplicate} | {form} | {owner} | {queue} | {flags} |".format(
                submission=row["submission"],
                matter=row["matter_ref"],
                duplicate=row["duplicate"],
                form=row["form_complete"],
                owner=row["owner_assigned"],
                queue=row["queue"],
                flags=", ".join(row["flags"]),
            )
        )
    return "\n".join(lines) + "\n"


def write_text(path: Optional[str], content: str) -> None:
    if not path:
        return
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def cmd_review(args: argparse.Namespace) -> int:
    report = review_file(args.input, threshold=args.threshold)
    if args.csv:
        write_text(args.csv, flags_csv_text(report["changes"]))
    markdown = render_markdown(report)
    if args.md:
        write_text(args.md, markdown)
    if args.json:
        write_text(args.json, json.dumps(report_for_json(report), indent=2) + "\n")
    if not args.quiet:
        sys.stdout.write(markdown)
    if args.strict and report["summary"]["material_changes"] > 0:
        return 1
    return 0


def cmd_route(args: argparse.Namespace) -> int:
    report = route_file(args.input)
    if args.csv:
        write_text(args.csv, routes_csv_text(report))
    markdown = render_route_markdown(report)
    if args.md:
        write_text(args.md, markdown)
    if args.json:
        write_text(args.json, json.dumps(route_report_for_json(report), indent=2) + "\n")
    if not args.quiet:
        sys.stdout.write(markdown)
    summary = report["summary"]
    if args.strict and (
        summary["expected_mismatches"] > 0
        or any(row["queue"] != "Review" for row in report["rows"])
    ):
        return 1
    return 0


def column_index(letters: str) -> int:
    number = 0
    for char in letters:
        number = number * 26 + (ord(char) - ord("A") + 1)
    return number - 1


def column_letters(index: int) -> str:
    letters = ""
    current = index + 1
    while current > 0:
        current, remainder = divmod(current - 1, 26)
        letters = chr(ord("A") + remainder) + letters
    return letters


def _cell_name(row_index: int, col_index: int) -> str:
    return f"{column_letters(col_index)}{row_index}"


def _arithmetic(expression: str) -> float:
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise InputError("Unsupported formula syntax") from exc

    def walk(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, (int, float))
            and not isinstance(node.value, bool)
        ):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = walk(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and isinstance(
            node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)
        ):
            left = walk(node.left)
            right = walk(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if right == 0:
                raise InputError("Division by zero in formula")
            return left / right
        raise InputError("Unsupported formula operation")

    return walk(tree)


def load_grid(path: str) -> List[List[str]]:
    text = read_input_text(path)
    reader = csv.reader(io.StringIO(text))
    grid = [row for row in reader]
    while grid and not any(cell.strip() for cell in grid[-1]):
        grid.pop()
    if not grid:
        raise InputError(f"Workbook is empty: {path}")
    return grid


def _format_override(value: float) -> str:
    if not math.isfinite(value):
        raise InputError("Override value must be a finite number")
    text = format(Decimal(str(value)), "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def resolve_budget_grid(
    grid: List[List[str]], overrides: Optional[Dict[str, float]] = None
) -> Dict[str, Any]:
    cells: Dict[str, str] = {}
    label_cells: Dict[str, str] = {}
    for row_index, row in enumerate(grid, 1):
        for col_index, value in enumerate(row):
            cells[_cell_name(row_index, col_index)] = value.strip()
        if row_index > 1 and row and row[0].strip():
            label_cells[row[0].strip()] = _cell_name(row_index, 1)
    for label, value in (overrides or {}).items():
        if label not in label_cells:
            raise InputError(f"Unknown input label: {label}")
        cells[label_cells[label]] = _format_override(value)

    memo: Dict[str, float] = {}
    visiting: set = set()

    def evaluate(ref: str) -> float:
        if ref in memo:
            return memo[ref]
        if ref in visiting:
            raise InputError(f"Circular formula reference at {ref}")
        raw = cells.get(ref)
        if raw is None or raw == "":
            raise InputError(f"Cell {ref} is empty")
        if raw.startswith("="):
            visiting.add(ref)
            expression = CELL_REF.sub(
                lambda match: repr(evaluate(match.group(0).replace("$", ""))),
                raw[1:],
            )
            value = _arithmetic(expression)
            visiting.remove(ref)
        else:
            try:
                value = float(raw)
            except ValueError as exc:
                raise InputError(f"Cell {ref} is not a number or formula: {raw}") from exc
            if not math.isfinite(value):
                raise InputError(f"Cell {ref} is not a finite number")
        memo[ref] = value
        return value

    values: Dict[str, float] = {}
    for row_index, row in enumerate(grid, 1):
        if row_index == 1 or not row:
            continue
        label = row[0].strip()
        if not label:
            continue
        value = evaluate(label_cells[label])
        values[label] = round(value, 2) if label == "net_usd" else value
    formula = ""
    if "net_usd" in label_cells:
        formula = cells.get(label_cells["net_usd"], "")
    return {"values": values, "formula": formula}


def cmd_budget(args: argparse.Namespace) -> int:
    overrides: Dict[str, float] = {}
    for item in args.set or []:
        if "=" not in item:
            raise InputError(f"--set expects label=value, got {item!r}")
        label, raw = item.split("=", 1)
        label = label.strip()
        try:
            overrides[label] = float(raw)
        except ValueError as exc:
            raise InputError(f"Override for {label} must be a number, got {raw!r}") from exc
        if not math.isfinite(overrides[label]):
            raise InputError(f"Override for {label} must be finite")
    grid = load_grid(args.input)
    resolved = resolve_budget_grid(grid, overrides)
    payload = {
        "generated_by": f"{TOOL_NAME} {VERSION}",
        "workbook": str(args.input),
        "formula": resolved["formula"],
        "values": resolved["values"],
        "attribution": attribution(),
    }
    if args.json:
        write_text(args.json, json.dumps(payload, indent=2) + "\n")
    if not args.quiet:
        sys.stdout.write(json.dumps(payload, indent=2) + "\n")
    return 0


def schema_payload() -> Dict[str, Any]:
    return {
        "tool": TOOL_NAME,
        "version": VERSION,
        "required_columns": list(REQUIRED_COLUMNS),
        "aliases": {key: list(value) for key, value in ALIASES.items()},
        "flag_columns": list(FLAG_COLUMNS),
        "default_threshold_percent": 10,
        "rules": [
            "Group readings by id and unit, then order them by captured_at in UTC.",
            "Compare each reading with the previous one in its series.",
            "change_percent = (metric_value - previous) / previous * 100, rounded half-up to 2 decimals.",
            "Flag a change when its absolute percent change is at or above the threshold in either direction.",
            "metric_value must be a finite number greater than 0.",
            "captured_at must be an ISO 8601 date or timestamp; datetimes need a time zone.",
            "Identical duplicate readings at one timestamp are skipped and counted; conflicting values at one timestamp stop the run with the line number.",
            "route uses the worksheet rule: duplicate=1 -> Duplicate; form_complete=0 -> Form; owner_assigned=0 -> Assign; otherwise Review.",
        ],
        "routes": [
            "/health",
            "/schema",
            "/summary",
            "/observations",
            "/observations/{id}",
            "/series",
            "/changes",
        ],
        "routing": {
            "required_columns": list(ROUTE_REQUIRED_COLUMNS),
            "aliases": {key: list(value) for key, value in ROUTE_ALIASES.items()},
            "queues": list(QUEUE_ORDER),
            "rule": "IF duplicate=1 THEN Duplicate ELSE IF form_complete=0 THEN Form ELSE IF owner_assigned=0 THEN Assign ELSE Review",
        },
    }


def build_api_state(report: Dict[str, Any]) -> Dict[str, Any]:
    observations = []
    for observation in sorted(
        report["observations"],
        key=lambda item: (item["id"], item["unit"], item["captured_dt"]),
    ):
        observations.append(
            {
                "row": observation["line"],
                "id": observation["id"],
                "entity_name": observation["entity_name"],
                "metric_value": json_number(observation["metric_value"]),
                "unit": observation["unit"],
                "captured_at": observation["captured_at"],
            }
        )
    return {
        "schema": schema_payload(),
        "summary": {
            "generated_by": report["generated_by"],
            "threshold_percent": report["threshold_percent"],
            "summary": report["summary"],
            "attribution": report["attribution"],
        },
        "observations": observations,
        "series": report["series"],
        "changes": {
            "threshold_percent": report["threshold_percent"],
            "count": len(report["changes"]),
            "changes": report["changes"],
        },
    }


class IntakeHandler(BaseHTTPRequestHandler):
    api_state: Dict[str, Any] = {}

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        body = (json.dumps(payload, indent=2) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _route(self) -> Tuple[int, Dict[str, Any]]:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        state = self.api_state
        if path == "/health":
            return 200, {"status": "ok", "tool": TOOL_NAME, "version": VERSION}
        if path == "/schema":
            return 200, state["schema"]
        if path == "/summary":
            return 200, state["summary"]
        if path == "/observations":
            return 200, {"count": len(state["observations"]), "observations": state["observations"]}
        if path.startswith("/observations/"):
            row_id = unquote(path[len("/observations/"):])
            matching = [item for item in state["observations"] if item["id"] == row_id]
            if not matching:
                return 404, {"error": "not_found", "id": row_id}
            return 200, {"id": row_id, "count": len(matching), "observations": matching}
        if path == "/series":
            return 200, {"count": len(state["series"]), "series": state["series"]}
        if path == "/changes":
            return 200, state["changes"]
        return 404, {"error": "not_found"}

    def do_GET(self) -> None:  # noqa: N802
        status, payload = self._route()
        self._send_json(status, payload)

    def _method_not_allowed(self) -> None:
        self.send_response(405)
        body = json.dumps({"error": "method_not_allowed", "allowed": ["GET"]}).encode("utf-8")
        self.send_header("Allow", "GET")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_POST = _method_not_allowed  # noqa: N815
    do_PUT = _method_not_allowed  # noqa: N815
    do_PATCH = _method_not_allowed  # noqa: N815
    do_DELETE = _method_not_allowed  # noqa: N815


def build_server(
    input_path: str, port: int = 0, threshold: float = 10.0, host: str = "127.0.0.1"
) -> Tuple[ThreadingHTTPServer, Dict[str, Any]]:
    report = review_file(input_path, threshold=threshold)
    state = build_api_state(report)
    handler = type("BoundIntakeHandler", (IntakeHandler,), {"api_state": state})
    server = ThreadingHTTPServer((host, port), handler)
    return server, state


def cmd_serve(args: argparse.Namespace) -> int:
    server, state = build_server(args.input, port=args.port, threshold=args.threshold)
    port = server.server_address[1]
    sys.stdout.write(
        f"Serving {state['summary']['summary']['observations']} observations on http://127.0.0.1:{port}\n"
    )
    sys.stdout.flush()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def cmd_scaffold(args: argparse.Namespace) -> int:
    target = Path(args.dir)
    source_dir = Path(__file__).resolve().parent / "examples"
    files = (
        "intake_team_sample.csv",
        "expected_flags.csv",
        "sample_observations.csv",
        "pack_schema_sample.csv",
        "intake_worksheet.csv",
        "expected_queues.csv",
        "time_budget_template.csv",
    )
    targets = [target / name for name in files]
    if not args.force:
        existing = [str(path) for path in targets if path.exists()]
        if existing:
            raise InputError(
                "Refusing to overwrite existing files without --force: " + ", ".join(existing)
            )
    target.mkdir(parents=True, exist_ok=True)
    written = []
    for name, dest in zip(files, targets):
        source = source_dir / name
        if not source.is_file():
            raise InputError(f"Bundled example missing: {source}")
        dest.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        written.append(str(dest))
    sys.stdout.write(json.dumps({"dir": str(target), "files": written}, indent=2) + "\n")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=TOOL_NAME,
        description="Review legal intake backlog observations, route intake submissions and serve local JSON.",
    )
    parser.add_argument("--version", action="version", version=f"{TOOL_NAME} {VERSION}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    review = subparsers.add_parser(
        "review", help="Validate observations and flag material percent changes"
    )
    review.add_argument("input", help="Path to a CSV or JSON export, or - for stdin")
    review.add_argument(
        "--threshold",
        type=float,
        default=10.0,
        help="Minimum absolute percent change to flag (default: 10)",
    )
    review.add_argument("--csv", default=None, help="Write material changes to this CSV path")
    review.add_argument("--md", default=None, help="Write the Markdown summary to this path")
    review.add_argument("--json", default=None, help="Write the JSON report to this path")
    review.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary")
    review.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 when at least one material change is flagged",
    )
    review.set_defaults(func=cmd_review)

    route = subparsers.add_parser(
        "route", help="Route incomplete matter intake submissions to next administrative queues"
    )
    route.add_argument("input", help="Path to a CSV or JSON worksheet export, or - for stdin")
    route.add_argument("--csv", default=None, help="Write routed submissions to this CSV path")
    route.add_argument("--md", default=None, help="Write the Markdown summary to this path")
    route.add_argument("--json", default=None, help="Write the JSON report to this path")
    route.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary")
    route.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 when a submission needs a follow-up queue or an expected_queue does not match",
    )
    route.set_defaults(func=cmd_route)

    budget = subparsers.add_parser(
        "budget", help="Resolve the raw-grid time budget workbook formula"
    )
    budget.add_argument("input", help="Path to a raw-grid CSV workbook, or - for stdin")
    budget.add_argument(
        "--set",
        action="append",
        default=[],
        metavar="LABEL=VALUE",
        help="Override an input cell by its row label (repeatable)",
    )
    budget.add_argument("--json", default=None, help="Write the resolved workbook JSON to this path")
    budget.add_argument("--quiet", action="store_true", help="Do not print the JSON result")
    budget.set_defaults(func=cmd_budget)

    serve = subparsers.add_parser(
        "serve", help="Serve review results from a local read-only JSON API"
    )
    serve.add_argument("input", help="Path to a CSV or JSON observations export")
    serve.add_argument("--port", type=int, default=8765, help="Port on 127.0.0.1 (default: 8765)")
    serve.add_argument(
        "--threshold",
        type=float,
        default=10.0,
        help="Minimum absolute percent change to flag (default: 10)",
    )
    serve.set_defaults(func=cmd_serve)

    scaffold = subparsers.add_parser(
        "scaffold", help="Copy the example CSV files into a workspace directory"
    )
    scaffold.add_argument("dir")
    scaffold.add_argument("--force", action="store_true")
    scaffold.set_defaults(func=cmd_scaffold)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except InputError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2
    except BrokenPipeError:
        return 0


if __name__ == "__main__":
    sys.exit(main())
