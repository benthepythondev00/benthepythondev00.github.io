#!/usr/bin/env python3
"""Fetch the raw rows behind the free B2B sample datasets on /snapshots/.

Three public sources, no credential and no scraping spend:

  jobs      the public Greenhouse board API for 26 companies that post engineering
            and go-to-market roles on it (boards-api.greenhouse.io)
  prices    the public Shopify /products.json feed of 15 US direct-to-consumer stores,
            one row per variant, with the list price when the store advertises one
  reviews   the public Apple App Store review feed (itunes.apple.com RSS) for the SaaS
            and productivity apps in APPS

Reviewer and author names are dropped, review text is cut at 400 characters, and nothing
private is kept. Writes one JSON file per source under data/snapshots/.

    python3 scripts/fetch_snapshot_sources.py --dry-run        # count what it would take
    python3 scripts/fetch_snapshot_sources.py                  # write data/snapshots/*.json
    python3 scripts/fetch_snapshot_sources.py --source reviews # one source
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "snapshots"
UA = "ListingrailDataSamples/1.0 (+https://listingrail.com/docs/)"

# Boards that answered with postings on 2026-12-07. Add a token only after it returns rows.
GREENHOUSE_BOARDS = [
    "stripe", "airbnb", "coinbase", "databricks", "figma", "datadog", "reddit", "discord",
    "robinhood", "instacart", "flexport", "brex", "anthropic", "vercel", "gitlab", "mongodb",
    "twilio", "asana", "cloudflare", "block", "dropbox", "pinterest", "lyft", "affirm",
    "chime", "ramp",
]
SHOPIFY_STORES = [
    "allbirds.com", "fentybeauty.com", "gymshark.com", "chubbiesshorts.com", "brooklinen.com",
    "taylorstitch.com", "mvmt.com", "casper.com", "deathwishcoffee.com", "magicspoon.com",
    "drinkolipop.com", "liquiddeath.com", "athleticbrewing.com", "peakdesign.com", "ridgewallet.com",
]
# Verified through the public iTunes lookup API on 2026-12-07 (name, App Store id).
APPS = [
    ("Slack", 803453959), ("Notion", 1232780281), ("Asana", 489969512),
    ("monday.com", 1290128888), ("ClickUp", 1535098836), ("Dropbox", 327630330),
    ("Zoom Workplace", 546505307), ("Evernote", 406056744), ("Todoist", 572688855),
]

MAX_JOBS = 1200
MAX_PRICES = 1200
ROWS_PER_BOARD = 46  # 26 boards x 46 keeps every board in a 1,200 row sample
ROWS_PER_STORE = 90
MAX_REVIEWS = 2000
REVIEW_TEXT_MAX = 400
REVIEW_PAGES = 4
MIN_ROWS = 200


def get_json(url: str, timeout: int = 45) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def iso(value: object) -> str:
    text = str(value or "").strip().replace(" ", "T")
    text = re.sub(r"(\.\d+)?(Z|[+-]\d{2}:?\d{2})?$", "", text)
    return text[:19]


def money(value: object) -> float | None:
    if value is None or value == "":
        return None
    try:
        return round(float(value), 2)
    except (TypeError, ValueError):
        return None


def fetch_jobs() -> list[dict]:
    rows: list[dict] = []
    for board in GREENHOUSE_BOARDS:
        try:
            payload = get_json(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs")
        except (urllib.error.HTTPError, urllib.error.URLError) as exc:
            print(f"  board {board}: {exc}", file=sys.stderr)
            continue
        jobs = (payload.get("jobs") or [])[:ROWS_PER_BOARD]
        before = len(rows)
        for job in jobs:
            title = str(job.get("title") or "").strip()
            url = str(job.get("absolute_url") or "").strip()
            company = str(job.get("company_name") or board).strip()
            if not title or not url:
                continue
            location = str((job.get("location") or {}).get("name") or "").strip()
            rows.append({
                "source": "greenhouse",
                "board": board,
                "company": company,
                "title": title,
                "location": location,
                "remote": "yes" if re.search(r"\bremote\b", location, re.I) else "no",
                "posted_date": iso(job.get("first_published") or job.get("updated_at")),
                "updated_date": iso(job.get("updated_at")),
                "job_id": str(job.get("id") or ""),
                "url": url,
            })
        print(f"  board {board}: {len(rows) - before} rows")
        if len(rows) >= MAX_JOBS:
            return rows[:MAX_JOBS]
    return rows


def fetch_prices() -> list[dict]:
    rows: list[dict] = []
    seen: set[str] = set()
    for store in SHOPIFY_STORES:
        try:
            payload = get_json(f"https://{store}/products.json?limit=250")
        except (urllib.error.HTTPError, urllib.error.URLError) as exc:
            print(f"  store {store}: {exc}", file=sys.stderr)
            continue
        products = (payload.get("products") or [])
        before = len(rows)
        for product in products:
            title = str(product.get("title") or "").strip()
            handle = str(product.get("handle") or "").strip()
            if not title or not handle:
                continue
            tags = product.get("tags") or []
            product_tags = ", ".join(tags) if isinstance(tags, list) else str(tags)
            for variant in product.get("variants") or []:
                price = money(variant.get("price"))
                if price is None:
                    continue
                key = f"{store}|{variant.get('id')}"
                if key in seen:
                    continue
                seen.add(key)
                compare = money(variant.get("compare_at_price"))
                rows.append({
                    "source": "shopify",
                    "store": store,
                    "vendor": str(product.get("vendor") or "").strip(),
                    "product_type": str(product.get("product_type") or "").strip(),
                    "product_title": title,
                    "variant_title": str(variant.get("title") or "").strip(),
                    "sku": str(variant.get("sku") or "").strip(),
                    "price": price,
                    "list_price": compare if compare and compare > price else None,
                    "discount_pct": round((1 - price / compare) * 100, 1) if compare and compare > price else None,
                    "available": "yes" if variant.get("available") else "no",
                    "tags": product_tags[:160],
                    "published_date": iso(product.get("published_at"))[:10],
                    "updated_date": iso(variant.get("updated_at"))[:10],
                    "product_url": f"https://{store}/products/{handle}",
                })
                if len(rows) - before >= ROWS_PER_STORE or len(rows) >= MAX_PRICES:
                    break
            if len(rows) - before >= ROWS_PER_STORE or len(rows) >= MAX_PRICES:
                break
        print(f"  store {store}: {len(rows) - before} rows")
        time.sleep(0.3)
    return rows


def clean_text(value: object, limit: int = REVIEW_TEXT_MAX) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    return text[: limit - 3].rstrip() + "..." if len(text) > limit else text


def fetch_reviews() -> list[dict]:
    rows: list[dict] = []
    seen: set[str] = set()
    for app_name, app_id in APPS:
        took = 0
        for page in range(1, REVIEW_PAGES + 1):
            url = (
                f"https://itunes.apple.com/us/rss/customerreviews/page={page}/id={app_id}"
                "/sortby=mostrecent/json"
            )
            try:
                payload = get_json(url, timeout=30)
            except (urllib.error.HTTPError, urllib.error.URLError) as exc:
                print(f"  {app_name} page {page}: {exc}", file=sys.stderr)
                break
            entries = payload.get("feed", {}).get("entry", [])
            if isinstance(entries, dict):
                entries = [entries]
            if not entries:
                break
            for entry in entries:
                rating = entry.get("im:rating", {}).get("label")
                review_id = str(entry.get("id", {}).get("label") or "").strip()
                body = clean_text(entry.get("content", {}).get("label"))
                if not review_id or not rating or not body:
                    continue
                if review_id in seen:
                    continue
                seen.add(review_id)
                rows.append({
                    "review_id": review_id,
                    "app_name": app_name,
                    "app_store_id": str(app_id),
                    "platform": "ios",
                    "rating": int(rating),
                    "title": clean_text(entry.get("title", {}).get("label"), 120),
                    "review_text": body,
                    "app_version": str(entry.get("im:version", {}).get("label") or "").strip(),
                    "country": "US",
                    "review_date": iso(entry.get("updated", {}).get("label")),
                })
                took += 1
                if len(rows) >= MAX_REVIEWS:
                    print(f"  {app_name}: {took} rows (cap reached)")
                    return rows
            time.sleep(0.25)
        print(f"  {app_name}: {took} rows")
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--source", choices=("all", "jobs", "prices", "reviews"), default="all")
    ap.add_argument("--dry-run", action="store_true", help="fetch and count, write nothing")
    args = ap.parse_args(argv)

    got: dict[str, list[dict]] = {}
    if args.source in ("all", "jobs"):
        got["jobs"] = fetch_jobs()
    if args.source in ("all", "prices"):
        got["prices"] = fetch_prices()
    if args.source in ("all", "reviews"):
        got["reviews"] = fetch_reviews()

    thin = [name for name, rows in got.items() if len(rows) < MIN_ROWS]
    for name, rows in got.items():
        print(f"{name}: {len(rows)} rows, {len({k for row in rows[:50] for k in row})} columns")
    if thin:
        print(f"too few rows from {', '.join(thin)}; nothing was written", file=sys.stderr)
        return 1
    if args.dry_run:
        print("dry run: nothing written")
        return 0

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in got.items():
        path = OUT / f"{name}.json"
        path.write_text(json.dumps({"generated_at": stamp, "rows": rows}, indent=1, ensure_ascii=False) + "\n")
        print(f"wrote {path.relative_to(ROOT)} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
