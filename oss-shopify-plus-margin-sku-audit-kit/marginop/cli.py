"""Command line interface for marginop."""

from __future__ import annotations

import argparse
import shutil
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import List, Optional

from . import __version__
from .core import (
    Config,
    ValidationError,
    analyze,
    filter_flagged,
    load_config,
    read_skus,
)
from .render import audit_markdown, json_text, skus_csv, skus_markdown

ASSET_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ASSET_ROOT / "templates"


def _print_errors(errors: List[str]) -> None:
    for error in errors:
        print(f"error: {error}", file=sys.stderr)


def _config(args) -> Config:
    base = load_config(Path(args.config) if getattr(args, "config", None) else None)
    min_margin = base.min_margin_pct
    low_stock = base.low_stock_threshold
    if getattr(args, "min_margin", None) is not None:
        try:
            min_margin = Decimal(args.min_margin)
        except InvalidOperation as exc:
            raise ValidationError([f"--min-margin: expected a number, got {args.min_margin!r}"]) from exc
        if not min_margin.is_finite() or min_margin < 0 or min_margin >= 100:
            raise ValidationError(["--min-margin must be between 0 and 99.9"])
    if getattr(args, "low_stock", None) is not None:
        if args.low_stock < 0:
            raise ValidationError(["--low-stock must be 0 or more"])
        low_stock = args.low_stock
    return Config(
        min_margin_pct=min_margin,
        low_stock_threshold=low_stock,
        currency_symbol=base.currency_symbol,
    )


def _load(args):
    config = _config(args)
    rows = read_skus(Path(args.path), config=config)
    return rows, config


def cmd_validate(args) -> int:
    rows, config = _load(args)
    counts = {status: sum(1 for row in rows if row.status == status) for status in ("active", "draft", "archived")}
    print(
        f"OK: {len(rows)} SKUs validated "
        f"({counts['active']} active, {counts['draft']} draft, {counts['archived']} archived); "
        f"target margin {config.min_margin_pct}%"
    )
    return 0


def cmd_audit(args) -> int:
    rows, config = _load(args)
    result = analyze(rows, config, top=args.top)
    if args.format == "json":
        sys.stdout.write(json_text(result))
    else:
        sys.stdout.write(audit_markdown(result, config.currency_symbol))
    return 0


def cmd_skus(args) -> int:
    rows, config = _load(args)
    result = analyze(rows, config, top=0)
    items = filter_flagged(
        result["skus"],
        below_margin=args.below_margin,
        below_map=args.below_map,
        out_of_stock=args.out_of_stock,
        low_stock=args.low_stock_only,
    )
    if args.top and args.top > 0:
        items = items[: args.top]
    if args.format == "json":
        sys.stdout.write(json_text({"skus": items}))
    elif args.format == "markdown":
        sys.stdout.write(skus_markdown(items, config.currency_symbol))
    else:
        sys.stdout.write(skus_csv(items))
    return 0


def cmd_scaffold(args) -> int:
    destination = Path(args.directory).expanduser()
    if destination.exists():
        if not destination.is_dir():
            _print_errors([f"destination exists and is not a directory: {destination}"])
            return 2
        if any(destination.iterdir()):
            _print_errors([f"destination exists and is not empty: {destination}"])
            return 2
    destination.mkdir(parents=True, exist_ok=True)
    for name in ("shopify_products_sample.csv", "audit-config.json"):
        source = TEMPLATES_DIR / name
        if not source.is_file():
            _print_errors([f"template missing: {source}"])
            return 2
        shutil.copyfile(source, destination / name)
    (destination / "README.md").write_text(
        "# marginop workspace\n\n"
        "Run the local audit against the sample export:\n\n"
        "```bash\n"
        "python3 -m marginop validate shopify_products_sample.csv\n"
        "python3 -m marginop audit shopify_products_sample.csv --config audit-config.json\n"
        "python3 -m marginop skus shopify_products_sample.csv --below-margin\n"
        "```\n\n"
        "Replace `shopify_products_sample.csv` with your own Shopify product export using the same columns.\n"
        "The audit is read-only and keeps your data on this machine.\n",
        encoding="utf-8",
    )
    print(f"Scaffolded marginop workspace in {destination}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="marginop",
        description="Audit Shopify Plus product margins and SKU flags from a CSV export.",
    )
    parser.add_argument("--version", action="version", version=f"marginop {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("path", help="path to the SKU CSV export")
    common.add_argument("--config", help="path to audit-config.json")
    common.add_argument("--min-margin", help="target gross margin percent, 0 to 99.9")
    common.add_argument("--low-stock", type=int, help="low-stock threshold in units")

    validate = sub.add_parser("validate", parents=[common], help="validate a SKU CSV export")
    validate.set_defaults(func=cmd_validate)

    audit = sub.add_parser("audit", parents=[common], help="print a margin and SKU audit report")
    audit.add_argument("--format", choices=("markdown", "json"), default="markdown")
    audit.add_argument("--top", type=int, default=10, help="flagged SKUs to include in the report")
    audit.set_defaults(func=cmd_audit)

    skus = sub.add_parser("skus", parents=[common], help="print per-SKU metrics")
    skus.add_argument("--format", choices=("csv", "json", "markdown"), default="csv")
    skus.add_argument("--below-margin", action="store_true", help="only zero, negative or below-target margin SKUs")
    skus.add_argument("--below-map", action="store_true", help="only SKUs priced below MAP")
    skus.add_argument("--out-of-stock", action="store_true", help="only SKUs with zero quantity")
    skus.add_argument("--low-stock-only", action="store_true", help="only SKUs flagged low stock")
    skus.add_argument("--top", type=int, default=0, help="limit rows after filtering")
    skus.set_defaults(func=cmd_skus)

    scaffold = sub.add_parser("scaffold", help="create a local workspace with the sample CSV and config")
    scaffold.add_argument("directory", help="new or empty directory for the workspace")
    scaffold.set_defaults(func=cmd_scaffold)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2


if __name__ == "__main__":
    sys.exit(main())
