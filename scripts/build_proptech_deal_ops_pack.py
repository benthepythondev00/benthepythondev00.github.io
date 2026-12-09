#!/usr/bin/env python3
"""Build the PropTech Rental Deal & Comps Ops Pack from the site's own public rental comps snapshots.

Product: PropTech Rental Deal & Comps Ops Pack (Gumroad https://benthepythondev.gumroad.com/l/pulrzq, $79)
Pack folder: products/proptech-deal-ops-pack/

The pack used to ship 500 invented placeholder rows ("Proptech Real Estate Record 1", a rising
metric) that could not support a single rent comp. This builder takes the real per-property rows the
site already publishes under data/rent-drops/zips/samples/ (Apartments.com asking rent, square
footage, concession text, net-effective rent, rent per square foot, listing URL, snapshot date) and
writes the 500-row sample the listing promises: 100 rows per metro, evenly spaced down the
ZIP/beds/sqft order so every submarket is represented and nobody is cherry-picked.

  python3 scripts/build_proptech_deal_ops_pack.py            # write the sample CSV and the ZIP
  python3 scripts/build_proptech_deal_ops_pack.py --check    # fail when the committed pack is stale

Inputs are committed by the weekly rent-drops workflow (scripts/fetch_sunbelt_zips.py + scripts/
build_rent_drops.py), so a clean clone builds the same bytes offline.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "products" / "proptech-deal-ops-pack"
SAMPLES = ROOT / "data" / "rent-drops" / "zips" / "samples"
SAMPLE_CSV = PACK / "proptech-deal-ops-pack_sample_500.csv"
ZIP_PATH = PACK / "files" / "proptech-deal-ops-pack.zip"
NOTION = PACK / "NOTION_TEMPLATE.md"
PLAYBOOK = PACK / "PLAYBOOK.md"
WORKFLOW = PACK / "proptech-deal-ops-pack_workflow.json"
CALCULATOR = PACK / "proptech-deal-ops-pack_calculator.csv"

ROW_TARGET = 500  # what the live listing sells: "Structured Sample CSV Dataset (500 rows)"
PER_METRO = ROW_TARGET // 5
METRO_LABELS = {
    "charlotte-nc": "Charlotte, NC",
    "nashville-tn": "Nashville, TN",
    "orlando-fl": "Orlando, FL",
    "raleigh-nc": "Raleigh, NC",
    "tampa-fl": "Tampa, FL",
}
COLUMNS = [
    "metro", "zip", "property_name", "beds", "sqft", "asking_rent", "concession_text",
    "free_weeks", "net_effective_rent", "rent_per_sqft", "monthly_concession_value_usd",
    "snapshot_date", "concession_verified", "concession_type", "already_net", "listing_id", "listing_url",
]
PACK_FILES = {  # the five files the listing promises, with their published names
    NOTION: "NOTION_TEMPLATE.md",
    PLAYBOOK: "PLAYBOOK.md",
    WORKFLOW: "proptech-deal-ops-pack_workflow.json",
    CALCULATOR: "proptech-deal-ops-pack_calculator.csv",
    SAMPLE_CSV: "proptech-deal-ops-pack_sample_500.csv",
}
ZIP_STAMP = (2026, 12, 6, 0, 0, 0)  # fixed so a rebuild is byte-identical


def complete_rows(metro: str, path: Path) -> list[dict]:
    """The rows a deal team can actually model: a published square footage, asking rent and net rent."""
    out = []
    with path.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if not (row["asking_rent"] and row["sqft"] and row["net_effective_rent"] and row["rent_per_sqft"]):
                continue
            if not row["listing_url"].startswith("https://www.apartments.com/"):
                continue
            asking, net = float(row["asking_rent"]), float(row["net_effective_rent"])
            row["metro"] = METRO_LABELS[metro]
            # monthly amortized saving; a listing whose rate already reflects the special is never discounted twice
            monthly_saving = 0.0 if row.get("already_net") == "yes" else max(0.0, asking - net)
            row["monthly_concession_value_usd"] = f"{monthly_saving:.2f}"
            out.append(row)
    return out


def select() -> list[dict]:
    """100 rows per metro, evenly spaced down the ZIP -> bedrooms -> size order (no cherry-picking)."""
    picked: list[dict] = []
    for metro, label in METRO_LABELS.items():
        rows: list[dict] = []
        paths = sorted(SAMPLES.glob(f"{metro}__*.csv"))
        if not paths:
            raise SystemExit(f"no committed snapshot rows for {metro} under {SAMPLES}")
        for path in paths:
            rows.extend(complete_rows(metro, path))
        rows.sort(key=lambda r: (r["zip"], int(r["beds"] or 0), int(r["sqft"]), r["listing_id"]))
        step = max(1, len(rows) // PER_METRO)
        chunk = rows[::step][:PER_METRO]
        if len(chunk) < PER_METRO:  # a metro with fewer rows than PER_METRO * step: fill from the tail
            chunk += [r for r in rows if r not in chunk][: PER_METRO - len(chunk)]
        picked.extend(chunk[:PER_METRO])
    if len(picked) != ROW_TARGET:
        raise SystemExit(f"selection produced {len(picked)} rows, the listing sells {ROW_TARGET}")
    return picked


def render_sample(rows: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: row.get(c, "") for c in COLUMNS})
    return buf.getvalue()


def render_zip(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=ZIP_STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[name])
    return buf.getvalue()


def build(write: bool = True) -> dict[str, bytes]:
    rows = select()
    sample = render_sample(rows).encode()
    files = {name: path.read_bytes() for path, name in PACK_FILES.items() if path != SAMPLE_CSV}
    files["proptech-deal-ops-pack_sample_500.csv"] = sample
    bundle = render_zip(files)
    if write:
        SAMPLE_CSV.parent.mkdir(parents=True, exist_ok=True)
        SAMPLE_CSV.write_bytes(sample)
        ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
        ZIP_PATH.write_bytes(bundle)
    return {"sample": sample, "zip": bundle, **files}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="verify the committed sample CSV and ZIP are current")
    args = ap.parse_args(argv)
    built = build(write=not args.check)
    print(f"sample rows: {built['sample'].count(b'\n') - 1}  sha256: {hashlib.sha256(built['sample']).hexdigest()[:16]}")
    print(f"zip bytes:   {len(built['zip'])}  sha256: {hashlib.sha256(built['zip']).hexdigest()[:16]}")
    if args.check:
        stale = [str(p.relative_to(ROOT)) for p, blob in ((SAMPLE_CSV, built["sample"]), (ZIP_PATH, built["zip"]))
                 if not p.is_file() or p.read_bytes() != blob]
        if stale:
            print(f"stale pack files: {', '.join(stale)}; run scripts/build_proptech_deal_ops_pack.py", file=sys.stderr)
            return 1
        print("committed pack is current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
