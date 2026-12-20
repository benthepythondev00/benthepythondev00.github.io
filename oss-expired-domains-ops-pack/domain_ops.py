#!/usr/bin/env python3
"""Domain expiry and status split CLI and local read-only JSON API.

Reads domain registry snapshots (CSV or JSON), validates every row, groups
snapshots by domain and observed_date, compares the latest status with the
previous snapshot and splits domains into upcoming_expiry, status_changed,
past_expiry_status_unconfirmed or monitored_unchanged. A second command
resolves the raw-grid time budget workbook, and a third serves the split
result from a local read-only HTTP API. Zero dependencies, Python 3.9+.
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
from datetime import date
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import parse_qs, unquote, urlparse

VERSION = "2.0.0"
TOOL_NAME = "domainops"
PRODUCT_NAME = "Expired Domains Ops Pack"
PRODUCT_TITLE = "Expired Domains Ops Pack: Domain Expiry and Status Split"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/yvjml"
REPO_URL = "https://github.com/benthepythondev00/oss-expired-domains-ops-pack"
POSTMAN_URL = "https://www.postman.com/benthepythondev0/expired-domains-ops-pack-starter/overview"
SKILLS_URL = (
    "https://www.skills.sh/benthepythondev00/oss-expired-domains-ops-pack/expired-domains-ops"
)
ATTRIBUTION_URL = (
    PRODUCT_URL
    + "?utm_source=cli_report&utm_medium=oss_starter&utm_campaign=oss-expired-domains-ops-pack"
)
AVAILABILITY_NOTE = "Expiration date alone never establishes registration availability."

REQUIRED_COLUMNS = ("domain", "observed_date", "status", "expiry_date")
ALIASES: Dict[str, Tuple[str, ...]] = {
    "domain": ("domain", "domain_name", "host", "name", "entity_name"),
    "observed_date": ("observed_date", "snapshot_date", "observed", "observed_at", "date"),
    "status": ("status", "registry_status", "domain_status", "state"),
    "expiry_date": ("expiry_date", "expiration_date", "expires", "expiry", "expiration"),
}
BUCKET_ORDER = (
    "upcoming_expiry",
    "status_changed",
    "past_expiry_status_unconfirmed",
    "monitored_unchanged",
)
OUTPUT_COLUMNS = (
    "domain",
    "bucket",
    "previous_status",
    "current_status",
    "expiry_date",
    "days_to_expiry",
    "available_confirmed",
    "availability_note",
)
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
CELL_REF = re.compile(r"\$?([A-Z]+)\$?(\d+)")
LABEL_HEADERS = ("parameter", "input", "label", "name", "input_name")
VALUE_HEADERS = ("default_value", "value", "amount", "input_value")


class InputError(Exception):
    """Raised when input or a workbook cannot be processed without guessing."""


class QueryError(ValueError):
    """Raised when an API query parameter is invalid."""


def attribution() -> Dict[str, Any]:
    return {
        "product": PRODUCT_TITLE,
        "pack": PRODUCT_NAME,
        "price_usd": "59.00",
        "starter_repo": REPO_URL,
        "postman_workspace": POSTMAN_URL,
        "skills_listing": SKILLS_URL,
        "paid_pack_url": ATTRIBUTION_URL,
    }


def normalize_header(name: Any) -> str:
    text = "" if name is None else str(name)
    text = text.strip().lstrip("\ufeff").lower()
    text = re.sub(r"[\s\-/]+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text.strip("_")


def canonical_for_header(name: Any) -> Optional[str]:
    normalized = normalize_header(name)
    for canonical, accepted in ALIASES.items():
        if normalized in accepted:
            return canonical
    return None


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def normalize_domain(raw: Any) -> str:
    text = _text(raw)
    if not text:
        return ""
    if "://" in text:
        parsed = urlparse(text)
        text = parsed.hostname or ""
    else:
        text = text.split("/", 1)[0]
    text = text.strip().strip(".").lower()
    if text.startswith("www."):
        text = text[4:]
    if not text or len(text) > 253:
        return ""
    try:
        ascii_text = text.encode("idna").decode("ascii")
    except UnicodeError:
        return ""
    labels = ascii_text.split(".")
    if len(labels) < 2:
        return ""
    label_re = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
    if any(not label_re.fullmatch(label) for label in labels):
        return ""
    if len(labels[-1]) < 2 or len(labels[-1]) > 63:
        return ""
    return ascii_text


def parse_date_value(value: Any, field: str, line_no: int) -> Tuple[date, str]:
    text = _text(value)
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    if not DATE_RE.fullmatch(text):
        raise InputError(f"Line {line_no}: {field} must be YYYY-MM-DD, got {text!r}")
    try:
        parsed = date.fromisoformat(text)
    except ValueError as exc:
        raise InputError(
            f"Line {line_no}: {field} must be a valid calendar date, got {text!r}"
        ) from exc
    return parsed, text


def parse_upcoming_days(value: Any) -> int:
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError) as exc:
        raise InputError(f"upcoming-days must be a whole number, got {value!r}") from exc
    if number < 0:
        raise InputError(f"upcoming-days must be zero or greater, got {value!r}")
    return number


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
        for key in ("rows", "snapshots", "domains", "data", "items"):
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
                canonical = canonical_for_header(key)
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
        canonical = canonical_for_header(name)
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


def parse_snapshots(path: str) -> Tuple[List[Dict[str, Any]], int, int]:
    rows = _parse_table(
        path, ALIASES, REQUIRED_COLUMNS, "Input has a header row but no snapshots"
    )
    snapshots: List[Dict[str, Any]] = []
    grouped: Dict[str, Dict[str, Dict[str, Any]]] = {}
    duplicates_skipped = 0
    for line_no, row in rows:
        domain = normalize_domain(row.get("domain"))
        if domain == "":
            raise InputError(
                f"Line {line_no}: domain is required and must be a valid domain name"
            )
        observed_date, observed_text = parse_date_value(
            row.get("observed_date"), "observed_date", line_no
        )
        expiry_date, expiry_text = parse_date_value(
            row.get("expiry_date"), "expiry_date", line_no
        )
        status = _text(row.get("status")).lower()
        if status == "":
            raise InputError(f"Line {line_no}: status is required")
        points = grouped.setdefault(domain, {})
        existing = points.get(observed_text)
        if existing is not None:
            if existing["status"] == status and existing["expiry_date"] == expiry_text:
                duplicates_skipped += 1
                continue
            raise InputError(
                f"Line {line_no}: conflicting snapshot for {domain} at {observed_text}"
            )
        snapshot = {
            "line": line_no,
            "domain": domain,
            "observed_date": observed_text,
            "status": status,
            "expiry_date": expiry_text,
            "observed": observed_date,
            "expiry": expiry_date,
        }
        points[observed_text] = snapshot
        snapshots.append(snapshot)
    if not snapshots:
        raise InputError("Input has no snapshots")
    return snapshots, len(rows), duplicates_skipped


def build_split(
    snapshots: Sequence[Dict[str, Any]],
    rows_read: int,
    duplicates_skipped: int = 0,
    upcoming_days: Any = 30,
) -> Dict[str, Any]:
    upcoming = parse_upcoming_days(upcoming_days)
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for snapshot in snapshots:
        grouped.setdefault(snapshot["domain"], []).append(snapshot)
    domains: List[Dict[str, Any]] = []
    bucket_counts = {bucket: 0 for bucket in BUCKET_ORDER}
    for domain in sorted(grouped):
        ordered = sorted(grouped[domain], key=lambda item: item["observed"])
        current = ordered[-1]
        previous = ordered[-2] if len(ordered) >= 2 else None
        days = (current["expiry"] - current["observed"]).days
        if previous is not None and previous["status"] != current["status"]:
            bucket = "status_changed"
        elif days < 0:
            bucket = "past_expiry_status_unconfirmed"
        elif days <= upcoming:
            bucket = "upcoming_expiry"
        else:
            bucket = "monitored_unchanged"
        bucket_counts[bucket] += 1
        domains.append(
            {
                "domain": domain,
                "bucket": bucket,
                "previous_status": previous["status"] if previous is not None else None,
                "current_status": current["status"],
                "expiry_date": current["expiry_date"],
                "days_to_expiry": days,
                "available_confirmed": False,
                "availability_note": AVAILABILITY_NOTE,
            }
        )
    needs_review = sum(
        count for bucket, count in bucket_counts.items() if bucket != "monitored_unchanged"
    )
    summary = {
        "rows_read": rows_read,
        "snapshots": len(snapshots),
        "domains": len(domains),
        "duplicates_skipped": duplicates_skipped,
        "upcoming_days": upcoming,
        "buckets": bucket_counts,
        "needs_review": needs_review,
        "available_confirmed_true": sum(
            1 for item in domains if item["available_confirmed"]
        ),
    }
    return {
        "generated_by": f"{TOOL_NAME} {VERSION}",
        "product": PRODUCT_TITLE,
        "pack": PRODUCT_NAME,
        "upcoming_days": upcoming,
        "summary": summary,
        "domains": domains,
        "snapshots": list(snapshots),
        "attribution": attribution(),
    }


def split_file(path: str, upcoming_days: Any = 30) -> Dict[str, Any]:
    snapshots, rows_read, duplicates = parse_snapshots(path)
    return build_split(
        snapshots, rows_read, duplicates_skipped=duplicates, upcoming_days=upcoming_days
    )


def report_for_json(report: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "generated_by": report["generated_by"],
        "product": report["product"],
        "pack": report["pack"],
        "upcoming_days": report["upcoming_days"],
        "summary": report["summary"],
        "domains": report["domains"],
        "attribution": report["attribution"],
    }


def domains_csv_text(domains: Sequence[Dict[str, Any]]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(OUTPUT_COLUMNS)
    for item in domains:
        writer.writerow(
            [
                item["domain"],
                item["bucket"],
                "" if item["previous_status"] is None else item["previous_status"],
                item["current_status"],
                item["expiry_date"],
                item["days_to_expiry"],
                "false" if not item["available_confirmed"] else "true",
                item["availability_note"],
            ]
        )
    return buffer.getvalue()


def render_markdown(report: Dict[str, Any]) -> str:
    summary = report["summary"]
    buckets = summary["buckets"]
    lines = [
        "# Expired Domains Ops Pack: Domain Expiry and Status Split",
        "",
        f"- Upcoming window: {summary['upcoming_days']} days",
        f"- Rows read: {summary['rows_read']}",
        f"- Unique snapshots: {summary['snapshots']}",
        f"- Domains: {summary['domains']}",
        f"- Duplicate snapshots skipped: {summary['duplicates_skipped']}",
    ]
    for bucket in BUCKET_ORDER:
        lines.append(f"- {bucket}: {buckets[bucket]}")
    lines.extend(
        [
            f"- Needs review: {summary['needs_review']}",
            f"- Results with available_confirmed true: {summary['available_confirmed_true']}",
            "",
            "| Domain | Bucket | Previous status | Current status | Expiry date | Days to expiry | Available confirmed |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for item in report["domains"]:
        previous = item["previous_status"] if item["previous_status"] is not None else ""
        lines.append(
            "| {domain} | {bucket} | {previous} | {current} | {expiry} | {days} | {confirmed} |".format(
                domain=item["domain"],
                bucket=item["bucket"],
                previous=previous,
                current=item["current_status"],
                expiry=item["expiry_date"],
                days=item["days_to_expiry"],
                confirmed="false" if not item["available_confirmed"] else "true",
            )
        )
    lines.extend(
        [
            "",
            "Expiration date alone never establishes registration availability. Verify live registrar availability separately.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_text(path: Optional[str], content: str) -> None:
    if not path:
        return
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def cmd_split(args: argparse.Namespace) -> int:
    report = split_file(args.input, upcoming_days=args.upcoming_days)
    if args.csv:
        write_text(args.csv, domains_csv_text(report["domains"]))
    markdown = render_markdown(report)
    if args.md:
        write_text(args.md, markdown)
    if args.json:
        write_text(args.json, json.dumps(report_for_json(report), indent=2) + "\n")
    if not args.quiet:
        sys.stdout.write(markdown)
    if args.strict and report["summary"]["needs_review"] > 0:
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
    for row_index, row in enumerate(grid, 1):
        for col_index, value in enumerate(row):
            cells[_cell_name(row_index, col_index)] = value.strip()
    header = grid[0] if grid else []
    norm_headers = [normalize_header(cell) for cell in header]
    label_col = 0
    for index, name in enumerate(norm_headers):
        if name in LABEL_HEADERS:
            label_col = index
            break
    value_col: Optional[int] = None
    for index, name in enumerate(norm_headers):
        if index != label_col and name in VALUE_HEADERS:
            value_col = index
            break
    if value_col is None:
        value_col = label_col + 1 if label_col + 1 < len(header) else label_col
    label_cells: Dict[str, str] = {}
    for row_index in range(2, len(grid) + 1):
        row = grid[row_index - 1]
        if label_col >= len(row):
            continue
        label = row[label_col].strip()
        if not label:
            continue
        if label in label_cells:
            raise InputError(f"Duplicate workbook label: {label}")
        if value_col >= len(row):
            raise InputError(f"Missing value cell for workbook label: {label}")
        label_cells[label] = _cell_name(row_index, value_col)
    for label, value in (overrides or {}).items():
        if label not in label_cells:
            raise InputError(f"Unknown input label: {label}")
        target = label_cells[label]
        raw = cells.get(target, "")
        if raw.startswith("="):
            raise InputError(f"Cannot override formula row: {label}")
        cells[target] = _format_override(value)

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
    for label, ref in label_cells.items():
        values[label] = round(evaluate(ref), 2)
    formula = ""
    hours_formula = ""
    if "net_monthly_savings_usd" in label_cells:
        formula = cells.get(label_cells["net_monthly_savings_usd"], "")
    if "hours_saved_per_month" in label_cells:
        hours_formula = cells.get(label_cells["hours_saved_per_month"], "")
    return {"values": values, "formula": formula, "hours_formula": hours_formula}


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
        "hours_formula": resolved["hours_formula"],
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
        "output_columns": list(OUTPUT_COLUMNS),
        "buckets": list(BUCKET_ORDER),
        "default_upcoming_days": 30,
        "availability_note": AVAILABILITY_NOTE,
        "rules": [
            "Group snapshots by normalized domain and order them by observed_date.",
            "Compare the latest snapshot status with the previous snapshot status.",
            "A status change between the latest two snapshots becomes status_changed.",
            "Otherwise expiry_date before observed_date becomes past_expiry_status_unconfirmed.",
            "Otherwise expiry_date within upcoming_days (default 30) becomes upcoming_expiry.",
            "Other domains stay in monitored_unchanged.",
            "Every result keeps available_confirmed false and the note that an expiration date alone never establishes registration availability.",
            "Exact duplicate snapshots for one domain and observed_date are skipped and counted; conflicting values stop the run with the line number.",
        ],
        "routes": [
            "/health",
            "/schema",
            "/summary",
            "/domains",
            "/domains/{domain}",
            "/buckets",
            "/snapshots",
        ],
    }


def build_api_state(report: Dict[str, Any]) -> Dict[str, Any]:
    domains = [dict(item) for item in report["domains"]]
    index = {item["domain"]: item for item in domains}
    snapshots = sorted(
        report["snapshots"], key=lambda item: (item["domain"], item["observed_date"])
    )
    snapshot_list = [
        {
            "domain": item["domain"],
            "observed_date": item["observed_date"],
            "status": item["status"],
            "expiry_date": item["expiry_date"],
        }
        for item in snapshots
    ]
    snapshots_by_domain: Dict[str, List[Dict[str, Any]]] = {}
    for item in snapshot_list:
        snapshots_by_domain.setdefault(item["domain"], []).append(
            {
                "observed_date": item["observed_date"],
                "status": item["status"],
                "expiry_date": item["expiry_date"],
            }
        )
    buckets: Dict[str, List[Dict[str, Any]]] = {bucket: [] for bucket in BUCKET_ORDER}
    for item in domains:
        buckets[item["bucket"]].append(item)
    return {
        "schema": schema_payload(),
        "summary": {
            "generated_by": report["generated_by"],
            "product": report["product"],
            "pack": report["pack"],
            "upcoming_days": report["upcoming_days"],
            "summary": report["summary"],
            "attribution": report["attribution"],
        },
        "domains": domains,
        "index": index,
        "snapshots": snapshot_list,
        "snapshots_by_domain": snapshots_by_domain,
        "buckets": {"counts": report["summary"]["buckets"], "buckets": buckets},
    }


def _query_value(query: Dict[str, List[str]], key: str) -> Optional[str]:
    values = query.get(key)
    if not values:
        return None
    return values[0]


class DomainHandler(BaseHTTPRequestHandler):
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
        query = parse_qs(parsed.query)
        state = self.api_state
        if path == "/health":
            return 200, {
                "status": "ok",
                "tool": TOOL_NAME,
                "version": VERSION,
                "domains": state["summary"]["summary"]["domains"],
            }
        if path == "/schema":
            return 200, state["schema"]
        if path == "/summary":
            return 200, state["summary"]
        if path == "/domains":
            records = list(state["domains"])
            bucket = _query_value(query, "bucket")
            if bucket is not None:
                if bucket not in BUCKET_ORDER:
                    raise QueryError(
                        "bucket must be one of: " + ", ".join(BUCKET_ORDER)
                    )
                records = [item for item in records if item["bucket"] == bucket]
            status_filter = _query_value(query, "status")
            if status_filter is not None:
                wanted = status_filter.strip().lower()
                records = [
                    item for item in records if item["current_status"] == wanted
                ]
            q = _query_value(query, "q")
            if q is not None:
                needle = q.strip().lower()
                records = [item for item in records if needle in item["domain"]]
            return 200, {"count": len(records), "domains": records}
        if path.startswith("/domains/"):
            raw_domain = unquote(path[len("/domains/"):])
            normalized = normalize_domain(raw_domain)
            record = state["index"].get(normalized) if normalized else None
            if record is None:
                return 404, {"error": "not_found", "domain": raw_domain}
            detail = dict(record)
            detail["snapshots"] = state["snapshots_by_domain"].get(record["domain"], [])
            return 200, detail
        if path == "/buckets":
            return 200, state["buckets"]
        if path == "/snapshots":
            return 200, {
                "count": len(state["snapshots"]),
                "snapshots": state["snapshots"],
            }
        return 404, {"error": "not_found"}

    def do_GET(self) -> None:  # noqa: N802
        try:
            status, payload = self._route()
        except QueryError as exc:
            status, payload = 400, {"error": "invalid_query", "message": str(exc)}
        self._send_json(status, payload)

    def _method_not_allowed(self) -> None:
        self.send_response(405)
        body = json.dumps({"error": "method_not_allowed", "allowed": ["GET"]}).encode(
            "utf-8"
        )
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
    input_path: str,
    port: int = 0,
    upcoming_days: Any = 30,
    host: str = "127.0.0.1",
) -> Tuple[ThreadingHTTPServer, Dict[str, Any]]:
    report = split_file(input_path, upcoming_days=upcoming_days)
    state = build_api_state(report)
    handler = type("BoundDomainHandler", (DomainHandler,), {"api_state": state})
    server = ThreadingHTTPServer((host, port), handler)
    return server, state


def cmd_serve(args: argparse.Namespace) -> int:
    server, state = build_server(
        args.input, port=args.port, upcoming_days=args.upcoming_days
    )
    port = server.server_address[1]
    sys.stdout.write(
        f"Serving {state['summary']['summary']['domains']} domains on http://127.0.0.1:{port}\n"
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
        "reference_sample.csv",
        "expected_reference.json",
        "expected_reference.csv",
        "sample_snapshots.csv",
        "time_budget_template.csv",
    )
    targets = [target / name for name in files]
    if not args.force:
        existing = [str(path) for path in targets if path.exists()]
        if existing:
            raise InputError(
                "Refusing to overwrite existing files without --force: "
                + ", ".join(existing)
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
        description="Split domain registry snapshots by expiry and status change and serve local JSON.",
    )
    parser.add_argument("--version", action="version", version=f"{TOOL_NAME} {VERSION}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    split = subparsers.add_parser(
        "split", help="Validate snapshots and split domains into expiry and status buckets"
    )
    split.add_argument("input", help="Path to a CSV or JSON snapshot export, or - for stdin")
    split.add_argument(
        "--upcoming-days",
        type=int,
        default=30,
        help="Days before expiry for upcoming_expiry (default: 30)",
    )
    split.add_argument("--csv", default=None, help="Write split domains to this CSV path")
    split.add_argument("--md", default=None, help="Write the Markdown summary to this path")
    split.add_argument("--json", default=None, help="Write the JSON report to this path")
    split.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary")
    split.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 when at least one domain is outside monitored_unchanged",
    )
    split.set_defaults(func=cmd_split)

    budget = subparsers.add_parser(
        "budget", help="Resolve the raw-grid time budget workbook formulas"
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
        "serve", help="Serve split domains from a local read-only JSON API"
    )
    serve.add_argument("input", help="Path to a CSV or JSON snapshot export")
    serve.add_argument("--port", type=int, default=8765, help="Port on 127.0.0.1 (default: 8765)")
    serve.add_argument(
        "--upcoming-days",
        type=int,
        default=30,
        help="Days before expiry for upcoming_expiry (default: 30)",
    )
    serve.set_defaults(func=cmd_serve)

    scaffold = subparsers.add_parser(
        "scaffold", help="Copy the example CSV and JSON files into a workspace directory"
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
