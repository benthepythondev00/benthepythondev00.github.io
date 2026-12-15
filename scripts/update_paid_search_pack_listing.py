#!/usr/bin/env python3
"""Update the live Paid Search Negative-Keyword & CRO Pack Gumroad listing for buyer search and AI answers.

Only name, custom_summary, description and tags are written. Price, files,
publication state and the short URL are never changed; the check fails if
the live price or file set differs from the expected offer.

Dry run by default:
  python3 scripts/update_paid_search_pack_listing.py
  python3 scripts/update_paid_search_pack_listing.py --execute
  python3 scripts/update_paid_search_pack_listing.py --check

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
PRODUCT_ID = "wTeGPtt74dBPLR2NwXf1ug=="
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/bdogoth"
PRICE_CENTS = 6900

TITLE = "Paid Search Negative-Keyword & CRO Pack: n8n Workflow & Notion"
CUSTOM_SUMMARY = (
    "Negative-keyword and CRO ops kit: 3-node n8n workflow template, 700-row sample CSV, "
    "Notion dashboard and ROI calculator. One-time $69, instant ZIP."
)
TAGS = [
    "negative keyword",
    "paid search",
    "google ads",
    "ppc automation",
    "n8n workflow",
    "notion template",
    "cro checklist",
    "ppc audit",
    "csv dataset",
    "b2b ops pack",
]

DESCRIPTION = "\n".join([
    "<p><strong>Paid Search Negative-Keyword &amp; CRO Pack</strong> is a one-time $69 operations kit for "
    "PPC managers, paid search agencies and performance marketing teams that want a repeatable "
    "<strong>Google Ads negative keyword</strong> and conversion-rate optimization workflow in "
    "<strong>n8n</strong>, Google Sheets and <strong>Notion</strong>.</p>",
    "<p>It gives you a ready-to-import 3-node n8n workflow template, a 700-row structured sample CSV for "
    "schema testing, a Notion dashboard blueprint, an ROI calculator and a setup playbook so you can "
    "organize negative-keyword candidates, search-term reviews and landing-page CRO checks without a "
    "$129 to $209 a month PPC subscription.</p>",
    "<h3>What is inside the 8.6 KB ZIP</h3>",
    "<ul>",
    "<li><strong>Importable n8n workflow</strong> (<code>paid-search-neg-keyword-cro-pack_workflow.json</code>): "
    "3 nodes (Schedule Trigger, Fetch Data HTTP Request, Upsert Sheet Google Sheets) wired in order. The JSON "
    "imports inactive with empty node parameters so you connect your own paid-search data source and Google "
    "Sheets credentials.</li>",
    "<li><strong>700-row sample CSV</strong> (<code>paid-search-neg-keyword-cro-pack_sample_700.csv</code>): columns "
    "<code>id</code>, <code>entity_name</code>, <code>metric_value</code>, <code>currency</code>, "
    "<code>captured_at</code> for testing your import and field mapping before going live.</li>",
    "<li><strong>Notion workspace blueprint</strong> (<code>NOTION_TEMPLATE.md</code>): one Master Dashboard with "
    "Table, Pipeline and Alerts views as a lightweight starter layout.</li>",
    "<li><strong>ROI calculator</strong> (<code>paid-search-neg-keyword-cro-pack_calculator.csv</code>): editable "
    "model with 700 monthly records, a $65 hourly analyst rate and 14 hours saved per month ($910 default "
    "monthly estimate).</li>",
    "<li><strong>Quickstart playbook</strong> (<code>PLAYBOOK.md</code>): rollout checklist for wiring credentials, "
    "loading the sample CSV and activating the schedule trigger.</li>",
    "</ul>",
    "<h3>Who it is for</h3>",
    "<p>Paid search managers, performance marketing teams and PPC agencies tracking negative-keyword lists, "
    "search-term reviews and landing-page CRO fixes who want a self-owned n8n plus Google Sheets workflow "
    "instead of a recurring PPC suite. Use it alongside Google Ads and your own search-term export.</p>",
    "<h3>How it works with live paid-search data</h3>",
    "<p>The pack is the workflow and operations layer, not a hosted PPC platform. Export the Google Ads "
    "search-terms report as CSV or point the Fetch Data HTTP Request node at an endpoint you control, map the "
    "response into your Google Sheets columns, test the mapping with the 700-row sample CSV, connect Google "
    "Sheets credentials to Upsert Sheet and activate the schedule. The 700-row CSV is a schema-check sample with "
    "placeholder rows, not a live dump of Google Ads search terms; no Google Ads API token, scraping compute or "
    "API keys are included. Google Ads is a trademark of Google LLC; this independent kit is not affiliated with "
    "or endorsed by Google.</p>",
    "<h3>Price, delivery and VAT</h3>",
    "<p><strong>$69 one-time</strong> purchase with instant ZIP download (8.6 KB). Gumroad is the Merchant of "
    "Record and issues the VAT or sales-tax invoice at checkout. There is no subscription, per-seat fee or "
    "renewal.</p>",
    "<h3>Common questions</h3>",
    "<p><strong>Does this pack connect to Google Ads or apply negative keywords automatically?</strong><br>No. "
    "It includes a 3-node n8n workflow template that imports inactive with empty node parameters. Connect your "
    "own Google Ads search-term export or HTTP endpoint and Google Sheets credential before activating it.</p>",
    "<p><strong>What files are in the 8.6 KB ZIP?</strong><br>paid-search-neg-keyword-cro-pack_workflow.json, "
    "paid-search-neg-keyword-cro-pack_sample_700.csv, NOTION_TEMPLATE.md, "
    "paid-search-neg-keyword-cro-pack_calculator.csv and PLAYBOOK.md.</p>",
    "<p><strong>Is the 700-row CSV live Google Ads search-term data?</strong><br>No. It is a structured sample "
    "dataset with five schema-check columns (id, entity_name, metric_value, currency, captured_at) and "
    "placeholder rows for import and field-mapping tests.</p>",
    "<p><strong>What is inside the Notion blueprint?</strong><br>NOTION_TEMPLATE.md has one Master Dashboard with "
    "Table, Pipeline and Alerts views. It is a lightweight starter blueprint, not a pre-built multi-database PPC "
    "CRM, so you can adapt the views to your own negative-keyword lists and CRO checks.</p>",
    "<p><strong>Is there a subscription?</strong><br>No. It is a one-time $69 purchase with instant ZIP delivery "
    "and no renewal.</p>",
    "<p><strong>Where can I inspect the sample schema and buyer guide?</strong><br>See the "
    "<a href=\"https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/\">Paid Search Negative-Keyword "
    "&amp; CRO Pack buyer guide and free sample preview</a>, the official "
    "<a href=\"https://support.google.com/google-ads/answer/2453972\">Google Ads negative keywords reference</a>, "
    "and the <a href=\"https://n8n.io/workflows/15385-analyze-google-ads-search-terms-and-get-negative-keyword-suggestions-with-openai-gpt-54-mini/\">"
    "n8n community search-term analysis template</a>.</p>",
])

MUST_HAVE = [
    "Paid Search Negative-Keyword & CRO Pack",
    "one-time $69",
    "Google Ads negative keyword",
    "n8n",
    "Notion",
    "700-row",
    "Google Sheets",
    "Gumroad",
    "VAT",
    "listingrail.com/packs/paid-search-negative-keyword-cro-pack/",
    "not a live dump of Google Ads search terms",
    "not affiliated with or endorsed by Google",
]

MUST_LACK = ["verified in code", "AI tools", "8-node", "auto-apply negative keywords"]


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
    if len(files) != 1 or files[0].get("name") != "paid-search-neg-keyword-cro-pack.zip":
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
