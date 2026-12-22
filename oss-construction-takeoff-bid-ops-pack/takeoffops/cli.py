"""Command line interface for takeoffops."""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import date
from pathlib import Path
from typing import List, Optional

from . import __version__
from .core import (
    ValidationError,
    deadline_rows,
    load_config,
    pipeline,
    read_bids,
    takeoff_rows,
)
from .budget import budget_markdown, budget_payload
from .render import (
    deadlines_table,
    json_text,
    pipeline_markdown,
    rows_csv,
    takeoff_table,
)
from .review import (
    review_file,
    review_flags_csv,
    review_json_text,
    review_markdown,
)
from .server import build_server
from .worksheet import (
    worksheet_csv,
    worksheet_file,
    worksheet_json_text,
    worksheet_markdown,
    worksheet_needs_follow_up,
)

ASSET_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ASSET_ROOT / "templates"
DEADLINE_COLUMNS = [
    "id",
    "entity_name",
    "stage",
    "due_date",
    "days_left",
    "urgency",
    "metric_value",
    "currency",
    "estimator",
    "probability_pct",
]
TAKEOFF_COLUMNS = [
    "id",
    "entity_name",
    "stage",
    "metric_value",
    "currency",
    "takeoff_qty",
    "unit",
    "unit_cost",
    "takeoff_cost",
    "margin",
    "margin_pct",
    "flag",
]


def _as_of(value: Optional[str]) -> date:
    if value is None:
        return date.today()
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValidationError([f"--as-of: expected YYYY-MM-DD, got {value!r}"]) from exc


def _print_errors(errors: List[str]) -> None:
    for error in errors:
        print(f"error: {error}", file=sys.stderr)


def _load(args) -> tuple:
    try:
        as_of = _as_of(args.as_of)
        config = load_config(Path(args.config) if getattr(args, "config", None) else None)
        bids = read_bids(Path(args.path), as_of=as_of)
        return bids, as_of, config
    except ValidationError as exc:
        _print_errors(exc.errors)
        raise SystemExit(2) from exc


def cmd_validate(args) -> int:
    bids, as_of, _ = _load(args)
    active = sum(1 for bid in bids if bid.active)
    awarded = sum(1 for bid in bids if bid.stage == "awarded")
    lost = sum(1 for bid in bids if bid.stage == "lost")
    print(
        f"OK: {len(bids)} bids ({active} active, {awarded} awarded, {lost} lost) validated as of {as_of.isoformat()}"
    )
    return 0


def cmd_pipeline(args) -> int:
    bids, as_of, config = _load(args)
    result = pipeline(bids, as_of, config)
    if args.format == "json":
        sys.stdout.write(json_text(result))
    else:
        sys.stdout.write(pipeline_markdown(result))
    return 0


def cmd_deadlines(args) -> int:
    bids, as_of, config = _load(args)
    try:
        result = deadline_rows(bids, as_of, config, days=args.days)
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    if args.format == "json":
        sys.stdout.write(json_text(result))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(result["rows"], DEADLINE_COLUMNS))
    else:
        sys.stdout.write(deadlines_table(result))
    return 0


def cmd_takeoff(args) -> int:
    bids, _, _ = _load(args)
    result = takeoff_rows(bids)
    if args.format == "json":
        sys.stdout.write(json_text(result))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(result["rows"], TAKEOFF_COLUMNS))
    else:
        sys.stdout.write(takeoff_table(result))
    return 0


def cmd_scaffold(args) -> int:
    target = Path(args.directory)
    if target.exists() and any(target.iterdir()) and not args.force:
        print(f"error: {target} already exists and is not empty (use --force to overwrite files)", file=sys.stderr)
        return 2
    if not TEMPLATES_DIR.is_dir():
        print(f"error: packaged templates not found at {TEMPLATES_DIR}", file=sys.stderr)
        return 2
    target.mkdir(parents=True, exist_ok=True)
    copied = []
    for source in sorted(TEMPLATES_DIR.iterdir()):
        if source.is_file():
            destination = target / source.name
            shutil.copy2(source, destination)
            copied.append(source.name)
    print(f"Created starter workspace in {target}")
    for name in copied:
        print(f"  {name}")
    print("Next: python3 -m takeoffops pipeline bid-log.csv --as-of 2026-12-15")
    return 0


def _write_output(path_text: str, content: str) -> None:
    target = Path(path_text)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def cmd_review(args) -> int:
    try:
        threshold = float(args.threshold)
        report = review_file(Path(args.path), threshold=threshold)
    except ValueError as exc:
        print(f"error: --threshold: expected a number, got {args.threshold!r}", file=sys.stderr)
        return 2
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    if args.csv:
        _write_output(args.csv, review_flags_csv(report))
    if args.md:
        _write_output(args.md, review_markdown(report))
    if args.json:
        _write_output(args.json, review_json_text(report))
    if not args.quiet:
        sys.stdout.write(review_markdown(report))
    if args.strict and report["summary"]["material_changes"] > 0:
        return 1
    return 0


def cmd_worksheet(args) -> int:
    try:
        report = worksheet_file(Path(args.path))
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    if args.csv:
        _write_output(args.csv, worksheet_csv(report))
    if args.md:
        _write_output(args.md, worksheet_markdown(report))
    if args.json:
        _write_output(args.json, worksheet_json_text(report))
    if not args.quiet:
        sys.stdout.write(worksheet_markdown(report))
    if args.strict and worksheet_needs_follow_up(report):
        return 1
    return 0


def cmd_budget(args) -> int:
    overrides = {}
    for item in args.set or []:
        if "=" not in item:
            print(f"error: --set expects label=value, got {item!r}", file=sys.stderr)
            return 2
        label, raw = item.split("=", 1)
        label = label.strip()
        try:
            value = float(raw)
        except ValueError:
            print(f"error: --set value for {label} must be a number, got {raw!r}", file=sys.stderr)
            return 2
        if label in overrides:
            print(f"error: --set label repeated: {label}", file=sys.stderr)
            return 2
        overrides[label] = value
    try:
        payload = budget_payload(Path(args.path), overrides=overrides, pack_price=args.pack_price)
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    if args.json:
        _write_output(args.json, json_text(payload))
    if args.md:
        _write_output(args.md, budget_markdown(payload))
    if not args.quiet:
        sys.stdout.write(json_text(payload))
    return 0


def cmd_serve(args) -> int:
    if not 0 <= args.port <= 65535:
        print(f"error: --port must be between 0 and 65535, got {args.port}", file=sys.stderr)
        return 2
    try:
        server, state = build_server(
            Path(args.path), port=args.port, threshold=args.threshold, host=args.host
        )
    except ValueError as exc:
        print(f"error: --threshold: expected a number, got {args.threshold!r}", file=sys.stderr)
        return 2
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    host, port = server.server_address[0], server.server_address[1]
    print(
        f"Serving {len(state['observations'])} observations on http://{host}:{port}",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="takeoffops",
        description="Local construction takeoff, bid deadline and weighted pipeline toolkit for CSV bid logs.",
    )
    parser.add_argument("--version", action="version", version=f"takeoffops {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="validate a bid log CSV against the takeoffops schema")
    p_validate.add_argument("path", help="bid log CSV path")
    p_validate.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_validate.add_argument("--config", help="bid config JSON path")
    p_validate.set_defaults(func=cmd_validate)

    p_pipeline = sub.add_parser("pipeline", help="summarize active bids, weighted pipeline, deadlines and win rate")
    p_pipeline.add_argument("path", help="bid log CSV path")
    p_pipeline.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_pipeline.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p_pipeline.add_argument("--config", help="bid config JSON path")
    p_pipeline.set_defaults(func=cmd_pipeline)

    p_deadlines = sub.add_parser("deadlines", help="list overdue and upcoming bid submission deadlines")
    p_deadlines.add_argument("path", help="bid log CSV path")
    p_deadlines.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_deadlines.add_argument("--days", type=int, default=30, help="look ahead N days (default: 30); overdue always included")
    p_deadlines.add_argument("--format", choices=["table", "json", "csv"], default="table")
    p_deadlines.add_argument("--config", help="bid config JSON path")
    p_deadlines.set_defaults(func=cmd_deadlines)

    p_takeoff = sub.add_parser("takeoff", help="compare quantity x unit cost takeoffs against bid values")
    p_takeoff.add_argument("path", help="bid log CSV path")
    p_takeoff.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_takeoff.add_argument("--format", choices=["table", "json", "csv"], default="table")
    p_takeoff.add_argument("--config", help="bid config JSON path")
    p_takeoff.set_defaults(func=cmd_takeoff)

    p_review = sub.add_parser("review", help="flag consecutive bid revision changes at or above the threshold")
    p_review.add_argument("path", help="bid revision CSV path")
    p_review.add_argument("--threshold", type=float, default=10.0, help="minimum absolute percent change to flag (default: 10)")
    p_review.add_argument("--csv", help="write material change flags to this CSV path")
    p_review.add_argument("--md", help="write the Markdown review summary to this path")
    p_review.add_argument("--json", help="write the JSON review report to this path")
    p_review.add_argument("--quiet", action="store_true", help="do not print the Markdown summary")
    p_review.add_argument("--strict", action="store_true", help="exit 1 when at least one material change is flagged")
    p_review.set_defaults(func=cmd_review)

    p_worksheet = sub.add_parser("worksheet", help="route bid revision review worksheet rows to next checks")
    p_worksheet.add_argument("path", help="bid revision worksheet CSV path")
    p_worksheet.add_argument("--csv", help="write routed worksheet rows to this CSV path")
    p_worksheet.add_argument("--md", help="write the Markdown worksheet summary to this path")
    p_worksheet.add_argument("--json", help="write the JSON worksheet report to this path")
    p_worksheet.add_argument("--quiet", action="store_true", help="do not print the Markdown summary")
    p_worksheet.add_argument("--strict", action="store_true", help="exit 1 when a revision needs follow-up or an expected status differs")
    p_worksheet.set_defaults(func=cmd_worksheet)

    p_budget = sub.add_parser("budget", help="resolve a raw-grid time budget workbook and payback against the pack price")
    p_budget.add_argument("path", help="raw-grid CSV workbook path")
    p_budget.add_argument("--set", action="append", default=[], metavar="LABEL=VALUE", help="override an input cell by its row label (repeatable)")
    p_budget.add_argument("--pack-price", type=float, default=139.0, help="one-time pack price in USD for payback (default: 139)")
    p_budget.add_argument("--json", help="write the resolved workbook JSON to this path")
    p_budget.add_argument("--md", help="write the Markdown budget summary to this path")
    p_budget.add_argument("--quiet", action="store_true", help="do not print the JSON result")
    p_budget.set_defaults(func=cmd_budget)

    p_serve = sub.add_parser("serve", help="serve review results from a local read-only JSON API")
    p_serve.add_argument("path", help="bid revision observations CSV path")
    p_serve.add_argument("--port", type=int, default=8765, help="port on 127.0.0.1 (default: 8765)")
    p_serve.add_argument("--threshold", type=float, default=10.0, help="minimum absolute percent change to flag (default: 10)")
    p_serve.add_argument("--host", default="127.0.0.1", help="bind address (default: 127.0.0.1)")
    p_serve.set_defaults(func=cmd_serve)

    p_scaffold = sub.add_parser("scaffold", help="copy the sample bid log, config and quickstart into a new folder")
    p_scaffold.add_argument("directory", help="target directory")
    p_scaffold.add_argument("--force", action="store_true", help="overwrite files in an existing non-empty directory")
    p_scaffold.set_defaults(func=cmd_scaffold)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
