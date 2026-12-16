#!/usr/bin/env python3
"""Snapchat story metric change review CLI and local read-only JSON API.

Reads a CSV of metric observations (id, entity_name, metric_value, currency,
captured_at), validates every row, compares consecutive observations per
series and flags material percent changes. Zero dependencies, Python 3.9+.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlparse

REQUIRED_COLUMNS = ("id", "entity_name", "metric_value", "currency", "captured_at")
COMPUTED_COLUMNS = ("previous_metric_value", "change_percent", "material_change", "flags")
RESERVED_COLUMNS = set(COMPUTED_COLUMNS)
DEFAULT_MIN_PERCENT = 10.0
CENT = Decimal("0.01")


class InputError(Exception):
    """Raised when the CSV cannot be reviewed without guessing."""


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def parse_metric(value: Any, field: str, line_no: int) -> Decimal:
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
    if number <= 0:
        raise InputError(f"Line {line_no}: {field} must be greater than 0, got {text!r}")
    return number


def parse_timestamp(value: Any, field: str, line_no: int) -> Tuple[datetime, str]:
    text = _text(value)
    if text == "":
        raise InputError(f"Line {line_no}: {field} is required")
    parse_text = text
    if text.endswith(("Z", "z")):
        parse_text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(parse_text)
    except ValueError:
        raise InputError(
            f"Line {line_no}: {field} must be an ISO 8601 timestamp with a timezone, got {text!r}"
        ) from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise InputError(
            f"Line {line_no}: {field} must include a timezone (Z or +/-HH:MM), got {text!r}"
        )
    utc = parsed.astimezone(timezone.utc)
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
        reserved = [name for name in fieldnames if name in RESERVED_COLUMNS]
        if reserved:
            raise InputError("Reserved computed column(s) in input: " + ", ".join(reserved))
        records: List[Dict[str, Any]] = []
        for line_no, raw in enumerate(reader, start=2):
            if None in raw:
                raise InputError(f"Line {line_no}: more values than header columns")
            if not any(_text(value) for value in raw.values()):
                continue
            observation_id = _require_text(raw, "id", line_no)
            entity_name = _require_text(raw, "entity_name", line_no)
            currency = _require_text(raw, "currency", line_no).upper()
            metric_value = parse_metric(raw.get("metric_value"), "metric_value", line_no)
            captured_dt, captured_utc = parse_timestamp(raw.get("captured_at"), "captured_at", line_no)
            extras = {name: _text(raw.get(name)) for name in fieldnames if name not in REQUIRED_COLUMNS}
            records.append(
                {
                    "line": line_no,
                    "id": observation_id,
                    "entity_name": entity_name,
                    "metric_value": metric_value,
                    "currency": currency,
                    "captured_at": _text(raw.get("captured_at")),
                    "captured_dt": captured_dt,
                    "captured_utc": captured_utc,
                    "extras": extras,
                }
            )
    if not records:
        raise InputError(f"{csv_path} has no observation rows")
    return fieldnames, records


def _quantize2(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _float_or_none(value: Optional[Decimal]) -> Optional[float]:
    return None if value is None else float(_quantize2(value))


def review_records(
    fieldnames: Sequence[str],
    records: Sequence[Dict[str, Any]],
    min_percent: float,
) -> Dict[str, Any]:
    threshold = Decimal(str(min_percent))
    groups: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for record in records:
        groups.setdefault((record["id"], record["currency"]), []).append(record)

    computed_by_line: Dict[int, Dict[str, Any]] = {}
    series_rows: List[Dict[str, Any]] = []
    duplicates_skipped = 0
    for (series_id, currency) in sorted(groups):
        rows = sorted(groups[(series_id, currency)], key=lambda r: (r["captured_dt"], r["line"]))
        first_name = rows[0]["entity_name"]
        for row in rows:
            if row["entity_name"] != first_name:
                raise InputError(
                    f"Line {row['line']}: entity_name {row['entity_name']!r} does not match "
                    f"{first_name!r} for series {series_id!r} ({currency})"
                )
        points: List[Dict[str, Any]] = []
        for row in rows:
            if points and row["captured_dt"] == points[-1]["record"]["captured_dt"]:
                if row["metric_value"] != points[-1]["record"]["metric_value"]:
                    raise InputError(
                        f"Line {row['line']}: conflicting observations for {series_id!r} ({currency}) "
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
                flags.append("baseline")
            else:
                change_raw = (record["metric_value"] - previous) / previous * Decimal("100")
                change_pct = _quantize2(change_raw)
                changes += 1
                if abs(change_raw) >= threshold:
                    material_yes = True
                    material += 1
                    flags.append("material_change")
                else:
                    material_yes = False
                    flags.append("within_threshold")
            if point["duplicate"]:
                flags.append("duplicate_observation")
            computed_by_line[record["line"]] = {
                "previous": previous,
                "change": change_pct,
                "change_raw": change_raw,
                "material": material_yes,
                "flags": flags,
            }
            previous = record["metric_value"]
        series_rows.append(
            {
                "id": series_id,
                "entity_name": first_name,
                "currency": currency,
                "observations": len(points),
                "changes": changes,
                "material_changes": material,
                "first_captured_at": points[0]["record"]["captured_utc"],
                "last_captured_at": points[-1]["record"]["captured_utc"],
                "latest_metric_value": float(_quantize2(points[-1]["record"]["metric_value"])),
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
            "metric_value": float(_quantize2(record["metric_value"])),
            "currency": record["currency"],
            "captured_at": record["captured_at"],
            "previous_metric_value": _float_or_none(computed["previous"]),
            "change_percent": _float_or_none(computed["change"]),
            "material_change": "yes" if computed["material"] else "no",
            "flags": list(computed["flags"]),
        }
        for name in fieldnames:
            if name not in REQUIRED_COLUMNS:
                row[name] = record["extras"].get(name, "")
        observations.append(row)

    changes_list = [row for row in observations if row["material_change"] == "yes"]
    changes_list.sort(
        key=lambda row: (
            -abs(row["change_percent"] if row["change_percent"] is not None else 0.0),
            row["id"],
            row["currency"],
            row["captured_at"],
        )
    )
    non_baseline = [row for row in observations if row["change_percent"] is not None]
    largest_increase = None
    largest_decrease = None
    if non_baseline:
        inc = min(
            non_baseline,
            key=lambda row: (-row["change_percent"], row["id"], row["currency"], row["captured_at"]),
        )
        dec = min(
            non_baseline,
            key=lambda row: (row["change_percent"], row["id"], row["currency"], row["captured_at"]),
        )
        largest_increase = {
            "id": inc["id"],
            "entity_name": inc["entity_name"],
            "currency": inc["currency"],
            "captured_at": inc["captured_at"],
            "change_percent": inc["change_percent"],
        }
        largest_decrease = {
            "id": dec["id"],
            "entity_name": dec["entity_name"],
            "currency": dec["currency"],
            "captured_at": dec["captured_at"],
            "change_percent": dec["change_percent"],
        }
    flag_counts: Dict[str, int] = {}
    for row in observations:
        for flag in row["flags"]:
            flag_counts[flag] = flag_counts.get(flag, 0) + 1
    currencies = sorted({row["currency"] for row in observations})
    start = min(records, key=lambda r: (r["captured_dt"], r["line"]))["captured_utc"]
    end = max(records, key=lambda r: (r["captured_dt"], r["line"]))["captured_utc"]
    summary = {
        "observations": len(observations),
        "series": len(series_rows),
        "changes": len(non_baseline),
        "material_changes": len(changes_list),
        "within_threshold": flag_counts.get("within_threshold", 0),
        "baselines": flag_counts.get("baseline", 0),
        "duplicate_observations": duplicates_skipped,
        "min_percent": float(min_percent),
        "currencies": currencies,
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
    }


def _format_number(value: Optional[float]) -> str:
    if value is None:
        return ""
    return f"{Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP):.2f}"


def _format_signed_pct(value: Optional[float]) -> str:
    if value is None:
        return ""
    number = Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    return f"{number:+.2f}%" if number > 0 else f"{number:.2f}%"


def render_markdown(summary: Dict[str, Any]) -> str:
    lines = [
        "# Snapchat Story Metrics Review",
        "",
        f"- Observations: {summary['observations']}",
        f"- Series: {summary['series']}",
        f"- Changes reviewed: {summary['changes']}",
        f"- Material changes (abs >= {summary['min_percent']:g}%): {summary['material_changes']}",
        f"- Within threshold: {summary['within_threshold']}",
        f"- Baselines: {summary['baselines']}",
        f"- Duplicate observations skipped: {summary['duplicate_observations']}",
        f"- Currencies: {', '.join(summary['currencies'])}",
        f"- Date range: {summary['date_range']['start']} to {summary['date_range']['end']}",
    ]
    inc = summary.get("largest_increase")
    dec = summary.get("largest_decrease")
    if inc:
        lines.append(
            f"- Largest increase: {inc['id']} {inc['currency']} "
            f"{_format_signed_pct(inc['change_percent'])} ({inc['captured_at']})"
        )
    else:
        lines.append("- Largest increase: none")
    if dec:
        lines.append(
            f"- Largest decrease: {dec['id']} {dec['currency']} "
            f"{_format_signed_pct(dec['change_percent'])} ({dec['captured_at']})"
        )
    else:
        lines.append("- Largest decrease: none")
    return "\n".join(lines) + "\n"


def write_csv(path: Path, fieldnames: Sequence[str], observations: Sequence[Dict[str, Any]]) -> None:
    computed = [name for name in COMPUTED_COLUMNS if name not in fieldnames]
    extra = [name for name in fieldnames if name not in REQUIRED_COLUMNS]
    all_fields = list(REQUIRED_COLUMNS) + extra + computed
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=all_fields, extrasaction="ignore")
        writer.writeheader()
        for row in observations:
            out: Dict[str, Any] = {
                "id": row["id"],
                "entity_name": row["entity_name"],
                "metric_value": _format_number(row["metric_value"]),
                "currency": row["currency"],
                "captured_at": row["captured_at"],
                "previous_metric_value": _format_number(row["previous_metric_value"]),
                "change_percent": _format_number(row["change_percent"]),
                "material_change": row["material_change"],
                "flags": ",".join(row["flags"]),
            }
            for name in extra:
                out[name] = row.get(name, "")
            writer.writerow(out)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, result: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def input_schema() -> Dict[str, Any]:
    return {
        "title": "Story Metric Observation",
        "type": "object",
        "required": list(REQUIRED_COLUMNS),
        "properties": {
            "id": {"type": "string", "description": "Stable series or story identifier."},
            "entity_name": {"type": "string", "description": "Display name for the entity or story."},
            "metric_value": {
                "type": "number",
                "exclusiveMinimum": 0,
                "description": "Positive observation value. Values are compared only within one id and currency.",
            },
            "currency": {
                "type": "string",
                "description": "Currency or unit code such as USD or EUR. Uppercased on load.",
            },
            "captured_at": {
                "type": "string",
                "format": "date-time",
                "description": "ISO 8601 timestamp with a timezone (Z or +/-HH:MM).",
            },
        },
        "additionalProperties": True,
    }


def make_handler(result: Dict[str, Any]) -> Any:
    summary = result["summary"]
    observations = result["observations"]
    changes = result["changes"]
    series = result["series"]
    by_id: Dict[str, List[Dict[str, Any]]] = {}
    for row in observations:
        by_id.setdefault(row["id"], []).append(row)
    schema = input_schema()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            if path == "/health":
                self._send(
                    200,
                    {
                        "status": "ok",
                        "observations": summary["observations"],
                        "series": summary["series"],
                        "min_percent": summary["min_percent"],
                    },
                )
            elif path == "/observations":
                self._send(200, {"count": len(observations), "observations": list(observations)})
            elif path == "/changes":
                self._send(
                    200,
                    {
                        "count": len(changes),
                        "min_percent": summary["min_percent"],
                        "changes": list(changes),
                    },
                )
            elif path == "/series":
                self._send(200, {"count": len(series), "series": list(series)})
            elif path == "/summary":
                self._send(200, summary)
            elif path == "/schema":
                self._send(200, schema)
            elif path.startswith("/observations/"):
                observation_id = unquote(path.split("/", 2)[2])
                if observation_id in by_id:
                    rows = by_id[observation_id]
                    self._send(
                        200,
                        {"id": observation_id, "count": len(rows), "observations": rows},
                    )
                else:
                    self._send(404, {"error": "observation_not_found", "id": observation_id})
            else:
                self._send(404, {"error": "not_found", "path": parsed.path})

        def _send(self, status: int, payload: Any) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: Any) -> None:
            return

    return Handler


def build_server(
    csv_path: Path,
    host: str = "127.0.0.1",
    port: int = 8765,
    min_percent: float = DEFAULT_MIN_PERCENT,
) -> Tuple[ThreadingHTTPServer, Dict[str, Any]]:
    fieldnames, records = load_rows(csv_path)
    result = review_records(fieldnames, records, min_percent)
    server = ThreadingHTTPServer((host, port), make_handler(result))
    return server, result


def _positive_float(value: str) -> float:
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a number") from None
    if not (number > 0 and number < float("inf")):
        raise argparse.ArgumentTypeError("must be greater than 0")
    return number


SCAFFOLD_README = """# Story metrics review workspace

1. Replace `story_metrics.csv` with your own observations.
2. Run the review:

   python3 story_ops.py review story_metrics.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md

3. Serve the same rows locally:

   python3 story_ops.py serve story_metrics.csv --port 8765

Required columns: id, entity_name, metric_value, currency, captured_at.
`captured_at` must be ISO 8601 with a timezone such as 2026-12-01T09:00:00Z.
"""


def scaffold(dest: Path, force: bool = False) -> List[Path]:
    if dest.exists() and any(dest.iterdir()) and not force:
        raise InputError(f"{dest} is not empty; pass --force to overwrite the starter files")
    dest.mkdir(parents=True, exist_ok=True)
    example = Path(__file__).resolve().parent / "examples" / "story_metrics.csv"
    if not example.is_file():
        raise InputError(f"Bundled example not found: {example}")
    csv_dest = dest / "story_metrics.csv"
    readme_dest = dest / "README.md"
    csv_dest.write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
    readme_dest.write_text(SCAFFOLD_README, encoding="utf-8")
    return [csv_dest, readme_dest]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="story_ops.py",
        description="Validate a story metrics CSV and flag material percent changes.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    review_p = sub.add_parser("review", help="Review observations and flag material changes.")
    review_p.add_argument("csv_path", type=Path, help="Metric observations CSV to review.")
    review_p.add_argument(
        "--min-percent",
        dest="min_percent",
        type=_positive_float,
        default=DEFAULT_MIN_PERCENT,
        help="Absolute percent change that counts as material, default 10.",
    )
    review_p.add_argument("--csv", dest="csv_out", type=Path, help="Write the enriched CSV.")
    review_p.add_argument("--md", dest="md_out", type=Path, help="Write the Markdown summary.")
    review_p.add_argument("--json", dest="json_out", type=Path, help="Write the review as JSON.")
    review_p.add_argument("--quiet", action="store_true", help="Do not print the Markdown summary.")

    validate_p = sub.add_parser("validate", help="Validate the CSV without writing files.")
    validate_p.add_argument("csv_path", type=Path, help="Metric observations CSV to validate.")

    serve_p = sub.add_parser("serve", help="Serve reviewed observations on a local read-only JSON API.")
    serve_p.add_argument("csv_path", type=Path, help="Metric observations CSV to serve.")
    serve_p.add_argument("--host", default="127.0.0.1", help="Bind host, default 127.0.0.1.")
    serve_p.add_argument("--port", type=int, default=8765, help="Port, default 8765.")
    serve_p.add_argument(
        "--min-percent",
        dest="min_percent",
        type=_positive_float,
        default=DEFAULT_MIN_PERCENT,
        help="Absolute percent change that counts as material, default 10.",
    )

    scaffold_p = sub.add_parser("scaffold", help="Create a starter workspace with the example CSV.")
    scaffold_p.add_argument("dest", type=Path, help="Directory for the workspace.")
    scaffold_p.add_argument("--force", action="store_true", help="Overwrite starter files in a non-empty directory.")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))

    if args.command == "serve":
        try:
            server, result = build_server(
                args.csv_path, host=args.host, port=args.port, min_percent=args.min_percent
            )
        except InputError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        host, port = server.server_address[:2]
        print(
            f"Serving {result['summary']['observations']} observations on http://{host}:{port}",
            flush=True,
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
        return 0

    if args.command == "scaffold":
        try:
            created = scaffold(args.dest, force=args.force)
        except (InputError, OSError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        for path in created:
            print(f"created {path}")
        return 0

    try:
        fieldnames, records = load_rows(args.csv_path)
        min_percent = getattr(args, "min_percent", DEFAULT_MIN_PERCENT)
        result = review_records(fieldnames, records, min_percent)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    summary = result["summary"]
    if args.command == "validate":
        print(
            f"Valid: {summary['observations']} observations, {summary['series']} series, "
            f"currencies {', '.join(summary['currencies'])}, "
            f"{summary['date_range']['start']} to {summary['date_range']['end']}"
        )
        return 0

    markdown = render_markdown(summary)
    try:
        if args.csv_out is not None:
            write_csv(args.csv_out, fieldnames, result["observations"])
        if args.md_out is not None:
            write_text(args.md_out, markdown)
        if args.json_out is not None:
            write_json(args.json_out, result)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not args.quiet:
        print(markdown, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
