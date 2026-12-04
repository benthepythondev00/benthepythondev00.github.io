#!/usr/bin/env python3
"""Build the monthly 50-metro rent-drops summary CSV and the Hugging Face / Kaggle metadata.

Reads the public weekly snapshot(s) written by scripts/fetch_rent_drops.py and writes
  datasets/rent-drops/rent-drops-monthly.csv     one row per metro per calendar month
  datasets/rent-drops/README.md                  Hugging Face dataset card (YAML configs, CC-BY-4.0)
  datasets/rent-drops/dataset-metadata.json      Kaggle dataset metadata (CC0-1.0)

The panel is monthly: the latest snapshot in a month replaces that month's 50 rows. The source of
truth is data/rent-drops/latest.json; pass older snapshots with --snapshot to seed earlier months.

Usage: python3 scripts/build_rent_drops_dataset.py [--snapshot PATH ...] [--out DIR] [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_rent_drops as B  # noqa: E402

DEFAULT_SNAPSHOT = ROOT / "data" / "rent-drops" / "latest.json"
DEFAULT_OUT = ROOT / "datasets" / "rent-drops"
CSV_NAME = "rent-drops-monthly.csv"
SITE = "https://benthepythondev00.github.io"
HUB = SITE + "/rent-drops/"
FEEDS = SITE + "/feeds/"
KAGGLE_ID = "benthepythondev00/us-metro-apartment-concessions"
LATEST_MONTH_MIN = 50

COLUMNS = [
    "month", "snapshot_date", "iso_week", "metro", "city", "state", "slug",
    "priced_listings", "apartments_com_listings", "zumper_listings", "apartments_com_properties",
    "concessions_verified", "concession_share_pct", "median_free_weeks",
    "median_concession_discount_pct",
    "studio_n", "studio_headline_median", "studio_net_effective_median",
    "br1_n", "br1_headline_median", "br1_net_effective_median",
    "br2_n", "br2_headline_median", "br2_net_effective_median",
    "br3_n", "br3_headline_median", "br3_net_effective_median",
    "rent_per_sqft_median",
    "zumper_studio_spread_pct", "zumper_br1_spread_pct", "zumper_br2_spread_pct",
    "metro_page_url",
]
BED_COLUMNS = (("0", "studio"), ("1", "br1"), ("2", "br2"), ("3", "br3"))
ZUM_COLUMNS = (("0", "zumper_studio"), ("1", "zumper_br1"), ("2", "zumper_br2"))


class DatasetError(ValueError):
    pass


def num(v, places: int = 2) -> str:
    """Plain number for CSV: empty for null, fixed decimals otherwise."""
    if v is None:
        return ""
    return f"{float(v):.{places}f}"


def count(v) -> int | str:
    return "" if v is None else int(v)


def month_label(month: str) -> str:
    y, m = month.split("-")
    return date(int(y), int(m), 1).strftime("%B %Y")


def metro_row(snap: dict, m: dict) -> dict:
    d = snap["snapshot_date"]
    row = {
        "month": d[:7],
        "snapshot_date": d,
        "iso_week": snap.get("iso_week") or "",
        "metro": m["label"],
        "city": m["city"],
        "state": m["state"],
        "slug": m["slug"],
        "priced_listings": count(m["n_priced"]),
        "apartments_com_listings": count(m["n_apartments_com"]),
        "zumper_listings": count(m["n_zumper"]),
        "apartments_com_properties": count(m["concessions"].get("n_properties")),
        "concessions_verified": count(m["concessions"].get("n_verified")),
        "concession_share_pct": num(m["concessions"].get("share_pct")),
        "median_free_weeks": num(m["concessions"].get("median_free_weeks")),
        "median_concession_discount_pct": num(m["concessions"].get("median_effective_discount_pct")),
        "rent_per_sqft_median": num(m.get("rent_per_sqft_median"), 3),
        "metro_page_url": f"{HUB}{m['slug']}/",
    }
    for bed, prefix in BED_COLUMNS:
        e = m["bedrooms"][bed]
        row[f"{prefix}_n"] = count(e.get("n"))
        if e.get("published"):
            row[f"{prefix}_headline_median"] = num(e.get("headline_median"))
            row[f"{prefix}_net_effective_median"] = num(e.get("net_effective_median"))
        else:
            row[f"{prefix}_headline_median"] = ""
            row[f"{prefix}_net_effective_median"] = ""
    for bed, prefix in ZUM_COLUMNS:
        z = m["zumper_spread"].get(bed)
        row[f"{prefix}_spread_pct"] = num(z.get("spread_pct")) if z else ""
    return {k: row[k] for k in COLUMNS}


def read_panel(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    if rows and list(rows[0]) != COLUMNS:
        raise DatasetError(f"{path}: header does not match the dataset columns")
    return rows


def build_rows(snaps: list[dict], existing: list[dict]) -> list[dict]:
    """Replace each supplied snapshot's month, keep other months, sort by month then metro."""
    by_month: dict[str, list[dict]] = {}
    for row in existing:
        by_month.setdefault(row["month"], []).append(row)
    for snap in sorted(snaps, key=lambda s: s["snapshot_date"]):
        month = snap["snapshot_date"][:7]
        rows = [metro_row(snap, m) for m in snap["metros"]]
        if len(rows) != LATEST_MONTH_MIN:
            raise DatasetError(f"{snap['snapshot_date']}: {len(rows)} metros, expected {LATEST_MONTH_MIN}")
        by_month[month] = rows
    out = [r for month in sorted(by_month) for r in sorted(by_month[month], key=lambda r: r["metro"])]
    validate_rows(out)
    return out


def validate_rows(rows: list[dict]) -> None:
    if not rows:
        raise DatasetError("dataset has no rows")
    seen = set()
    per_month: dict[str, int] = {}
    for r in rows:
        key = (r["month"], r["slug"])
        if key in seen:
            raise DatasetError(f"duplicate row {key}")
        seen.add(key)
        per_month[r["month"]] = per_month.get(r["month"], 0) + 1
        if r["snapshot_date"][:7] != r["month"]:
            raise DatasetError(f"{r['slug']}: snapshot {r['snapshot_date']} is not in {r['month']}")
        date.fromisoformat(r["snapshot_date"])
        for field in ("month", "snapshot_date", "metro", "city", "state", "slug", "metro_page_url"):
            if not r[field]:
                raise DatasetError(f"{key}: empty {field}")
        for field in ("priced_listings", "apartments_com_properties", "concession_share_pct",
                      "studio_n", "br1_n", "br2_n", "br3_n"):
            if r[field] == "":
                raise DatasetError(f"{key}: empty {field}")
    for month, n in per_month.items():
        if n != LATEST_MONTH_MIN:
            raise DatasetError(f"{month}: {n} rows, expected {LATEST_MONTH_MIN}")


def latest_rows(rows: list[dict]) -> tuple[str, list[dict]]:
    month = max(r["month"] for r in rows)
    return month, [r for r in rows if r["month"] == month]


def stats(rows: list[dict]) -> dict:
    month, latest = latest_rows(rows)
    props = sum(int(r["apartments_com_properties"]) for r in latest)
    verified = sum(int(r["concessions_verified"]) for r in latest)
    shares = sorted(float(r["concession_share_pct"]) for r in latest)
    mid = len(shares) // 2
    median_share = shares[mid] if len(shares) % 2 else (shares[mid - 1] + shares[mid]) / 2
    top = sorted(latest, key=lambda r: -float(r["concession_share_pct"]))[:3]
    low = min(latest, key=lambda r: float(r["concession_share_pct"]))
    nets = sorted(float(r["br1_net_effective_median"]) for r in latest if r["br1_net_effective_median"])
    net_mid = len(nets) // 2
    return {
        "month": month,
        "month_label": month_label(month),
        "snapshot_date": latest[0]["snapshot_date"],
        "metros": len(latest),
        "rows": len(rows),
        "months": len({r["month"] for r in rows}),
        "priced": sum(int(r["priced_listings"]) for r in latest),
        "properties": props,
        "zumper": sum(int(r["zumper_listings"]) for r in latest),
        "verified": verified,
        "share_pct": round(100 * verified / props, 1) if props else 0.0,
        "median_share": median_share,
        "top": [(r["metro"], float(r["concession_share_pct"])) for r in top],
        "low": (low["metro"], float(low["concession_share_pct"])),
        "median_1br_net": nets[net_mid] if len(nets) % 2 else (nets[net_mid - 1] + nets[net_mid]) / 2,
    }


def card(st: dict) -> str:
    top = ", ".join(f"{name} at {pct:.1f}%" for name, pct in st["top"])
    return f"""---
license: cc-by-4.0
language:
- en
pretty_name: US Metro Apartment Concessions and Net-Effective Rents
tags:
- real-estate
- housing
- rent
- apartments
- concessions
- net-effective-rent
- economics
- csv
size_categories:
- n<1K
configs:
- config_name: monthly
  data_files:
  - split: train
    path: rent-drops-monthly.csv
---

# US Metro Apartment Concessions and Net-Effective Rents

This dataset tracks apartment move-in concessions and the net-effective asking rent behind them in 50 US metros, with one row per metro per month. It is the monthly summary of the public weekly snapshot that powers [Rent Drops]({HUB}).

In {st['month_label']}, {st['verified']:,} of {st['properties']:,} priced Apartments.com properties ({st['share_pct']:.1f}%) advertised a concrete move-in concession across the {st['metros']} metros. The median metro concession share was {st['median_share']:.1f}%. The highest shares were {top}; the lowest was {st['low'][0]} at {st['low'][1]:.1f}%. The median metro 1-bedroom net-effective asking rent was ${st['median_1br_net']:,.2f}.

## Dataset at a glance

| Field | Value |
|---|---|
| Rows | {st['rows']:,} ({st['metros']} metros x {st['months']} month{'s' if st['months'] != 1 else ''}) |
| Columns | {len(COLUMNS)} |
| Latest snapshot | {st['snapshot_date']} |
| Priced listings in the latest snapshot | {st['priced']:,} |
| Apartments.com properties | {st['properties']:,} |
| Zumper listings | {st['zumper']:,} |
| Sources | Apartments.com and Zumper, through the Listingrail API |
| Update cadence | Monthly panel, refreshed from the weekly snapshot |
| License | CC-BY-4.0 (attribution required) |

The Kaggle listing of the same snapshot uses CC0-1.0.

## Columns

| Column | Meaning | Unit |
|---|---|---|
| month | Calendar month of the row | YYYY-MM |
| snapshot_date | Date of the weekly snapshot used for the row | YYYY-MM-DD |
| iso_week | ISO week of the snapshot | YYYY-Www |
| metro | Metro label, for example Seattle, WA | text |
| city, state, slug | Parts of the metro label; slug matches the live metro page | text |
| priced_listings | Listings with an advertised price, both portals | count |
| apartments_com_listings | Apartments.com listings in the sample | count |
| zumper_listings | Zumper listings in the sample | count |
| apartments_com_properties | Priced Apartments.com properties in the sample | count |
| concessions_verified | Properties whose advertised special matched the strict concession parser | count |
| concession_share_pct | concessions_verified divided by apartments_com_properties | percent |
| median_free_weeks | Median weeks free among parsed free-time specials | weeks |
| median_concession_discount_pct | Median effective discount among parsed specials | percent |
| studio_n, br1_n, br2_n, br3_n | Floor plans in each bedroom bucket | count |
| *_headline_median | Median advertised rent for the bucket, when n is 20 or more | USD per month |
| *_net_effective_median | Median rent after the advertised concession, when n is 20 or more | USD per month |
| rent_per_sqft_median | Median advertised rent per square foot | USD |
| zumper_*_spread_pct | Zumper median minus Apartments.com median, as a percent, when both have 20 or more listings | percent |
| metro_page_url | Live metro page with the sample, calculator and method | URL |

Empty cells mean the value was not published for that row. Bedroom medians are withheld below 20 floor plans. The Zumper spread needs 20 or more listings on both portals. Concession medians need at least one parsed special.

## Method

Net-effective rent is the advertised rent adjusted by the largest concrete concession in the ad. Weeks or months free: asking rent times (1 minus free months divided by 12). Dollar-off and look-and-lease: asking rent minus the dollar amount divided by 12. Percent-off: asking rent times (1 minus percent times months divided by 12). Waived fees do not change the monthly rent. Specials that say the advertised rate already reflects the concession are counted but not discounted a second time.

A concession counts only when the ad carries a concrete value: weeks or months free, a percent off for a set number of months, a dollar amount off, look-and-lease, or waived fees. Generic taglines such as "ask about our specials", gift cards and "rents starting at" prices are not counted. The share is based on priced Apartments.com properties; Zumper has no specials field.

Floor plans with two or more bedrooms advertised below 75% of the metro 1-bedroom median, below the same property's cheapest 1-bedroom, or named as student or co-living are removed before medians. Medians are published only from 20 floor plans per bedroom bucket.

## Reader questions

### Which US metros have the most apartment concessions?

In {st['month_label']}, the highest concession shares were {top}. New York, NY had the lowest share at {st['low'][1]:.1f}%.

### What is net-effective rent?

Net-effective rent is the monthly rent a renter pays after a move-in concession is spread over the lease. A $1,800 asking rent with six weeks free on a 12-month lease is $1,800 times (1 minus 1.38 months divided by 12), or about $1,593 a month. The advertised rent stays $1,800; the net-effective figure is what the lease costs on average.

### How often is the dataset updated?

The panel is rebuilt from the weekly snapshot and published monthly. Each month's row uses the latest snapshot in that month, so a month can be revised once before the next month starts. The live weekly snapshot and 25-row metro samples are at {HUB}.

### Are these signed lease rents?

No. Every figure comes from publicly advertised asking rents and move-in specials on Apartments.com and Zumper. This is not signed lease data, not private rent-roll data, and not pricing or legal advice.

## Quick start

```python
import pandas as pd

df = pd.read_csv("hf://datasets/<owner>/us-metro-apartment-concessions/rent-drops-monthly.csv")
latest = df[df["month"] == df["month"].max()]
print(latest.sort_values("concession_share_pct", ascending=False)[["metro", "concession_share_pct", "br1_net_effective_median"]].head(10))
```

The CSV is plain UTF-8 with a header row and no index column.

## Free samples and the live directory

Every metro has a 25-row sanitized sample and a net-effective rent calculator at [benthepythondev00.github.io/rent-drops]({HUB}). The directory shows the current weekly numbers, the Zumper-to-Apartments.com gap, and a method page for each metro.

## Weekly data and managed feeds

The monthly panel is a free summary. Weekly files, rent-cut diffs and webhook delivery for every metro are available as a managed feed from $199 to $999 a month, month to month. See the [managed feed plans]({FEEDS}?utm_source=huggingface&utm_medium=dataset&utm_campaign=rent-drops#real-estate).

## Limits

- Asking rents and advertised specials, not signed leases or rent rolls.
- The concession value is the largest advertised value, so the net-effective figure is the maximum advertised saving, not a guaranteed one.
- Medians need 20 or more floor plans; smaller buckets keep their count and publish no median.
- The 50-metro roster keeps the first candidate metros with 60 or more priced listings. It is never padded.
- Zumper carries no specials field, so concession figures are Apartments.com only.

## Citation

```
Rent Drops. US Metro Apartment Concessions and Net-Effective Rents, {st['month_label']} snapshot.
https://benthepythondev00.github.io/rent-drops/
```

Licensed CC-BY-4.0. Attribution: Rent Drops (benthepythondev00.github.io/rent-drops).

"""
def kaggle_metadata(st: dict) -> dict:
    top = ", ".join(f"{name} {pct:.1f}%" for name, pct in st["top"])
    description = (
        f"Monthly apartment concession share and net-effective asking rents for 50 US metros, "
        f"built from publicly advertised listings on Apartments.com and Zumper. "
        f"The {st['month_label']} snapshot covers {st['priced']:,} priced listings "
        f"({st['properties']:,} Apartments.com properties and {st['zumper']:,} Zumper listings). "
        f"{st['verified']:,} Apartments.com properties ({st['share_pct']:.1f}%) advertised a concrete "
        f"move-in concession; the median metro share was {st['median_share']:.1f}%. "
        f"Highest shares: {top}. Lowest: {st['low'][0]} {st['low'][1]:.1f}%. "
        f"The median metro 1-bedroom net-effective asking rent was ${st['median_1br_net']:,.2f}.\n\n"
        "Each row is one metro for one month. Columns cover concession share, median weeks free, "
        "Studio to 3BR headline and net-effective medians (published from 20 or more floor plans), "
        "rent per square foot, and the Zumper-to-Apartments.com spread.\n\n"
        f"Live directory, 25-row metro samples and a net-effective rent calculator: {HUB}\n\n"
        f"Managed weekly feeds from $199 to $999 a month: {FEEDS}"
        "?utm_source=kaggle&utm_medium=dataset&utm_campaign=rent-drops#real-estate\n\n"
        "Source: publicly advertised asking rents and move-in specials. Not signed leases, "
        "not private rent rolls, not pricing or legal advice. Medians are withheld below 20 floor plans. "
        "Concession figures are Apartments.com only because Zumper has no specials field.\n\n"
        f"License: CC0-1.0. The Hugging Face copy of this package uses CC-BY-4.0."
    )
    return {
        "title": "US Apartment Concessions and Net-Effective Rents",
        "id": KAGGLE_ID,
        "licenses": [{"name": "CC0-1.0"}],
        "subtitle": "Monthly concession share and net-effective asking rents for 50 US metros",
        "description": description,
        "keywords": ["real estate", "housing", "rent", "apartments", "economics"],
        "expectedUpdateFrequency": "monthly",
        "userSpecifiedSources": "Rent Drops weekly snapshot, built from Apartments.com and Zumper "
                                "listing data through the Listingrail API: " + HUB,
    }


def write_dataset(rows: list[dict], out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    st = stats(rows)
    paths = []
    csv_path = out / CSV_NAME
    with csv_path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    paths.append(csv_path)
    readme = out / "README.md"
    readme.write_text(card(st))
    paths.append(readme)
    meta = out / "dataset-metadata.json"
    meta.write_text(json.dumps(kaggle_metadata(st), indent=2, ensure_ascii=False) + "\n")
    paths.append(meta)
    return paths


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--snapshot", action="append", type=Path, default=None,
                    help="weekly snapshot JSON; repeat to seed earlier months")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--dry-run", action="store_true", help="validate and print, write nothing")
    args = ap.parse_args(argv)
    snaps = [B.load_snapshot(p) for p in (args.snapshot or [DEFAULT_SNAPSHOT])]
    rows = build_rows(snaps, read_panel(args.out / CSV_NAME))
    st = stats(rows)
    print(f"{st['rows']} rows, {st['metros']} metros x {st['months']} months; latest {st['snapshot_date']}")
    print(f"{st['verified']:,}/{st['properties']:,} properties with a concession ({st['share_pct']:.1f}%), "
          f"median metro {st['median_share']:.1f}%")
    print(f"top: {', '.join(f'{n} {p:.1f}%' for n, p in st['top'])}; low: {st['low'][0]} {st['low'][1]:.1f}%")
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
