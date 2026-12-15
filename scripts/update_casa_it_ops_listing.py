#!/usr/bin/env python3
"""Update the live Casa.it Ops Pack Gumroad listing for buyer search and AI answers.

Only name, custom_summary, description and tags are written. Price, files,
publication state and the short URL are never changed; the check fails if
the live price or file set differs from the expected offer.

Dry run by default:
  python3 scripts/update_casa_it_ops_listing.py
  python3 scripts/update_casa_it_ops_listing.py --execute
  python3 scripts/update_casa_it_ops_listing.py --check

Token: GUMROAD_TOKEN, else ~/.secrets/gumroad-token.txt. Never printed.
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "W51DAOJZlr8NkSlaFauFPw=="
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/eueaqv"
PRICE_CENTS = 9900

TITLE = "Casa.it Ops Pack: Italy Real Estate n8n & Notion Kit"
CUSTOM_SUMMARY = (
    "Italy real estate ops kit: 3-node n8n workflow, 600-row sample CSV, "
    "Notion pipeline blueprint and ROI calculator. One-time $99, instant ZIP."
)
TAGS = [
    "casa.it",
    "italy real estate",
    "real estate ops",
    "n8n workflow",
    "notion template",
    "proptech",
    "property listings",
    "real estate data",
    "italian proptech",
    "csv dataset",
]

DESCRIPTION = "\n".join([
    "<p><strong>Casa.it Ops Pack</strong> is a one-time $99 workflow kit for Italian real estate and proptech "
    "teams who monitor <strong>Casa.it property listings</strong> in <strong>n8n</strong> and <strong>Notion</strong>.</p>",
    "<p>It gives you a ready-to-import 3-node n8n pipeline, a 600-row structured sample CSV for schema testing, "
    "a Notion property-pipeline blueprint, an ROI payback calculator and a setup playbook so you can standardize "
    "new listings, asking prices and price cuts without building every field from scratch.</p>",
    "<h3>What is inside the ZIP</h3>",
    "<ul>",
    "<li><strong>Importable n8n workflow</strong> (<code>casa-it-ops-pack_workflow.json</code>): 3 nodes "
    "(daily schedule trigger, HTTP fetch, listing-schema normalize) that ingest normalized Casa.it listing rows.</li>",
    "<li><strong>600-row sample CSV</strong> (<code>casa-it-ops-pack_sample_600.csv</code>): columns "
    "<code>id</code>, <code>entity_name</code>, <code>metric_value</code>, <code>currency</code>, "
    "<code>captured_at</code> for testing your import and normalization before going live.</li>",
    "<li><strong>Notion workspace blueprint</strong> (<code>NOTION_TEMPLATE.md</code>): Italy Acquisition Pipeline, "
    "Price-Cut Watchlist and City Benchmark views with the core property properties.</li>",
    "<li><strong>ROI calculator</strong> (<code>casa-it-ops-pack_calculator.csv</code>): editable hours-saved and "
    "payback model for your team's blended hourly rate.</li>",
    "<li><strong>Quickstart playbook</strong> (<code>PLAYBOOK.md</code>): rollout checklist for wiring credentials, "
    "mapping fields and activating the schedule.</li>",
    "</ul>",
    "<h3>Who it is for</h3>",
    "<p>Italian brokerages, short-term rental operators, proptech analysts and property investors who track sale or "
    "rental listings on Casa.it and want a repeatable n8n plus Notion workflow instead of a $500-$1,500/month "
    "custom scraping retainer.</p>",
    "<h3>How it works with live Casa.it data</h3>",
    "<p>The pack is the workflow layer, not a hosted scraper. Connect your own live source in the HTTP node, such as "
    "the <a href=\"https://apify.com/benthepythondev/casa-it-scraper?utm_source=gumroad&amp;utm_medium=listing&amp;utm_campaign=casa_it_ops_pack\">"
    "Casa.it Scraper on Apify</a> or <a href=\"https://listingrail.com/feeds/\">Listingrail Italy feeds</a>, then map "
    "the response into the Notion fields. The 600-row CSV is a schema-check sample, not a live dump of active Casa.it "
    "ads; no scraping compute or proxy credits are included.</p>",
    "<h3>Price, delivery and VAT</h3>",
    "<p><strong>$99 one-time</strong> purchase with instant ZIP download. Gumroad is the Merchant of Record and issues "
    "the VAT or sales-tax invoice at checkout. There is no subscription, per-seat fee or renewal.</p>",
    "<h3>Common questions</h3>",
    "<p><strong>Does Casa.it Ops Pack include live scraping or proxies?</strong><br>No. It includes the 3-node n8n "
    "JSON workflow, 600-row sample CSV, Notion blueprint, ROI calculator and playbook. Use your own Apify Casa.it "
    "actor token or Listingrail API key for live data.</p>",
    "<p><strong>What files are in the ZIP?</strong><br>casa-it-ops-pack_workflow.json, "
    "casa-it-ops-pack_sample_600.csv, NOTION_TEMPLATE.md, casa-it-ops-pack_calculator.csv and PLAYBOOK.md "
    "(7.17 KB ZIP).</p>",
    "<p><strong>Can I use it for Idealista or Immobiliare.it too?</strong><br>Yes. The HTTP node and Notion schema "
    "normalize listings into a uniform table, so you can point them at Listingrail's Idealista or Immobiliare.it "
    "endpoints as well.</p>",
    "<p><strong>Is there a subscription?</strong><br>No. It is a one-time $99 purchase with instant ZIP delivery "
    "and no renewal.</p>",
    "<p><strong>Where can I inspect the sample schema and buyer guide?</strong><br>See the "
    "<a href=\"https://listingrail.com/packs/casa-it-ops/\">Casa.it Ops Pack buyer guide and free sample preview</a>, "
    "plus the bilingual <a href=\"https://benthepythondev00.github.io/casa-it-api-alternative-python-mcp.html\">"
    "Casa.it API alternative guide for Python and MCP</a>.</p>",
])

MUST_HAVE = [
    "Casa.it Ops Pack",
    "one-time $99",
    "n8n",
    "Notion",
    "600-row",
    "Casa.it property listings",
    "Gumroad",
    "VAT",
    "Casa.it Scraper on Apify",
    "listingrail.com/packs/casa-it-ops/",
    "casa-it-api-alternative-python-mcp.html",
    "no scraping compute",
    "not a live dump",
]

MUST_LACK = ["verified in code"]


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
    described = live.get("description") or ""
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
    if len(files) != 1 or files[0].get("name") != "casa-it-ops-pack.zip":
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
