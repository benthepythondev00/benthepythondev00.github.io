#!/usr/bin/env python3
"""Publish the FMCSA Freight Broker Intake & Carrier Ops Pack ZIP, title, description and tags to Gumroad.

The live listing https://benthepythondev.gumroad.com/l/wycmc previously sold a 7.4 KB ZIP of generic
placeholder rows, empty n8n node parameters and a three-line Notion file. This script uploads the
rebuilt pack from scripts/build_fmcsa_freight_broker_pack.py, keeps the $99 price untouched, and writes
buyer-facing copy built only from facts the ZIP and the buyer guide verify.

  python3 scripts/update_fmcsa_freight_broker_listing.py            # dry run: show planned writes
  python3 scripts/update_fmcsa_freight_broker_listing.py --execute  # upload ZIP and update listing
  python3 scripts/update_fmcsa_freight_broker_listing.py --check    # read-only verification

Token: GUMROAD_TOKEN, else ~/.secrets/gumroad-token.txt. Never printed.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_fmcsa_freight_broker_pack as pack  # noqa: E402

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "iI_kgxryP2lcjV7uaH6yhA=="
LISTING_URL = pack.LISTING_URL
TITLE = "FMCSA Freight Broker Intake & Carrier Vetting Ops Pack"
PRICE_CENTS = 9900
ZIP_PATH = pack.ZIP_PATH
FILE_NAME = pack.PACK_FILES[pack.SAMPLE_CSV].replace("_sample_600.csv", ".zip")
GUIDE_URL = pack.GUIDE_URL
SUPPORT_EMAIL = pack.SUPPORT_EMAIL
TAGS = [
    "fmcsa compliance",
    "freight broker",
    "carrier vetting",
    "carrier onboarding",
    "n8n workflow",
    "csv dataset",
    "notion template",
    "trucking ops",
]
OPENING = (
    f"{TITLE} is a $99 one-time n8n workflow, 600-row carrier vetting CSV, "
    "Notion tracker and ROI calculator."
)
MUST_HAVE = [
    TITLE,
    "$99",
    "600-row",
    "17 columns",
    "7-node",
    "60-day money-back guarantee",
    SUPPORT_EMAIL,
    GUIDE_URL,
    "synthetic",
    "Descartes MyCarrierPortal",
    "$500",
    "not legal advice",
]
MUST_NOT_HAVE = [
    "pre-wired",
    "verified in code",
    "live FMCSA leads",
    "guaranteed approval",
    "lifetime updates",
    "AI tools",
]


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
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:400]
        raise SystemExit(f"Gumroad refused {method} {path}: HTTP {exc.code} {body}") from exc


def product() -> dict:
    return request("GET", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}")["product"]


def upload(path: Path) -> str:
    pre = request("POST", "/files/presign", [("filename", path.name), ("file_size", str(path.stat().st_size))])
    if not pre.get("success"):
        raise SystemExit(f"presign refused {path.name}: {pre.get('message')}")
    parts: list[tuple[str, str]] = []
    blob = path.read_bytes()
    for part in pre.get("parts") or []:
        put = urllib.request.Request(part["presigned_url"], data=blob, method="PUT")
        with urllib.request.urlopen(put, timeout=300) as resp:
            etag = (resp.headers.get("etag") or resp.headers.get("ETag") or "").strip('"')
        parts.append((str(part.get("part_number")), etag))
    if not parts:
        raise SystemExit(f"presign gave no parts for {path.name}")
    pairs = [("upload_id", pre["upload_id"]), ("key", pre["key"])]
    for number, etag in parts:
        pairs += [("parts[][part_number]", number), ("parts[][etag]", etag)]
    done = request("POST", "/files/complete", pairs)
    if not done.get("success") or not done.get("file_url"):
        raise SystemExit(f"complete refused {path.name}: {done.get('message') or done.get('error')}")
    return done["file_url"]


def description_html() -> str:
    return f"""<p><strong>{TITLE}</strong> is a $99 one-time n8n workflow, 600-row carrier vetting CSV, Notion tracker and ROI calculator.</p>
<p>It turns raw carrier intake rows into a consistent PASS, REVIEW or HOLD queue using editable rules, so a broker office can stop re-typing authority and insurance checks into scattered spreadsheets. Free sample preview and buyer guide: <a href="{GUIDE_URL}">{GUIDE_URL}</a>.</p>
<h3>What is inside the $99 ZIP</h3>
<ul>
<li><strong>7-node n8n workflow JSON</strong> (<code>fmcsa-freight-broker-intake-pack_workflow.json</code>): daily schedule trigger, editable Vetting Rules node, Google Sheets intake read, a Code node that scores every row, an Is Hold? branch, and two Google Sheets append targets for Hold Queue and Vetting Log.</li>
<li><strong>600-row carrier intake CSV, 17 columns</strong> (<code>fmcsa-freight-broker-intake-pack_sample_600.csv</code>): intake ID, carrier legal name, MC and DOT numbers, state, fleet size, authority status and grant date, insurance on file and limit and expiry, commodity, intake source, last verified date, decision, risk score and hold reason.</li>
<li><strong>Notion workspace blueprint</strong> (<code>NOTION_TEMPLATE.md</code>): three linked databases (Carrier Intake Pipeline, Vetting Log, Insurance &amp; Authority Follow-Ups), property types, formula text and six saved views.</li>
<li><strong>ROI calculator CSV</strong> (<code>fmcsa-freight-broker-intake-pack_calculator.csv</code>): live spreadsheet formulas for monthly intake volume, review minutes, hourly cost and SaaS replacement value. Defaults show 100.00 hours saved per month, $3,700.00 monthly total value, a 0.80-day payback on the $99 pack and $44,301.00 first-year net value.</li>
<li><strong>Setup playbook</strong> (<code>PLAYBOOK.md</code>): 15-minute setup steps, the scoring rules, the column dictionary, how to connect your own lookup data, and the limits.</li>
</ul>
<h3>How the vetting rules work</h3>
<ul>
<li><strong>HOLD</strong> when authority status is not ACTIVE, insurance is not on file, insurance expiry is before the as-of date, or the insurance limit is below $750,000.</li>
<li><strong>REVIEW</strong> when the insurance limit is below the $1,000,000 underwriting target, authority was granted fewer than 90 days ago, or fleet size is under 3 power units.</li>
<li><strong>PASS</strong> when no hard or soft rule fired. Risk score runs from 0 to 100 and every threshold is editable in one node.</li>
</ul>
<h3>Honest comparison</h3>
<ul>
<li><strong>This pack ($99 one-time):</strong> self-owned n8n workflow, Google Sheets targets, Notion blueprint, calculator and synthetic sample data. You run n8n and supply any data-source credentials.</li>
<li><strong>Descartes MyCarrierPortal (starting at $500/month):</strong> hosted carrier onboarding, identity and fraud checks, insurance validation and FMCSA/DOT monitoring. Public pricing page read 15 December 2026.</li>
<li><strong>Truckstop Carrier Hub:</strong> carrier data, monitoring and onboarding inside Truckstop; public product page does not list a standalone price (quote-based).</li>
<li><strong>Manual Google Sheets plus FMCSA SAFER lookups:</strong> $0 software, but roughly 12 minutes of re-keying and checking per carrier.</li>
</ul>
<h3>Frequently asked questions</h3>
<p><strong>Does this pack fetch live FMCSA records automatically?</strong><br>No. The workflow scores rows in your Carrier Intake Google Sheet. Connect your own FMCSA QCMobile API key through an HTTP Request node or map output from your own lookup tool or Apify actor. The 600-row CSV is synthetic sample data with fictional company names and numbers, not real FMCSA carrier records.</p>
<p><strong>Who is it for?</strong><br>US freight brokers, freight forwarders and 3PL carrier onboarding teams that want a repeatable n8n and Google Sheets vetting queue without a $500+/month hosted portal.</p>
<p><strong>Do I need n8n Cloud?</strong><br>No. Import the JSON into n8n Cloud or self-hosted n8n, connect a Google Sheets credential and replace <code>YOUR_SPREADSHEET_ID</code>. The workflow ships inactive so the first run never writes to your sheet before you test it.</p>
<p><strong>Is this legal or compliance advice?</strong><br>No. This is not legal advice. It is a workflow template with editable rule-of-thumb thresholds. Verify authority, insurance and safety records on the official FMCSA SAFER or QCMobile sources and follow your brokerage's written vetting policy before tendering a load.</p>
<p><strong>What is the license and refund policy?</strong><br>One team, unlimited internal carriers. Resale or redistribution of the files is not allowed. 60-day money-back guarantee: email {SUPPORT_EMAIL} within 60 days of purchase with your Gumroad receipt and the full amount is refunded.</p>
<p><strong>Price and delivery:</strong> $99 one time, instant ZIP download. Gumroad is the merchant of record and issues the VAT or sales-tax invoice at checkout. Support: {SUPPORT_EMAIL}.</p>"""


def plain_text(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def verify_product(live: dict) -> list[str]:
    bad: list[str] = []
    if live.get("name") != TITLE:
        bad.append(f"title is {live.get('name')!r}, expected {TITLE!r}")
    if int(live.get("price") or 0) != PRICE_CENTS:
        bad.append(f"price is {live.get('price')} cents, expected {PRICE_CENTS}")
    if int(live.get("price") or 0) != pack.PRICE_USD * 100:
        bad.append("live price differs from the pack build price")
    if not live.get("published"):
        bad.append("the product is not published")
    short_url = str(live.get("short_url") or "")
    if short_url and not short_url.endswith("/wycmc"):
        bad.append(f"short_url is {short_url}, expected the /wycmc listing")
    tags = [str(t) for t in live.get("tags") or []]
    if sorted(tags) != sorted(TAGS):
        bad.append(f"tags are {tags}, expected {TAGS}")
    for tag in tags:
        if not tag.strip() or len(tag) > 19:
            bad.append(f"tag {tag!r} breaks Gumroad's 20-character cap or is empty")
    files = live.get("files") or []
    zips = [f for f in files if str(f.get("name", "")).endswith(".zip")]
    if len(files) != 1 or len(zips) != 1:
        bad.append(f"the product attaches files {[f.get('name') for f in files]}, expected one ZIP")
    else:
        z = zips[0]
        if z.get("name") != FILE_NAME:
            bad.append(f"ZIP name is {z.get('name')!r}, expected {FILE_NAME!r}")
        if int(z.get("size") or 0) < 20_000:
            bad.append(f"the attached ZIP is {z.get('size')} bytes, still the old placeholder pack")
        if ZIP_PATH.is_file() and int(z.get("size") or 0) != ZIP_PATH.stat().st_size:
            bad.append(f"the attached ZIP is {z.get('size')} bytes, the built pack is {ZIP_PATH.stat().st_size}")
    desc = str(live.get("description") or "")
    if not desc.strip():
        bad.append("the listing has no description")
        return bad
    text = plain_text(desc)
    for needle in MUST_HAVE:
        if needle not in text and needle not in html.unescape(desc):
            bad.append(f"description is missing {needle!r}")
    for banned in MUST_NOT_HAVE:
        if banned.lower() in text.lower():
            bad.append(f"description still carries banned claim {banned!r}")
    first = text.split(". ")[0]
    if len(first) > 160:
        bad.append(f"first sentence is {len(first)} chars, Gumroad meta description clips near 160")
    if not text.startswith(TITLE):
        bad.append("description does not open with the product name for Gumroad's meta description")
    if "&amp;" not in desc and "&" not in desc:
        bad.append("description lost its HTML entities")
    return bad


def link_problems(desc: str) -> list[str]:
    bad: list[str] = []
    for url in sorted(set(re.findall(r'href="(https?://[^"]+)"', desc))):
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0 ie-audit"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                if resp.status != 200:
                    bad.append(f"link {url} answered HTTP {resp.status}")
        except Exception as exc:  # noqa: BLE001 - a dead link is the finding
            bad.append(f"link {url} failed: {exc}")
    return bad


def execute() -> dict:
    if not ZIP_PATH.is_file():
        pack.build(write=True)
    url = upload(ZIP_PATH)
    pairs = [
        ("name", TITLE),
        ("description", description_html()),
        ("files[][url]", url),
        ("files[][name]", FILE_NAME),
    ] + [("tags[]", t) for t in TAGS]
    result = request("PUT", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}", pairs)
    if not result.get("success"):
        raise SystemExit(f"Gumroad refused the update: {result.get('message')}")
    live = product()
    return {
        "uploaded_bytes": ZIP_PATH.stat().st_size,
        "files": [(f.get("name"), f.get("size")) for f in live.get("files") or []],
        "tags": live.get("tags"),
        "name": live.get("name"),
        "price": live.get("price"),
        "findings": verify_product(live),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--execute", action="store_true", help="upload ZIP and write listing copy/tags")
    ap.add_argument("--check", action="store_true", help="read-only: exit 1 when live product differs from plan")
    ap.add_argument("--links", action="store_true", help="also HEAD-check links in the live description")
    args = ap.parse_args(argv)
    if args.check:
        live = product()
        bad = verify_product(live)
        if args.links:
            bad += link_problems(str(live.get("description") or ""))
        print("PASS" if not bad else "FAIL")
        for item in bad:
            print(f"  - {item}")
        return 0 if not bad else 1
    if not args.execute:
        live = product()
        if not ZIP_PATH.is_file():
            pack.build(write=True)
        print(json.dumps({
            "would_set": {
                "title": TITLE,
                "price_cents": PRICE_CENTS,
                "tags": TAGS,
                "description_first_sentence": OPENING,
                "description_bytes": len(description_html()),
                "file": FILE_NAME,
                "file_bytes": ZIP_PATH.stat().st_size,
                "guide_url": GUIDE_URL,
            },
            "live": {
                "title": live.get("name"),
                "price": live.get("price"),
                "tags": live.get("tags"),
                "files": [(f.get("name"), f.get("size")) for f in live.get("files") or []],
                "description_bytes": len(str(live.get("description") or "")),
            },
            "findings_now": verify_product(live),
        }, indent=2))
        return 0
    report = execute()
    print(json.dumps(report, indent=2))
    return 0 if not report["findings"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
