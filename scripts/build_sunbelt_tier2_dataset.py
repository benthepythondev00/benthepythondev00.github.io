#!/usr/bin/env python3
"""Build the monthly Southeast Sunbelt Tier-2 ZIP concession benchmark dataset for HF and Kaggle.

Reads data/rent-drops/zips/latest.json (Charlotte, Nashville, Tampa, Orlando, Raleigh) and writes:
  datasets/sunbelt-tier2-zips/sunbelt-tier2-zips-monthly.csv   one row per submarket per month
  datasets/sunbelt-tier2-zips/README.md                        Hugging Face dataset card (CC-BY-4.0)
  datasets/sunbelt-tier2-zips/dataset-metadata.json            Kaggle dataset metadata (CC0-1.0)

Red lines enforced:
  - Whitelisted aggregate fields only: zero raw portal blobs, agent names, emails, or phone numbers ([p-raw]).
  - Explicit ZIP boundaries: single-ZIP vs 2-ZIP cluster (e.g. 27609+27612) labeled explicitly.
  - Bedroom medians withheld below n=20 floor plans.
  - 30-day rent cuts left empty until 4 distinct weekly snapshots exist.
  - Explicitly labeled as publicly advertised asking rents and move-in specials (not signed leases).

Usage: python3 scripts/build_sunbelt_tier2_dataset.py [--snapshot PATH ...] [--out DIR] [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SNAPSHOT = ROOT / "data" / "rent-drops" / "zips" / "latest.json"
DEFAULT_OUT = ROOT / "datasets" / "sunbelt-tier2-zips"
CSV_NAME = "sunbelt-tier2-zips-monthly.csv"
SITE = "https://benthepythondev00.github.io"
HUB = SITE + "/rent-drops/"
FEEDS = SITE + "/feeds/"
KAGGLE_ID = "benthepythondev00/southeast-sunbelt-zip-apartment-concessions"
MIN_EXACT_PROPERTIES = 60
EXPECTED_SUBMARKETS = 50
MIN_BEDROOM_N = 20

COLUMNS = [
    "month", "snapshot_date", "iso_week",
    "metro_slug", "metro_label", "city", "state",
    "submarket_slug", "submarket_name", "zips", "is_cluster", "cluster_reason",
    "exact_properties", "priced_listings", "floor_plans",
    "concessions_verified", "concession_share_pct",
    "metro_concession_share_pct", "concession_share_spread_pp",
    "median_free_weeks", "max_free_weeks", "median_concession_discount_pct",
    "studio_n", "studio_headline_median", "studio_net_effective_median",
    "br1_n", "br1_headline_median", "br1_net_effective_median",
    "br2_n", "br2_headline_median", "br2_net_effective_median",
    "br3_n", "br3_headline_median", "br3_net_effective_median",
    "rent_per_sqft_median", "metro_rent_per_sqft", "rent_per_sqft_spread",
    "rent_cuts_30d_count", "rent_cuts_30d_share_pct",
    "submarket_page_url", "sample_csv_url",
]
BED_COLUMNS = (("0", "studio"), ("1", "br1"), ("2", "br2"), ("3", "br3"))
PII_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b\d{3}[-.)\s]+\d{3}[-\s]+\d{4}\b")


class DatasetError(ValueError):
    pass


def num(v, places: int = 2) -> str:
    if v is None:
        return ""
    return f"{float(v):.{places}f}"


def count(v) -> int | str:
    return "" if v is None else int(v)


def month_label(month: str) -> str:
    y, m = month.split("-")
    return date(int(y), int(m), 1).strftime("%B %Y")


def submarket_row(snap: dict, s: dict) -> dict:
    d = s.get("snapshot_date") or snap["snapshot_date"]
    zips = [str(z).strip() for z in (s.get("zips") or []) if str(z).strip()]
    is_cluster = bool(s.get("is_cluster")) or len(zips) > 1
    conc = s.get("concessions") or {}
    spread = s.get("metro_spread") or {}
    cuts = s.get("rent_cuts_30d") or {}
    cuts_unlocked = bool(cuts.get("unlocked")) and cuts.get("count") is not None

    row = {
        "month": d[:7],
        "snapshot_date": d,
        "iso_week": snap.get("iso_week") or "",
        "metro_slug": s["metro_slug"],
        "metro_label": s["metro_label"],
        "city": s["city"],
        "state": s["state"],
        "submarket_slug": s["slug"],
        "submarket_name": s["name"],
        "zips": "+".join(zips),
        "is_cluster": "true" if is_cluster else "false",
        "cluster_reason": (s.get("cluster_reason") or "").strip(),
        "exact_properties": count(conc.get("n_properties")),
        "priced_listings": count(s.get("n_priced")),
        "floor_plans": count(s.get("n_floor_plans")),
        "concessions_verified": count(conc.get("n_verified")),
        "concession_share_pct": num(conc.get("share_pct")),
        "metro_concession_share_pct": num(spread.get("metro_concession_share_pct")),
        "concession_share_spread_pp": num(spread.get("concession_share_spread_pp")),
        "median_free_weeks": num(conc.get("median_free_weeks")),
        "max_free_weeks": num(conc.get("max_free_weeks")),
        "median_concession_discount_pct": num(conc.get("median_effective_discount_pct")),
        "rent_per_sqft_median": num(s.get("rent_per_sqft_median"), 3),
        "metro_rent_per_sqft": num(spread.get("metro_rent_per_sqft"), 3),
        "rent_per_sqft_spread": num(spread.get("rent_per_sqft_spread"), 3),
        "rent_cuts_30d_count": count(cuts.get("count")) if cuts_unlocked else "",
        "rent_cuts_30d_share_pct": num(cuts.get("share_pct")) if cuts_unlocked else "",
        "submarket_page_url": f"{HUB}{s['metro_slug']}/{s['slug']}/",
        "sample_csv_url": f"{SITE}/data/rent-drops/zips/samples/{s['metro_slug']}__{s['slug']}.csv",
    }

    bedrooms = s.get("bedrooms") or {}
    for bed, prefix in BED_COLUMNS:
        e = bedrooms.get(bed) or {}
        n_val = int(e.get("n") or 0)
        row[f"{prefix}_n"] = n_val
        if e.get("published") and n_val >= MIN_BEDROOM_N:
            row[f"{prefix}_headline_median"] = num(e.get("headline_median"))
            row[f"{prefix}_net_effective_median"] = num(e.get("net_effective_median"))
        else:
            row[f"{prefix}_headline_median"] = ""
            row[f"{prefix}_net_effective_median"] = ""

    return {k: row[k] for k in COLUMNS}


def read_panel(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if rows and list(rows[0]) != COLUMNS:
        raise DatasetError(f"{path}: header does not match expected columns")
    return rows


def build_rows(snaps: list[dict], existing: list[dict]) -> list[dict]:
    by_month: dict[str, list[dict]] = {}
    for row in existing:
        by_month.setdefault(row["month"], []).append(row)
    for snap in sorted(snaps, key=lambda s: s["snapshot_date"]):
        month = snap["snapshot_date"][:7]
        subs = [s for s in snap.get("submarkets") or [] if s.get("batch") == 2]
        rows = [submarket_row(snap, s) for s in subs]
        # Weekly fetches keep only submarkets clearing the 60-property floor, so a month can have fewer than 50.
        if not rows:
            raise DatasetError(f"{snap['snapshot_date']}: 0 Batch 2 submarkets, expected 1-{EXPECTED_SUBMARKETS}")
        if len(rows) > EXPECTED_SUBMARKETS:
            raise DatasetError(
                f"{snap['snapshot_date']}: {len(rows)} Batch 2 submarkets, expected at most {EXPECTED_SUBMARKETS}"
            )
        by_month[month] = rows
    out = [
        r
        for month in sorted(by_month)
        for r in sorted(by_month[month], key=lambda r: (r["metro_slug"], r["submarket_slug"]))
    ]
    validate_rows(out)
    return out


def validate_rows(rows: list[dict]) -> None:
    if not rows:
        raise DatasetError("dataset has no rows")
    seen = set()
    per_month: dict[str, int] = {}
    for r in rows:
        key = (r["month"], r["metro_slug"], r["submarket_slug"])
        if key in seen:
            raise DatasetError(f"duplicate row {key}")
        seen.add(key)
        per_month[r["month"]] = per_month.get(r["month"], 0) + 1
        if r["snapshot_date"][:7] != r["month"]:
            raise DatasetError(f"{key}: snapshot {r['snapshot_date']} is not in {r['month']}")
        date.fromisoformat(r["snapshot_date"])
        for field in (
            "month", "snapshot_date", "metro_slug", "metro_label",
            "city", "state", "submarket_slug", "submarket_name",
            "zips", "is_cluster", "submarket_page_url", "sample_csv_url",
        ):
            if not str(r[field]).strip():
                raise DatasetError(f"{key}: empty {field}")
        if int(r["exact_properties"]) < MIN_EXACT_PROPERTIES:
            raise DatasetError(f"{key}: exact_properties={r['exact_properties']} < {MIN_EXACT_PROPERTIES}")
        zips = r["zips"].split("+")
        if len(zips) > 1 and r["is_cluster"] != "true":
            raise DatasetError(f"{key}: multi-ZIP row must set is_cluster=true")
        if len(zips) == 1 and r["is_cluster"] != "false":
            raise DatasetError(f"{key}: single-ZIP row must set is_cluster=false")
        for _, prefix in BED_COLUMNS:
            n_val = int(r[f"{prefix}_n"])
            if n_val < MIN_BEDROOM_N and (
                str(r[f"{prefix}_headline_median"]).strip() != ""
                or str(r[f"{prefix}_net_effective_median"]).strip() != ""
            ):
                raise DatasetError(f"{key}: {prefix} median published with n={n_val} < {MIN_BEDROOM_N}")
        joined = " ".join(str(v) for v in r.values())
        if PII_RE.search(joined):
            raise DatasetError(f"{key}: PII pattern detected in row")
    for month, n in per_month.items():
        if n > EXPECTED_SUBMARKETS:
            raise DatasetError(f"{month}: {n} rows, expected at most {EXPECTED_SUBMARKETS}")


def latest_rows(rows: list[dict]) -> tuple[str, list[dict]]:
    month = max(r["month"] for r in rows)
    return month, [r for r in rows if r["month"] == month]


def stats(rows: list[dict]) -> dict:
    month, latest = latest_rows(rows)
    props = sum(int(r["exact_properties"]) for r in latest)
    plans = sum(int(r["floor_plans"]) for r in latest)
    verified = sum(int(r["concessions_verified"]) for r in latest)
    clusters = sum(1 for r in latest if r["is_cluster"] == "true")
    singles = len(latest) - clusters
    shares = sorted(float(r["concession_share_pct"]) for r in latest)
    mid = len(shares) // 2
    median_share = shares[mid] if len(shares) % 2 else (shares[mid - 1] + shares[mid]) / 2
    top = sorted(latest, key=lambda r: -float(r["concession_share_pct"]))[:3]
    low = min(latest, key=lambda r: float(r["concession_share_pct"]))
    widest_spread = min(
        [r for r in latest if r["concession_share_spread_pp"] != ""],
        key=lambda r: float(r["concession_share_spread_pp"]),
    )
    return {
        "month": month,
        "month_label": month_label(month),
        "snapshot_date": latest[0]["snapshot_date"],
        "submarkets": len(latest),
        "singles": singles,
        "clusters": clusters,
        "rows": len(rows),
        "months": len({r["month"] for r in rows}),
        "properties": props,
        "floor_plans": plans,
        "verified": verified,
        "share_pct": round(100 * verified / props, 1) if props else 0.0,
        "median_share": median_share,
        "top": [(f"{r['submarket_name']} ({r['zips']}, {r['city']})", float(r["concession_share_pct"])) for r in top],
        "low": (f"{low['submarket_name']} ({low['zips']}, {low['city']})", float(low["concession_share_pct"])),
        "widest_spread": (
            f"{widest_spread['submarket_name']} ({widest_spread['zips']}, {widest_spread['city']})",
            float(widest_spread["concession_share_pct"]),
            float(widest_spread["metro_concession_share_pct"]),
            float(widest_spread["concession_share_spread_pp"]),
        ),
    }


def card(st: dict) -> str:
    top = ", ".join(f"{name} at {pct:.1f}%" for name, pct in st["top"])
    ws_name, ws_sub, ws_metro, ws_pp = st["widest_spread"]
    return f"""---
license: cc-by-4.0
language:
- en
pretty_name: Southeast Sunbelt ZIP Apartment Concessions and Net-Effective Rents
tags:
- real-estate
- multifamily
- housing
- rent
- apartments
- concessions
- net-effective-rent
- sunbelt
- csv
size_categories:
- n<1K
configs:
- config_name: monthly
  data_files:
  - split: train
    path: {CSV_NAME}
---

# Southeast Sunbelt ZIP Apartment Concessions and Net-Effective Rents

This dataset tracks exact-ZIP apartment move-in concessions, Submarket-vs-Metro spreads, and net-effective asking rents across **{st['submarkets']} submarkets** in five high-supply Southeast Sunbelt metros (**Charlotte, Nashville, Tampa, Orlando, and Raleigh**), with one row per submarket per calendar month. It powers the Tier-2 submarket directory at [Rent Drops]({HUB}).

In {st['month_label']}, {st['verified']:,} of {st['properties']:,} exact-ZIP priced Apartments.com properties ({st['share_pct']:.1f}%, spanning {st['floor_plans']:,} floor plans) advertised a concrete move-in concession across the {st['submarkets']} submarkets ({st['singles']} single-ZIP submarkets and {st['clusters']} explicitly labeled 2-ZIP clusters). The median submarket concession share was {st['median_share']:.1f}%. Highest shares: {top}. Lowest share: {st['low'][0]} at {st['low'][1]:.1f}%. Widest submarket-vs-metro gap: {ws_name} at {ws_sub:.1f}% versus {ws_metro:.1f}% metro ({ws_pp:+.1f} pp).

## Dataset at a glance

| Field | Value |
|---|---|
| Rows | {st['rows']:,} ({st['submarkets']} submarkets x {st['months']} month{'s' if st['months'] != 1 else ''}) |
| Columns | {len(COLUMNS)} |
| Latest snapshot | {st['snapshot_date']} |
| Metros covered | Charlotte NC, Nashville TN, Tampa FL, Orlando FL, Raleigh NC |
| Exact-ZIP properties | {st['properties']:,} ({st['singles']} single-ZIP, {st['clusters']} labeled 2-ZIP clusters) |
| Floor plans | {st['floor_plans']:,} |
| Source | Publicly advertised Apartments.com listings via the Listingrail API |
| Update cadence | Monthly panel refreshed from the weekly snapshot |
| License | CC-BY-4.0 (attribution required); Kaggle mirror is CC0-1.0 |

## Key columns

| Column | Meaning | Unit |
|---|---|---|
| month, snapshot_date, iso_week | Calendar month, exact snapshot date, ISO week | YYYY-MM / YYYY-MM-DD / YYYY-Www |
| metro_slug, metro_label, city, state | Parent metro identifiers | text |
| submarket_slug, submarket_name | Submarket slug and label | text |
| zips, is_cluster, cluster_reason | Exact 5-digit ZIP (or explicit `ZIP1+ZIP2` cluster) and cluster flag | text / bool |
| exact_properties, priced_listings, floor_plans | Sample sizes after strict `postal_code == target_zip` filtering | count |
| concessions_verified, concession_share_pct | Verified concrete specials and share of exact-ZIP properties | count / percent |
| metro_concession_share_pct, concession_share_spread_pp | Parent metro concession share and percentage-point spread | percent / pp |
| median_free_weeks, max_free_weeks, median_concession_discount_pct | Parsed free-time and effective discount medians | weeks / percent |
| studio_*, br1_*, br2_*, br3_* | Floor-plan count, asking median, and net-effective median (withheld if n < 20) | count / USD |
| rent_per_sqft_median, metro_rent_per_sqft, rent_per_sqft_spread | Asking rent per sq ft and spread vs parent metro | USD / sqft |
| rent_cuts_30d_count, rent_cuts_30d_share_pct | 30-day asking-rent cuts (empty until 4 distinct weekly snapshots exist) | count / percent |
| submarket_page_url, sample_csv_url | Live submarket page and zero-login 25-row Excel-ready CSV sample | URL |

## Method and strict rules

- **Exact-ZIP filtering:** Every property is filtered strictly on `postal_code == target_zip`. Neighboring ZIPs returned by the portal are dropped and never silently blended. Where a core ZIP has fewer than 60 exact properties (such as Raleigh `27609 + 27612`), two adjacent ZIPs are combined into an explicitly labeled 2-ZIP cluster (`is_cluster = true`).
- **Strict concession parser:** Only concrete move-in specials count (weeks/months free, dollar-off, percent-off for N months, look-and-lease, waived fees). Generic marketing taglines, gift cards, and "rents starting at" lines are excluded. Ads whose listed rate already reflects the concession are counted once and never double-discounted.
- **Bedroom medians & 30-day rent cuts:** Co-living and per-bed student plans are removed. Bedroom medians are published only when `n >= 20` floor plans exist. 30-day rent-cut fields stay empty until four weekly snapshots accumulate.
- **Publicly advertised data only:** Every figure reflects publicly advertised asking rents and move-in specials. This is not signed lease transaction data, not private rent-roll pooling, and not pricing or legal advice. Zero raw portal blobs, agent names, emails, or phone numbers are included.

## Quick start

```python
import pandas as pd

df = pd.read_csv("hf://datasets/<owner>/southeast-sunbelt-zip-apartment-concessions/{CSV_NAME}")
latest = df[df["month"] == df["month"].max()]
print(latest.sort_values("concession_share_pct", ascending=False)[
    ["metro_label", "submarket_name", "zips", "concession_share_pct", "concession_share_spread_pp", "br1_net_effective_median"]
].head(10))
```

## Live directory and weekly managed feeds

- Browse all {st['submarkets']} Southeast Sunbelt submarkets, zero-login 25-row property CSV samples, and the underwriting concession burn-off calculator at [benthepythondev00.github.io/rent-drops/]({HUB}).
- Need full weekly property-level CSV, JSON, or webhook feeds for your target ZIPs? Flat month-to-month plans ($199/$499/$999/mo or 2-months-free annual prepaid) with no seat fees or annual lock-in: [Managed Data Feeds]({FEEDS}?utm_source=huggingface&utm_medium=dataset&utm_campaign=sunbelt-tier2-zips#real-estate).
"""


def kaggle_metadata(st: dict) -> dict:
    top = ", ".join(f"{name} {pct:.1f}%" for name, pct in st["top"])
    ws_name, ws_sub, ws_metro, ws_pp = st["widest_spread"]
    description = (
        f"Monthly exact-ZIP apartment move-in concessions, Submarket-vs-Metro spreads, and net-effective "
        f"asking rents across {st['submarkets']} Southeast Sunbelt submarkets in Charlotte, Nashville, Tampa, Orlando, and Raleigh.\n\n"
        f"The {st['month_label']} snapshot covers {st['properties']:,} exact-ZIP Apartments.com properties "
        f"({st['floor_plans']:,} floor plans; {st['singles']} single-ZIP submarkets and {st['clusters']} explicitly "
        f"labeled 2-ZIP clusters). {st['verified']:,} properties ({st['share_pct']:.1f}%) advertised a concrete "
        f"move-in concession. Highest shares: {top}. Widest submarket-vs-metro gap: {ws_name} ({ws_sub:.1f}% vs "
        f"{ws_metro:.1f}% metro, {ws_pp:+.1f} pp).\n\n"
        f"Live directory, zero-login 25-row Excel-ready ZIP CSV samples, and underwriting burn-off calculator: {HUB}\n\n"
        f"Weekly property-level managed feeds ($199-$999/mo, month-to-month or 2-months-free annual): "
        f"{FEEDS}?utm_source=kaggle&utm_medium=dataset&utm_campaign=sunbelt-tier2-zips#real-estate\n\n"
        "Source: publicly advertised asking rents and move-in specials on Apartments.com via Listingrail. "
        "Not signed lease transactions, not private rent-roll pooling, and not pricing or legal advice. "
        "Bedroom medians are withheld below 20 floor plans; 30-day rent cuts unlock after 4 weekly snapshots. "
        "License: CC0-1.0 (Hugging Face mirror is CC-BY-4.0)."
    )
    return {
        "title": "Southeast Sunbelt ZIP Apartment Concessions",
        "id": KAGGLE_ID,
        "licenses": [{"name": "CC0-1.0"}],
        "subtitle": f"Monthly ZIP concessions & net-effective rents in {st['submarkets']} Sunbelt submarkets",
        "description": description,
        "keywords": ["real estate", "housing", "rent", "apartments", "sunbelt"],
        "expectedUpdateFrequency": "monthly",
        "userSpecifiedSources": (
            "Rent Drops Sunbelt Tier-2 weekly ZIP snapshot (publicly advertised Apartments.com "
            "listings via Listingrail API): " + HUB
        ),
    }


def write_dataset(rows: list[dict], out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    st = stats(rows)
    paths = []
    csv_path = out / CSV_NAME
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    paths.append(csv_path)
    readme = out / "README.md"
    readme.write_text(card(st), encoding="utf-8")
    paths.append(readme)
    meta = out / "dataset-metadata.json"
    meta.write_text(json.dumps(kaggle_metadata(st), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    paths.append(meta)
    return paths


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--snapshot", action="append", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    snaps = [json.loads(p.read_text(encoding="utf-8")) for p in (args.snapshot or [DEFAULT_SNAPSHOT])]
    rows = build_rows(snaps, read_panel(args.out / CSV_NAME))
    st = stats(rows)
    print(
        f"{st['rows']} rows ({st['submarkets']} submarkets x {st['months']} months; "
        f"{st['singles']} single-ZIP, {st['clusters']} clusters); latest {st['snapshot_date']}"
    )
    print(
        f"{st['verified']:,}/{st['properties']:,} exact-ZIP properties with a concession ({st['share_pct']:.1f}%), "
        f"median submarket {st['median_share']:.1f}%"
    )
    if args.dry_run:
        print("dry run: no files written")
        return 0
    for path in write_dataset(rows, args.out):
        print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except DatasetError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
