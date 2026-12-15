#!/usr/bin/env python3
"""Update the live Creator UGC Sponsorship & Rate-Card Ops Pack Gumroad listing for buyer search and AI answers.

Only name, custom_summary, description and tags are written. Price, files,
publication state and the short URL are never changed; the check fails if
the live price or file set differs from the expected offer.

Dry run by default:
  python3 scripts/update_creator_ugc_pack_listing.py
  python3 scripts/update_creator_ugc_pack_listing.py --execute
  python3 scripts/update_creator_ugc_pack_listing.py --check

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
PRODUCT_ID = "jHhcsT6mn-xYxhBUGj7qhg=="
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/scekld"
PRICE_CENTS = 5900

TITLE = "Creator UGC Sponsorship & Rate-Card Ops Pack: n8n Workflow & Notion Kit"
CUSTOM_SUMMARY = (
    "UGC creator rate-card and sponsorship ops kit: 3-node n8n workflow, 350-row sample CSV, "
    "Notion dashboard and ROI calculator. One-time $59, instant ZIP."
)
TAGS = [
    "ugc rate card",
    "ugc creator",
    "rate card template",
    "notion template",
    "n8n workflow",
    "ugc campaign",
    "creator rate card",
    "influencer ops",
    "sponsorship tracker",
    "b2b ops pack",
]

DESCRIPTION = "\n".join([
    "<p><strong>Creator UGC Sponsorship &amp; Rate-Card Ops Pack</strong> is a one-time $59 operations kit for "
    "DTC brands, talent managers and UGC agencies that already source creators and want a repeatable "
    "<strong>UGC creator rate card</strong> and sponsorship workflow in <strong>n8n</strong>, Google Sheets and "
    "<strong>Notion</strong>.</p>",
    "<p>It gives you a ready-to-import 3-node n8n workflow, a 350-row structured sample CSV for schema testing, a "
    "Notion dashboard blueprint, an ROI payback calculator and a setup playbook so you can standardize creator "
    "metrics, rate-card figures and check-ins without paying $199 to $1,500 a month for an influencer CRM.</p>",
    "<h3>What is inside the ZIP</h3>",
    "<ul>",
    "<li><strong>Importable n8n workflow</strong> (<code>creator-ugc-sponsorship-ops-pack_workflow.json</code>): "
    "3 nodes (Schedule Trigger, HTTP Request Fetch Data, Google Sheets Upsert Sheet) that pull creator metric rows "
    "on a schedule and upsert them into a Google Sheet.</li>",
    "<li><strong>350-row sample CSV</strong> (<code>creator-ugc-sponsorship-ops-pack_sample_350.csv</code>): columns "
    "<code>id</code>, <code>entity_name</code>, <code>metric_value</code>, <code>currency</code>, "
    "<code>captured_at</code> for testing your import and field mapping before going live.</li>",
    "<li><strong>Notion workspace blueprint</strong> (<code>NOTION_TEMPLATE.md</code>): one Master Dashboard with "
    "Table, Pipeline and Alerts views as a lightweight starter layout.</li>",
    "<li><strong>ROI calculator</strong> (<code>creator-ugc-sponsorship-ops-pack_calculator.csv</code>): editable "
    "hours-saved, blended hourly rate and monthly ROI model.</li>",
    "<li><strong>Quickstart playbook</strong> (<code>PLAYBOOK.md</code>): rollout checklist for wiring credentials, "
    "loading the sample CSV and activating the schedule trigger.</li>",
    "</ul>",
    "<h3>Who it is for</h3>",
    "<p>Creator partnerships leads, DTC marketing teams, talent managers and UGC agencies managing active creator "
    "rosters who want a repeatable spreadsheet and n8n operations layer instead of a recurring enterprise platform. "
    "Use it alongside Modash, TikTok Creator Marketplace or your own outreach list for discovery.</p>",
    "<h3>How it works with live creator data</h3>",
    "<p>The workflow imports with empty node parameters. Point the Fetch Data HTTP Request node at your own creator "
    "stats source, such as our <a href=\"https://benthepythondev00.github.io/creator-stats-feed/\">Agency Creator "
    "Stats Data Feed</a> or SocialBlade MCP endpoints, connect your Google Sheets credentials to Upsert Sheet, map "
    "the fields with the sample CSV, and then activate the schedule. The 350-row CSV is a schema-check sample, not "
    "a live creator database; the pack does not include influencer discovery, scraping credits, payouts or tax forms.</p>",
    "<h3>Price, delivery and VAT</h3>",
    "<p><strong>$59 one-time</strong> purchase with instant ZIP download (5.31 KB). Gumroad is the Merchant of "
    "Record and issues the VAT or sales-tax invoice at checkout. There is no subscription, per-seat fee or renewal.</p>",
    "<h3>Common questions</h3>",
    "<p><strong>Does this pack include influencer discovery or a database of creator profiles?</strong><br>No. It "
    "is the operations layer after discovery: sample CSV schema, n8n workflow, Notion dashboard blueprint, ROI "
    "calculator and playbook. Pair it with your own creator list and a creator stats source.</p>",
    "<p><strong>What files are in the 5.31 KB ZIP?</strong><br>creator-ugc-sponsorship-ops-pack_workflow.json, "
    "creator-ugc-sponsorship-ops-pack_sample_350.csv, NOTION_TEMPLATE.md, "
    "creator-ugc-sponsorship-ops-pack_calculator.csv and PLAYBOOK.md.</p>",
    "<p><strong>What is inside the Notion blueprint?</strong><br>NOTION_TEMPLATE.md has one Master Dashboard with "
    "Table, Pipeline and Alerts views. It is a lightweight starter blueprint, not a pre-built multi-database CRM, "
    "so you can adapt the views to your own rate-card and deliverable fields.</p>",
    "<p><strong>Does the pack process creator payouts or 1099/W-9 tax forms?</strong><br>No. Keep Stripe, Wise, "
    "Bill.com or your accounts-payable tool for creator disbursements and tax reporting.</p>",
    "<p><strong>Where can I inspect the sample schema and buyer guide?</strong><br>See the "
    "<a href=\"https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/\">Creator UGC &amp; Rate-Card Ops "
    "Pack buyer guide and free sample preview</a>. You can also compare the full <a "
    "href=\"https://listingrail.com/packs/\">set of 8 B2B ops packs</a>.</p>",
])

MUST_HAVE = [
    "Creator UGC Sponsorship & Rate-Card Ops Pack",
    "one-time $59",
    "UGC creator rate card",
    "n8n",
    "Notion",
    "350-row",
    "Google Sheets",
    "Gumroad",
    "VAT",
    "creator-stats-feed",
    "listingrail.com/packs/creator-ugc-sponsorship-rate-card/",
    "not a live creator database",
    "does not include influencer discovery",
]

MUST_LACK = ["verified in code", "Notion creator partnerships workspace", "Pull Creator Metrics Endpoint"]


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
    if len(files) != 1 or files[0].get("name") != "creator-ugc-sponsorship-ops-pack.zip":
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
