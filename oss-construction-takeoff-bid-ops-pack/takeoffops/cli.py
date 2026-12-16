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
from .render import (
    deadlines_table,
    json_text,
    pipeline_markdown,
    rows_csv,
    takeoff_table,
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
