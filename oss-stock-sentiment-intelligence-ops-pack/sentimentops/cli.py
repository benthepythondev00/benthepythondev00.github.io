"""Command line interface for sentimentops."""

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
    alert_rows,
    analyze,
    entity_rows,
    load_config,
    read_observations,
)
from .render import (
    ALERT_COLUMNS,
    ENTITY_COLUMNS,
    alert_table,
    analysis_markdown,
    entity_table,
    json_text,
    rows_csv,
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


def _print_errors(errors: List[str]) -> None:
    for error in errors:
        print(f"error: {error}", file=sys.stderr)


def _load(args) -> tuple:
    try:
        as_of = _as_of(args.as_of)
        config = load_config(Path(args.config) if getattr(args, "config", None) else None)
        observations = read_observations(Path(args.path), as_of=as_of)
        return observations, as_of, config
    except ValidationError as exc:
        _print_errors(exc.errors)
        raise SystemExit(2) from exc


def cmd_validate(args) -> int:
    observations, as_of, _ = _load(args)
    tickers = len({o.ticker for o in observations})
    print(f"OK: {len(observations)} observations ({tickers} tickers) validated as of {as_of.isoformat()}")
    if any(o.momentum_signal for o in observations):
        scored = sum(o.score is not None for o in observations)
        print(f"Actor labels describe attention momentum. {scored} rows have a separate sentiment score.")
    return 0


def cmd_analyze(args) -> int:
    observations, as_of, config = _load(args)
    try:
        result = analyze(observations, as_of, config=config, days=args.days)
        entities = entity_rows(observations, as_of, config=config, days=args.days, sort="score")
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    if args.format == "json":
        sys.stdout.write(json_text(result))
    else:
        sys.stdout.write(analysis_markdown(result, entities))
    return 0


def cmd_entities(args) -> int:
    observations, as_of, config = _load(args)
    try:
        rows = entity_rows(
            observations,
            as_of,
            config=config,
            days=args.days,
            sort=args.sort,
            label=args.label,
        )
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    if args.format == "json":
        sys.stdout.write(json_text(rows))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(rows, ENTITY_COLUMNS))
    else:
        sys.stdout.write(entity_table(rows))
    return 0


def cmd_alerts(args) -> int:
    observations, as_of, config = _load(args)
    try:
        rows = alert_rows(observations, as_of, config=config, days=args.days, min_band=args.band)
    except ValidationError as exc:
        _print_errors(exc.errors)
        return 2
    if args.format == "json":
        sys.stdout.write(json_text(rows))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(rows, ALERT_COLUMNS))
    else:
        sys.stdout.write(alert_table(rows))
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
    print("Next: python3 -m sentimentops analyze sentiment.csv --as-of 2026-12-16")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sentimentops",
        description="Local stock sentiment review and alert toolkit for CSV exports.",
    )
    parser.add_argument("--version", action="version", version=f"sentimentops {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="validate an observation CSV against the sentimentops schema")
    p_validate.add_argument("path", help="observation CSV path")
    p_validate.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_validate.set_defaults(func=cmd_validate)

    p_analyze = sub.add_parser("analyze", help="summarize sentiment, movers and the alert queue")
    p_analyze.add_argument("path", help="observation CSV path")
    p_analyze.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_analyze.add_argument("--days", type=int, default=7, help="window length in days (default: 7)")
    p_analyze.add_argument("--config", help="alert config JSON path")
    p_analyze.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p_analyze.set_defaults(func=cmd_analyze)

    p_entities = sub.add_parser("entities", help="list tickers with sentiment index and change")
    p_entities.add_argument("path", help="observation CSV path")
    p_entities.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_entities.add_argument("--days", type=int, default=7, help="window length in days (default: 7)")
    p_entities.add_argument("--sort", choices=["score", "delta", "mentions", "ticker"], default="score")
    p_entities.add_argument("--label", choices=["bullish", "neutral", "bearish"], default=None)
    p_entities.add_argument("--config", help="alert config JSON path")
    p_entities.add_argument("--format", choices=["table", "json", "csv"], default="table")
    p_entities.set_defaults(func=cmd_entities)

    p_alerts = sub.add_parser("alerts", help="rank tickers by explainable alert score")
    p_alerts.add_argument("path", help="observation CSV path")
    p_alerts.add_argument("--as-of", help="snapshot date YYYY-MM-DD (default: today)")
    p_alerts.add_argument("--days", type=int, default=7, help="window length in days (default: 7)")
    p_alerts.add_argument("--band", choices=["low", "medium", "high"], default="low")
    p_alerts.add_argument("--config", help="alert config JSON path")
    p_alerts.add_argument("--format", choices=["table", "json", "csv"], default="table")
    p_alerts.set_defaults(func=cmd_alerts)

    p_scaffold = sub.add_parser("scaffold", help="copy the sample CSV, alert config and quickstart into a new folder")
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
