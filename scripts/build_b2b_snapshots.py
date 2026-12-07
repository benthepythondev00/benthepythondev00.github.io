#!/usr/bin/env python3
"""Build the free B2B sample datasets and the /snapshots/ pages that publish them.

Three packages, each with a CSV, a Hugging Face dataset card and Kaggle metadata:

  tech-job-postings     1,200 open roles from 26 public Greenhouse boards
  dtc-product-prices    1,200 product variants from 15 US direct-to-consumer Shopify stores
  saas-app-reviews      1,500 App Store reviews for nine SaaS and productivity apps

Real estate is already covered by datasets/rent-drops (the 50-metro monthly panel built
by scripts/build_rent_drops_dataset.py), so /snapshots/ links to that package instead of
republishing it. The per-metro preview rows in the weekly snapshot are weighted toward
properties whose special was read, so they are not a market sample and are not published.

Reads only committed data, so a build is reproducible:

  data/snapshots/jobs.json       from scripts/fetch_snapshot_sources.py
  data/snapshots/prices.json     from scripts/fetch_snapshot_sources.py
  data/snapshots/reviews.json    from scripts/fetch_snapshot_sources.py

Writes:
  datasets/<slug>/<slug>.csv, README.md, dataset-metadata.json
  snapshots/index.html and snapshots/<slug>/index.html
  snapshots/style.css (once)

Links to the Hugging Face and Kaggle copies are rendered only when data/snapshots/published.json
holds a live URL for that dataset, so a page never points at a listing that does not exist yet.

Usage: python3 scripts/build_b2b_snapshots.py [--dry-run] [--only SLUG]
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import statistics
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASETS_DIR = ROOT / "datasets"
SNAPSHOTS_DIR = ROOT / "snapshots"
DATA = ROOT / "data"
SITE = "https://benthepythondev00.github.io"
HUB = SITE + "/snapshots/"
FEEDS = "https://listingrail.com/pricing/"
GTM = "GTM-PQG7BMFT"
TODAY = date.today().isoformat()
LICENSE = "CC-BY-4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"

CSV_ESCAPE = {None: ""}


# ---------------------------------------------------------------- data loading


def read_json(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"missing {path.relative_to(ROOT)}; run scripts/fetch_snapshot_sources.py")
    return json.loads(path.read_text())


def load_jobs() -> list[dict]:
    raw = read_json(DATA / "snapshots" / "jobs.json")["rows"]
    keep = ("source", "board", "company", "title", "location", "remote",
            "posted_date", "updated_date", "job_id", "url")
    return [{k: row.get(k) for k in keep} for row in raw]


def load_prices() -> list[dict]:
    raw = read_json(DATA / "snapshots" / "prices.json")["rows"]
    keep = ("store", "vendor", "product_type", "product_title", "variant_title", "sku",
            "price", "list_price", "discount_pct", "available",
            "published_date", "updated_date", "product_url")
    # A zero price is a gift-with-purchase or a placeholder variant, not a market price.
    return [{k: row.get(k) for k in keep} for row in raw if (row.get("price") or 0) > 0]


def load_reviews() -> list[dict]:
    raw = read_json(DATA / "snapshots" / "reviews.json")["rows"]
    keep = ("review_id", "app_name", "app_store_id", "platform", "rating", "title",
            "review_text", "app_version", "country", "review_date")
    return [{k: row.get(k) for k in keep} for row in raw]


# ---------------------------------------------------------------- statistics


def median(values) -> float | None:
    vals = [v for v in values if isinstance(v, (int, float))]
    return round(statistics.median(vals), 2) if vals else None


def share(part: int, whole: int) -> float:
    return round(part / whole * 100, 1) if whole else 0.0


def stats_jobs(rows: list[dict]) -> dict:
    companies = {r["company"] for r in rows}
    remote = [r for r in rows if r["remote"] == "yes"]
    top_companies = sorted(
        ((c, sum(1 for r in rows if r["company"] == c)) for c in companies),
        key=lambda pair: pair[1], reverse=True,
    )[:5]
    locations = {}
    for row in rows:
        city = (row["location"] or "").split(",")[0].strip()
        if city:
            locations[city] = locations.get(city, 0) + 1
    top_locations = sorted(locations.items(), key=lambda pair: pair[1], reverse=True)[:5]
    return {
        "rows": len(rows),
        "companies": len(companies),
        "boards": len({r["board"] for r in rows}),
        "remote": len(remote),
        "remote_share": share(len(remote), len(rows)),
        "top_companies": top_companies,
        "top_locations": top_locations,
        "newest": max(r["posted_date"] for r in rows if r["posted_date"]),
    }


def stats_prices(rows: list[dict]) -> dict:
    stores = {r["store"] for r in rows}
    discounted = [r for r in rows if r["discount_pct"]]
    in_stock = [r for r in rows if r["available"] == "yes"]
    edges = [0, 25, 50, 100, 200, 500, 10 ** 9]
    labels = ["Under $25", "$25 to $49", "$50 to $99", "$100 to $199", "$200 to $499", "$500 and up"]
    bands = []
    for index, label in enumerate(labels):
        low, high = edges[index], edges[index + 1]
        bands.append((label, sum(1 for r in rows if r["price"] is not None and low <= r["price"] < high)))
    return {
        "rows": len(rows),
        "stores": len(stores),
        "discounted": len(discounted),
        "discount_share": share(len(discounted), len(rows)),
        "in_stock": len(in_stock),
        "in_stock_share": share(len(in_stock), len(rows)),
        "median_price": median(r["price"] for r in rows),
        "median_discount": median(r["discount_pct"] for r in discounted),
        "max_discount": max((r["discount_pct"] for r in discounted), default=None),
        "bands": bands,
    }


def stats_reviews(rows: list[dict]) -> dict:
    apps = {}
    for row in rows:
        apps.setdefault(row["app_name"], []).append(row["rating"])
    per_app = sorted(
        ((name, len(ratings), round(sum(ratings) / len(ratings), 2)) for name, ratings in apps.items()),
        key=lambda item: item[2], reverse=True,
    )
    low = [r for r in rows if r["rating"] <= 2]
    high = [r for r in rows if r["rating"] >= 4]
    return {
        "rows": len(rows),
        "apps": len(apps),
        "per_app": per_app,
        "mean_rating": round(sum(r["rating"] for r in rows) / len(rows), 2),
        "low": len(low),
        "low_share": share(len(low), len(rows)),
        "high": len(high),
        "high_share": share(len(high), len(rows)),
        "newest": max(r["review_date"] for r in rows if r["review_date"]),
        "versions": len({(r["app_name"], r["app_version"]) for r in rows if r["app_version"]}),
    }


# ---------------------------------------------------------------- dataset config


def dataset_specs() -> list[dict]:
    return [
        {
            "slug": "tech-job-postings",
            "loader": load_jobs,
            "stat": stats_jobs,
            "h1": "{rows} open tech roles, straight from the boards",
            "standfirst": (
                "A free CSV of live job posts from {boards} public Greenhouse boards: company, title, "
                "location, a remote flag, and the date the posting was first published and last changed. "
                "Captured 7 December 2026, one snapshot."
            ),
            "title": "{rows} tech job postings from {boards} Greenhouse boards (CSV sample)",
            "description": (
                "Free CSV of {rows} live tech job postings from {boards} public Greenhouse boards with company, "
                "title, location, remote flag and posted date. One 2026-12-07 snapshot, CC-BY-4.0."
            ),
            "category": "Jobs and hiring",
            "group_by": "board",
            "preview": ["company", "title", "location", "remote", "posted_date"],
            "tags": ["jobs", "hiring", "recruiting", "greenhouse", "job-postings", "tech", "csv"],
            "spatial": "Worldwide",
            "temporal": "2026-12-07",
            "columns": [
                ("source", "Board software the post came from", "greenhouse"),
                ("board", "Board token, the company's slug", "text"),
                ("company", "Company that published the post", "text"),
                ("title", "Job title as posted", "text"),
                ("location", "Location string as posted", "text"),
                ("remote", "Whether the location string says remote", "yes | no"),
                ("posted_date", "First published", "YYYY-MM-DDThh:mm:ss"),
                ("updated_date", "Last changed", "YYYY-MM-DDThh:mm:ss"),
                ("job_id", "Posting id inside the board", "text"),
                ("url", "Public posting page", "URL"),
            ],
            "uses": [
                ("Track hiring velocity", "Count new posts per company per week instead of reading career pages by hand."),
                ("Find roles that keep reopening", "Compare posted_date with updated_date to spot requisitions that are being reposted."),
                ("Build a target list", "Filter by location or company to shape an outbound list for a recruiting or sales team."),
            ],
            "method": [
                "Rows come from the public Greenhouse board API, the same endpoint every Greenhouse-hosted careers page reads from. No login, no key, no scraping of the careers page itself.",
                "The {boards} boards that answered with open roles on 2026-12-07 were sampled, at most {per_board} postings per board, so the file spans companies rather than one giant board.",
                "Fields are the posting's own fields. The remote flag is set from the word remote in the location string, nothing else is inferred.",
                "Not included: applicant data, recruiter contact details, salary (Greenhouse only returns it inside the description, which this endpoint does not carry), or closed postings.",
            ],
            "faq": [
                ("Does this include salary?",
                 "No. The board endpoint used here returns title, location and dates, not the pay range, and we do not guess it from the description."),
                ("How do I get the full board set?",
                 "The managed feed polls a set of boards you choose daily and returns every open post with the description, department and any pay range the board publishes."),
                ("Is this legal to use?",
                 "The API is public, published by Greenhouse for each company's careers page. Job posts are employer-published facts. You still own what you do with them and any obligation under a board's terms."),
                ("Why only {boards} boards?",
                 "Because those are the boards that returned live roles when the sample was taken. The point of the free file is to show the shape and quality of the data, not to be a complete index of every employer."),
            ],
            "kaggle_title": "Tech Job Postings from Public ATS Boards",
            "kaggle_subtitle": "{rows} live tech roles from {boards} public Greenhouse boards, one snapshot",
            "hf_repo": "tech-job-postings-sample",
        },
        {
            "slug": "dtc-product-prices",
            "loader": load_prices,
            "stat": stats_prices,
            "h1": "{rows} prices from {stores} US direct-to-consumer stores",
            "standfirst": (
                "A free CSV with one row per product variant from the feeds these stores publish for "
                "their own storefronts: price, list price, discount, stock status, SKU and the date the "
                "variant changed. 15 stores, one snapshot, no key."
            ),
            "title": "{rows} DTC product prices from {stores} Shopify stores (CSV sample)",
            "description": (
                "Free CSV of {rows} product variants from {stores} US Shopify stores with price, list price, "
                "discount, stock status, SKU and variant dates. One snapshot, CC-BY-4.0, no login."
            ),
            "category": "Ecommerce prices",
            "group_by": "store",
            "preview": ["store", "product_title", "price", "variant_title", "list_price", "discount_pct", "available"],
            "tags": ["ecommerce", "prices", "price-monitoring", "shopify", "retail", "dtc", "csv"],
            "spatial": "United States",
            "temporal": "2026-12-07",
            "columns": [
                ("store", "Storefront domain", "text"),
                ("vendor", "Brand as the store declares it", "text"),
                ("product_type", "Product category as the store declares it", "text"),
                ("product_title", "Product name", "text"),
                ("variant_title", "Variant name, usually the size or colour", "text"),
                ("sku", "Stock keeping unit when the store publishes one", "text"),
                ("price", "Current selling price", "store currency"),
                ("list_price", "Compare-at price when the store shows a markdown", "store currency"),
                ("discount_pct", "Markdown against the list price", "percent"),
                ("available", "Whether the variant can be bought", "yes | no"),
                ("published_date", "Product first published", "YYYY-MM-DD"),
                ("updated_date", "Variant last changed", "YYYY-MM-DD"),
                ("product_url", "Public product page", "URL"),
            ],
            "uses": [
                ("Watch a competitor's markdowns", "Daily rows show whether a sale is real or a permanent compare-at price that never changes."),
                ("Price a matching product", "Compare your price against the same category across 15 brands instead of a single marketplace."),
                ("Spot stockouts", "The available column turns a price file into a demand signal: a sold-out best seller at full price tells you more than a discount."),
            ],
            "method": [
                "Each store publishes a public products feed for its own storefront (the Shopify products endpoint). The sample reads that endpoint, which is what a browser or a storefront theme reads too.",
                "One row per variant, not per product, because that is where the price and stock status actually live. A shoe in six sizes is six rows.",
                "Prices are the store's own selling price in the store's currency, with the compare-at price kept in a separate column so a markdown can be checked rather than trusted.",
                "Not included: personal data, customer data, seller contact details, shipping cost or tax, or any price behind a login or a members-only page.",
            ],
            "faq": [
                ("Which stores are in the sample?",
                 "Fifteen US-facing direct-to-consumer brands across footwear, beauty, apparel, home, coffee and accessories. The managed feed covers any store on your list that publishes a public feed."),
                ("Is a compare-at price a real discount?",
                 "Not always, and that is why both columns are here. A compare-at price that never changes is a permanent markdown, not a sale."),
                ("Can I track a store that is not in the sample?",
                 "Yes. The managed feed takes a list of storefronts you give it, so the sample is a demo of the shape, not the limit of the feed."),
                ("Are prices in USD?",
                 "All fifteen sampled stores price their US storefront in USD. The managed feed records the currency each store declares, so a mixed-currency list stays unambiguous."),
            ],
            "kaggle_title": "DTC Product Prices from Shopify Storefronts",
            "kaggle_subtitle": "{rows} product variants across {stores} US direct-to-consumer brands",
            "hf_repo": "dtc-product-prices-sample",
        },
        {
            "slug": "saas-app-reviews",
            "loader": load_reviews,
            "stat": stats_reviews,
            "h1": "{rows} App Store reviews of the tools teams pay for",
            "standfirst": (
                "A free CSV of recent US App Store reviews for Slack, Notion, Asana, monday.com, ClickUp, "
                "Dropbox, Zoom, Evernote and Todoist: rating, title, review text, app version and date. "
                "Reviewer names are removed."
            ),
            "title": "{rows} SaaS and productivity app reviews from the App Store",
            "description": (
                "Free CSV of {rows} recent US App Store reviews for {apps} SaaS and productivity apps, with "
                "rating, title, review text, app version and date. Reviewer names removed, CC-BY-4.0."
            ),
            "category": "SaaS reviews",
            "group_by": "app_name",
            "preview": ["app_name", "rating", "title", "review_text", "app_version"],
            "tags": ["saas", "reviews", "voice-of-customer", "app-store", "productivity", "product-research", "csv"],
            "spatial": "United States",
            "temporal": "2026-12-07",
            "columns": [
                ("review_id", "App Store review id", "text"),
                ("app_name", "App the review is for", "text"),
                ("app_store_id", "App Store id of the app", "text"),
                ("platform", "Store the review is from", "ios"),
                ("rating", "Stars, 1 to 5", "1-5"),
                ("title", "Review headline", "text"),
                ("review_text", "Review body, cut at 400 characters in this sample", "text"),
                ("app_version", "App version reviewed", "text"),
                ("country", "Store country", "US"),
                ("review_date", "Date of the review", "YYYY-MM-DDThh:mm:ss"),
            ],
            "uses": [
                ("Mine objections in the buyer's own words", "The text is unfiltered: the wording a churn review uses is the wording a competitor's product page is missing."),
                ("Track a release", "Compare the share of one and two star reviews before and after a version number shows up."),
                ("Benchmark a competitor", "Nine established tools with the same fields, so a complaint that repeats across all of them is a category gap."),
            ],
            "method": [
                "Reviews come from the public App Store review feed Apple publishes per app, the same one the App Store shows. No login and no key.",
                "The nine apps are established SaaS and productivity tools, so the file reads as a category rather than one product. Up to four pages of the most recent reviews per app.",
                "Reviewer names, reviewer profile URLs and helpfulness votes are dropped at fetch time. Reviews are cut at 400 characters here; the managed feed keeps the full text.",
                "Not included: reviewer identity, app analytics, private support conversations, or anything that would identify a person who wrote a review.",
            ],
            "faq": [
                ("Whose reviews are these?",
                 "Public reviews written by App Store users about nine business software apps. There are no reviewer names or profiles in the file, only the review and its rating."),
                ("Are the apps SaaS products?",
                 "They are the app halves of SaaS products teams pay for: Slack, Notion, Asana, monday.com, ClickUp, Dropbox, Zoom, Evernote and Todoist. A review of the mobile app is not a review of the desktop product, and the file does not claim it is."),
                ("Can I use this for a competitor analysis?",
                 "Yes. It is a factual sample of public reviews under CC-BY-4.0. Keep the attribution and do not present it as your own research dataset."),
                ("How would I get the full text and a longer history?",
                 "The managed feed keeps full review text, tracks a fixed app list on a schedule, and can add Android reviews, which this free sample does not include."),
            ],
            "kaggle_title": "SaaS and Productivity App Store Reviews",
            "kaggle_subtitle": "{rows} recent US App Store reviews across {apps} SaaS tools",
            "hf_repo": "saas-app-reviews-sample",
        },
    ]


PLACEHOLDER = re.compile(r"\{(rows|companies|boards|stores|apps|per_board)(:)?\}")


def fill(text: str, facts: dict) -> str:
    """Numbers in the copy follow the data, so a row dropped by a filter cannot leave a stale count.

    Only the known keys are substituted, so a stray brace in prose cannot break the build.
    """
    def replace(match):
        value = facts.get(match.group(1), "")
        return f"{value:,}" if match.group(2) == ":" and isinstance(value, int) else str(value)

    return PLACEHOLDER.sub(replace, text)


def facts_for(spec: dict, rows: list[dict], stats: dict) -> dict:
    return {
        "rows": f"{len(rows):,}",
        "companies": stats.get("companies", ""),
        "boards": stats.get("boards", ""),
        "per_board": ROWS_PER_BOARD,
        "stores": stats.get("stores", ""),
        "apps": stats.get("apps", ""),
    }


COPY_KEYS = ("h1", "standfirst", "title", "description", "kaggle_title", "kaggle_subtitle")
ROWS_PER_BOARD = 46


# ---------------------------------------------------------------- ordering


def interleave(rows: list[dict], key: str) -> list[dict]:
    """Round-robin the rows by a group column so the first screen spans sources.

    Without this the preview and the CSV open on one company or one store, which reads as
    a single-source file even when it covers 26 boards.
    """
    groups: dict[str, list[dict]] = {}
    order: list[str] = []
    for row in rows:
        group = str(row.get(key) or "")
        if group not in groups:
            groups[group] = []
            order.append(group)
        groups[group].append(row)
    out: list[dict] = []
    depth = max((len(v) for v in groups.values()), default=0)
    for index in range(depth):
        for group in order:
            if index < len(groups[group]):
                out.append(groups[group][index])
    return out


# ---------------------------------------------------------------- package writers


def csv_rows(rows: list[dict], columns: list[tuple[str, str, str]]) -> list[list]:
    names = [name for name, _, _ in columns]
    out = []
    for row in rows:
        out.append(["" if row.get(name) is None else row.get(name) for name in names])
    return out


def write_csv(path: Path, columns: list[tuple[str, str, str]], rows: list[dict]) -> int:
    names = [name for name, _, _ in columns]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(names)
        body = csv_rows(rows, columns)
        writer.writerows(body)
    return len(body)


def size_category(rows: int) -> str:
    if rows < 1000:
        return "n<1K"
    if rows < 10000:
        return "1K<n<10K"
    return "10K<n<100K"


def hf_card(spec: dict, rows: int, stats: dict) -> str:
    csv_name = f"{spec['slug']}.csv"
    points = []
    for name, meaning, unit in spec["columns"][:6]:
        points.append(f"- `{name}`: {meaning} ({unit})")
    return (
        "---\n"
        "license: cc-by-4.0\n"
        "language:\n"
        "- en\n"
        f"pretty_name: {spec['kaggle_title']}\n"
        "tags:\n"
        + "".join(f"- {tag}\n" for tag in spec["tags"]) +
        "size_categories:\n"
        f"- {size_category(rows)}\n"
        "configs:\n"
        "- config_name: default\n"
        "  data_files:\n"
        "  - split: train\n"
        f"    path: {csv_name}\n"
        "---\n\n"
        f"# {spec['kaggle_title']}\n\n"
        f"{spec['standfirst']}\n\n"
        f"This is the free sample behind the managed data feed at "
        f"[Listingrail pricing]({FEEDS}). The page for this dataset, with a live preview of the "
        f"first rows and the field dictionary, is {HUB}{spec['slug']}/.\n\n"
        "## Dataset at a glance\n\n"
        "| Field | Value |\n|---|---|\n"
        f"| Rows | {rows} |\n"
        f"| Columns | {len(spec['columns'])} |\n"
        f"| Snapshot | {spec['temporal']} |\n"
        f"| Category | {spec['category']} |\n"
        f"| Coverage | {spec['spatial']} |\n"
        f"| License | {LICENSE} (attribution required) |\n\n"
        "## Columns\n\n"
        "| Column | Meaning | Unit |\n|---|---|---|\n"
        + "".join(f"| `{name}` | {meaning} | {unit} |\n" for name, meaning, unit in spec["columns"]) +
        "\n## How it was collected\n\n"
        + "".join(f"- {line}\n" for line in spec["method"])
        + "\n## Use it\n\n"
        + "".join(f"- **{title}.** {body}\n" for title, body in spec["uses"])
        + f"\n## License and attribution\n\n{LICENSE}. Attribute the source as "
        f"\"Listingrail, {spec['kaggle_title']}, {HUB}{spec['slug']}/\" and keep this licence notice "
        f"with any rows you republish. The managed feed with daily or weekly delivery is at {FEEDS}.\n"
    )


def kaggle_metadata(spec: dict, rows: int, stats: dict) -> dict:
    return {
        "title": spec["kaggle_title"],
        "id": f"benthepythondev00/{spec['slug']}",
        "licenses": [{"name": "CC-BY-4.0"}],
        "subtitle": spec["kaggle_subtitle"],
        "description": (
            f"{spec['standfirst']}\n\n"
            f"The sample has {rows} rows and {len(spec['columns'])} columns, captured {spec['temporal']}. "
            f"Live preview, field dictionary and the CSV: {HUB}{spec['slug']}/\n\n"
            f"Managed feed with daily or weekly refresh, history and delivery by webhook, S3, Snowflake "
            f"or CSV: {FEEDS}\n\n"
            f"Columns: {', '.join(name for name, _, _ in spec['columns'])}.\n\n"
            f"License: {LICENSE}. Attribute the source as Listingrail and keep the licence notice with "
            f"any rows you republish."
        ),
        "keywords": spec["tags"][:10],
        "expectedUpdateFrequency": "monthly",
        "userSpecifiedSources": f"Public source feeds, compiled by Listingrail ({HUB}{spec['slug']}/)",
    }


# ---------------------------------------------------------------- pages


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def money(value) -> str:
    if value is None or value == "":
        return ""
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return esc(value)


def preview_table(spec: dict, rows: list[dict]) -> tuple[str, list[dict]]:
    """First 25 rows as a real table: the page's main exhibit, not a mockup."""
    sample = rows[:25]
    date_cols = {"snapshot_date", "posted_date", "updated_date", "published_date", "review_date"}
    names = spec.get("preview") or [name for name, _, _ in spec["columns"]][:7]
    head = "".join(f'<th scope="col">{esc(name.replace("_", " "))}</th>' for name in names)
    body = []
    for row in sample:
        cells = []
        for name in names:
            value = row.get(name)
            if value is None or value == "":
                cells.append('<td class="na"></td>')
            elif name in date_cols:
                cells.append(f'<td class="num">{esc(str(value)[:10])}</td>')
            elif name in ("price", "list_price"):
                cells.append(f'<td class="num">${money(value)}</td>' if value not in (None, "")
                             else '<td class="num na"></td>')
            elif isinstance(value, (int, float)) and name not in ("beds", "zip", "rating", "app_version"):
                cells.append(f'<td class="num">{money(value)}</td>')
            else:
                text = str(value)
                if len(text) > 72:
                    text = text[:69].rstrip() + "..."
                wide = " class=\"wide\"" if name in ("title", "product_title", "location", "review_text", "variant_title") else ""
                cells.append(f"<td{wide}>{esc(text)}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    table = (
        '<div class="exhibit">\n'
        '  <div class="exhibit-bar">\n'
        f'    <p class="exhibit-title">{esc(f"{spec["slug"]}.csv")}</p>\n'
        '    <label class="filter"><span>Filter rows</span>'
        '<input type="search" data-filter aria-label="Filter the preview rows" '
        'placeholder="Try a city, a company or a price" /></label>\n'
        "  </div>\n"
        '  <div class="exhibit-scroll">\n'
        f'    <table class="rows" data-preview><caption class="sr">First 25 rows of the sample</caption>'
        f"<thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>\n"
        "  </div>\n"
        f'  <p class="exhibit-foot">First {len(sample)} of {len(rows)} rows. The full file is below, '
        "unchanged and ungated.</p>\n"
        "</div>"
    )
    return table, sample


def body_stats(spec: dict, stats: dict) -> str:
    slug = spec["slug"]
    if slug == "tech-job-postings":
        return (
            f'<dl class="figures">'
            f'<div><dt>Postings</dt><dd>{stats["rows"]:,}</dd></div>'
            f'<div><dt>Companies</dt><dd>{stats["companies"]}</dd></div>'
            f'<div><dt>Boards</dt><dd>{stats["boards"]}</dd></div>'
            f'<div><dt>Remote in the location string</dt><dd>{stats["remote_share"]}%</dd></div>'
            f'<div><dt>Newest posting</dt><dd>{esc(stats["newest"][:10])}</dd></div>'
            f'<div><dt>Busiest city</dt><dd>{esc(stats["top_locations"][0][0] if stats["top_locations"] else "")}</dd></div>'
            f"</dl>"
        )
    if slug == "dtc-product-prices":
        return (
            f'<dl class="figures">'
            f'<div><dt>Variants</dt><dd>{stats["rows"]:,}</dd></div>'
            f'<div><dt>Stores</dt><dd>{stats["stores"]}</dd></div>'
            f'<div><dt>Marked down</dt><dd>{stats["discount_share"]}%</dd></div>'
            f'<div><dt>Median price</dt><dd>${money(stats["median_price"])}</dd></div>'
            f'<div><dt>Median markdown</dt><dd>{stats["median_discount"]}%</dd></div>'
            f'<div><dt>In stock</dt><dd>{stats["in_stock_share"]}%</dd></div>'
            f"</dl>"
        )
    return (
        f'<dl class="figures">'
        f'<div><dt>Reviews</dt><dd>{stats["rows"]:,}</dd></div>'
        f'<div><dt>Apps</dt><dd>{stats["apps"]}</dd></div>'
        f'<div><dt>Mean rating</dt><dd>{stats["mean_rating"]}</dd></div>'
        f'<div><dt>One or two stars</dt><dd>{stats["low_share"]}%</dd></div>'
        f'<div><dt>Four or five stars</dt><dd>{stats["high_share"]}%</dd></div>'
        f'<div><dt>Newest review</dt><dd>{esc(stats["newest"][:10])}</dd></div>'
        f"</dl>"
    )


def body_breakdown(spec: dict, stats: dict) -> str:
    """A second, differently shaped exhibit per dataset: never the same block twice."""
    slug = spec["slug"]
    if slug == "tech-job-postings":
        peak = max((count for _, count in stats["top_locations"]), default=1)
        rows = "".join(
            f"<tr><th scope=\"row\">{esc(name)}</th><td class=\"num\">{count}</td>"
            f"<td class=\"bar-cell\"><span class=\"bar\" style=\"width:{round(count / peak * 100, 1)}%\"></span></td></tr>"
            for name, count in stats["top_locations"][:8]
        )
        return (
            '<table class="plain"><caption>Postings per city, eight cities with the most openings</caption>'
            '<thead><tr><th scope="col">City</th><th scope="col">Postings</th>'
            '<th scope="col"><span class="sr">Share of the busiest city</span></th></tr></thead>'
            f"<tbody>{rows}</tbody></table>"
        )
    if slug == "dtc-product-prices":
        peak = max((count for _, count in stats["bands"]), default=1)
        rows = "".join(
            f"<tr><th scope=\"row\">{esc(band)}</th><td class=\"num\">{count:,}</td>"
            f"<td class=\"num\">{share(count, stats['rows'])}%</td>"
            f"<td class=\"bar-cell\"><span class=\"bar\" style=\"width:{round(count / peak * 100, 1)}%\"></span></td></tr>"
            for band, count in stats["bands"]
        )
        return (
            '<table class="plain"><caption>Variants by price band, in store currency</caption>'
            '<thead><tr><th scope="col">Price band</th><th scope="col">Variants</th>'
            '<th scope="col">Share</th><th scope="col"><span class="sr">Relative count</span></th></tr></thead>'
            f"<tbody>{rows}</tbody></table>"
        )
    bars = []
    top = max((mean for _, _, mean in stats["per_app"]), default=5)
    for name, count, mean in stats["per_app"]:
        width = round(mean / 5 * 100, 1)
        bars.append(
            f'<tr><th scope="row">{esc(name)}</th><td class="num">{count}</td>'
            f'<td class="num">{mean}</td>'
            f'<td class="bar-cell"><span class="bar" style="width:{width}%"></span></td></tr>'
        )
    return (
        '<table class="plain"><caption>Mean rating per app in this sample</caption>'
        '<thead><tr><th scope="col">App</th><th scope="col">Reviews</th><th scope="col">Mean</th>'
        '<th scope="col"><span class="sr">Mean rating bar</span></th></tr></thead>'
        f"<tbody>{''.join(bars)}</tbody></table>"
    )


def published_links(slug: str) -> dict:
    path = DATA / "snapshots" / "published.json"
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text()).get(slug, {}) or {}
    except json.JSONDecodeError:
        return {}


def render_page(spec: dict, rows: list[dict], stats: dict) -> str:
    slug = spec["slug"]
    url = f"{HUB}{slug}/"
    csv_name = f"{spec['slug']}.csv"
    csv_path = DATASETS_DIR / slug / csv_name
    csv_kb = round(csv_path.stat().st_size / 1024) if csv_path.exists() else 0
    table, _ = preview_table(spec, rows)
    live = published_links(slug)

    where = ""
    if live.get("hf") or live.get("kaggle"):
        parts = []
        if live.get("hf"):
            parts.append(f'<a href="{esc(live["hf"])}" rel="noopener">Hugging Face Datasets</a>')
        if live.get("kaggle"):
            parts.append(f'<a href="{esc(live["kaggle"])}" rel="noopener">Kaggle</a>')
        where = (
            '<p class="where">Also published as a dataset card on '
            + " and ".join(parts)
            + ", with the same rows and the same license.</p>"
        )

    fields = "".join(
        f'<tr><th scope="row"><code>{esc(name)}</code></th><td>{esc(meaning)}</td>'
        f'<td class="unit">{esc(unit)}</td></tr>'
        for name, meaning, unit in spec["columns"]
    )
    uses = "".join(
        f'<li><strong>{esc(title)}</strong> {esc(body)}</li>' for title, body in spec["uses"]
    )
    method = "".join(f"<li>{esc(line)}</li>" for line in spec["method"])
    faq_blocks = "".join(
        f'<div class="qa"><h3>{esc(question)}</h3><p>{esc(answer)}</p></div>'
        for question, answer in spec["faq"]
    )

    dataset_ld = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": spec["kaggle_title"],
        "description": spec["standfirst"],
        "url": url,
        "identifier": url,
        "license": LICENSE_URL,
        "isAccessibleForFree": True,
        "dateModified": spec["temporal"],
        "datePublished": spec["temporal"],
        "temporalCoverage": spec["temporal"],
        "spatialCoverage": {"@type": "Place", "name": spec["spatial"]},
        "size": f"{len(rows)} rows",
        "keywords": spec["tags"],
        "variableMeasured": [meaning for _, meaning, _ in spec["columns"]],
        "creator": {"@type": "Organization", "name": "Listingrail", "url": "https://listingrail.com/"},
        "publisher": {"@type": "Organization", "name": "Listingrail", "url": "https://listingrail.com/"},
        "distribution": {
            "@type": "DataDownload",
            "encodingFormat": "text/csv",
            "contentUrl": f"{SITE}/datasets/{slug}/{csv_name}",
            "contentSize": f"{csv_kb} KB",
        },
        "citation": "Listingrail, " + spec["kaggle_title"] + ", " + url,
    }
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {"@type": "Answer", "text": answer},
            }
            for question, answer in spec["faq"]
        ],
    }
    breadcrumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Snapshots", "item": HUB},
            {"@type": "ListItem", "position": 2, "name": spec["kaggle_title"], "item": url},
        ],
    }
    ld = "\n".join(
        f'<script type="application/ld+json">{json.dumps(block, ensure_ascii=False)}</script>'
        for block in (dataset_ld, faq_ld, breadcrumb_ld)
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(spec["title"])}</title>
<meta name="description" content="{esc(spec["description"])}" />
<meta name="robots" content="index,follow" />
<link rel="canonical" href="{url}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="{esc(spec["title"])}" />
<meta property="og:description" content="{esc(spec["description"])}" />
<meta property="og:url" content="{url}" />
<meta property="article:modified_time" content="{spec["temporal"]}" />
<meta name="color-scheme" content="light dark" />
<link rel="stylesheet" href="/snapshots/style.css" />
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM}');</script>
<script>(function(){{try{{var p=new URLSearchParams(window.location.search);var ks=['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];var st=JSON.parse(localStorage.getItem('snapshot_attrib')||'{{}}');var ch=false;ks.forEach(function(k){{var v=p.get(k);if(v){{st[k]=v;ch=true;}}}});if(ch){{st.captured_at=new Date().toISOString();localStorage.setItem('snapshot_attrib',JSON.stringify(st));}}window.__SNAPSHOT_ATTRIB__=st;if(Object.keys(st).length){{document.addEventListener('DOMContentLoaded',function(){{document.querySelectorAll('a[href*="listingrail.com"]').forEach(function(a){{try{{var u=new URL(a.href);ks.forEach(function(k){{if(st[k]&&!u.searchParams.has(k))u.searchParams.set(k,st[k]);}});a.href=u.toString();}}catch(e){{}}}});}});}}}}catch(e){{}}}})();</script>
{ld}
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<a class="skip" href="#main">Skip to content</a>
<header class="mast">
  <div class="wrap mast-row">
    <a class="brand" href="/snapshots/">Data Snapshots</a>
    <nav aria-label="Breadcrumb" class="crumbs">
      <a href="/snapshots/">All samples</a><span aria-hidden="true">/</span><span aria-current="page">{esc(spec["category"])}</span>
    </nav>
    <span class="mast-note">{esc(spec["temporal"])}</span>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <h1>{esc(spec["h1"])}</h1>
    <p class="standfirst">{esc(spec["standfirst"])}</p>
    <p class="actions">
      <a class="btn" href="/datasets/{slug}/{csv_name}" download="{csv_name}">Download the CSV, {csv_kb} KB</a>
      <a class="btn-quiet" href="{FEEDS}?utm_source=snapshots&amp;utm_medium=page&amp;utm_campaign={slug}">Managed feed, $199 to $999 a month</a>
    </p>
    <p class="meta">{len(rows):,} rows &middot; {len(spec["columns"])} columns &middot; {LICENSE} &middot; captured {esc(spec["temporal"])} &middot; no login, no email</p>
{body_stats(spec, stats)}

{table}

<section aria-labelledby="fields-h">
  <h2 id="fields-h">What every row carries</h2>
  <p class="lede">The columns are the ones the source publishes. Nothing is renamed to look tidier, and a field the source leaves empty stays empty here.</p>
  <div class="scroll">
    <table class="dictionary"><thead><tr><th scope="col">Column</th><th scope="col">Meaning</th><th scope="col">Unit</th></tr></thead>
      <tbody>{fields}</tbody></table>
  </div>
</section>

<section aria-labelledby="use-h">
  <h2 id="use-h">What people do with it</h2>
  <ul class="uses">{uses}</ul>
{body_breakdown(spec, stats)}
</section>

<section aria-labelledby="feed-h">
  <h2 id="feed-h">Free sample and the managed feed</h2>
  <p class="lede">The sample is the file above, now and forever free. The feed is the same rows on a schedule, with the fields the source only gives away in volume.</p>
  <div class="scroll">
    <table class="compare">
      <thead><tr><th scope="col">&nbsp;</th><th scope="col">This free sample</th><th scope="col">Managed feed</th></tr></thead>
      <tbody>
        <tr><th scope="row">Rows</th><td>{len(rows):,}, one snapshot</td><td>Every row in the markets or board list you choose</td></tr>
        <tr><th scope="row">Refresh</th><td>One file, as captured</td><td>Daily or weekly, on a schedule</td></tr>
        <tr><th scope="row">History</th><td>None</td><td>Kept, so change over time is visible</td></tr>
        <tr><th scope="row">Delivery</th><td>CSV download</td><td>Webhook, S3, Snowflake or CSV</td></tr>
        <tr><th scope="row">Fields</th><td>The columns listed above</td><td>The full source fields, mapped to your schema</td></tr>
        <tr><th scope="row">Price</th><td>Free</td><td>$199, $499 or $999 a month, two months free on annual</td></tr>
      </tbody>
    </table>
  </div>
  <p class="where"><a href="{FEEDS}?utm_source=snapshots&amp;utm_medium=page&amp;utm_campaign={slug}&amp;utm_content=compare">See what each managed tier includes</a>. Nothing in the free sample is held back to force an upgrade: it is a smaller slice of the same collection, not a teaser with columns removed.</p>
{where}
</section>

<section aria-labelledby="method-h">
  <h2 id="method-h">How this was collected, and what it is not</h2>
  <ul class="method">{method}</ul>
</section>

<section aria-labelledby="faq-h">
  <h2 id="faq-h">Questions people ask</h2>
  {faq_blocks}
</section>

<section class="close" aria-labelledby="close-h">
  <h2 id="close-h">Take the file</h2>
  <p>Download it, open it in a notebook, and check whether the shape fits your project before you pay anyone for anything.</p>
  <p class="actions">
    <a class="btn" href="/datasets/{slug}/{csv_name}" download="{csv_name}">Download {len(rows):,} rows as CSV</a>
    <a class="btn-quiet" href="/snapshots/">The other samples</a>
  </p>
  <h3>Load it in one line</h3>
  <pre><code>import pandas as pd
df = pd.read_csv("{SITE}/datasets/{slug}/{csv_name}")
print(df.shape, df.columns.tolist())</code></pre>
  <p class="where">No package, no key, no client library: the file is a plain UTF-8 CSV with a header row. From a shell, <code>curl -O {SITE}/datasets/{slug}/{csv_name}</code>.</p>
</section>
  </div>
</main>
<footer class="foot">
  <div class="wrap">
    <p class="foot-mark">Listingrail</p>
    <p>This sample is published by <a href="https://listingrail.com/">Listingrail</a> under {LICENSE}. Attribute it as
    &ldquo;Listingrail, {esc(spec["kaggle_title"])}&rdquo; and keep the licence notice with the rows you republish.</p>
    <p class="foot-links">
      <a href="/snapshots/">All samples</a>
      <a href="/feeds/">Managed data feeds</a>
      <a href="https://listingrail.com/docs/">API docs</a>
      <a href="/llms.txt">llms.txt</a>
    </p>
  </div>
</footer>
<script>
(function(){{
  var input=document.querySelector('[data-filter]');
  var table=document.querySelector('[data-preview]');
  if(input&&table){{
    var rows=[].slice.call(table.tBodies[0].rows);
    input.addEventListener('input',function(){{
      var q=input.value.trim().toLowerCase();
      rows.forEach(function(row){{row.hidden=q&&row.textContent.toLowerCase().indexOf(q)===-1;}});
    }});
  }}
}})();
</script>
</body>
</html>
"""


def render_hub(specs: list[dict], data: dict[str, tuple[list[dict], dict]]) -> str:
    url = HUB
    cards = []
    for spec in specs:
        rows, stats = data[spec["slug"]]
        cards.append(
            f'<li class="card"><h2><a href="/snapshots/{spec["slug"]}/">{esc(spec["category"])}</a></h2>'
            f'<p class="card-line">{esc(spec["h1"])}</p>'
            f'<p class="card-meta">{len(rows):,} rows &middot; {len(spec["columns"])} columns &middot; '
            f'{LICENSE} &middot; <a href="/datasets/{spec["slug"]}/{spec["slug"]}.csv">CSV</a></p>'
            f'<p>{esc(spec["standfirst"])}</p></li>'
        )
    # Real estate is the existing 50-metro panel, not a republished one, so it gets its own card.
    cards.append(
        '<li class="card"><h2><a href="/rent-drops/">Real estate</a></h2>'
        '<p class="card-line">Apartment concessions and net-effective rents in 50 US metros</p>'
        '<p class="card-meta">100 rows &middot; 32 columns &middot; CC-BY-4.0 &middot; '
        '<a href="/datasets/rent-drops/rent-drops-monthly.csv">CSV</a></p>'
        '<p>A monthly panel of one row per metro: how many advertised a move-in special, the median '
        'weeks free, and Studio to 3BR asking and net-effective rents. The weekly source, a calculator '
        'and 25-row samples per metro live at <a href="/rent-drops/">Rent Drops</a>.</p></li>'
    )
    total = sum(len(data[spec["slug"]][0]) for spec in specs) + 100
    total_cols = sum(len(spec["columns"]) for spec in specs) + 32
    collection_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Free B2B data samples",
        "description": (
            f"Four free CSV samples of production B2B data: {total:,} rows across US rental market "
            "benchmarks, tech job postings, direct-to-consumer prices and SaaS app reviews."
        ),
        "url": url,
        "isAccessibleForFree": True,
        "publisher": {"@type": "Organization", "name": "Listingrail", "url": "https://listingrail.com/"},
        "hasPart": [
            {
                "@type": "Dataset",
                "name": spec["kaggle_title"],
                "url": f"{HUB}{spec['slug']}/",
                "license": LICENSE_URL,
                "isAccessibleForFree": True,
            }
            for spec in specs
        ] + [
            {
                "@type": "Dataset",
                "name": "US Apartment Concessions and Net-Effective Rents",
                "url": SITE + "/rent-drops/",
                "license": LICENSE_URL,
                "isAccessibleForFree": True,
            }
        ],
    }
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Snapshots", "item": HUB}],
    }
    ld = "\n".join(
        f'<script type="application/ld+json">{json.dumps(block, ensure_ascii=False)}</script>'
        for block in (collection_ld, breadcrumb)
    )
    n_files = len(specs) + 1
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Free B2B data samples: {total:,} real rows in four categories</title>
<meta name="description" content="Four free CSV samples of production B2B data: {total:,} rows of US rental market benchmarks, tech job postings, direct-to-consumer prices and SaaS app reviews. No login, no email, CC-BY-4.0." />
<meta name="robots" content="index,follow" />
<link rel="canonical" href="{url}" />
<meta property="og:type" content="website" />
<meta property="og:title" content="Free B2B data samples: {total:,} real rows in four categories" />
<meta property="og:description" content="{total:,} real rows you can download without a form: rental market benchmarks, job postings, DTC prices and SaaS reviews." />
<meta property="og:url" content="{url}" />
<meta name="color-scheme" content="light dark" />
<link rel="stylesheet" href="/snapshots/style.css" />
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM}');</script>
<script>(function(){{try{{var p=new URLSearchParams(window.location.search);var ks=['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];var st=JSON.parse(localStorage.getItem('snapshot_attrib')||'{{}}');var ch=false;ks.forEach(function(k){{var v=p.get(k);if(v){{st[k]=v;ch=true;}}}});if(ch){{st.captured_at=new Date().toISOString();localStorage.setItem('snapshot_attrib',JSON.stringify(st));}}window.__SNAPSHOT_ATTRIB__=st;if(Object.keys(st).length){{document.addEventListener('DOMContentLoaded',function(){{document.querySelectorAll('a[href*="listingrail.com"]').forEach(function(a){{try{{var u=new URL(a.href);ks.forEach(function(k){{if(st[k]&&!u.searchParams.has(k))u.searchParams.set(k,st[k]);}});a.href=u.toString();}}catch(e){{}}}});}});}}}}catch(e){{}}}})();</script>
{ld}
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<a class="skip" href="#main">Skip to content</a>
<header class="mast">
  <div class="wrap mast-row">
    <a class="brand" href="/snapshots/">Data Snapshots</a>
    <nav aria-label="Breadcrumb" class="crumbs"><span aria-current="page">All samples</span></nav>
    <span class="mast-note">Updated monthly</span>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <h1>Four free samples of production B2B data</h1>
    <p class="standfirst">{total:,} rows across US rental market benchmarks, tech job postings, direct-to-consumer prices and SaaS app reviews. Each file is a real slice of a collection we run every day, published under {LICENSE} with no form, no login and no email step.</p>
    <p class="actions">
      <a class="btn" href="#samples">Pick a category</a>
      <a class="btn-quiet" href="{FEEDS}?utm_source=snapshots&amp;utm_medium=hub&amp;utm_campaign=index">Managed feeds, $199 to $999 a month</a>
    </p>
    <p class="meta">{total:,} rows &middot; {n_files} files &middot; {total_cols} columns &middot; {LICENSE} &middot; CSV, UTF-8</p>
    <h2 id="samples">The four samples</h2>
    <ul class="cards">{''.join(cards)}</ul>

    <section aria-labelledby="why-h">
      <h2 id="why-h">Why these files are free</h2>
      <p class="lede">Because a data buyer should be able to open the rows before talking to anyone. Each sample is generated by the same collector that runs the paid feed, then cut down to a size that is honest about what the data is. The paid feed exists for the parts a sample cannot carry: every row instead of a slice, a schedule instead of one file, history instead of a snapshot, and delivery into your warehouse instead of a download.</p>
      <p class="where">If you want the shape of the feed rather than a sample, the <a href="/feeds/?utm_source=snapshots&amp;utm_medium=hub&amp;utm_campaign=index&amp;utm_content=feeds">managed feeds page</a> lists the sources, delivery options and prices.</p>
    </section>

    <section aria-labelledby="how-h">
      <h2 id="how-h">How to cite a sample</h2>
      <p class="lede">Cite the dataset page, not this hub, so a reader can find the fields and the limits. For example: &ldquo;Listingrail, Tech Job Postings from Public ATS Boards, {HUB}tech-job-postings/&rdquo;.</p>
      <p class="where">Machine-readable index for assistants: <a href="/llms.txt">/llms.txt</a>. Every sample page carries Dataset, BreadcrumbList and FAQPage JSON-LD.</p>
    </section>
  </div>
</main>
<footer class="foot">
  <div class="wrap">
    <p class="foot-mark">Listingrail</p>
    <p>The samples are published by <a href="https://listingrail.com/">Listingrail</a> under {LICENSE}. The managed feeds they come from run daily and start at $199 a month.</p>
    <p class="foot-links">
      <a href="/feeds/">Managed data feeds</a>
      <a href="https://listingrail.com/docs/">API docs</a>
      <a href="/llms.txt">llms.txt</a>
    </p>
  </div>
</footer>
</body>
</html>
"""


STYLE = """
/* /snapshots/ — a specimen sheet: the rows are the design, on warm paper, one vermilion mark. */
@font-face { font-family: "Newsreader"; src: url("/rent-drops/fonts/newsreader-latin-opsz-normal.woff2") format("woff2"); font-weight: 200 800; font-display: swap; }
@font-face { font-family: "Plex Sans"; src: url("/rent-drops/fonts/ibm-plex-sans-latin-400-normal.woff2") format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Plex Sans"; src: url("/rent-drops/fonts/ibm-plex-sans-latin-600-normal.woff2") format("woff2"); font-weight: 600; font-display: swap; }

:root {
  --paper: #f7f5f0;
  --paper-2: #efece4;
  --ink: #1b1d22;
  --ink-2: #4a4d55;
  --ink-3: #686b73;
  --rule: #d9d4c8;
  --mark: #b5381c;
  --on-mark: #ffffff;
  --link: #1f4a7a;
  --focus: #1f4a7a;
  --serif: "Newsreader", "Iowan Old Style", Georgia, serif;
  --sans: "Plex Sans", "Helvetica Neue", Arial, sans-serif;
  --maxw: 1120px;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) {
  :root {
    --paper: #15171b;
    --paper-2: #1d2026;
    --ink: #ebe8e1;
    --ink-2: #bdbab3;
    --ink-3: #a19e98;
    --rule: #33363d;
    --mark: #f08a6c;
    --on-mark: #15171b;
    --link: #9cc0ea;
    --focus: #9cc0ea;
    color-scheme: dark;
  }
}
*, *::before, *::after { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 400 16px/1.55 var(--sans); font-variant-numeric: tabular-nums; -webkit-font-smoothing: antialiased; }
::selection { background: var(--mark); color: var(--on-mark); }
a { color: var(--link); text-underline-offset: 3px; }
a:hover { text-decoration-thickness: 2px; }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }
.wrap { max-width: var(--maxw); margin: 0 auto; padding: 0 24px; }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
.skip { position: absolute; left: -999px; top: 8px; background: var(--ink); color: var(--paper); padding: 8px 12px; }
.skip:focus { left: 8px; z-index: 10; }

/* masthead */
.mast { padding: 14px 0 12px; }
.mast-row { display: flex; align-items: baseline; gap: 18px; flex-wrap: wrap; }
.brand { font: 600 19px/1 var(--serif); letter-spacing: -.01em; color: var(--ink); text-decoration: none; }
.crumbs { font-size: 14px; color: var(--ink-3); display: flex; gap: 8px; }
.crumbs a { color: var(--ink-2); }
.mast-note { margin-left: auto; font-size: 14px; color: var(--ink-3); }

/* opening */
h1 { font: 400 clamp(2.1rem, 4.6vw, 3.5rem)/1.04 var(--serif); letter-spacing: -.02em; margin: 40px 0 0; max-width: 22ch; }
.standfirst { font-size: 19px; line-height: 1.5; color: var(--ink-2); max-width: 62ch; margin: 20px 0 0; }
.actions { display: flex; flex-wrap: wrap; align-items: center; gap: 20px; margin: 26px 0 0; }
.btn { display: inline-block; background: var(--mark); color: var(--on-mark); text-decoration: none; padding: 13px 20px; font-weight: 600; font-size: 16px; border-radius: 2px; }
.btn:hover { background: var(--ink); color: var(--paper); }
.btn-quiet { color: var(--ink); font-weight: 600; text-decoration: none; border-bottom: 2px solid var(--mark); padding-bottom: 2px; }
.btn-quiet:hover { color: var(--mark); }
.meta { font-size: 14px; color: var(--ink-3); margin: 18px 0 0; }

/* figures */
.figures { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 24px 32px; margin: 44px 0 0; padding: 22px 0 0; border-top: 2px solid var(--ink); }
.figures dt { font-size: 13px; color: var(--ink-3); }
.figures dd { margin: 4px 0 0; font: 400 26px/1.1 var(--serif); white-space: nowrap; }
.figures div + div { border-left: 1px solid var(--rule); padding-left: 20px; }

/* the exhibit: the real rows, full bleed inside the grid */
.exhibit { margin: 52px 0 0; background: var(--paper-2); }
.exhibit-bar { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; padding: 12px 16px; }
.exhibit-title { margin: 0; font-size: 14px; color: var(--ink-2); }
.filter { margin-left: auto; display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--ink-3); min-width: 0; }
.filter input { font: inherit; font-size: 14px; padding: 7px 10px; border: 1px solid var(--rule); border-radius: 2px; background: var(--paper); color: var(--ink); width: 240px; max-width: 48vw; }
.exhibit-scroll { overflow-x: auto; }
table.rows { width: 100%; border-collapse: collapse; font-size: 14px; }
table.rows th, table.rows td { text-align: left; padding: 8px 12px; white-space: nowrap; border-bottom: 1px solid var(--rule); }
table.rows thead th { font-weight: 600; color: var(--ink-2); font-size: 13px; border-bottom: 1px solid var(--ink); }
table.rows tbody tr:hover { background: var(--paper); }
table.rows .num { text-align: right; font-variant-numeric: tabular-nums; }
table.rows .na { background: var(--paper-2); }
table.rows td.wide { max-width: 300px; overflow: hidden; text-overflow: ellipsis; }
.exhibit-foot { margin: 0; padding: 10px 16px 14px; font-size: 13px; color: var(--ink-3); }
[hidden] { display: none !important; }

/* sections */
section { margin: 64px 0 0; }
h2 { font: 400 clamp(1.5rem, 2.6vw, 2rem)/1.15 var(--serif); letter-spacing: -.01em; margin: 0; max-width: 26ch; }
.meta + h2, .figures + h2 { margin-top: 60px; }
.lede { font-size: 17px; color: var(--ink-2); max-width: 66ch; margin: 14px 0 22px; }
.scroll { overflow-x: auto; }
table.dictionary, table.compare, table.plain { width: 100%; border-collapse: collapse; font-size: 15px; }
table.dictionary th, table.dictionary td, table.compare th, table.compare td, table.plain th, table.plain td { text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--rule); vertical-align: top; }
table.dictionary thead th, table.compare thead th, table.plain thead th { font-size: 13px; color: var(--ink-2); border-bottom: 1px solid var(--ink); font-weight: 600; }
table.dictionary code { font: 400 14px var(--sans); }
table.dictionary .unit { color: var(--ink-3); font-size: 14px; white-space: nowrap; }
table.compare thead th:nth-child(3) { color: var(--mark); }
table.compare td.num { font-variant-numeric: tabular-nums; }
table.plain caption { text-align: left; font-size: 14px; color: var(--ink-3); padding-bottom: 8px; }
table.plain .num { text-align: right; }
.bar-cell { width: 120px; }
.bar { display: block; height: 8px; background: var(--mark); }
.uses { margin: 0; padding: 0; list-style: none; max-width: 70ch; }
.uses li { padding: 14px 0; border-bottom: 1px solid var(--rule); }
.uses li strong { display: block; font: 600 17px/1.3 var(--sans); margin-bottom: 4px; }
.method { margin: 16px 0 0; padding-left: 20px; max-width: 74ch; color: var(--ink-2); }
.method li { margin: 10px 0; }
.prose-wide p { max-width: 70ch; font-size: 17px; color: var(--ink-2); }
.qa { padding: 16px 0; border-bottom: 1px solid var(--rule); max-width: 74ch; }
.qa h3 { font: 600 17px/1.35 var(--sans); margin: 0 0 6px; }
.qa p { margin: 0; color: var(--ink-2); }
.where { font-size: 15px; color: var(--ink-3); max-width: 70ch; margin: 18px 0 0; }
.close { padding: 32px 0 8px; border-top: 2px solid var(--ink); }
.close h3 { font: 600 15px/1.4 var(--sans); margin: 26px 0 8px; }
pre { margin: 0 0 10px; background: var(--paper-2); padding: 14px 16px; overflow-x: auto; font: 400 14px/1.5 ui-monospace, Menlo, monospace; white-space: pre-wrap; overflow-wrap: anywhere; }
.close code, .where code { font-family: ui-monospace, Menlo, monospace; font-size: 13.5px; overflow-wrap: anywhere; }
.close p { max-width: 62ch; color: var(--ink-2); }

/* hub cards */
.cards { list-style: none; margin: 24px 0 0; padding: 0; display: grid; gap: 0; }
.card { padding: 30px 0 0; }
.card + .card { padding-top: 40px; }
.card h2 { font-size: 1.35rem; }
.card h2 a { color: var(--ink); text-decoration: none; }
.card h2 a:hover { color: var(--mark); }
.card-line { font: 400 17px/1.35 var(--serif); color: var(--ink-2); margin: 6px 0 0; }
.card-meta { font-size: 13px; color: var(--ink-3); margin: 6px 0 10px; }
.card p:last-child { max-width: 68ch; color: var(--ink-2); margin: 0; }

.foot { margin: 80px 0 0; padding: 32px 0 56px; background: var(--paper-2); }
.foot-mark { font: 600 24px/1 var(--serif); margin: 0 0 12px; }
.foot p { max-width: 66ch; color: var(--ink-2); font-size: 15px; }
.foot-links { display: flex; gap: 20px; flex-wrap: wrap; margin-top: 18px; }

@media (max-width: 640px) {
  .wrap { padding: 0 18px; }
  h1 { margin-top: 26px; max-width: none; }
  .standfirst { font-size: 17px; }
  .figures { grid-template-columns: 1fr 1fr; gap: 18px; }
  .figures div + div { border-left: 0; padding-left: 0; }
  .figures dd { font-size: 21px; }
  .filter { margin-left: 0; width: 100%; }
  .filter input { min-width: 0; width: 100%; }
  table.rows, table.dictionary, table.compare, table.plain { font-size: 14px; }
  table.rows thead th:nth-child(n+4), table.rows tbody td:nth-child(n+4) { display: none; }
  table.rows { table-layout: fixed; }
  table.rows th, table.rows td { overflow: hidden; text-overflow: ellipsis; padding: 8px 8px; }
  table.dictionary .unit { white-space: normal; }
  .exhibit { margin-left: 0; margin-right: 0; }
  section { margin-top: 48px; }
  .actions .btn, .actions .btn-quiet { display: block; width: 100%; text-align: center; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
"""


# ---------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="validate and report; write nothing")
    ap.add_argument("--only", help="build one dataset by slug")
    args = ap.parse_args(argv)

    specs = [spec for spec in dataset_specs() if not args.only or spec["slug"] == args.only]
    if not specs:
        raise SystemExit(f"no dataset with slug {args.only}")

    loaded: dict[str, tuple[list[dict], dict]] = {}
    problems: list[str] = []
    for spec in specs:
        rows = spec["loader"]()
        if not rows:
            problems.append(f"{spec['slug']}: no rows")
            continue
        rows = interleave(rows, spec["group_by"])
        stats = spec["stat"](rows)
        facts = facts_for(spec, rows, stats)
        spec.update({key: fill(spec[key], facts) for key in COPY_KEYS})
        spec["method"] = [fill(line, facts) for line in spec["method"]]
        spec["faq"] = [(fill(q, facts), fill(a, facts)) for q, a in spec["faq"]]
        names = [name for name, _, _ in spec["columns"]]
        missing = sorted({k for row in rows[:40] for k in row} - set(names))
        blank = [name for name in names if all(row.get(name) in (None, "") for row in rows)]
        if missing:
            problems.append(f"{spec['slug']}: columns not declared: {', '.join(missing)}")
        if not 200 <= len(rows) <= 5000:
            problems.append(f"{spec['slug']}: {len(rows)} rows is outside the sample range")
        loaded[spec["slug"]] = (rows, stats)
        print(
            f"{spec['slug']}: {len(rows)} rows, {len(names)} columns, "
            f"empty columns: {', '.join(blank) if blank else 'none'}"
        )

    if problems:
        for line in problems:
            print("FAIL " + line, file=sys.stderr)
        return 1
    if args.dry_run:
        print("dry run: nothing written")
        return 0

    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    (SNAPSHOTS_DIR / "style.css").write_text(STYLE)

    for spec in specs:
        rows, stats = loaded[spec["slug"]]
        slug = spec["slug"]
        package = DATASETS_DIR / slug
        csv_name = f"{slug}.csv"
        written = write_csv(package / csv_name, spec["columns"], rows)
        (package / "README.md").write_text(hf_card(spec, written, stats))
        (package / "dataset-metadata.json").write_text(
            json.dumps(kaggle_metadata(spec, written, stats), indent=2, ensure_ascii=False) + "\n"
        )
        page = SNAPSHOTS_DIR / slug / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(render_page(spec, rows, stats))
        print(f"wrote datasets/{slug}/ and snapshots/{slug}/index.html ({written} rows)")

    hub = SNAPSHOTS_DIR / "index.html"
    hub.write_text(render_hub([spec for spec in dataset_specs()], loaded))
    print("wrote snapshots/index.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
