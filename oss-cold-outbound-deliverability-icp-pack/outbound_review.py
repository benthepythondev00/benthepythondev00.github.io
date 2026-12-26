#!/usr/bin/env python3
"""Local outbound delivery review CLI and read-only JSON API.

Reads a CSV of hard-bounce or other outbound delivery readings, validates every
row, compares consecutive readings per id and unit, flags changes at or above
the threshold (default 10 percent) in either direction and serves the reviewed
rows from a local read-only HTTP API.

Zero dependencies, Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlparse

VERSION = "1.0.0"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/pnyxfw"
PRODUCT_PRICE_USD = 99

REQUIRED_COLUMNS = ("id", "metric_value", "captured_at")
CORE_COLUMNS = ("id", "entity_name", "unit", "metric_value", "captured_at")
OPTIONAL_COLUMNS = ("entity_name", "unit", "currency")
COMPUTED_COLUMNS = (
    "previous_metric_value",
    "change_percent",
    "direction",
    "material_change",
    "flags",
)
DEFAULT_MIN_PERCENT = 10.0
CENT = Decimal("0.01")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "Outbound delivery observation row",
    "type": "object",
    "required": ["id", "metric_value", "captured_at"],
    "properties": {
        "id": {
            "type": "string",
            "minLength": 1,
            "description": "Series identifier, for example a sending domain or partner cohort id.",
        },
        "entity_name": {
            "type": "string",
            "description": "Display name held constant inside one series. Defaults to id.",
        },
        "unit": {
            "type": "string",
            "description": "Unit for the reading, for example hard_bounces. Defaults to currency when unit is blank.",
        },
        "metric_value": {
            "type": "number",
            "minimum": 0,
            "description": "Reading value for the series at captured_at. Plain, comma grouped or dollar prefixed numbers are accepted.",
        },
        "captured_at": {
            "type": "string",
            "description": "YYYY-MM-DD date or ISO 8601 datetime with a timezone (Z or +/-HH:MM).",
        },
        "currency": {
            "type": "string",
            "description": "Optional currency code used as the unit when the unit column is blank or absent.",
        },
    },
    "additionalProperties": True,
    "x-review-rules": {
        "series_key": ["id", "unit"],
        "threshold_percent": DEFAULT_MIN_PERCENT,
        "change_percent_formula": "(metric_value - previous_metric_value) / previous_metric_value * 100",
        "material_change": "yes when the absolute raw percent change is at or above the threshold",
        "duplicate_observations": "Exact duplicate rows at one timestamp and value collapse into one row flagged duplicate_observation",
        "conflicting_observations": "Two different values at one timestamp in one series stop the run with the CSV line number and exit code 2",
        "zero_previous_value": "A change from 0 to a positive value has no percent change, is flagged material_change and from_zero, and carries a null change_percent",
    },
}


class InputError(Exception):
    """Raised when the CSV or its values cannot be processed without guessing."""


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _round2(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _float_or_none(value: Optional[Decimal]) -> Optional[float]:
    return None if value is None else float(_round2(value))


def _check_threshold(value: float) -> float:
    if value != value or value in (float("inf"), float("-inf")):
        raise InputError("--min-percent must be a finite number")
    if value < 0:
        raise InputError("--min-percent must be 0 or greater")
    return float(value)


def parse_number(value: Any, field: str, line_no: int, *, allow_zero: bool = True) -> Decimal:
    text = _text(value)
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    cleaned = text.replace("$", "").replace(",", "").strip()
    try:
        number = Decimal(cleaned)
    except InvalidOperation:
        raise InputError(f"Line {line_no}: {field} must be a number, got {text!r}") from None
    if not number.is_finite():
        raise InputError(f"Line {line_no}: {field} must be a finite number, got {text!r}")
    if number < 0:
        raise InputError(f"Line {line_no}: {field} must be 0 or greater, got {text!r}")
    if not allow_zero and number == 0:
        raise InputError(f"Line {line_no}: {field} must be greater than 0, got {text!r}")
    return number


def parse_timestamp(value: Any, field: str, line_no: int) -> Tuple[datetime, str]:
    text = _text(value)
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    if DATE_RE.match(text):
        try:
            parsed = datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            raise InputError(f"Line {line_no}: {field} must be a valid date, got {text!r}") from None
        return parsed, parsed.strftime("%Y-%m-%dT%H:%M:%SZ")
    parse_text = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
    try:
        parsed_dt = datetime.fromisoformat(parse_text)
    except ValueError:
        raise InputError(
            f"Line {line_no}: {field} must be an ISO 8601 date or timestamp with a timezone, got {text!r}"
        ) from None
    if parsed_dt.tzinfo is None or parsed_dt.utcoffset() is None:
        raise InputError(
            f"Line {line_no}: {field} must include a timezone (Z or +/-HH:MM), got {text!r}"
        )
    utc = parsed_dt.astimezone(timezone.utc)
    canonical = utc.isoformat().replace("+00:00", "Z")
    return utc, canonical


def _require_text(raw: Dict[str, Any], field: str, line_no: int) -> str:
    text = _text(raw.get(field))
    if not text:
        raise InputError(f"Line {line_no}: {field} is required")
    return text


def load_rows(csv_path: Path) -> Tuple[List[str], List[Dict[str, Any]]]:
    try:
        handle = csv_path.open(newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise InputError(f"Cannot open {csv_path}: {exc}") from None
    with handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise InputError(f"{csv_path} is empty or has no header row")
        fieldnames = [name.strip() for name in reader.fieldnames if name is not None]
        missing = [name for name in REQUIRED_COLUMNS if name not in fieldnames]
        if missing:
            raise InputError("Missing required column(s): " + ", ".join(missing))
        reserved = [name for name in fieldnames if name in COMPUTED_COLUMNS]
        if reserved:
            raise InputError("Reserved computed column(s) in input: " + ", ".join(reserved))
        records: List[Dict[str, Any]] = []
        for line_no, raw in enumerate(reader, start=2):
            if None in raw:
                raise InputError(f"Line {line_no}: more values than header columns")
            cleaned = {
                (key.strip() if key is not None else key): value for key, value in raw.items()
            }
            if not any(_text(value) for value in cleaned.values()):
                continue
            record_id = _require_text(cleaned, "id", line_no)
            metric_value = parse_number(cleaned.get("metric_value"), "metric_value", line_no)
            captured_dt, captured_utc = parse_timestamp(cleaned.get("captured_at"), "captured_at", line_no)
            entity_name = _text(cleaned.get("entity_name")) or record_id
            explicit_unit = _text(cleaned.get("unit"))
            currency = _text(cleaned.get("currency")).upper()
            unit = explicit_unit or currency or "default"
            extras: Dict[str, str] = {}
            for name in fieldnames:
                if name in ("id", "entity_name", "unit", "metric_value", "captured_at"):
                    continue
                extras[name] = _text(cleaned.get(name))
            records.append(
                {
                    "line": line_no,
                    "id": record_id,
                    "entity_name": entity_name,
                    "unit": unit,
                    "metric_value": metric_value,
                    "captured_at": _text(cleaned.get("captured_at")),
                    "captured_dt": captured_dt,
                    "captured_utc": captured_utc,
                    "extras": extras,
                }
            )
    if not records:
        raise InputError(f"{csv_path} has no observation rows")
    return fieldnames, records


def output_columns(fieldnames: Sequence[str]) -> List[str]:
    extras = [
        name
        for name in fieldnames
        if name not in ("id", "entity_name", "unit", "metric_value", "captured_at")
    ]
    return list(CORE_COLUMNS) + list(COMPUTED_COLUMNS) + extras


def review_records(
    fieldnames: Sequence[str],
    records: Sequence[Dict[str, Any]],
    min_percent: float = DEFAULT_MIN_PERCENT,
) -> Dict[str, Any]:
    threshold = _check_threshold(min_percent)
    threshold_decimal = Decimal(str(threshold))
    groups: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for record in records:
        groups.setdefault((record["id"], record["unit"]), []).append(record)

    computed_by_line: Dict[int, Dict[str, Any]] = {}
    series_rows: List[Dict[str, Any]] = []
    duplicates_skipped = 0
    for series_id, unit in sorted(groups):
        rows = sorted(groups[(series_id, unit)], key=lambda r: (r["captured_dt"], r["line"]))
        first_name = rows[0]["entity_name"]
        for row in rows:
            if row["entity_name"] != first_name:
                raise InputError(
                    f"Line {row['line']}: entity_name {row['entity_name']!r} does not match "
                    f"{first_name!r} for series {series_id!r} ({unit})"
                )
        points: List[Dict[str, Any]] = []
        for row in rows:
            if points and row["captured_dt"] == points[-1]["record"]["captured_dt"]:
                if row["metric_value"] != points[-1]["record"]["metric_value"]:
                    raise InputError(
                        f"Line {row['line']}: conflicting observations for {series_id!r} ({unit}) "
                        f"at {row['captured_at']!r} "
                        f"({points[-1]['record']['metric_value']} vs {row['metric_value']})"
                    )
                points[-1]["duplicate"] = True
                duplicates_skipped += 1
                continue
            points.append({"record": row, "duplicate": False})

        previous: Optional[Decimal] = None
        changes = 0
        material = 0
        for point in points:
            record = point["record"]
            flags: List[str] = []
            if previous is None:
                change_raw: Optional[Decimal] = None
                change_pct: Optional[Decimal] = None
                material_yes = False
                direction = "baseline"
                flags.append("baseline")
            else:
                changes += 1
                delta = record["metric_value"] - previous
                if delta > 0:
                    direction = "up"
                elif delta < 0:
                    direction = "down"
                else:
                    direction = "flat"
                if previous == 0:
                    if record["metric_value"] == 0:
                        change_raw = Decimal("0")
                        change_pct = Decimal("0.00")
                        material_yes = Decimal("0") >= threshold_decimal
                    else:
                        change_raw = None
                        change_pct = None
                        material_yes = True
                    if material_yes:
                        material += 1
                        flags.append("material_change")
                        if record["metric_value"] > 0:
                            flags.append("from_zero")
                    else:
                        flags.append("within_threshold")
                else:
                    change_raw = delta / previous * Decimal("100")
                    change_pct = _round2(change_raw)
                    material_yes = abs(change_raw) >= threshold_decimal
                    if material_yes:
                        material += 1
                        flags.append("material_change")
                    else:
                        flags.append("within_threshold")
            if point["duplicate"]:
                flags.append("duplicate_observation")
            computed_by_line[record["line"]] = {
                "previous": previous,
                "change": change_pct,
                "change_raw": change_raw,
                "direction": direction,
                "material": material_yes,
                "flags": flags,
            }
            previous = record["metric_value"]
        series_rows.append(
            {
                "id": series_id,
                "entity_name": first_name,
                "unit": unit,
                "observations": len(points),
                "changes": changes,
                "material_changes": material,
                "first_captured_at": points[0]["record"]["captured_utc"],
                "last_captured_at": points[-1]["record"]["captured_utc"],
                "latest_metric_value": float(_round2(points[-1]["record"]["metric_value"])),
            }
        )

    observations: List[Dict[str, Any]] = []
    for record in records:
        if record["line"] not in computed_by_line:
            continue
        computed = computed_by_line[record["line"]]
        row: Dict[str, Any] = {
            "id": record["id"],
            "entity_name": record["entity_name"],
            "unit": record["unit"],
            "metric_value": float(_round2(record["metric_value"])),
            "captured_at": record["captured_at"],
            "previous_metric_value": _float_or_none(computed["previous"]),
            "change_percent": _float_or_none(computed["change"]),
            "direction": computed["direction"],
            "material_change": "yes" if computed["material"] else "no",
            "flags": list(computed["flags"]),
        }
        for name, value in record["extras"].items():
            row[name] = value
        observations.append(row)

    changes_list = [row for row in observations if row["material_change"] == "yes"]
    changes_list.sort(
        key=lambda row: (
            -abs(row["change_percent"] if row["change_percent"] is not None else 0.0),
            row["id"],
            row["unit"],
            row["captured_at"],
        )
    )
    non_baseline = [row for row in observations if row["change_percent"] is not None]
    largest_increase = None
    largest_decrease = None
    if non_baseline:
        inc = min(
            non_baseline,
            key=lambda row: (-row["change_percent"], row["id"], row["unit"], row["captured_at"]),
        )
        dec = min(
            non_baseline,
            key=lambda row: (row["change_percent"], row["id"], row["unit"], row["captured_at"]),
        )
        largest_increase = {
            "id": inc["id"],
            "entity_name": inc["entity_name"],
            "unit": inc["unit"],
            "captured_at": inc["captured_at"],
            "change_percent": inc["change_percent"],
        }
        largest_decrease = {
            "id": dec["id"],
            "entity_name": dec["entity_name"],
            "unit": dec["unit"],
            "captured_at": dec["captured_at"],
            "change_percent": dec["change_percent"],
        }
    flag_counts: Dict[str, int] = {}
    for row in observations:
        for flag in row["flags"]:
            flag_counts[flag] = flag_counts.get(flag, 0) + 1
    units = sorted({row["unit"] for row in observations})
    start = min(records, key=lambda r: (r["captured_dt"], r["line"]))["captured_utc"]
    end = max(records, key=lambda r: (r["captured_dt"], r["line"]))["captured_utc"]
    summary = {
        "observations": len(observations),
        "series": len(series_rows),
        "changes": sum(int(row["changes"]) for row in series_rows),
        "material_changes": len(changes_list),
        "within_threshold": flag_counts.get("within_threshold", 0),
        "baselines": flag_counts.get("baseline", 0),
        "duplicate_observations": duplicates_skipped,
        "min_percent": float(threshold),
        "units": units,
        "date_range": {"start": start, "end": end},
        "largest_increase": largest_increase,
        "largest_decrease": largest_decrease,
        "flag_counts": flag_counts,
    }
    return {
        "summary": summary,
        "series": series_rows,
        "observations": observations,
        "changes": changes_list,
        "columns": output_columns(fieldnames),
    }


def _csv_value(key: str, value: Any) -> str:
    if value is None:
        return ""
    if key == "flags":
        return ",".join(value) if isinstance(value, list) else str(value)
    if key == "change_percent":
        return f"{float(value):.2f}"
    if key in ("metric_value", "previous_metric_value") and isinstance(value, (int, float)):
        formatted = f"{float(value):.2f}".rstrip("0").rstrip(".")
        return formatted or "0"
    return str(value)


def rows_csv(observations: Sequence[Dict[str, Any]], columns: Sequence[str]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(columns)
    for row in observations:
        writer.writerow([_csv_value(column, row.get(column)) for column in columns])
    return buffer.getvalue()


def _format_signed_pct(value: Optional[float]) -> str:
    return "n/a" if value is None else f"{value:+.2f}%"


def review_markdown(result: Dict[str, Any]) -> str:
    summary = result["summary"]
    lines = [
        "# Outbound delivery review",
        "",
        f"- Observations: {summary['observations']}",
        f"- Series: {summary['series']}",
        f"- Changes reviewed: {summary['changes']}",
        f"- Material changes (abs >= {summary['min_percent']:g}%): {summary['material_changes']}",
        f"- Within threshold: {summary['within_threshold']}",
        f"- Baselines: {summary['baselines']}",
        f"- Duplicate observations skipped: {summary['duplicate_observations']}",
        f"- Units: {', '.join(summary['units'])}",
        f"- Date range: {summary['date_range']['start']} to {summary['date_range']['end']}",
    ]
    inc = summary["largest_increase"]
    dec = summary["largest_decrease"]
    if inc:
        lines.append(
            f"- Largest increase: {inc['id']} {inc['unit']} "
            f"{_format_signed_pct(inc['change_percent'])} ({inc['captured_at']})"
        )
    else:
        lines.append("- Largest increase: n/a")
    if dec:
        lines.append(
            f"- Largest decrease: {dec['id']} {dec['unit']} "
            f"{_format_signed_pct(dec['change_percent'])} ({dec['captured_at']})"
        )
    else:
        lines.append("- Largest decrease: n/a")
    lines.extend(["", "## Flagged changes", ""])
    if not result["changes"]:
        lines.append(f"None at or above {summary['min_percent']:g}%.")
        return "\n".join(lines) + "\n"
    lines.append(
        "| id | entity_name | unit | captured_at | metric_value | previous_metric_value | change_percent | direction |"
    )
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for row in result["changes"]:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row["id"]),
                    str(row["entity_name"]),
                    str(row["unit"]),
                    str(row["captured_at"]),
                    _csv_value("metric_value", row["metric_value"]),
                    _csv_value("previous_metric_value", row["previous_metric_value"]),
                    _csv_value("change_percent", row["change_percent"]),
                    str(row["direction"]),
                ]
            )
            + " |"
        )
    return "\n".join(lines) + "\n"


def json_text(result: Dict[str, Any]) -> str:
    return json.dumps(result, indent=2, ensure_ascii=False) + "\n"


class ReviewHandler(BaseHTTPRequestHandler):
    result: Dict[str, Any] = {}
    min_percent: float = DEFAULT_MIN_PERCENT
    server_version = "OutboundReview/" + VERSION

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        parts = [unquote(part) for part in parsed.path.strip("/").split("/") if part]
        result = self.result
        if parts == ["health"]:
            self._send_json(
                200,
                {
                    "status": "ok",
                    "version": VERSION,
                    "observations": result["summary"]["observations"],
                    "series": result["summary"]["series"],
                    "min_percent": self.min_percent,
                },
            )
            return
        if parts == ["schema"]:
            self._send_json(200, SCHEMA)
            return
        if parts == ["summary"]:
            self._send_json(200, result["summary"])
            return
        if parts == ["observations"]:
            self._send_json(
                200,
                {"count": len(result["observations"]), "observations": result["observations"]},
            )
            return
        if len(parts) == 2 and parts[0] == "observations":
            series_id = parts[1]
            rows = [row for row in result["observations"] if row["id"] == series_id]
            if not rows:
                self._send_json(404, {"error": "observation_not_found", "id": series_id})
                return
            self._send_json(200, {"id": series_id, "count": len(rows), "observations": rows})
            return
        if parts == ["changes"]:
            self._send_json(
                200,
                {
                    "count": len(result["changes"]),
                    "min_percent": self.min_percent,
                    "changes": result["changes"],
                },
            )
            return
        if parts == ["series"]:
            self._send_json(
                200, {"count": len(result["series"]), "series": result["series"]}
            )
            return
        self._send_json(404, {"error": "not_found", "path": parsed.path})


def build_server(
    result: Dict[str, Any],
    min_percent: float,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
) -> ThreadingHTTPServer:
    handler = type(
        "BoundReviewHandler",
        (ReviewHandler,),
        {"result": result, "min_percent": float(min_percent)},
    )
    return ThreadingHTTPServer((host, port), handler)


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        fieldnames, records = load_rows(Path(args.path))
        result = review_records(fieldnames, records, args.min_percent)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    summary = result["summary"]
    print(
        f"OK: {summary['observations']} observations across {summary['series']} series validated"
    )
    return 0


def cmd_review(args: argparse.Namespace) -> int:
    try:
        fieldnames, records = load_rows(Path(args.path))
        result = review_records(fieldnames, records, args.min_percent)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    try:
        if args.csv:
            target = Path(args.csv)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                rows_csv(result["observations"], result["columns"]), encoding="utf-8"
            )
        if args.md:
            target = Path(args.md)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(review_markdown(result), encoding="utf-8")
        if args.json:
            target = Path(args.json)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json_text(result), encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot write output file: {exc}", file=sys.stderr)
        return 2
    if not args.quiet:
        sys.stdout.write(review_markdown(result))
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    try:
        fieldnames, records = load_rows(Path(args.path))
        result = review_records(fieldnames, records, args.min_percent)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    try:
        server = build_server(result, args.min_percent, host=args.host, port=args.port)
    except OSError as exc:
        print(f"error: cannot bind server: {exc}", file=sys.stderr)
        return 2
    host, port = server.server_address[0], server.server_address[1]
    print(
        f"Outbound review API listening on http://{host}:{port} "
        f"({result['summary']['observations']} observations, {result['summary']['series']} series)"
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def cmd_scaffold(args: argparse.Namespace) -> int:
    target = Path(args.directory)
    if target.exists() and any(target.iterdir()) and not args.force:
        print(
            f"error: {target} already exists and is not empty (use --force to overwrite files)",
            file=sys.stderr,
        )
        return 2
    templates_dir = Path(__file__).resolve().parent / "templates"
    if not templates_dir.is_dir():
        print(f"error: packaged templates not found at {templates_dir}", file=sys.stderr)
        return 2
    target.mkdir(parents=True, exist_ok=True)
    copied: List[str] = []
    for source in sorted(templates_dir.iterdir()):
        if source.is_file():
            shutil.copy2(source, target / source.name)
            copied.append(source.name)
    print(f"Created starter workspace in {target}")
    for name in copied:
        print(f"  {name}")
    print(
        "Next: python3 outbound_review.py review partner_cohort.csv "
        "--min-percent 10 --md report.md --json report.json"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="outbound-review",
        description=(
            "Local outbound delivery review CLI and read-only JSON API for "
            "hard-bounce observation CSVs."
        ),
    )
    parser.add_argument("--version", action="version", version=f"outbound-review {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="validate an observations CSV without writing files")
    p_validate.add_argument("path", help="observations CSV path")
    p_validate.add_argument(
        "--min-percent",
        type=float,
        default=DEFAULT_MIN_PERCENT,
        help="change threshold percentage used by conflict and duplicate checks (default: 10)",
    )
    p_validate.set_defaults(func=cmd_validate)

    p_review = sub.add_parser("review", help="compare consecutive readings and flag material changes")
    p_review.add_argument("path", help="observations CSV path")
    p_review.add_argument(
        "--min-percent",
        type=float,
        default=DEFAULT_MIN_PERCENT,
        help="absolute percent change that counts as material (default: 10)",
    )
    p_review.add_argument("--csv", help="write reviewed rows to this CSV path")
    p_review.add_argument("--md", help="write the Markdown summary to this path")
    p_review.add_argument("--json", help="write the JSON result to this path")
    p_review.add_argument("--quiet", action="store_true", help="skip printing the Markdown summary")
    p_review.set_defaults(func=cmd_review)

    p_serve = sub.add_parser("serve", help="start the local read-only JSON API")
    p_serve.add_argument("path", help="observations CSV path")
    p_serve.add_argument(
        "--min-percent",
        type=float,
        default=DEFAULT_MIN_PERCENT,
        help="absolute percent change that counts as material (default: 10)",
    )
    p_serve.add_argument("--host", default="127.0.0.1", help="bind host (default: 127.0.0.1)")
    p_serve.add_argument("--port", type=int, default=8765, help="bind port (default: 8765)")
    p_serve.set_defaults(func=cmd_serve)

    p_scaffold = sub.add_parser("scaffold", help="copy sample observations and a README into a folder")
    p_scaffold.add_argument("directory", help="target directory")
    p_scaffold.add_argument(
        "--force", action="store_true", help="overwrite files in an existing non-empty directory"
    )
    p_scaffold.set_defaults(func=cmd_scaffold)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
