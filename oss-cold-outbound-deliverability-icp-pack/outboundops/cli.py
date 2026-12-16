"""Command line interface for outboundops."""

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
    build_plan,
    clean_leads,
    deliverability_report,
    icp_report,
    load_config,
    read_domains,
    read_leads,
    read_suppressions,
)
from .render import (
    CLEAN_COLUMNS,
    DOMAIN_COLUMNS,
    ICP_COLUMNS,
    PLAN_QUEUE_COLUMNS,
    SUPPRESSED_COLUMNS,
    deliverability_markdown,
    deliverability_table,
    hygiene_markdown,
    hygiene_table,
    icp_markdown,
    icp_table,
    json_text,
    plan_markdown,
    plan_table,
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


def _fail(exc: ValidationError) -> None:
    for error in exc.errors:
        print(f"error: {error}", file=sys.stderr)
    raise SystemExit(2) from exc


def cmd_validate(args) -> int:
    try:
        leads = read_leads(Path(args.path), strict_email=True)
        domains = read_domains(Path(args.domains)) if args.domains else []
    except ValidationError as exc:
        _fail(exc)
        return 2
    if args.domains:
        print(f"OK: {len(leads)} leads and {len(domains)} sending domains validated")
    else:
        print(f"OK: {len(leads)} leads validated")
    return 0


def cmd_icp(args) -> int:
    try:
        config = load_config(Path(args.config) if args.config else None)
        leads = read_leads(Path(args.path), strict_email=False)
        suppressions = read_suppressions(Path(args.suppressions)) if args.suppressions else None
        report = icp_report(leads, config, suppressions=suppressions)
    except ValidationError as exc:
        _fail(exc)
        return 2
    if args.format == "json":
        sys.stdout.write(json_text(report))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(report["leads"], ICP_COLUMNS))
    elif args.format == "table":
        sys.stdout.write(icp_table(report))
    else:
        sys.stdout.write(icp_markdown(report))
    return 0


def cmd_deliverability(args) -> int:
    try:
        config = load_config(Path(args.config) if args.config else None)
        domains = read_domains(Path(args.path))
        report = deliverability_report(domains, config)
    except ValidationError as exc:
        _fail(exc)
        return 2
    if args.format == "json":
        sys.stdout.write(json_text(report))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(report["domains"], DOMAIN_COLUMNS))
    elif args.format == "table":
        sys.stdout.write(deliverability_table(report))
    else:
        sys.stdout.write(deliverability_markdown(report))
    return 0


def cmd_clean(args) -> int:
    try:
        leads = read_leads(Path(args.path), strict_email=False)
        suppressions = read_suppressions(Path(args.suppressions)) if args.suppressions else None
        report = clean_leads(leads, suppressions)
        if args.out_clean:
            Path(args.out_clean).write_text(rows_csv(report["clean"], CLEAN_COLUMNS), encoding="utf-8")
        if args.out_suppressed:
            Path(args.out_suppressed).write_text(rows_csv(report["suppressed"], SUPPRESSED_COLUMNS), encoding="utf-8")
    except ValidationError as exc:
        _fail(exc)
        return 2
    except OSError as exc:
        print(f"error: cannot write output file: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        sys.stdout.write(json_text(report))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(report["clean"], CLEAN_COLUMNS))
    elif args.format == "table":
        sys.stdout.write(hygiene_table(report))
    else:
        sys.stdout.write(hygiene_markdown(report))
    return 0


def cmd_plan(args) -> int:
    try:
        config = load_config(Path(args.config) if args.config else None)
        leads = read_leads(Path(args.path), strict_email=False)
        domains = read_domains(Path(args.domains))
        suppressions = read_suppressions(Path(args.suppressions)) if args.suppressions else None
        plan = build_plan(
            leads,
            domains,
            _as_of(args.as_of),
            config,
            suppressions=suppressions,
            days=args.days,
            min_tier=args.min_tier,
        )
    except ValidationError as exc:
        _fail(exc)
        return 2
    if args.format == "json":
        sys.stdout.write(json_text(plan))
    elif args.format == "csv":
        sys.stdout.write(rows_csv(plan["queue"], PLAN_QUEUE_COLUMNS))
    elif args.format == "table":
        sys.stdout.write(plan_table(plan))
    else:
        sys.stdout.write(plan_markdown(plan))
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
    print("Next: python3 -m outboundops plan leads.csv domains.csv --suppressions suppressions.txt --as-of 2026-12-16")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="outboundops",
        description="Local cold outbound lead hygiene, ICP fit scoring, deliverability checks and capped send plans.",
    )
    parser.add_argument("--version", action="version", version=f"outboundops {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser("validate", help="validate a leads CSV and optional sending domains CSV")
    p_validate.add_argument("path", help="leads CSV path")
    p_validate.add_argument("--domains", help="sending domains CSV path")
    p_validate.set_defaults(func=cmd_validate)

    p_icp = sub.add_parser("icp", help="clean leads and rank them by ICP fit score")
    p_icp.add_argument("path", help="leads CSV path")
    p_icp.add_argument("--config", help="ICP config JSON path")
    p_icp.add_argument("--suppressions", help="suppression list path (emails or @domains, one per line)")
    p_icp.add_argument("--format", choices=["markdown", "json", "csv", "table"], default="markdown")
    p_icp.set_defaults(func=cmd_icp)

    p_deliverability = sub.add_parser("deliverability", help="score sending domains and compute capped daily limits")
    p_deliverability.add_argument("path", help="sending domains CSV path")
    p_deliverability.add_argument("--config", help="ICP config JSON path")
    p_deliverability.add_argument("--format", choices=["markdown", "json", "csv", "table"], default="markdown")
    p_deliverability.set_defaults(func=cmd_deliverability)

    p_clean = sub.add_parser("clean", help="audit lead hygiene and split clean and suppressed rows")
    p_clean.add_argument("path", help="leads CSV path")
    p_clean.add_argument("--suppressions", help="suppression list path (emails or @domains, one per line)")
    p_clean.add_argument("--format", choices=["markdown", "json", "csv", "table"], default="markdown")
    p_clean.add_argument("--out-clean", help="write the clean leads to this CSV path")
    p_clean.add_argument("--out-suppressed", help="write the suppressed rows with reasons to this CSV path")
    p_clean.set_defaults(func=cmd_clean)

    p_plan = sub.add_parser("plan", help="build a day-by-day send queue within each domain's safe cap")
    p_plan.add_argument("path", help="leads CSV path")
    p_plan.add_argument("domains", help="sending domains CSV path")
    p_plan.add_argument("--config", help="ICP config JSON path")
    p_plan.add_argument("--suppressions", help="suppression list path (emails or @domains, one per line)")
    p_plan.add_argument("--as-of", help="plan date YYYY-MM-DD (default: today)")
    p_plan.add_argument("--days", type=int, default=5, help="number of sending days to plan (default: 5)")
    p_plan.add_argument("--min-tier", choices=["A", "B", "C", "D"], default="C", help="lowest ICP tier to queue")
    p_plan.add_argument("--format", choices=["markdown", "json", "csv", "table"], default="markdown")
    p_plan.set_defaults(func=cmd_plan)

    p_scaffold = sub.add_parser("scaffold", help="copy sample leads, domains, config and suppression list into a folder")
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
