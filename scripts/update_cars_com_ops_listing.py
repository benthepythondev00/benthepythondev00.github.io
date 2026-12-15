#!/usr/bin/env python3
"""Update the live Cars.com Ops Pack Gumroad listing for buyer search and AI answers.

Only name, custom_summary, description and tags are written. Price, files,
publication state and the short URL are never changed; the check fails if
the live price or file set differs from the expected offer.

Dry run by default:
  python3 scripts/update_cars_com_ops_listing.py
  python3 scripts/update_cars_com_ops_listing.py --execute
  python3 scripts/update_cars_com_ops_listing.py --check

Token: GUMROAD_TOKEN, else ~/.secrets/gumroad-token.txt. Never printed.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "_dcET_oer4BupeAslinFmw=="
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/bcqxup"
PRICE_CENTS = 5900

TITLE = "Cars.com Ops Pack: Vehicle Data n8n Workflow & Notion Kit"
CUSTOM_SUMMARY = (
    "Cars.com vehicle data ops kit: 3-node n8n workflow, 400-row sample CSV, "
    "Notion dashboard blueprint and ROI calculator. One-time $59, instant ZIP."
)
TAGS = [
    "cars.com",
    "cars.com scraper",
    "vehicle data",
    "car dealership",
    "n8n workflow",
    "notion template",
    "csv dataset",
    "car price tracking",
    "auto inventory",
    "b2b ops pack",
]

DESCRIPTION = "\n".join([
    "<p><strong>Cars.com Ops Pack</strong> is a one-time $59 operations kit for automotive data teams and "
    "dealership analysts who collect <strong>Cars.com vehicle listings</strong> and want a repeatable "
    "<strong>n8n</strong>, Google Sheets and <strong>Notion</strong> workflow.</p>",
    "<p>It gives you a ready-to-import 3-node n8n workflow, a 400-row structured sample CSV for schema testing, "
    "a Notion dashboard blueprint, an ROI calculator and a setup playbook so you can normalize vehicle rows and "
    "track prices without rebuilding a spreadsheet from scratch.</p>",
    "<h3>What is inside the ZIP</h3>",
    "<ul>",
    "<li><strong>Importable n8n workflow</strong> (<code>cars-com-ops-pack_workflow.json</code>): 3 nodes "
    "(Schedule Trigger, HTTP Request Fetch Data, Google Sheets Upsert Sheet) wired in order. The JSON imports "
    "inactive with empty node parameters so you connect your own data source and Google Sheets credentials.</li>",
    "<li><strong>400-row sample CSV</strong> (<code>cars-com-ops-pack_sample_400.csv</code>): columns "
    "<code>id</code>, <code>entity_name</code>, <code>metric_value</code>, <code>currency</code>, "
    "<code>captured_at</code> for testing your import and field mapping before going live.</li>",
    "<li><strong>Notion workspace blueprint</strong> (<code>NOTION_TEMPLATE.md</code>): one Master Dashboard "
    "with Table, Pipeline and Alerts views as a lightweight starter layout.</li>",
    "<li><strong>ROI calculator</strong> (<code>cars-com-ops-pack_calculator.csv</code>): editable model with "
    "400 monthly records, a $65 hourly analyst rate and 14 hours saved per month ($910 default monthly "
    "estimate).</li>",
    "<li><strong>Quickstart playbook</strong> (<code>PLAYBOOK.md</code>): rollout checklist for wiring "
    "credentials, loading the sample CSV and activating the schedule trigger.</li>",
    "</ul>",
    "<h3>Who it is for</h3>",
    "<p>Automotive marketplaces, dealership groups, used-car analysts and data teams tracking Cars.com "
    "inventory, asking prices and price changes who want a self-owned n8n plus Google Sheets workflow instead "
    "of a recurring data platform.</p>",
    "<h3>How it works with live Cars.com data</h3>",
    "<p>The pack is the workflow and operations layer, not a hosted scraper. Point the Fetch Data HTTP Request "
    "node at your own live source, such as the <a href=\"https://apify.com/benthepythondev/cars-com-scraper"
    "?utm_source=gumroad&amp;utm_medium=listing&amp;utm_campaign=cars_com_ops_pack\">Cars.com Scraper on "
    "Apify</a> or your own endpoint, map the response into your sheet columns, connect Google Sheets to Upsert "
    "Sheet and activate the schedule. The 400-row CSV is a schema-check sample, not a live dump of Cars.com "
    "listings; no scraping compute, proxies or API keys are included. Cars.com is a trademark of its owner; "
    "this independent kit is not affiliated with or endorsed by Cars.com.</p>",
    "<h3>Price, delivery and VAT</h3>",
    "<p><strong>$59 one-time</strong> purchase with instant ZIP download (5.39 KB). Gumroad is the Merchant of "
    "Record and issues the VAT or sales-tax invoice at checkout. There is no subscription, per-seat fee or "
    "renewal.</p>",
    "<h3>Common questions</h3>",
    "<p><strong>Does Cars.com Ops Pack include live scraping or proxies?</strong><br>No. It includes the "
    "3-node n8n JSON workflow, 400-row sample CSV, Notion dashboard blueprint, ROI calculator and setup "
    "playbook. Use your own Apify Cars.com actor token or HTTP endpoint for live data.</p>",
    "<p><strong>What files are in the 5.39 KB ZIP?</strong><br>cars-com-ops-pack_workflow.json, "
    "cars-com-ops-pack_sample_400.csv, NOTION_TEMPLATE.md, cars-com-ops-pack_calculator.csv and "
    "PLAYBOOK.md.</p>",
    "<p><strong>Is the n8n workflow ready to run as-is?</strong><br>The workflow has three wired nodes "
    "(Schedule Trigger, Fetch Data HTTP Request and Upsert Sheet Google Sheets) and imports inactive with empty "
    "node parameters. Connect your HTTP source and Google Sheets credentials, map fields, then activate it.</p>",
    "<p><strong>What is inside the Notion blueprint?</strong><br>NOTION_TEMPLATE.md is a lightweight starter "
    "with one Master Dashboard and three views (Table, Pipeline and Alerts), not a pre-built multi-database "
    "CRM.</p>",
    "<p><strong>Does the pack track dealer inventory or price drops for me?</strong><br>No. It supplies the "
    "workflow, schema sample, Notion starter and ROI model. Tracking coverage and price-drop logic depend on "
    "the data source you connect and how you map its fields in n8n.</p>",
    "<p><strong>Is there a subscription?</strong><br>No. It is a one-time $59 purchase with instant ZIP delivery "
    "and no renewal.</p>",
    "<p><strong>Where can I inspect the sample schema and buyer guide?</strong><br>See the "
    "<a href=\"https://listingrail.com/packs/cars-com-ops/\">Cars.com Ops Pack buyer guide and free sample "
    "preview</a>, plus the <a href=\"https://benthepythondev00.github.io/skills/apify-cars-com/SKILL.md\">"
    "Cars.com Scraper agent skill</a> for input and output fields.</p>",
])

MUST_HAVE = [
    "Cars.com Ops Pack",
    "one-time $59",
    "Cars.com vehicle listings",
    "n8n",
    "Notion",
    "400-row",
    "Google Sheets",
    "Gumroad",
    "VAT",
    "Cars.com Scraper on Apify",
    "listingrail.com/packs/cars-com-ops/",
    "not a live dump",
    "not affiliated with or endorsed by Cars.com",
]

MUST_LACK = ["verified in code", "Pull Vehicle Listings Endpoint", "8-node"]


def token() -> str:
    env = os.environ.get("GUMROAD_TOKEN")
    if env:
        return env.strip()
    return (Path.home() / ".secrets" / "gumroad-token.txt").read_text().strip()


def request(method: str, path: str, pairs: list[tuple[str, str]] | None = None) -> dict:
    data = None
    headers = {"Authorization": f"Bearer {token()}"}
    if pairs is not None:
        data = urllib.parse.urlencode(pairs).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def product() -> dict:
    return request("GET", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}")["product"]


def planned() -> dict:
    return {"name": TITLE, "custom_summary": CUSTOM_SUMMARY, "description": DESCRIPTION, "tags": TAGS}


def live_values(product_json: dict) -> dict:
    return {
        "name": product_json.get("name"),
        "custom_summary": product_json.get("custom_summary"),
        "description": product_json.get("description"),
        "tags": product_json.get("tags") or [],
    }


def file_identity(product_json: dict) -> list[tuple]:
    # Gumroad signs each file URL per GET, so compare the stable file identity only.
    return [
        (f.get("id"), f.get("name"), f.get("size"))
        for f in product_json.get("files") or []
    ]


def findings(live: dict) -> list[str]:
    out: list[str] = []
    if live.get("name") != TITLE:
        out.append(f"name is {live.get('name')!r}")
    if live.get("custom_summary") != CUSTOM_SUMMARY:
        out.append("custom_summary differs")
    described = html.unescape(live.get("description") or "")
    missing = [phrase for phrase in MUST_HAVE if phrase not in described]
    if missing:
        out.append(f"description is missing: {missing}")
    for phrase in MUST_LACK:
        if phrase in described:
            out.append(f"description still contains: {phrase!r}")
    if sorted(live.get("tags") or []) != sorted(TAGS):
        out.append(f"tags are {live.get('tags')}, expected {TAGS}")
    if int(live.get("price") or 0) != PRICE_CENTS:
        out.append(f"price is {live.get('price')} cents, expected {PRICE_CENTS}")
    if not live.get("published"):
        out.append("product is not published")
    files = live.get("files") or []
    if len(files) != 1 or files[0].get("name") != "cars-com-ops-pack.zip":
        out.append(f"files are {[(f.get('name'), f.get('size')) for f in files]}")
    if live.get("short_url") != PRODUCT_URL:
        out.append(f"short_url is {live.get('short_url')!r}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--execute", action="store_true", help="write name, custom_summary, description and tags")
    parser.add_argument("--check", action="store_true", help="read-only: exit 1 when the live listing differs")
    args = parser.parse_args(argv)

    if args.check:
        bad = findings(product())
        print("PASS" if not bad else "FAIL")
        for finding in bad:
            print(f"  - {finding}")
        return 0 if not bad else 1

    before = product()
    if not args.execute:
        print(json.dumps({
            "product": PRODUCT_URL,
            "current": {k: (v if k != "description" else f"{len(v or '')} chars") for k, v in live_values(before).items()},
            "would_write": {k: (v if k != "description" else f"{len(v)} chars") for k, v in planned().items()},
            "unchanged": {"price": before.get("price"), "published": before.get("published"),
                          "files": [(f.get("name"), f.get("size")) for f in before.get("files") or []]},
        }, indent=2, ensure_ascii=False))
        return 0

    pairs = [
        ("name", TITLE),
        ("custom_summary", CUSTOM_SUMMARY),
        ("description", DESCRIPTION),
    ] + [("tags[]", tag) for tag in TAGS]
    out = request("PUT", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}", pairs)
    if not out.get("success"):
        raise SystemExit(f"Gumroad refused the update: {out.get('message') or out}")
    after = product()
    report = {
        "product": PRODUCT_URL,
        "name": after.get("name"),
        "custom_summary": after.get("custom_summary"),
        "tags": after.get("tags"),
        "price": after.get("price"),
        "published": after.get("published"),
        "files_unchanged": file_identity(after) == file_identity(before),
        "findings": findings(after),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if not report["findings"] and report["files_unchanged"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
