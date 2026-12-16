"""Command line interface for returnops."""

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
    analyze,
    load_config,
    load_dataset,
    queue_rows,
    read_dataset,
    sku_rows,
)
from .render import (
    QUEUE_COLUMNS,
    SKU_COLUMNS,
    analysis_markdown,
    json_text,
    queue_table,
    rows_csv,
    sku_table,
)

ASSET_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ASSET_ROOT / "templates"


def _as_of(value: Optional[str]) -> date:
    if value is None:
        return date.today()
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValidationError([f"--as-of: expected YYYY-MM-DD, got {value!r}"]) from exc


def _config(value: Optional[str]):
    return load_config(Path(value) if value else None)


def _print_errors(errors: List[str]) -> None:
    for error in errors:
        print(f"error: {error}", file=sys.stderr)


def _load(args):
    try:
        as_of = _as_of(args.as_of)
        config = _config(getattr(args, "config", None))
        orders, returns = load_dataset(Path(args.orders), Path(args.returns), as_of=as_of)
        return orders, returns, as_of, config
    except ValidationError as exc:
        _print_errors(exc.errors)
        raise SystemExit(2) from exc


def cmd_validate(args) -> int:
    try:
        as_of = _as_of(args.as_of)
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    dataset = read_dataset(Path(args.orders), Path(args.returns), as_of=as_of)
    for warning in dataset.warnings:
        print(f"warning: {warning}")
    for error in dataset.errors:
        print(f"error: {error}", file=sys.stderr)
    units_sold = sum(order.units_sold for order in dataset.orders)
    gross = sum((order.gross_revenue for order in dataset.orders), start=0)
    returned_units = sum(record.quantity for record in dataset.returns)
    refunded = sum((record.refund_amount for record in dataset.returns), start=0)
    if dataset.errors:
        print(
            f"FAILED: {len(dataset.errors)} error(s), {len(dataset.warnings)} warning(s)",
            file=sys.stderr,
        )
        return 2
    print(
        f"OK: orders {len(dataset.orders)} rows / {units_sold} units / ${gross:,.2f}; "
        f"returns {len(dataset.returns)} rows / {returned_units} units / ${refunded:,.2f} "
        f"as of {as_of.isoformat()} ({len(dataset.warnings)} warning(s))"
    )
    return 0


def cmd_analyze(args) -> int:
    orders, returns, as_of, config = _load(args)
    result = analyze(orders, returns, as_of, config=config)
    if args.format == "json":
        sys.stdout.write(json_text(result))
    else:
        sys.stdout.write(analysis_markdown(result))
    return 0


def cmd_sku(args) -> int:
    orders, returns, _, config = _load(args)
    rows = sku_rows(orders, returns, config=config)
    if args.flag:
        rows = [row for row in rows if args.flag in row["flags"]]
    if args.format == "json":
        sys.stdout.write(json_text(rows))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(rows, SKU_COLUMNS))
    else:
        sys.stdout.write(sku_table(rows))
    return 0


def cmd_queue(args) -> int:
    orders, returns, as_of, config = _load(args)
    if args.aging_days is not None:
        if args.aging_days < 0:
            print("error: --aging-days must be 0 or more", file=sys.stderr)
            return 2
        config["aging_days"] = float(args.aging_days)
    rows = queue_rows(orders, returns, as_of, config=config)
    if args.format == "json":
        sys.stdout.write(json_text(rows))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(rows, QUEUE_COLUMNS))
    else:
        sys.stdout.write(queue_table(rows))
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
    print("Next: python3 -m returnops analyze orders.csv returns.csv --as-of 2026-12-15")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="returnops",
        description="Local e-commerce returns and margin recovery toolkit for order and return CSV exports.",
    )
    parser.add_argument("--version", action="version", version=f"returnops {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="validate orders and returns CSV files against the schema")
    p_validate.add_argument("orders", help="orders CSV path")
    p_validate.add_argument("returns", help="returns CSV path")
    p_validate.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_validate.set_defaults(func=cmd_validate)

    p_analyze = sub.add_parser("analyze", help="calculate return rate, recovery and net margin leak")
    p_analyze.add_argument("orders", help="orders CSV path")
    p_analyze.add_argument("returns", help="returns CSV path")
    p_analyze.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_analyze.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p_analyze.add_argument("--config", help="recovery config JSON path")
    p_analyze.set_defaults(func=cmd_analyze)

    p_sku = sub.add_parser("sku", help="rank SKUs by net margin leak and flag high-return or high-leak items")
    p_sku.add_argument("orders", help="orders CSV path")
    p_sku.add_argument("returns", help="returns CSV path")
    p_sku.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_sku.add_argument("--format", choices=["table", "json", "csv"], default="table")
    p_sku.add_argument("--flag", choices=["high_return", "high_leak"], help="only show rows with this flag")
    p_sku.add_argument("--config", help="recovery config JSON path")
    p_sku.set_defaults(func=cmd_sku)

    p_queue = sub.add_parser("queue", help="list open returns and pending dispositions by priority")
    p_queue.add_argument("orders", help="orders CSV path")
    p_queue.add_argument("returns", help="returns CSV path")
    p_queue.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_queue.add_argument("--aging-days", type=int, help="override the receipt window in days")
    p_queue.add_argument("--format", choices=["table", "json", "csv"], default="table")
    p_queue.add_argument("--config", help="recovery config JSON path")
    p_queue.set_defaults(func=cmd_queue)

    p_scaffold = sub.add_parser("scaffold", help="copy the sample CSVs, config and quickstart into a new folder")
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
