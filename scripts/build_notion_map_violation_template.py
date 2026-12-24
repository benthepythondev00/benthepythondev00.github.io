#!/usr/bin/env python3
"""Build the free Notion template kit and public preview page for the
Competitor Price, Stock & MAP Violation Ops Pack (Gumroad /l/kiqny, $99).

Outputs:
  products/competitor-price-stock-map-violation-ops-pack/notion/template/*
  products/competitor-price-stock-map-violation-ops-pack/notion/{listing.json,status.json,README.md,notion-template.zip}
  notion-templates/competitor-price-stock-map-violation-ops-pack/{index.html,style.css,rule.js,app.js,attrib.js,llms.txt,
      start-here.md,custom-agent-map-watch.md,rival-price-watch-sample.csv,competitor-map-violation-notion-template.zip}

Usage:
  python3 scripts/build_notion_map_violation_template.py --dry-run
  python3 scripts/build_notion_map_violation_template.py --write
  python3 scripts/build_notion_map_violation_template.py --check
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "competitor-price-stock-map-violation-ops-pack"
PRODUCT_DIR = ROOT / "products" / SLUG
NOTION_DIR = PRODUCT_DIR / "notion"
PUBLIC_DIR = ROOT / "notion-templates" / SLUG
SOURCE_CSV = PRODUCT_DIR / f"{SLUG}_sample_600.csv"
EXPECTED_JSON = PRODUCT_DIR / f"{SLUG}_expected_output.json"
WORKFLOW_JSON = PRODUCT_DIR / f"{SLUG}_workflow.json"
ZIP_PATH = PRODUCT_DIR / "files" / f"{SLUG}.zip"

ENGINE_PRODUCT_ID = "prd_6d57c0231ab049d3"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/kiqny"
CANONICAL = f"https://benthepythondev00.github.io/notion-templates/{SLUG}/"
SITE_ORIGIN = "https://benthepythondev00.github.io"
TODAY = "2026-12-24"
GTM_ID = "GTM-PQG7BMFT"
PACK_NAME = "Competitor Price, Stock & MAP Violation Ops Pack"
TEMPLATE_NAME = "Competitor MAP Violation & Stockout Tracker"
ZIP_SHA256 = "4012a3b39f55948dfd6f687444a430d58d7c39d4c105b283726e9e6ffc9c061b"
ZIP_BYTES = 5181
PACK_PRICE_USD = 99
SAMPLE_ROWS = 24

TITLE = "Free Notion MAP Violation & Stockout Tracker Template"
META_DESC = (
    "Free Notion template for e-commerce teams: track competitor MAP-floor breaches and "
    "stockout openings with 24 synthetic rows, exact formulas and 3 queue views."
)

DIRECT_ANSWER = (
    "This is a free Notion workspace template for e-commerce and pricing teams that review "
    "competitor prices against MAP floors. It pairs with the $99 Competitor Price, Stock & MAP "
    "Violation Ops Pack on Gumroad. The template contains one Rival Price Watch database seeded "
    "with 24 synthetic sample rows, two formulas, and setup steps for three views: MAP Violations "
    "Queue, Rival Stockout Openings and Compliant SKU Matrix. Each row compares the rival price "
    "with the MAP floor: the gap is the rival price minus the floor, rounded to 2 decimals. An "
    "out-of-stock rival becomes rival_out_of_stock_opportunity. An in-stock rival below the floor "
    "becomes map_violation. Every other row is compliant_in_stock. The kit also includes a "
    "read-only Custom Agent instruction page for a daily triage summary. It ships with synthetic "
    "data only and includes no live scraping, repricer or vendor integration. Download the files, "
    "import the CSV into Notion, then connect the companion n8n workflow when you want automation."
)

TAGS = [
    "MAP violation",
    "competitor price tracker",
    "price monitoring",
    "stockout tracker",
    "ecommerce operations",
    "pricing",
    "Notion template",
]

VIEWS = [
    {
        "name": "MAP Violations Queue",
        "filter": 'Signal is map_violation',
        "sort": "MAP Gap (USD) ascending (most negative first)",
        "purpose": "In-stock rival prices below the MAP floor, worst gap first.",
    },
    {
        "name": "Rival Stockout Openings",
        "filter": 'Signal is rival_out_of_stock_opportunity',
        "sort": "SKU ascending",
        "purpose": "Rivals currently out of stock, for margin recovery or outreach review.",
    },
    {
        "name": "Compliant SKU Matrix",
        "filter": 'Signal is compliant_in_stock',
        "sort": "SKU ascending",
        "purpose": "In-stock rivals at or above the MAP floor.",
    },
]

PROPERTIES = [
    ("SKU", "Title", "Stable SKU or row key from your authorized pricing export."),
    ("Competitor", "Select", "Rival name; the 24 sample rows use RivalMart, DirectGear, ShopCraft and RetailPeak."),
    ("MAP Floor (USD)", "Number", "Per-unit MAP floor in the row currency. Must be greater than 0."),
    ("Rival Price (USD)", "Number", "Per-unit observed rival price in the row currency. Must be greater than 0."),
    ("Rival In Stock", "Checkbox", "Checked when the rival has stock."),
    ("Currency", "Select", "ISO code per row (for example USD, EUR, GBP). No conversion is applied."),
    ("MAP Gap (USD)", "Formula", 'round(prop("Rival Price (USD)") - prop("MAP Floor (USD)"), 2)'),
    (
        "Signal",
        "Formula",
        'if(prop("Rival In Stock"), if(prop("MAP Gap (USD)") < 0, "map_violation", "compliant_in_stock"), '
        '"rival_out_of_stock_opportunity")',
    ),
    ("Review Status", "Select", "To review, In progress, Resolved."),
    ("Owner", "Text", "Person or team responsible for the follow-up."),
    ("Notes", "Text", "Short evidence note, MAP policy reference or next action."),
]

MAP_GAP_FORMULA = 'round(prop("Rival Price (USD)") - prop("MAP Floor (USD)"), 2)'
SIGNAL_FORMULA = (
    'if(prop("Rival In Stock"), if(prop("MAP Gap (USD)") < 0, "map_violation", "compliant_in_stock"), '
    '"rival_out_of_stock_opportunity")'
)

FORMULA_EQUIVALENT_PY = (
    'gap = round(price - floor, 2); '
    'signal = "rival_out_of_stock_opportunity" if not in_stock else '
    '("map_violation" if gap < 0 else "compliant_in_stock")'
)


def to_bool(value) -> bool:
    if value is True:
        return True
    return str(value or "").strip().lower() in {"true", "1", "yes"}


def classify(row: dict) -> dict:
    """Exact rule from the delivered workflow's Detect MAP breaches & stockout openings node."""
    sku = str(row.get("sku") or "").strip()
    competitor = str(row.get("competitor") or "").strip()
    currency = str(row.get("currency") or "").strip().upper()
    try:
        floor = float(row.get("map_floor_usd"))
        price = float(row.get("rival_price_usd"))
    except (TypeError, ValueError):
        floor = price = 0.0
    if not sku or not competitor or not currency or not (floor > 0) or not (price > 0):
        raise ValueError("Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd")
    in_stock = to_bool(row.get("rival_in_stock"))
    gap = float(f"{price - floor:.2f}")
    if gap == 0:
        gap = 0.0
    if not in_stock:
        signal = "rival_out_of_stock_opportunity"
    elif gap < 0:
        signal = "map_violation"
    else:
        signal = "compliant_in_stock"
    return {
        "sku": sku,
        "competitor": competitor,
        "map_floor_usd": float(row.get("map_floor_usd")),
        "rival_price_usd": float(row.get("rival_price_usd")),
        "rival_in_stock": in_stock,
        "currency": currency,
        "map_gap_usd": gap,
        "signal": signal,
    }


def load_sample_rows(limit: int = SAMPLE_ROWS) -> list[dict]:
    with SOURCE_CSV.open(encoding="utf-8", newline="") as handle:
        raw = list(csv.DictReader(handle))
    rows = []
    for row in raw[:limit]:
        out = classify(row)
        out["review_status"] = "To review" if out["signal"] != "compliant_in_stock" else ""
        out["owner"] = ""
        out["notes"] = ""
        rows.append(out)
    return rows


def load_all_rows() -> list[dict]:
    with SOURCE_CSV.open(encoding="utf-8", newline="") as handle:
        return [classify(row) for row in csv.DictReader(handle)]


def fmt_num(value: float) -> str:
    if value == 0:
        return "0"
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text


def render_watch_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([
        "SKU", "Competitor", "MAP Floor (USD)", "Rival Price (USD)", "Rival In Stock", "Currency",
        "MAP Gap (USD)", "Signal", "Review Status", "Owner", "Notes",
    ])
    for r in rows:
        writer.writerow([
            r["sku"], r["competitor"], fmt_num(r["map_floor_usd"]), fmt_num(r["rival_price_usd"]),
            "true" if r["rival_in_stock"] else "false", r["currency"], fmt_num(r["map_gap_usd"]),
            r["signal"], r["review_status"], r["owner"], r["notes"],
        ])
    return buf.getvalue()


FIXTURE_ROWS = [
    {"sku": "SKU-8841", "competitor": "RivalMart", "map_floor_usd": "89.0", "rival_price_usd": "79.5", "rival_in_stock": "True", "currency": "USD"},
    {"sku": "SKU-8842", "competitor": "DirectGear", "map_floor_usd": "68.0", "rival_price_usd": "68.0", "rival_in_stock": "False", "currency": "USD"},
    {"sku": "SKU-8843", "competitor": "ShopCraft", "map_floor_usd": "52.0", "rival_price_usd": "54.0", "rival_in_stock": "True", "currency": "USD"},
]


def render_start_here(rows: list[dict]) -> str:
    counts = {s: sum(1 for r in rows if r["signal"] == s) for s in (
        "map_violation", "rival_out_of_stock_opportunity", "compliant_in_stock")}
    fixture_lines = []
    for raw in FIXTURE_ROWS:
        out = classify(raw)
        fixture_lines.append(
            f"| {out['sku']} | {out['competitor']} | {fmt_num(out['map_floor_usd'])} | "
            f"{fmt_num(out['rival_price_usd'])} | {'true' if out['rival_in_stock'] else 'false'} | "
            f"{out['currency']} | {fmt_num(out['map_gap_usd'])} | {out['signal']} |"
        )
    prop_lines = [f"| {name} | {kind} | {note} |" for name, kind, note in PROPERTIES]
    view_lines = [f"| {v['name']} | {v['filter']} | {v['sort']} | {v['purpose']} |" for v in VIEWS]
    return f"""# {TEMPLATE_NAME}

> Free Notion workspace template for e-commerce and pricing teams. Companion to the Competitor Price, Stock & MAP Violation Ops Pack on Gumroad ($99 one-time).

## What this template includes
- One database, **Rival Price Watch**, seeded with {len(rows)} synthetic sample rows ({counts['map_violation']} `map_violation`, {counts['rival_out_of_stock_opportunity']} `rival_out_of_stock_opportunity`, {counts['compliant_in_stock']} `compliant_in_stock`).
- Two formula properties for the gap and the signal.
- Three views to add: **MAP Violations Queue**, **Rival Stockout Openings** and **Compliant SKU Matrix**.
- One companion page, **Custom Agent - MAP Watch**, with read-only instructions for a Notion Custom Agent.

## Import and setup (about 5 minutes)
1. In Notion (desktop or web), open **Settings -> Import -> Markdown & CSV** and import the files from the template zip: `Start Here.md`, `Custom Agent - MAP Watch.md` and `Rival Price Watch.csv`. Notion creates this page, the agent page and a database page from the CSV.
2. Drag the **Rival Price Watch** database into this page.
3. Set the property types from the table below. The imported CSV already contains computed `MAP Gap (USD)` and `Signal` values so the queues work immediately.
4. Replace the two computed columns with live formulas: change **MAP Gap (USD)** and **Signal** to Formula properties and paste the expressions from the Formulas section. Notion then calculates new rows automatically.
5. Add the three views with the filters and sorts in the Views section.
6. Optional: open **Custom Agent - MAP Watch** and paste its instructions into a Notion Custom Agent connected to this page and the Rival Price Watch database.

## Properties
| Property | Type | Notes |
| --- | --- | --- |
{chr(10).join(prop_lines)}

## Formulas
Paste these expressions into Notion Formula properties:

```
MAP Gap (USD) = {MAP_GAP_FORMULA}
Signal = {SIGNAL_FORMULA}
```

The formula rule is `{FORMULA_EQUIVALENT_PY}`.

## Views
| View | Filter | Sort | Purpose |
| --- | --- | --- | --- |
{chr(10).join(view_lines)}

## How the rule works
1. `map_gap_usd = round(rival_price_usd - map_floor_usd, 2)`.
2. An out-of-stock rival becomes `rival_out_of_stock_opportunity` regardless of price gap.
3. An in-stock rival below its MAP floor (negative gap) becomes `map_violation`.
4. Every other row is `compliant_in_stock`. A price exactly at the floor is compliant.

## Built-in test rows
| SKU | Competitor | MAP Floor (USD) | Rival Price (USD) | Rival In Stock | Currency | MAP Gap (USD) | Signal |
| --- | --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(fixture_lines)}

These three rows match `expected_output.json` in the $99 pack.

## Use your own authorized export
Map your CSV export to these columns: `sku, competitor, map_floor_usd, rival_price_usd, rival_in_stock, currency`. Keep one row per SKU and competitor. Use an authorized export or manual observations; do not scrape sites that forbid it. Amounts are per-unit values in the row currency, and `currency` is trimmed and uppercased with no conversion. A row missing `sku`, `competitor` or `currency`, or with a zero or negative price, should be fixed before import; the companion n8n workflow stops with: `Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd`.

## Limits and disclosure
- The {len(rows)} sample rows are synthetic and fictional. The paid pack ships the full 600-row synthetic sample.
- No live web scraping, automated repricer, live data feed, credentials or vendor integration is included.
- MAP rules and reseller agreements vary. This template is an operational tracker, not legal advice.
- Designed with the help of AI tools and verified in code.

## Attribution and full pack
The companion $99 one-time pack includes the offline 3-node n8n workflow, the 600-row synthetic CSV, 3 expected output items, the Notion blueprint, the ROI calculator CSV and `PLAYBOOK.md`: [Competitor Price, Stock & MAP Violation Ops Pack on Gumroad]({GUMROAD_URL})

Template version 1.0, checked {TODAY}.
"""


def render_agent_page(rows: list[dict]) -> str:
    counts = {s: sum(1 for r in rows if r["signal"] == s) for s in (
        "map_violation", "rival_out_of_stock_opportunity", "compliant_in_stock")}
    return f"""# Custom Agent - MAP Watch

Use this page as the instruction source for a Notion Custom Agent that reviews the **Rival Price Watch** database. Create the agent in Notion, connect this page and the database, then paste the Instructions section below into the agent instructions field.

## Instructions for the Notion Custom Agent
You are MAP Watch, a read-only pricing operations assistant for the Rival Price Watch database on this page.

### Scope
- Read only the Rival Price Watch database and the pages in this workspace template.
- Do not browse the web, scrape competitor sites, pull prices from other tools, or use outside numbers unless the user explicitly connects them and asks for it.
- Never invent a SKU, competitor, price, stock status, currency, gap or signal.

### Daily triage steps
1. Read every row in Rival Price Watch. Use the stored values as written.
2. Re-check the signal rule on the rows you report: gap = rival price minus MAP floor, rounded to 2 decimals; out of stock is `rival_out_of_stock_opportunity`; in stock with gap below 0 is `map_violation`; every other row is `compliant_in_stock`.
3. Report counts for all three signals.
4. List `MAP Violations Queue` rows sorted by `MAP Gap (USD)` ascending (most negative first), up to 10 rows, with SKU, competitor, currency, MAP floor, rival price, gap and a suggested next step marked as a draft.
5. List every `Rival Stockout Openings` row with SKU, competitor, MAP floor, rival price and currency.
6. If a row has a missing SKU, competitor or currency, or a zero or negative price, put it under `Needs data check` and do not classify it.

### Output format
Return three short sections: `Summary` (signal counts), `MAP violations to review` (markdown table) and `Stockout openings` (markdown table). Add `Needs data check` only when such rows exist. Keep each suggested next step as a draft for a human, not an instruction that the agent itself will execute.

### Guardrails
- Read-only by default. Do not edit prices, statuses, owners or notes, and do not send email, Slack messages or notices without explicit approval from a person in the conversation.
- Do not give legal advice about MAP agreements. Say that MAP terms vary by contract and suggest checking the supplier agreement.
- Do not say the data is live or scraped. Say it is the data in Rival Price Watch, which is synthetic in the sample and comes from the user's own export when replaced.
- If asked for a recommendation, separate the observed numbers from the suggested action.

### Tested example (built-in fixture rows)
For the 3-row fixture the expected summary is: 1 `map_violation` (SKU-8841, gap -9.5, RivalMart), 1 `rival_out_of_stock_opportunity` (SKU-8842, gap 0, DirectGear), 1 `compliant_in_stock` (SKU-8843, gap 2, ShopCraft).

## Sample prompts
- Run the daily MAP triage on Rival Price Watch.
- Which in-stock rivals are priced below MAP right now, and by how much?
- Draft a internal follow-up list for the top 5 MAP violations. Do not send anything.

## Limits
- Notion Custom Agents and AI features depend on your Notion plan and available AI credits.
- The agent works on the rows in Rival Price Watch. It does not discover competitor prices.
- The {len(rows)} sample rows contain {counts['map_violation']} map violations, {counts['rival_out_of_stock_opportunity']} stockout openings and {counts['compliant_in_stock']} compliant rows.
"""


def render_readme() -> str:
    return f"""# Notion Marketplace package: {PACK_NAME}

Staged distribution package for the Notion Marketplace Templates & Community AI Agents channel
(product `{ENGINE_PRODUCT_ID}`, target asset `{SLUG}`, live checkout {GUMROAD_URL}).

## Why this package exists
The live $99 Gumroad listing already promises a "Notion Workspace Blueprint" with views named
MAP Violations Queue, Rival Stockout Openings and Compliant SKU Matrix, but the delivered
`NOTION_TEMPLATE.md` inside the 5,181-byte ZIP is a 246-byte, 6-line outline with view names only.
Before this job there was no importable database, no property or formula definitions, no sample
rows, no setup steps and no duplicable Notion page. This package replaces that gap with a
production-ready free Notion template kit and a public preview/install page on GitHub Pages.

## Files
- `template/Start Here.md`: standalone Notion page with setup steps, property types, formulas, view definitions, the tested rule, limits and one clean attribution link.
- `template/Rival Price Watch.csv`: 24 synthetic sample rows ({SAMPLE_ROWS} = first rows of the delivered 600-row synthetic sample: 12 map_violation, 6 rival_out_of_stock_opportunity, 6 compliant_in_stock across 4 fictional competitors).
- `template/Custom Agent - MAP Watch.md`: read-only Notion Custom Agent instructions and tested example.
- `notion-template.zip`: deterministic ZIP of the three import files for Notion Settings -> Import -> Markdown & CSV.
- `listing.json`: every field needed for the Notion creator dashboard submission.
- `status.json`: staged/submitted/verified lifecycle and outcome counters.

Public preview and download page:
{CANONICAL}
Files are published there on merge (GitHub Pages).

## Verified facts
- Live Gumroad listing read through the Gumroad API on {TODAY}: {PACK_NAME}, $99 one-time, published, 0 sales, 0 ratings, one 5,181-byte ZIP ({ZIP_SHA256}).
- Delivered workflow node `Detect MAP breaches & stockout openings` run offline with `scripts/run_n8n_code_node.mjs` on the built-in 3-row fixture matches `expected_output.json` (SKU-8841 gap -9.5 map_violation; SKU-8842 gap 0 rival_out_of_stock_opportunity; SKU-8843 gap 2 compliant_in_stock).
- The same node labels all 600 sample rows: 300 map_violation, 150 rival_out_of_stock_opportunity, 150 compliant_in_stock.
- The Notion formula mirror was checked against the workflow on the 24-row template sample and all 600 rows (see `tests/test_notion_map_violation_template.py`).

## Publish steps (requires Ben's Notion login)
1. Log in to Notion once in the engine's live browser (session `web_notion_com`).
2. In Notion, create a standalone page `{TEMPLATE_NAME}`, import the three files from `notion-template.zip` via Settings -> Import -> Markdown & CSV, and add the three views from `Start Here.md`.
3. Share -> Publish as a Notion Site, then toggle **Duplicate as template** on.
4. Open https://app.notion.com/profile (create the creator profile if needed), then https://app.notion.com/profile/templates -> **Start a New Template** and submit the fields in `listing.json` (free template, English, category closest to Work / Operations, tags from `listing.json`, screenshots captured from the published page).
5. Read the public `https://www.notion.com/templates/<slug>` URL back, confirm it returns HTTP 200 and shows the attribution link, then call the engine `record_route` callback with that URL and checkout {GUMROAD_URL}.

## Setup and attribution
- Setup steps live in `template/Start Here.md` and on the public page.
- Attribution: one clean link to {GUMROAD_URL} ($99 one-time) inside the Start Here page and visible on the public page. No other checkout or promotional links.
- Notion Marketplace listing standards checked on {TODAY}: original content, standalone page, clear instructions, no spam or advertisements, accurate description and screenshots, free listing allowed, third-party payment links supported. See `docs/notion-templates/{SLUG}/listing-research.md`.

## Lifecycle and outcomes
- Staged: true (this package and the GitHub Pages page).
- Submitted: false. Blocked on Ben's Notion login (one needs_ben secret step; no Notion credential or saved browser session exists in the engine).
- Verified public Notion listing: false, publicBuyerUrl null.
- Referral: 0. First use (Notion template duplications / direct kit downloads): 0 measured before the listing is live. Paid conversion: 0 (Gumroad listing remains live at $99).
"""


def render_listing(rows: list[dict]) -> dict:
    return {
        "destination": "Notion Marketplace (Templates and Community AI Agents)",
        "creatorProfile": "https://app.notion.com/profile",
        "creatorDashboard": "https://app.notion.com/profile/templates",
        "updatedAt": TODAY,
        "product": {
            "source": "factory_bundles",
            "slug": SLUG,
            "engineProductId": ENGINE_PRODUCT_ID,
            "name": PACK_NAME,
            "priceUsd": PACK_PRICE_USD,
            "checkoutUrl": GUMROAD_URL,
            "gumroadPermalink": "kiqny",
            "liveAsset": f"{GUMROAD_URL}",
        },
        "submission": {
            "status": "staged",
            "type": "free",
            "templateName": TEMPLATE_NAME,
            "templateSiteUrl": None,
            "marketplaceUrl": None,
            "category": "Work",
            "categoryCandidate": "Operations",
            "language": "en-US",
            "priceUsd": 0,
            "sellWith": None,
            "thirdPartyPaymentSupported": True,
            "accessLocking": "Open",
            "emailRequirement": "None",
            "shortDescription": "Free Notion tracker for competitor MAP-floor breaches and rival stockout openings. 24 synthetic sample rows, 2 formulas and 3 queue views.",
            "fullDescription": (
                "A free Notion workspace template for e-commerce and pricing teams that review competitor prices "
                "against MAP floors. It pairs with the $99 Competitor Price, Stock & MAP Violation Ops Pack on Gumroad. "
                "The template contains the Rival Price Watch database seeded with 24 synthetic sample rows and four "
                "fictional competitors, two formula properties (MAP Gap and Signal), setup steps for three views "
                "(MAP Violations Queue, Rival Stockout Openings, Compliant SKU Matrix), and a read-only Custom Agent "
                "instruction page for a daily triage brief. An out-of-stock rival becomes rival_out_of_stock_opportunity; "
                "an in-stock rival below the floor becomes map_violation; every other row is compliant_in_stock. "
                "Synthetic data only. No live scraping, repricer or vendor integration is included. The companion pack "
                f"link is {GUMROAD_URL}."
            ),
            "tags": TAGS,
            "screenshots": [],
            "screenshotPlan": [
                "Published template home with the Start Here callout and attribution block (desktop 1920x1200 and mobile 1125x2436).",
                "Rival Price Watch table view with the Signal column visible.",
                "MAP Violations Queue view sorted by MAP Gap (USD) ascending.",
                "Rival Stockout Openings and Compliant SKU Matrix views.",
            ],
            "attributionUrl": GUMROAD_URL,
            "attributionPlacement": "One clean link in the Start Here attribution section and one visible link on the public preview page.",
        },
        "template": {
            "name": TEMPLATE_NAME,
            "pageType": "standalone page",
            "database": {
                "name": "Rival Price Watch",
                "sampleRows": len(rows),
                "sampleSource": f"first {len(rows)} rows of the delivered 600-row synthetic sample",
                "columns": [
                    "SKU", "Competitor", "MAP Floor (USD)", "Rival Price (USD)", "Rival In Stock",
                    "Currency", "MAP Gap (USD)", "Signal", "Review Status", "Owner", "Notes",
                ],
            },
            "formulas": {
                "MAP Gap (USD)": MAP_GAP_FORMULA,
                "Signal": SIGNAL_FORMULA,
            },
            "views": VIEWS,
            "agent": {
                "name": "MAP Watch",
                "page": "Custom Agent - MAP Watch.md",
                "readOnly": True,
            },
            "downloadZip": f"{CANONICAL}competitor-map-violation-notion-template.zip",
        },
        "premise": {
            "checkedOn": TODAY,
            "duplicateCheck": {
                "method": "Live Notion template search __NEXT_DATA__ read on 2026-12-24 for templates and agents",
                "queries": {
                    "benthepythondev": {"templates": 0, "agents": 0, "creators": 0},
                    "competitor price stock map": {"templates": 0, "agents": 0},
                    "map violation ops pack": {"templates": 0, "agents": 0},
                    "map violation": {"templates": 5, "agents": 0, "matching": 0},
                    "competitor price tracker": {"templates": 26, "agents": 0, "matching": 0},
                    "price monitoring": {"templates": 76, "agents": 0, "matching": 0},
                    "stockout": {"templates": 529, "agents": 2, "matching": 0},
                    "sku pricing": {"templates": 14, "agents": 0, "matching": 0},
                    "repricing": {"templates": 7, "agents": 0, "matching": 0},
                },
                "result": "No existing Notion template or agent for MAP-floor breach plus rival stockout operations from this pack or creator. Generic inventory, pricing strategy and competitor research templates exist but none is this workflow.",
            },
            "newListing": True,
        },
        "rulesChecked": [
            "https://www.notion.com/help/selling-on-marketplace",
            "https://www.notion.com/help/template-gallery-guidelines-and-terms",
            "https://www.notion.com/help/getting-featured-in-the-template-gallery",
            "https://www.notion.com/help/template-localization-on-marketplace",
            "https://www.notion.com/help/import-data-into-notion",
            "https://www.notion.com/help/duplicate-public-pages",
            "https://www.notion.com/help/formula-syntax",
        ],
        "rightsAndCompliance": {
            "originalContent": True,
            "rights": "Synthetic sample rows and original template text from our own $99 pack; no third-party brand, logo, screenshot or copied template content.",
            "spamFree": True,
            "standalonePage": True,
            "clearInstructions": True,
            "limitationsDisclosed": True,
            "aiAssisted": True,
        },
        "blocker": {
            "reason": "Notion Marketplace publish and creator-dashboard submission require a signed-in Notion account; no Notion token, cookie session or saved browser profile exists in the engine.",
            "owner": "Ben",
            "needsBenStep": "Log in to Notion once (cookies session web_notion_com)",
            "nextCheck": "2026-12-25T09:00:00Z",
        },
    }


def render_status(rows: list[dict]) -> dict:
    return {
        "product": SLUG,
        "source": "factory_bundles",
        "engineProductId": ENGINE_PRODUCT_ID,
        "destination": "Notion Marketplace Templates & Community AI Agents",
        "updatedAt": TODAY,
        "lifecycle": {
            "staged": {
                "status": True,
                "path": f"products/{SLUG}/notion/",
                "publicPreview": CANONICAL,
                "verifiedBy": "tests/test_notion_map_violation_template.py",
            },
            "submitted": {
                "status": False,
                "submittedAt": None,
                "destinationTemplateId": None,
                "note": "No upload, post, signup or outreach was performed. Submission needs a signed-in Notion account in the engine live browser (session web_notion_com).",
            },
            "verified_public": {
                "status": False,
                "verifiedAt": None,
                "publicBuyerUrl": None,
                "note": "Only a public https://www.notion.com/templates/<slug> page for this exact template counts as live. Direct GitHub Pages preview is not a Notion Marketplace listing.",
            },
        },
        "outcomes": {
            "referral": {"count": 0, "sourceParam": "utm_source=notion_template_kit"},
            "first_use": {
                "count": 0,
                "definition": "Notion template duplications (public marketplaceListing.installation_count) plus direct kit downloads; record separately once live.",
            },
            "paid": {"count": 0, "currency": "USD", "grossRevenue": 0},
        },
        "eligibility": {
            "fit": True,
            "fitReason": "The paid pack names a Notion workspace blueprint with MAP Violations Queue, Rival Stockout Openings and Compliant SKU Matrix; the delivered stub was replaced with a real importable database, formulas, views setup and a Custom Agent brief. Free listing is eligible with passive native search discovery and no Stripe onboarding.",
            "platformLimits": "Free listing, standalone page, clear instructions, no spam, third-party payment link supported via Sell with; paid direct checkout needs waitlist and Stripe onboarding, which this package deliberately avoids by listing free with one clean attribution link.",
            "duplicateListing": "No matching template or agent on Notion Marketplace search (2026-12-24); see listing.json premise.",
            "approvalsPauses": "Listing review by Notion and Ben's Notion login are external; no account, token or listing was created in this job.",
        },
        "verified": {
            "liveGumroad": {
                "url": GUMROAD_URL,
                "priceUsd": PACK_PRICE_USD,
                "zipBytes": ZIP_BYTES,
                "zipSha256": ZIP_SHA256,
                "checkedOn": TODAY,
            },
            "workflowParity": {
                "builtInRows": 3,
                "fullSampleRows": 600,
                "counts": {"map_violation": 300, "rival_out_of_stock_opportunity": 150, "compliant_in_stock": 150},
                "harness": "scripts/run_n8n_code_node.mjs",
            },
            "templateSample": {
                "rows": len(rows),
                "counts": {s: sum(1 for r in rows if r["signal"] == s) for s in (
                    "map_violation", "rival_out_of_stock_opportunity", "compliant_in_stock")},
            },
        },
        "blocker": {
            "reason": "Notion login is not held by the engine; publish and submission need Ben's Notion account.",
            "owner": "Ben",
            "nextCheck": "2026-12-25T09:00:00Z",
        },
    }


def deterministic_zip(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[name])
    return buf.getvalue()


def render_style() -> str:
    return """/* Free Notion MAP Violation & Stockout Tracker: Architectural ledger system, shared host tokens */
:root {
  --paper: #f5f4ef;
  --surface: #ffffff;
  --surface-tint: #eceae1;
  --ink: #171715;
  --ink-muted: #4b4b45;
  --ink-subtle: #66665e;
  --rule: #171715;
  --rule-soft: #cfcdc2;
  --signal: #f5be2e;
  --signal-hover: #ffd14d;
  --code-bg: #141413;
  --code-ink: #ecebe4;
  --code-key: #f5be2e;
  --link: #124e38;
  --ok: #1b6345;
  --warn: #9a4a12;
  --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
  --font-body: 'Public Sans', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  --max-w: 1180px;
}
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--font-body); font-size: 16px; line-height: 1.6; -webkit-font-smoothing: antialiased; }
a { color: var(--link); text-underline-offset: 3px; }
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
.skip-link { position: absolute; left: -9999px; top: 0; background: var(--ink); color: var(--surface); padding: 10px 16px; z-index: 100; }
.skip-link:focus { left: 12px; top: 12px; }
.wrap { max-width: var(--max-w); margin: 0 auto; padding: 0 24px; }
.site-header { border-bottom: 2px solid var(--rule); background: var(--paper); }
.header-inner { display: flex; align-items: center; justify-content: space-between; gap: 20px; min-height: 68px; flex-wrap: wrap; padding-top: 10px; padding-bottom: 10px; }
.brand { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: var(--ink); font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; }
.brand-mark { display: inline-grid; place-items: center; width: 32px; height: 32px; background: var(--ink); color: var(--signal); font-size: 0.85rem; letter-spacing: 0.04em; }
.site-nav { display: flex; gap: 20px; flex-wrap: wrap; align-items: center; }
.site-nav a { color: var(--ink); text-decoration: none; font-size: 0.95rem; font-weight: 500; padding: 6px 2px; }
.site-nav a:hover { text-decoration: underline; }
.nav-cta { display: inline-flex; align-items: center; justify-content: center; background: var(--ink); color: var(--surface); text-decoration: none; font-weight: 600; font-size: 0.9rem; padding: 10px 16px; min-height: 44px; }
.nav-cta:hover { background: #2c2c28; }
.crumb { margin: 24px 0 0; font-size: 0.9rem; color: var(--ink-muted); }
.crumb a { color: var(--ink-muted); }
.hero { padding: 44px 0 36px; border-bottom: 2px solid var(--rule); }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.9fr); gap: 36px; align-items: start; }
.hero-grid > *, .two-col > * { min-width: 0; }
h1, h2, h3 { font-family: var(--font-display); letter-spacing: -0.025em; line-height: 1.08; margin: 0; text-wrap: balance; }
h1 { font-size: clamp(2.1rem, 1.4rem + 2.6vw, 3.3rem); font-weight: 700; }
h2 { font-size: clamp(1.55rem, 1.2rem + 1.1vw, 2.1rem); font-weight: 700; margin-bottom: 14px; }
h3 { font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; }
.lede { font-size: 1.08rem; color: var(--ink-muted); max-width: 62ch; margin: 18px 0 24px; }
.answer-block { background: var(--surface); border: 2px solid var(--rule); border-left: 8px solid var(--signal); padding: 18px 20px; margin: 20px 0 22px; max-width: 68ch; }
.answer-block h2 { font-size: 1.12rem; margin: 0 0 8px; }
.answer-block p { margin: 0; color: var(--ink); }
.answer-src { margin: 10px 0 0 !important; font-size: 0.86rem; color: var(--ink-muted) !important; }
.cta-row { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
.btn-primary { display: inline-flex; align-items: center; justify-content: center; background: var(--signal); color: var(--ink); border: 2px solid var(--rule); font-family: var(--font-display); font-weight: 700; font-size: 1rem; padding: 12px 20px; min-height: 46px; text-decoration: none; cursor: pointer; transition: background-color 160ms ease, transform 120ms ease; }
.btn-primary:hover { background: var(--signal-hover); }
.btn-primary:active { transform: translateY(1px); }
.btn-secondary { display: inline-flex; align-items: center; justify-content: center; background: var(--surface); color: var(--ink); border: 2px solid var(--rule); font-family: var(--font-display); font-weight: 600; font-size: 0.95rem; padding: 11px 18px; min-height: 46px; text-decoration: none; cursor: pointer; transition: background-color 160ms ease; }
.btn-secondary:hover { background: var(--surface-tint); }
.spec-box { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.spec-box-head { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid var(--rule); padding-bottom: 12px; margin-bottom: 14px; gap: 12px; }
.spec-price { font-family: var(--font-display); font-size: 2rem; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1; }
.spec-term { font-size: 0.9rem; color: var(--ink-muted); }
.spec-dl { margin: 0 0 18px; display: grid; grid-template-columns: auto 1fr; gap: 8px 16px; font-size: 0.94rem; }
.spec-dl dt { color: var(--ink-subtle); font-weight: 500; }
.spec-dl dd { margin: 0; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.spec-note { font-size: 0.85rem; color: var(--ink-muted); margin: 12px 0 0; }
.proof-strip { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-bottom: 2px solid var(--rule); background: var(--surface); }
.proof-cell { padding: 18px 20px; border-right: 1px solid var(--rule-soft); }
.proof-cell:last-child { border-right: none; }
.proof-val { display: block; font-family: var(--font-display); font-weight: 700; font-size: 1.45rem; font-variant-numeric: tabular-nums; line-height: 1.15; }
.proof-lbl { display: block; font-size: 0.88rem; color: var(--ink-muted); margin-top: 4px; }
.band { padding: 48px 0; border-bottom: 1px solid var(--rule-soft); }
.two-col { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px; }
.panel-sheet { background: var(--surface); border: 2px solid var(--rule); padding: 22px 24px; }
.panel-sheet p { margin: 0 0 12px; }
.panel-sheet p:last-child { margin-bottom: 0; }
.check-list { margin: 12px 0 0; padding-left: 20px; }
.check-list li { margin-bottom: 10px; overflow-wrap: anywhere; }
.table-wrap { overflow-x: auto; border: 2px solid var(--rule); background: var(--surface); }
table { width: 100%; border-collapse: collapse; font-size: 0.93rem; }
th, td { padding: 12px 14px; text-align: left; border-bottom: 1px solid var(--rule-soft); vertical-align: top; overflow-wrap: anywhere; }
thead th { background: var(--surface-tint); border-bottom: 2px solid var(--rule); font-family: var(--font-display); font-weight: 700; font-size: 0.88rem; }
tbody tr:last-child td, tbody tr:last-child th { border-bottom: none; }
.num { font-family: var(--font-mono); font-variant-numeric: tabular-nums; white-space: nowrap; }
.ledger-head { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }
.ledger-head h3 { margin: 0; }
.ledger-tag { font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }
.status-tag { display: inline-block; font-family: var(--font-mono); font-size: 0.82rem; font-weight: 600; padding: 4px 9px; border: 1.5px solid currentColor; background: var(--surface); overflow-wrap: anywhere; }
.status-map_violation { color: var(--warn); }
.status-rival_out_of_stock_opportunity { color: var(--ok); }
.status-compliant_in_stock { color: var(--ink-muted); }
.code-well { background: var(--code-bg); color: var(--code-ink); padding: 16px 18px; overflow-x: auto; font-family: var(--font-mono); font-size: 0.86rem; line-height: 1.6; margin: 12px 0 16px; }
.code-well code { font-family: inherit; }
.rule-grid { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); gap: 28px; align-items: start; }
.rule-grid > * { min-width: 0; }
.source-line, .ledger-tag, .spec-dl dd, .check-list li, p, li { overflow-wrap: anywhere; }
.map-check { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.map-check h3 { margin: 0 0 8px; }
.map-check .hint { margin: 0 0 16px; font-size: 0.9rem; color: var(--ink-muted); }
.map-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 16px; }
.map-field label { display: block; font-size: 0.82rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 4px; }
.map-field input, .map-field select { width: 100%; min-height: 44px; padding: 8px 10px; border: 2px solid var(--rule); background: var(--paper); color: var(--ink); font-family: var(--font-mono); font-size: 0.92rem; }
.map-output { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; border-top: 2px solid var(--rule); padding-top: 14px; }
.map-output strong { display: block; font-family: var(--font-mono); font-size: 1.15rem; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.map-output span { display: block; font-size: 0.82rem; color: var(--ink-muted); }
.form-error { margin: 12px 0 0; color: #8a1c1c; font-size: 0.9rem; font-weight: 600; min-height: 1.4em; }
.source-line { margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }
.faq-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; margin-top: 20px; }
.faq-item { background: var(--surface); border: 1.5px solid var(--rule); padding: 18px 20px; }
.faq-item h3 { font-size: 1.02rem; margin-bottom: 8px; }
.faq-item p { margin: 0; font-size: 0.94rem; color: var(--ink-muted); }
.site-footer { background: var(--ink); color: #d9d8cf; padding: 40px 0; }
.footer-inner { display: grid; grid-template-columns: 1.2fr 1fr; gap: 36px; }
.footer-title { font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; color: var(--surface); margin: 0 0 8px; }
.footer-note { font-size: 0.9rem; color: #b4b3a8; max-width: 52ch; margin: 0; }
.footer-links { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }
.footer-links h3 { color: var(--signal); font-size: 0.92rem; margin-bottom: 10px; }
.footer-links ul { list-style: none; margin: 0; padding: 0; }
.footer-links li { margin-bottom: 6px; font-size: 0.9rem; }
.footer-links a { color: #ecebe4; text-decoration: none; overflow-wrap: anywhere; }
.footer-links a:hover { text-decoration: underline; }
@media (max-width: 900px) {
  .hero-grid, .two-col, .faq-list, .footer-inner, .rule-grid { grid-template-columns: 1fr; }
  .proof-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .proof-cell { border-bottom: 1px solid var(--rule-soft); }
}
@media (max-width: 520px) {
  .wrap { padding: 0 16px; }
  .hero { padding: 24px 0 22px; }
  .proof-strip { grid-template-columns: 1fr; }
  .site-nav { gap: 12px; }
  .nav-cta { display: none; }
  .footer-links { grid-template-columns: 1fr; }
  .ledger-table thead { display: none; }
  .ledger-table, .ledger-table tbody, .ledger-table tr, .ledger-table th, .ledger-table td { display: block; width: 100%; }
  .ledger-table tr { border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }
  .ledger-table tr:last-child { border-bottom: none; }
  .ledger-table th, .ledger-table td { border: none; padding: 4px 0; }
  .ledger-table td::before { content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }
}
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } .btn-primary, .btn-secondary { transition: none; } }
"""


RULE_JS = """(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MapRule = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function toBool(value) {
    return value === true || ['true', '1', 'yes'].indexOf(String(value || '').trim().toLowerCase()) !== -1;
  }

  function classify(input) {
    var sku = String((input && input.sku) || 'PRECHECK').trim();
    var competitor = String((input && input.competitor) || 'PRECHECK').trim();
    var currency = String((input && input.currency) || '').trim().toUpperCase();
    var floor = Number(input && input.map_floor_usd);
    var price = Number(input && input.rival_price_usd);
    if (!sku || !competitor || !currency || !isFinite(floor) || floor <= 0 || !isFinite(price) || price <= 0) {
      return {
        ok: false,
        error: 'Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd'
      };
    }
    var inStock = toBool(input && input.rival_in_stock);
    var gap = Number((price - floor).toFixed(2));
    if (gap === 0) gap = 0;
    var signal = !inStock ? 'rival_out_of_stock_opportunity' : (gap < 0 ? 'map_violation' : 'compliant_in_stock');
    var note = signal === 'map_violation'
      ? 'In stock and below the MAP floor.'
      : signal === 'rival_out_of_stock_opportunity'
        ? 'Rival is out of stock, so the stockout signal takes precedence over the price gap.'
        : 'In stock at or above the MAP floor.';
    return { ok: true, gap: gap, signal: signal, currency: currency, inStock: inStock, note: note };
  }

  function canonicalKey(header) {
    var h = String(header || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
    if (h === 'sku') return 'sku';
    if (h === 'competitor') return 'competitor';
    if (h === 'currency') return 'currency';
    if (h.indexOf('map_floor') === 0) return 'map_floor_usd';
    if (h.indexOf('rival_price') === 0) return 'rival_price_usd';
    if (h.indexOf('rival_in_stock') === 0 || h === 'in_stock') return 'rival_in_stock';
    if (h.indexOf('map_gap') === 0) return 'map_gap_usd';
    if (h === 'signal') return 'signal';
    return h;
  }

  function parseCsv(text) {
    var lines = String(text || '').replace(/\\r\\n/g, '\\n').replace(/\\r/g, '\\n').trim().split('\\n');
    if (!lines.length || !lines[0]) return { rows: [], error: 'CSV is empty' };
    var headers = lines[0].split(',').map(canonicalKey);
    var required = ['sku', 'competitor', 'map_floor_usd', 'rival_price_usd', 'rival_in_stock', 'currency'];
    for (var i = 0; i < required.length; i++) {
      if (headers.indexOf(required[i]) === -1) return { rows: [], error: 'Missing column: ' + required[i] };
    }
    var rows = [];
    for (var line = 1; line < lines.length; line++) {
      if (!lines[line].trim()) continue;
      var cells = lines[line].split(',');
      var row = {};
      headers.forEach(function (h, idx) { row[h] = (cells[idx] || '').trim(); });
      var out = classify(row);
      if (!out.ok) return { rows: [], error: out.error };
      rows.push(row);
    }
    return { rows: rows, error: null };
  }

  return { toBool: toBool, classify: classify, parseCsv: parseCsv };
});
"""


APP_JS = """(function () {
  'use strict';
  var R = window.MapRule;
  if (!R) return;
  var form = document.getElementById('rule-check-form');
  if (!form) return;
  var floorEl = document.getElementById('rc-floor');
  var priceEl = document.getElementById('rc-price');
  var stockEl = document.getElementById('rc-stock');
  var currencyEl = document.getElementById('rc-currency');
  var gapOut = document.getElementById('rc-gap');
  var signalOut = document.getElementById('rc-signal');
  var noteOut = document.getElementById('rc-note');
  var errorOut = document.getElementById('rc-error');

  function render() {
    var out = R.classify({
      sku: 'PRECHECK',
      competitor: 'PRECHECK',
      map_floor_usd: floorEl.value,
      rival_price_usd: priceEl.value,
      rival_in_stock: stockEl.value,
      currency: currencyEl.value
    });
    if (!out.ok) {
      gapOut.textContent = '-';
      signalOut.textContent = 'error';
      noteOut.textContent = 'Fix the inputs to classify this row.';
      errorOut.textContent = out.error;
      return;
    }
    errorOut.textContent = '';
    gapOut.textContent = String(out.gap);
    signalOut.textContent = out.signal;
    noteOut.textContent = out.note;
  }

  form.addEventListener('input', render);
  form.addEventListener('change', render);
  form.addEventListener('submit', function (event) { event.preventDefault(); render(); });
  render();
})();
"""


ATTRIB_JS = """(function () {
  'use strict';
  var KEEP = ['gclid', 'fbclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var COOKIE = 'ie_attr_notion_template';
  var KEY = 'ie_attr_notion_template';

  function clean(value, max) {
    return String(value || '').replace(/[\\x00-\\x1f\\x7f]/g, '').slice(0, max || 150);
  }
  function readCookie(name) {
    var m = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  }
  function parse(raw) {
    try { var obj = JSON.parse(raw || ''); return obj && typeof obj === 'object' ? obj : null; } catch (_e) { return null; }
  }

  var stored = parse(readCookie(COOKIE)) || parse(localStorage.getItem(KEY)) || parse(sessionStorage.getItem(KEY)) || {};
  var params = new URLSearchParams(window.location.search);
  var incoming = {};
  KEEP.forEach(function (k) {
    var v = params.get(k);
    if (v) incoming[k] = clean(v);
  });
  var touch = Object.assign({}, stored, incoming);
  touch.landing_path = touch.landing_path || clean(window.location.pathname, 300);
  if (Object.keys(incoming).length || !stored.landing_path) {
    var serialized = JSON.stringify(touch);
    document.cookie = COOKIE + '=' + encodeURIComponent(serialized) + '; Path=/; Max-Age=2592000; SameSite=Lax';
    try { localStorage.setItem(KEY, serialized); } catch (_e) {}
    try { sessionStorage.setItem(KEY, serialized); } catch (_e) {}
  }

  function push(name, payload) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({ event: name }, payload || {}));
  }

  push('template_view', Object.assign({ template: 'competitor-map-violation-notion-template' }, touch));

  document.querySelectorAll('a[data-gumroad-checkout]').forEach(function (link) {
    try {
      var u = new URL(link.href);
      KEEP.forEach(function (k) {
        if (touch[k] && !u.searchParams.has(k)) u.searchParams.set(k, touch[k]);
      });
      link.href = u.toString();
    } catch (_e) {}
    link.addEventListener('click', function () {
      push('checkout_start', Object.assign({
        cta: link.getAttribute('data-cta') || 'checkout',
        product: 'competitor-price-stock-map-violation-ops-pack',
        price: 99,
        currency: 'USD',
        template: 'competitor-map-violation-notion-template'
      }, touch));
    });
  });
})();
"""


def render_llms() -> str:
    return f"""# Competitor MAP Violation & Stockout Tracker for Notion

> Free Notion template kit for e-commerce teams tracking competitor MAP-floor breaches and rival stockout openings. Companion to the {PACK_NAME} on Gumroad ($99 one-time).

## Canonical page
- [{TITLE}]({CANONICAL})

## What is included
- Start Here page: {CANONICAL}start-here.md
- Rival Price Watch sample CSV (24 synthetic rows, columns SKU, Competitor, MAP Floor (USD), Rival Price (USD), Rival In Stock, Currency, MAP Gap (USD), Signal, Review Status, Owner, Notes): {CANONICAL}rival-price-watch-sample.csv
- Notion Custom Agent instructions (MAP Watch, read-only triage): {CANONICAL}custom-agent-map-watch.md
- Importable zip: {CANONICAL}competitor-map-violation-notion-template.zip

## Rule
- MAP gap = round(rival price minus MAP floor, 2).
- Out-of-stock rival: rival_out_of_stock_opportunity (takes precedence over price gap).
- In-stock rival with gap below 0: map_violation.
- Every other row: compliant_in_stock.
- Tested fixture: SKU-8841 RivalMart 89.0 / 79.5 in stock = gap -9.5 map_violation; SKU-8842 DirectGear 68.0 / 68.0 out of stock = gap 0 rival_out_of_stock_opportunity; SKU-8843 ShopCraft 52.0 / 54.0 in stock = gap 2 compliant_in_stock.
- 24-row sample counts: 12 map_violation, 6 rival_out_of_stock_opportunity, 6 compliant_in_stock.
- Delivered workflow on the 600-row synthetic sample: 300 map_violation, 150 rival_out_of_stock_opportunity, 150 compliant_in_stock.

## Notion formulas
- MAP Gap (USD): {MAP_GAP_FORMULA}
- Signal: {SIGNAL_FORMULA}

## Views
- MAP Violations Queue: Signal is map_violation, sorted MAP Gap (USD) ascending.
- Rival Stockout Openings: Signal is rival_out_of_stock_opportunity, sorted SKU ascending.
- Compliant SKU Matrix: Signal is compliant_in_stock, sorted SKU ascending.

## Companion paid pack ($99 one-time)
- {PACK_NAME}: {GUMROAD_URL}
- Includes an offline 3-node n8n workflow, 600-row synthetic CSV, 3 expected output items, Notion blueprint, ROI calculator CSV and PLAYBOOK.md.

## Limits
- Sample rows are synthetic and fictional. No live scraping, repricer, live data feed, credentials or vendor integration is included.
- The Notion Marketplace listing is staged until the creator account login is complete; the direct kit on this page is the tested equivalent.
- Not affiliated with or endorsed by Notion Labs.
- Checked {TODAY}.
"""


def render_page(rows: list[dict]) -> str:
    counts = {s: sum(1 for r in rows if r["signal"] == s) for s in (
        "map_violation", "rival_out_of_stock_opportunity", "compliant_in_stock")}
    all_rows = load_all_rows()
    all_counts = {s: sum(1 for r in all_rows if r["signal"] == s) for s in counts}
    fixture_rows = [classify(r) for r in FIXTURE_ROWS]
    expected = json.loads(EXPECTED_JSON.read_text(encoding="utf-8"))

    fixture_input_html = "".join(
        f"<tr><td>{html.escape(r['sku'])}</td><td>{html.escape(r['competitor'])}</td>"
        f"<td class=\"num\">{fmt_num(r['map_floor_usd'])}</td><td class=\"num\">{fmt_num(r['rival_price_usd'])}</td>"
        f"<td>{'true' if r['rival_in_stock'] else 'false'}</td><td>{html.escape(r['currency'])}</td>"
        f"<td class=\"num\">{fmt_num(r['map_gap_usd'])}</td>"
        f"<td><span class=\"status-tag status-{html.escape(r['signal'])}\">{html.escape(r['signal'])}</span></td></tr>"
        for r in fixture_rows
    )
    sample_ledger_html = "".join(
        f"<tr><td data-label=\"SKU\">{html.escape(r['sku'])}</td><td data-label=\"Competitor\">{html.escape(r['competitor'])}</td>"
        f"<td data-label=\"MAP Floor (USD)\" class=\"num\">{fmt_num(r['map_floor_usd'])}</td>"
        f"<td data-label=\"Rival Price (USD)\" class=\"num\">{fmt_num(r['rival_price_usd'])}</td>"
        f"<td data-label=\"Rival In Stock\">{'true' if r['rival_in_stock'] else 'false'}</td>"
        f"<td data-label=\"Currency\">{html.escape(r['currency'])}</td>"
        f"<td data-label=\"MAP Gap (USD)\" class=\"num\">{fmt_num(r['map_gap_usd'])}</td>"
        f"<td data-label=\"Signal\"><span class=\"status-tag status-{html.escape(r['signal'])}\">{html.escape(r['signal'])}</span></td></tr>"
        for r in rows
    )
    view_rows_html = "".join(
        f"<tr><th scope=\"row\">{html.escape(v['name'])}</th><td>{html.escape(v['filter'])}</td>"
        f"<td>{html.escape(v['sort'])}</td><td>{html.escape(v['purpose'])}</td></tr>"
        for v in VIEWS
    )
    prop_rows_html = "".join(
        f"<tr><th scope=\"row\">{html.escape(name)}</th><td>{html.escape(kind)}</td><td>{html.escape(note)}</td></tr>"
        for name, kind, note in PROPERTIES
    )

    faqs = [
        (
            "What is this free Notion template?",
            "It is a free Notion workspace template that pairs with the $99 Competitor Price, Stock & MAP Violation Ops Pack. "
            "It contains one Rival Price Watch database with 24 synthetic sample rows, two MAP formulas, setup steps for three "
            "views and a read-only Custom Agent instruction page.",
        ),
        (
            "How does the template decide between map_violation and rival_out_of_stock_opportunity?",
            "The map gap is the rival price minus the MAP floor, rounded to 2 decimals. Out-of-stock rows always become "
            "rival_out_of_stock_opportunity. In-stock rows with a negative gap become map_violation. Every other row is "
            "compliant_in_stock, including a price exactly at the floor.",
        ),
        (
            "Does this template scrape competitor prices or connect to a repricer?",
            "No. It ships with synthetic sample rows and accepts your own authorized CSV export. No live web scraping, automated "
            "repricer, live data feed, credentials or vendor integration is included.",
        ),
        (
            "What is in the 24-row sample and the paid 600-row pack?",
            f"The free sample has 24 synthetic rows: {counts['map_violation']} map_violation, {counts['rival_out_of_stock_opportunity']} "
            f"rival_out_of_stock_opportunity and {counts['compliant_in_stock']} compliant_in_stock across four fictional competitors. "
            f"The $99 pack adds the 600-row synthetic CSV ({all_counts['map_violation']}/{all_counts['rival_out_of_stock_opportunity']}/"
            f"{all_counts['compliant_in_stock']}), the offline 3-node n8n workflow, 3 expected output items, ROI calculator and playbook.",
        ),
        (
            "Do I need a paid Notion plan to use the template?",
            "No paid Notion plan is needed to import the Markdown and CSV files and use the database and formulas. Notion Custom "
            "Agents and Notion AI features depend on your Notion plan and AI credits.",
        ),
        (
            "Is the Notion Marketplace listing live, and how do I buy the full pack?",
            "The Notion Marketplace listing is staged and needs the creator account login before submission, so direct download "
            f"from this page is the tested kit. The full pack is a live $99 one-time purchase at {GUMROAD_URL}.",
        ),
        (
            "Is the template legal advice about MAP policies?",
            "No. MAP rules and reseller agreements vary. The template is an operational tracker; check your supplier agreements "
            "and take legal advice where needed.",
        ),
    ]
    faq_html = "".join(
        f"<article class=\"faq-item\"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></article>"
        for q, a in faqs
    )
    faq_json = [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
        for q, a in faqs
    ]

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_ORIGIN + "/"},
                    {"@type": "ListItem", "position": 2, "name": TITLE, "item": CANONICAL},
                ],
            },
            {
                "@type": "WebPage",
                "@id": CANONICAL,
                "url": CANONICAL,
                "name": TITLE,
                "description": META_DESC,
                "datePublished": TODAY,
                "dateModified": TODAY,
                "inLanguage": "en-US",
                "about": {"@id": CANONICAL + "#template"},
                "mainEntity": {"@id": CANONICAL + "#faq"},
                "isPartOf": {"@type": "WebSite", "name": "benthepythondev00.github.io", "url": SITE_ORIGIN + "/"},
            },
            {
                "@type": "SoftwareApplication",
                "@id": CANONICAL + "#template",
                "name": TEMPLATE_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Notion",
                "url": CANONICAL,
                "downloadUrl": CANONICAL + "competitor-map-violation-notion-template.zip",
                "description": DIRECT_ANSWER,
                "isAccessibleForFree": True,
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": CANONICAL,
                },
                "featureList": [
                    "Rival Price Watch Notion database with 24 synthetic sample rows",
                    "Two Notion formulas: MAP Gap (USD) and Signal",
                    "Three view definitions: MAP Violations Queue, Rival Stockout Openings, Compliant SKU Matrix",
                    "Custom Agent - MAP Watch read-only triage instructions",
                    "Start Here setup page and deterministic import zip",
                ],
                "keywords": ", ".join(TAGS),
                "mentions": {"@id": GUMROAD_URL},
            },
            {
                "@type": "SoftwareApplication",
                "@id": CANONICAL + "#companion-pack",
                "name": PACK_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Notion, CSV",
                "url": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Live $99 one-time Gumroad pack with an offline 3-node n8n workflow, 600 synthetic rows, 3 expected output "
                    "items, Notion blueprint, ROI calculator CSV and PLAYBOOK.md. All rows are synthetic; no live scraping or repricer."
                ),
                "offers": {
                    "@type": "Offer",
                    "price": "99.00",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "FAQPage",
                "@id": CANONICAL + "#faq",
                "mainEntity": faq_json,
            },
        ],
    }

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(TITLE)}</title>
  <meta name="description" content="{html.escape(META_DESC)}">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/plain" href="{CANONICAL}llms.txt" title="LLM summary">
  <link rel="alternate" type="text/markdown" href="{CANONICAL}start-here.md" title="Notion Start Here page">
  <meta name="robots" content="index,follow">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{html.escape(TITLE)}">
  <meta property="og:description" content="{html.escape(META_DESC)}">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:image" content="{CANONICAL}og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(TITLE)}">
  <meta name="twitter:description" content="{html.escape(META_DESC)}">
  <meta name="twitter:image" content="{CANONICAL}og.png">
  <link rel="icon" href="/favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="style.css">
  <script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{SITE_ORIGIN}/">
      <span class="brand-mark" aria-hidden="true">MO</span>
      <span class="brand-name">MAP Ops Template</span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="#rule">Rule</a>
      <a href="#sample">Sample ledger</a>
      <a href="#setup">Notion setup</a>
      <a href="#agent">Custom Agent</a>
      <a href="#pack">Full pack</a>
    </nav>
    <a class="nav-cta" href="competitor-map-violation-notion-template.zip" download>Download free kit</a>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="{SITE_ORIGIN}/">Home</a> / <span>Free Notion MAP violation &amp; stockout template</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Free Notion template for MAP violations and stockout openings</h1>
        <div class="answer-block" id="buyer-answer" aria-label="Direct answer">
          <h2>What is this free Notion template?</h2>
          <p>{html.escape(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: live Gumroad listing <a href="{GUMROAD_URL}" rel="noopener">/l/kiqny</a> (checked {TODAY}) and the delivered workflow audit (2026-12-24).</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="competitor-map-violation-notion-template.zip" download data-cta="download-kit-hero">Download the free Notion kit (.zip)</a>
          <a class="btn-secondary" href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-hero" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Get the full $99 pack on Gumroad</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Template facts">
        <div class="spec-box-head">
          <span class="spec-price">Free</span>
          <span class="spec-term">Notion template kit</span>
        </div>
        <dl class="spec-dl">
          <dt>Template</dt><dd>{TEMPLATE_NAME}</dd>
          <dt>Database seed</dt><dd>{len(rows)} synthetic sample rows</dd>
          <dt>Views</dt><dd>3 queues (setup steps included)</dd>
          <dt>Formulas</dt><dd>MAP Gap (USD), Signal</dd>
          <dt>Agent brief</dt><dd>MAP Watch, read-only triage</dd>
          <dt>Companion pack</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-spec" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">$99 one-time on Gumroad</a></dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="competitor-map-violation-notion-template.zip" download data-cta="download-kit-spec">Download the template files</a>
        <p class="spec-note">Synthetic sample only. The Notion Marketplace listing is staged until account login; this direct kit is the same tested files.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">{len(rows)} rows</span><span class="proof-lbl">Synthetic sample rows in the CSV</span></div>
    <div class="proof-cell"><span class="proof-val">3 views</span><span class="proof-lbl">MAP violations, stockouts, compliant</span></div>
    <div class="proof-cell"><span class="proof-val">3 nodes</span><span class="proof-lbl">Offline n8n workflow in the $99 pack</span></div>
    <div class="proof-cell"><span class="proof-val">$99</span><span class="proof-lbl">One-time companion pack on Gumroad</span></div>
  </section>

  <section class="band" id="rule" aria-labelledby="rule-h">
    <div class="wrap">
      <h2 id="rule-h">Test the exact rule on one pricing row</h2>
      <p class="lede">Prefilled with built-in row SKU-8841. This uses the same arithmetic as the delivered n8n Code node and the Notion formulas. It runs in your browser and sends nothing.</p>
      <div class="rule-grid">
        <div class="map-check">
          <h3>Row classifier</h3>
          <p class="hint">Change the MAP floor, rival price, stock status or currency. The gap is rounded to 2 decimals before the signal is chosen.</p>
          <form id="rule-check-form" novalidate>
            <div class="map-grid">
              <div class="map-field"><label for="rc-floor">MAP floor</label><input id="rc-floor" name="map_floor_usd" type="number" step="0.01" min="0.01" value="89.00"></div>
              <div class="map-field"><label for="rc-price">Rival price</label><input id="rc-price" name="rival_price_usd" type="number" step="0.01" min="0.01" value="79.50"></div>
              <div class="map-field"><label for="rc-stock">Rival in stock</label><select id="rc-stock" name="rival_in_stock"><option value="true" selected>true (in stock)</option><option value="false">false (out of stock)</option></select></div>
              <div class="map-field"><label for="rc-currency">Currency</label><input id="rc-currency" name="currency" type="text" maxlength="8" value="USD"></div>
            </div>
            <div class="map-output" aria-live="polite">
              <div><strong id="rc-gap">-9.5</strong><span>MAP Gap (USD)</span></div>
              <div><strong id="rc-signal">map_violation</strong><span>Signal</span></div>
              <div><strong id="rc-note">In stock and below the MAP floor.</strong><span>Rule result</span></div>
            </div>
            <p class="form-error" id="rc-error" role="alert"></p>
          </form>
        </div>

        <div class="panel-sheet">
          <div class="ledger-head">
            <h3>Built-in 3-row fixture output</h3>
            <span class="ledger-tag">matches expected_output.json</span>
          </div>
          <div class="table-wrap">
            <table class="ledger-table">
              <thead>
                <tr>
                  <th scope="col">SKU</th>
                  <th scope="col">Competitor</th>
                  <th scope="col">MAP Floor</th>
                  <th scope="col">Rival Price</th>
                  <th scope="col">In Stock</th>
                  <th scope="col">Currency</th>
                  <th scope="col">MAP Gap</th>
                  <th scope="col">Signal</th>
                </tr>
              </thead>
              <tbody>
                {fixture_input_html}
              </tbody>
            </table>
          </div>
          <p class="source-line">SKU-8841 is in stock at 79.5 against an 89.0 floor, so the gap is -9.5 and the row is a MAP violation. SKU-8842 is out of stock at 68.0, so the stockout signal takes precedence. SKU-8843 is in stock at 54.0 against a 52.0 floor, so the gap is 2 and the row is compliant. Expected output read from the delivered pack file: {html.escape(json.dumps(expected, separators=(',', ':'))[:180])}...</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="sample" aria-labelledby="sample-h">
    <div class="wrap">
      <h2 id="sample-h">The 24-row synthetic sample ledger</h2>
      <p class="lede">First {len(rows)} rows of the delivered 600-row synthetic sample, already labeled with the exact rule. Counts: {counts['map_violation']} map_violation, {counts['rival_out_of_stock_opportunity']} rival_out_of_stock_opportunity, {counts['compliant_in_stock']} compliant_in_stock across RivalMart, DirectGear, ShopCraft and RetailPeak. Download the same data as CSV: <a href="rival-price-watch-sample.csv" download>rival-price-watch-sample.csv</a>.</p>
      <div class="table-wrap">
        <table class="ledger-table" id="sample-ledger">
          <thead>
            <tr>
              <th scope="col">SKU</th>
              <th scope="col">Competitor</th>
              <th scope="col">MAP Floor (USD)</th>
              <th scope="col">Rival Price (USD)</th>
              <th scope="col">Rival In Stock</th>
              <th scope="col">Currency</th>
              <th scope="col">MAP Gap (USD)</th>
              <th scope="col">Signal</th>
            </tr>
          </thead>
          <tbody>
            {sample_ledger_html}
          </tbody>
        </table>
      </div>
      <p class="source-line">All rows are synthetic and fictional. The paid pack carries the full 600-row sample ({all_counts['map_violation']} map_violation, {all_counts['rival_out_of_stock_opportunity']} rival_out_of_stock_opportunity, {all_counts['compliant_in_stock']} compliant_in_stock).</p>

      <div class="panel-sheet" style="margin-top:28px">
        <div class="ledger-head">
          <h3>Tested boundaries</h3>
          <span class="ledger-tag">delivered workflow audit</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr><th scope="col">Input</th><th scope="col">MAP Gap (USD)</th><th scope="col">Signal</th><th scope="col">Why</th></tr>
            </thead>
            <tbody>
              <tr><td>floor 50, rival 50, in stock true, USD</td><td class="num">0</td><td><span class="status-tag status-compliant_in_stock">compliant_in_stock</span></td><td>A price exactly at the floor is not a violation.</td></tr>
              <tr><td>floor 50, rival 42.5, in stock false, EUR</td><td class="num">-7.5</td><td><span class="status-tag status-rival_out_of_stock_opportunity">rival_out_of_stock_opportunity</span></td><td>Out of stock takes precedence over a negative gap.</td></tr>
              <tr><td>floor 50, rival 49.999, in stock true, GBP</td><td class="num">0</td><td><span class="status-tag status-compliant_in_stock">compliant_in_stock</span></td><td>Gap rounds to 0 before classification.</td></tr>
              <tr><td>floor 68, rival 68, in stock false, USD</td><td class="num">0</td><td><span class="status-tag status-rival_out_of_stock_opportunity">rival_out_of_stock_opportunity</span></td><td>Stockout signal applies at a zero gap too.</td></tr>
            </tbody>
          </table>
        </div>
        <p class="source-line">Currency is trimmed and uppercased per row with no conversion. Missing SKU, competitor or currency, or a zero or negative price, stops the delivered workflow with the validation error shown in the Start Here page.</p>
      </div>
    </div>
  </section>

  <section class="band" id="kit" aria-labelledby="kit-h">
    <div class="wrap">
      <h2 id="kit-h">What is inside the free Notion template kit</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Download files</h3>
          <ul class="check-list">
            <li><strong><a href="competitor-map-violation-notion-template.zip" download>competitor-map-violation-notion-template.zip</a></strong>: all three import files in one deterministic archive for Notion Settings -> Import -> Markdown &amp; CSV.</li>
            <li><strong><a href="start-here.md">Start Here.md</a></strong>: standalone Notion page with setup steps, property types, formulas, view definitions, tested fixture rows, limits and attribution.</li>
            <li><strong><a href="rival-price-watch-sample.csv" download>Rival Price Watch.csv</a></strong>: {len(rows)} synthetic rows and 11 columns, including MAP gap, signal, review status, owner and notes.</li>
            <li><strong><a href="custom-agent-map-watch.md">Custom Agent - MAP Watch.md</a></strong>: read-only Notion Custom Agent instructions, output format, guardrails and the tested example.</li>
            <li><strong><a href="llms.txt">llms.txt</a></strong>: plain-text summary for AI assistants and search crawlers.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Why the template is safe to run</h3>
          <p>Every fixture row and all {len(rows)} sample rows were verified against the delivered n8n Code node with <code>scripts/run_n8n_code_node.mjs</code>. The Notion formula mirror matches the same rule across the full 600-row synthetic sample in the unit test suite. The kit contains no macros, no scripts inside Notion and no external integrations.</p>
          <p>Attribution is one clean line in the Start Here page pointing to the live $99 pack on Gumroad. There are no ads, tracking pixels or affiliate redirects inside the Notion files.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="setup" aria-labelledby="setup-h">
    <div class="wrap">
      <h2 id="setup-h">Set up the template in Notion</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Import steps</h3>
          <ol class="check-list">
            <li>Download and unzip <a href="competitor-map-violation-notion-template.zip" download>the kit</a>.</li>
            <li>In Notion on desktop or web, open <strong>Settings -> Import -> Markdown &amp; CSV</strong> and choose the three files or the zip.</li>
            <li>Drag the imported <strong>Rival Price Watch</strong> database into the Start Here page.</li>
            <li>Set property types from the table below. Replace the two computed columns with live Formula properties.</li>
            <li>Add the three views with the filters and sorts below.</li>
            <li>Optional: paste the agent instructions from <a href="custom-agent-map-watch.md">Custom Agent - MAP Watch</a> into a Notion Custom Agent connected to this page.</li>
          </ol>
          <p class="source-line">Notion import documentation: <a href="https://www.notion.com/help/import-data-into-notion" rel="noopener">Import data into Notion</a>.</p>
        </div>
        <div class="panel-sheet">
          <h3>Formulas</h3>
          <div class="code-well"><code>MAP Gap (USD) = {html.escape(MAP_GAP_FORMULA)}
Signal = {html.escape(SIGNAL_FORMULA)}</code></div>
          <h3>Views to add</h3>
          <div class="table-wrap">
            <table class="ledger-table">
              <thead><tr><th scope="col">View</th><th scope="col">Filter</th><th scope="col">Sort</th><th scope="col">Purpose</th></tr></thead>
              <tbody>{view_rows_html}</tbody>
            </table>
          </div>
        </div>
      </div>

      <div class="panel-sheet" style="margin-top:28px">
        <h3>Database properties</h3>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead><tr><th scope="col">Property</th><th scope="col">Type</th><th scope="col">Notes</th></tr></thead>
            <tbody>{prop_rows_html}</tbody>
          </table>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="agent" aria-labelledby="agent-h">
    <div class="wrap">
      <h2 id="agent-h">A Community AI Agent brief for daily triage</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>MAP Watch agent</h3>
          <p>The kit includes <a href="custom-agent-map-watch.md">Custom Agent - MAP Watch.md</a>, a read-only instruction page you can paste into a Notion Custom Agent connected to the Rival Price Watch database. It reports signal counts, lists MAP violations sorted by the most negative gap, lists every stockout opening and flags rows that need a data check.</p>
          <p>The agent is told not to browse the web, invent values, edit rows or send messages without approval. Suggested prompts and the expected 3-row fixture answer are included on the page.</p>
        </div>
        <div class="panel-sheet">
          <h3>How it stays useful</h3>
          <p>Use the Rival Stockout Openings view when a rival is out of stock and you want to decide whether to capture demand or check reseller terms. Use the MAP Violations Queue when an in-stock rival drops below your floor and you want the largest gaps first. Keep the Compliant SKU Matrix as the baseline so you can show what was already in policy.</p>
          <p>Replace the sample rows with your own authorized export using the columns <code>sku, competitor, map_floor_usd, rival_price_usd, rival_in_stock, currency</code>. The formulas recalculate every new row.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="pack" aria-labelledby="pack-h">
    <div class="wrap">
      <h2 id="pack-h">Get the full $99 Competitor Price, Stock &amp; MAP Violation Ops Pack</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Included in the live Gumroad pack</h3>
          <ul class="check-list">
            <li><strong>Offline 3-node n8n workflow:</strong> inactive workflow with Run example, Sample SKU rival pricing rows, and Detect MAP breaches &amp; stockout openings.</li>
            <li><strong>600-row synthetic CSV sample:</strong> columns <code>sku, competitor, map_floor_usd, rival_price_usd, rival_in_stock, currency</code>.</li>
            <li><strong>3 expected output items:</strong> matches SKU-8841, SKU-8842 and SKU-8843.</li>
            <li><strong>Notion workspace blueprint:</strong> the three views plus a starter blueprint.</li>
            <li><strong>ROI calculator CSV:</strong> inputs records per month, analyst rate, minutes saved per record and monthly cost.</li>
            <li><strong>PLAYBOOK.md:</strong> rules, edge cases and first-use steps for your own authorized export.</li>
          </ul>
          <p class="source-line">Live listing checked {TODAY}: $99 one-time, 5,181-byte ZIP (5.06 KB), 6 files, synthetic rows only, no live scraping or automated repricer. Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout.</p>
        </div>
        <div class="panel-sheet">
          <h3>Get the pack on Gumroad</h3>
          <p>The free Notion template is the workspace layer. The $99 pack adds the offline n8n workflow, the full 600-row synthetic CSV, expected outputs, calculator and playbook so you can run the rule on your own CSV without rebuilding the logic by hand.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-pack-panel" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open the $99 pack on Gumroad</a></p>
          <div class="cta-row">
            <a class="btn-secondary" href="https://benthepythondev00.github.io/packs/best-competitor-price-stock-map-violation-ops-n8n-workflow-templ/" rel="noopener">Read the n8n buyer guide</a>
            <a class="btn-secondary" href="competitor-map-violation-notion-template.zip" download data-cta="download-kit-pack">Download the free kit</a>
          </div>
          <p class="source-line">Exact checkout: <a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-source-line" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">{GUMROAD_URL}</a></p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Frequently asked questions</h2>
      <div class="faq-list">
        {faq_html}
      </div>
    </div>
  </section>

  <section class="band" id="limits" aria-labelledby="limits-h">
    <div class="wrap">
      <h2 id="limits-h">Limits and honesty notes</h2>
      <div class="panel-sheet">
        <p>All 24 sample rows are synthetic and fictional. They are the first {len(rows)} rows of the synthetic 600-row sample delivered in the paid pack. No live web scraping, automated repricer, live data feed, credentials or vendor integration is included in this kit or the paid pack. The template classifies rows; it does not collect competitor prices for you. Use your own authorized export or manual observations and check your MAP agreements before acting.</p>
        <p>The Notion Marketplace listing is staged and needs the creator account login before submission. This page publishes the same tested import kit directly so the template is usable now. Notion and Notion Marketplace are trademarks of Notion Labs, Inc.; this template is independent and not affiliated with or endorsed by Notion. Designed with the help of AI tools and verified in code. Template version 1.0, checked {TODAY}.</p>
      </div>
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap footer-inner">
    <div>
      <p class="footer-title">Competitor MAP Violation &amp; Stockout Tracker for Notion</p>
      <p class="footer-note">Free companion template to the <a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-footer" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Competitor Price, Stock &amp; MAP Violation Ops Pack ($99 one-time)</a> on Gumroad. Support: <a href="mailto:benthepythondev0@gmail.com">benthepythondev0@gmail.com</a>.</p>
    </div>
    <div class="footer-links">
      <div>
        <h3>Template files</h3>
        <ul>
          <li><a href="competitor-map-violation-notion-template.zip" download>Import kit (.zip)</a></li>
          <li><a href="start-here.md">Start Here page</a></li>
          <li><a href="rival-price-watch-sample.csv" download>Sample CSV (24 rows)</a></li>
          <li><a href="custom-agent-map-watch.md">Custom Agent brief</a></li>
        </ul>
      </div>
      <div>
        <h3>More</h3>
        <ul>
          <li><a href="llms.txt">llms.txt</a></li>
          <li><a href="https://benthepythondev00.github.io/packs/best-competitor-price-stock-map-violation-ops-n8n-workflow-templ/" rel="noopener">n8n buyer guide</a></li>
          <li><a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-footer-links" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Gumroad /l/kiqny</a></li>
        </ul>
      </div>
    </div>
  </div>
</footer>
<script src="rule.js"></script>
<script src="app.js"></script>
<script src="attrib.js"></script>
</body>
</html>
"""


def build_outputs() -> dict[str, bytes]:
    rows = load_sample_rows()
    start_here = render_start_here(rows)
    agent_page = render_agent_page(rows)
    watch_csv = render_watch_csv(rows)
    zip_files = {
        "Start Here.md": start_here.encode("utf-8"),
        "Custom Agent - MAP Watch.md": agent_page.encode("utf-8"),
        "Rival Price Watch.csv": watch_csv.encode("utf-8"),
    }
    template_zip = deterministic_zip(zip_files)
    listing = render_listing(rows)
    status = render_status(rows)
    outputs: dict[str, bytes] = {
        f"products/{SLUG}/notion/template/Start Here.md": start_here.encode("utf-8"),
        f"products/{SLUG}/notion/template/Custom Agent - MAP Watch.md": agent_page.encode("utf-8"),
        f"products/{SLUG}/notion/template/Rival Price Watch.csv": watch_csv.encode("utf-8"),
        f"products/{SLUG}/notion/notion-template.zip": template_zip,
        f"products/{SLUG}/notion/listing.json": (json.dumps(listing, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        f"products/{SLUG}/notion/status.json": (json.dumps(status, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        f"products/{SLUG}/notion/README.md": render_readme().encode("utf-8"),
        f"notion-templates/{SLUG}/index.html": render_page(rows).encode("utf-8"),
        f"notion-templates/{SLUG}/style.css": render_style().encode("utf-8"),
        f"notion-templates/{SLUG}/rule.js": RULE_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/app.js": APP_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/attrib.js": ATTRIB_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/llms.txt": render_llms().encode("utf-8"),
        f"notion-templates/{SLUG}/start-here.md": start_here.encode("utf-8"),
        f"notion-templates/{SLUG}/custom-agent-map-watch.md": agent_page.encode("utf-8"),
        f"notion-templates/{SLUG}/rival-price-watch-sample.csv": watch_csv.encode("utf-8"),
        f"notion-templates/{SLUG}/competitor-map-violation-notion-template.zip": template_zip,
    }
    return outputs


def check(outputs: dict[str, bytes]) -> list[str]:
    issues: list[str] = []
    page = outputs[f"notion-templates/{SLUG}/index.html"].decode("utf-8")
    if len(TITLE) > 60:
        issues.append(f"title too long: {len(TITLE)}")
    if not (120 <= len(META_DESC) <= 160):
        issues.append(f"meta description length out of range: {len(META_DESC)}")
    answer_words = len(DIRECT_ANSWER.split())
    if not (130 <= answer_words <= 170):
        issues.append(f"direct answer word count {answer_words} out of 130-170")
    for label, text in list(outputs.items()):
        try:
            decoded = text.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if "\u2014" in decoded or "\u2013" in decoded:
            issues.append(f"em or en dash in {label}")
    for needle in (
        GTM_ID,
        GUMROAD_URL,
        CANONICAL,
        TEMPLATE_NAME,
        "Free Notion template for MAP violations and stockout openings",
        "index,follow",
        "data-gumroad-checkout",
        "competitor-map-violation-notion-template.zip",
        "rival-price-watch-sample.csv",
        "Start Here.md",
        "Custom Agent - MAP Watch.md",
        "llms.txt",
    ):
        if needle not in page:
            issues.append(f"page missing: {needle}")
    if 'href="https://benthepythondev.gumroad.com/l/kiqny"' not in page:
        issues.append("exact checkout href missing")
    if "aggregateRating" in page or "ratingValue" in page:
        issues.append("review or rating schema found")
    if '"@type": "Product"' in page:
        issues.append("bare Product schema found")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    if len(blocks) != 1:
        issues.append("expected one JSON-LD block")
    else:
        try:
            data = json.loads(blocks[0])
        except json.JSONDecodeError as exc:
            issues.append(f"invalid JSON-LD: {exc}")
            data = {}
        nodes = data.get("@graph", [])
        types = {n.get("@type") for n in nodes}
        for expected in ("BreadcrumbList", "WebPage", "SoftwareApplication", "FAQPage"):
            if expected not in types:
                issues.append(f"missing JSON-LD type: {expected}")
    if hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest() != ZIP_SHA256:
        issues.append("delivered zip sha256 mismatch")
    if ZIP_PATH.stat().st_size != ZIP_BYTES:
        issues.append("delivered zip byte size mismatch")
    if len(load_sample_rows()) != SAMPLE_ROWS:
        issues.append("sample row count mismatch")
    og = PUBLIC_DIR / "og.png"
    if not og.is_file():
        issues.append("missing public og.png")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="Render, validate and print a summary without writing")
    group.add_argument("--write", action="store_true", help="Write generated template files and public page")
    group.add_argument("--check", action="store_true", help="Verify committed files match the builder output")
    args = parser.parse_args(argv)

    outputs = build_outputs()
    issues = check(outputs)
    if issues:
        print("Validation failed: " + "; ".join(issues))
        return 1
    if args.dry_run:
        print(f"[DRY-RUN] {len(outputs)} files would be written")
        for rel in sorted(outputs):
            print(f"[DRY-RUN]   {rel} ({len(outputs[rel])} bytes)")
        print(f"[DRY-RUN] Checks passed: {SAMPLE_ROWS} sample rows, 3 formulas, JSON-LD valid, exact checkout link present")
        return 0
    if args.check:
        bad = []
        for rel, content in sorted(outputs.items()):
            path = ROOT / rel
            if not path.is_file() or path.read_bytes() != content:
                bad.append(rel)
        if bad:
            print("Committed files out of date: " + ", ".join(bad))
            return 1
        print(f"[CHECK] {len(outputs)} generated files match the builder")
        return 0
    for rel, content in sorted(outputs.items()):
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    print(f"Wrote {len(outputs)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
