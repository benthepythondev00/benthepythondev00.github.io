#!/usr/bin/env python3
"""Sync and validate the free SKU Pricing, Margin & MAP Audit micro-tool.

Keeps tools/ecom-catalog-pricing-pack/sample-24-skus.csv and the inline sample
CSV inside tools/ecom-catalog-pricing-pack/index.html locked to the canonical
preview CSV (data/ecom-catalog-pricing-pack/preview.csv) and canonical pack
config (config/ecom-catalog-pricing-pack.json).

Usage:
    python3 scripts/build_ecom_pricing_tool.py --dry-run
    python3 scripts/build_ecom_pricing_tool.py --check
    python3 scripts/build_ecom_pricing_tool.py --write
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "ecom-catalog-pricing-pack.json"
PREVIEW_PATH = ROOT / "data" / "ecom-catalog-pricing-pack" / "preview.csv"
TOOL_DIR = ROOT / "tools" / "ecom-catalog-pricing-pack"
INDEX_PATH = TOOL_DIR / "index.html"
SAMPLE_CSV_PATH = TOOL_DIR / "sample-24-skus.csv"
LLMS_PATH = TOOL_DIR / "llms.txt"
OG_PATH = TOOL_DIR / "og.png"

SAMPLE_SCRIPT_RE = re.compile(
    r'(<script id="sample-csv-data" type="text/csv">)(.*?)(</script>)',
    re.DOTALL,
)
JSONLD_RE = re.compile(
    r'<script type="application/ld\+json">(.*?)</script>',
    re.DOTALL,
)


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def sync_sample(dry_run: bool = False, check_only: bool = False) -> list[str]:
    preview_text = PREVIEW_PATH.read_text(encoding="utf-8").strip() + "\n"
    html = INDEX_PATH.read_text(encoding="utf-8")
    changes: list[str] = []

    current_sample = SAMPLE_CSV_PATH.read_text(encoding="utf-8") if SAMPLE_CSV_PATH.exists() else None
    if current_sample != preview_text:
        changes.append(f"sync {SAMPLE_CSV_PATH.relative_to(ROOT)} ({len(preview_text)} bytes)")
        if not dry_run and not check_only:
            SAMPLE_CSV_PATH.write_text(preview_text, encoding="utf-8")

    match = SAMPLE_SCRIPT_RE.search(html)
    if not match:
        raise ValueError("Missing <script id=\"sample-csv-data\"> block in tools/ecom-catalog-pricing-pack/index.html")
    expected_inline = preview_text.strip()
    if match.group(2).strip() != expected_inline:
        changes.append(f"sync inline sample-csv-data in {INDEX_PATH.relative_to(ROOT)}")
        if not dry_run and not check_only:
            updated = SAMPLE_SCRIPT_RE.sub(r"\1" + expected_inline + r"\3", html, count=1)
            INDEX_PATH.write_text(updated, encoding="utf-8")

    return changes


def validate_tool() -> list[str]:
    errors: list[str] = []
    cfg = load_config()
    html = INDEX_PATH.read_text(encoding="utf-8")
    llms = LLMS_PATH.read_text(encoding="utf-8")

    for label, text in (("index.html", html), ("llms.txt", llms)):
        if "\u2014" in text or "\u2013" in text:
            errors.append(f"{label} contains em-dash or en-dash")

    expected_canonical = "https://benthepythondev00.github.io/tools/ecom-catalog-pricing-pack/"
    if f'<link rel="canonical" href="{expected_canonical}">' not in html:
        errors.append("Canonical link missing or mismatched")

    if "GTM-PQG7BMFT" not in html:
        errors.append("Missing GTM-PQG7BMFT container snippet")

    checkout = cfg["checkoutUrl"]
    if checkout not in html:
        errors.append(f"Checkout URL {checkout} missing from index.html")
    if checkout not in llms:
        errors.append(f"Checkout URL {checkout} missing from llms.txt")
    if f"${cfg['priceUsd']}" not in html:
        errors.append(f"Price ${cfg['priceUsd']} missing from index.html")
    if f"{cfg['guaranteeDays']}-day" not in html:
        errors.append(f"Guarantee {cfg['guaranteeDays']}-day missing from index.html")

    ld_match = JSONLD_RE.search(html)
    if not ld_match:
        errors.append("Missing JSON-LD script block")
    else:
        try:
            ld = json.loads(ld_match.group(1))
            types = {node.get("@type") for node in ld.get("@graph", [])}
            for needed in ("WebApplication", "HowTo", "FAQPage", "BreadcrumbList"):
                if needed not in types:
                    errors.append(f"JSON-LD @graph missing @type {needed}")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON-LD: {exc}")

    if not SAMPLE_CSV_PATH.exists():
        errors.append("Missing sample-24-skus.csv")
    if not OG_PATH.exists() or OG_PATH.stat().st_size < 1000:
        errors.append("Missing or empty og.png")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Report needed sync actions without writing files")
    mode.add_argument("--check", action="store_true", help="Fail non-zero if files are out of sync or invalid")
    mode.add_argument("--write", action="store_true", help="Sync sample files and validate")
    args = parser.parse_args(argv)

    dry_run = args.dry_run
    check_only = args.check
    if not (dry_run or check_only or args.write):
        dry_run = True

    changes = sync_sample(dry_run=dry_run, check_only=check_only)
    errors = validate_tool()

    if changes:
        print("Sync actions:" if (dry_run or check_only) else "Applied sync actions:")
        for c in changes:
            print(f"  - {c}")
    else:
        print("Sample CSV and inline dataset are in sync with data/ecom-catalog-pricing-pack/preview.csv.")

    if errors:
        print("Validation errors:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    if check_only and changes:
        print("Check failed: run with --write to sync files.", file=sys.stderr)
        return 1

    print("Validation passed: canonical config, JSON-LD, GTM, checkout attribution, and assets verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
