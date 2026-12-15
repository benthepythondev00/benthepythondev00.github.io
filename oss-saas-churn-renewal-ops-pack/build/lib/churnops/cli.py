"""Command line interface for churnops."""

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
    read_subscriptions,
    renewal_rows,
    risk_rows,
)
from .render import analysis_markdown, json_text, renewals_table, risk_table, rows_csv

ASSET_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ASSET_ROOT / "templates"
RISK_COLUMNS = [
    "customer_id",
    "customer_name",
    "plan",
    "mrr",
    "renews_at",
    "days_to_renewal",
    "risk_score",
    "risk_band",
    "next_step",
    "signals",
]
RENEWAL_COLUMNS = [
    "customer_id",
    "customer_name",
    "plan",
    "mrr",
    "renews_at",
    "days_to_renewal",
    "risk_score",
    "risk_band",
    "next_step",
    "signals",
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
        subscriptions = read_subscriptions(Path(args.path), as_of=as_of)
        return subscriptions, as_of, config
    except ValidationError as exc:
        _print_errors(exc.errors)
        raise SystemExit(2) from exc


def cmd_validate(args) -> int:
    subscriptions, as_of, _ = _load(args)
    active = sum(1 for s in subscriptions if s.status == "active")
    churned = sum(1 for s in subscriptions if s.status == "churned")
    print(
        f"OK: {len(subscriptions)} subscriptions ({active} active, {churned} churned) validated as of {as_of.isoformat()}"
    )
    return 0


def cmd_analyze(args) -> int:
    subscriptions, as_of, config = _load(args)
    result = analyze(subscriptions, as_of, config=config)
    if args.format == "json":
        sys.stdout.write(json_text(result))
    else:
        sys.stdout.write(analysis_markdown(result))
    return 0


def cmd_risk(args) -> int:
    subscriptions, as_of, config = _load(args)
    days = args.days
    rows = risk_rows(subscriptions, as_of, config=config, days=days, min_band=args.band)
    if args.format == "json":
        sys.stdout.write(json_text(rows))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(rows, RISK_COLUMNS))
    else:
        sys.stdout.write(risk_table(rows))
    return 0


def cmd_renewals(args) -> int:
    subscriptions, as_of, config = _load(args)
    rows = renewal_rows(subscriptions, as_of, config=config, days=args.days)
    if args.format == "json":
        sys.stdout.write(json_text(rows))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(rows, RENEWAL_COLUMNS))
    else:
        sys.stdout.write(renewals_table(rows))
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
    print("Next: python3 -m churnops analyze subscriptions.csv --as-of 2026-12-15")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="churnops",
        description="Local SaaS churn, retention and renewal risk toolkit for subscription CSV exports.",
    )
    parser.add_argument("--version", action="version", version=f"churnops {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="validate a subscription CSV against the churnops schema")
    p_validate.add_argument("path", help="subscription CSV path")
    p_validate.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_validate.set_defaults(func=cmd_validate)

    p_analyze = sub.add_parser("analyze", help="compute MRR churn, NRR, GRR and renewal windows")
    p_analyze.add_argument("path", help="subscription CSV path")
    p_analyze.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_analyze.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p_analyze.add_argument("--config", help="risk config JSON path")
    p_analyze.set_defaults(func=cmd_analyze)

    p_risk = sub.add_parser("risk", help="rank active accounts by renewal risk")
    p_risk.add_argument("path", help="subscription CSV path")
    p_risk.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_risk.add_argument("--days", type=int, default=None, help="only include renewals in the next N days")
    p_risk.add_argument("--band", choices=["low", "medium", "high"], default="low")
    p_risk.add_argument("--format", choices=["table", "json", "csv"], default="table")
    p_risk.add_argument("--config", help="risk config JSON path")
    p_risk.set_defaults(func=cmd_risk)

    p_renewals = sub.add_parser("renewals", help="list active renewals due in the next N days")
    p_renewals.add_argument("path", help="subscription CSV path")
    p_renewals.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_renewals.add_argument("--days", type=int, default=30)
    p_renewals.add_argument("--format", choices=["table", "json", "csv"], default="table")
    p_renewals.add_argument("--config", help="risk config JSON path")
    p_renewals.set_defaults(func=cmd_renewals)

    p_scaffold = sub.add_parser("scaffold", help="copy the sample CSV, risk config and quickstart into a new folder")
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
