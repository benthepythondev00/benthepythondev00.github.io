#!/usr/bin/env python3
"""Publish the Remote Jobs Ops Pack ZIP, title, subtitle, description and tags to Gumroad.

The live listing https://benthepythondev.gumroad.com/l/wbpri previously sold a 6.4 KB ZIP of generic
placeholder rows, empty n8n node parameters, a four-row calculator and a six-line Notion file. This
script uploads the rebuilt pack from scripts/build_remote_jobs_ops_pack.py, keeps the $99 price
untouched, and writes buyer-facing copy built only from facts the ZIP and the buyer guide verify.

  python3 scripts/update_remote_jobs_ops_pack.py            # dry run: show planned writes
  python3 scripts/update_remote_jobs_ops_pack.py --execute  # upload ZIP and update listing
  python3 scripts/update_remote_jobs_ops_pack.py --check    # read-only verification
  python3 scripts/update_remote_jobs_ops_pack.py --links    # HEAD-check links in the live description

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

import build_remote_jobs_ops_pack as pack  # noqa: E402

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "-pmyf49q2QRnht4xkXsgOg=="
LISTING_URL = pack.LISTING_URL
TITLE = "Remote Jobs Ops Pack: n8n Recruiting Workflow + CSV"
SUBTITLE = "n8n workflow, 500 real Jobicy remote job rows, Notion pipeline and ROI calculator for recruiting ops teams. $99 one-time."
PRICE_CENTS = 9900
ZIP_PATH = pack.ZIP_PATH
FILE_NAME = "remote-jobs-ops-pack.zip"
GUIDE_URL = pack.GUIDE_URL
SUPPORT_EMAIL = pack.SUPPORT_EMAIL
COVER_PATH = ROOT / "covers" / "remote-jobs-ops-pack.png"
COVER_PUBLIC_URL = "https://benthepythondev00.github.io/covers/remote-jobs-ops-pack.png"
TAGS = [
    "remote jobs",
    "recruiting ops",
    "n8n workflow",
    "job board data",
    "jobicy api",
    "csv dataset",
    "google sheets",
    "notion template",
    "job scraper",
]
OPENING = (
    f"{TITLE} is a $99 one-time n8n workflow, 500-row remote job CSV, "
    "Notion tracker and ROI calculator."
)
MUST_HAVE = [
    TITLE,
    "$99",
    "500-row",
    "13 columns",
    "4-node",
    "60-day money-back guarantee",
    SUPPORT_EMAIL,
    GUIDE_URL,
    "Jobicy",
    "point-in-time",
    "not a hosted job board",
    "n8n.io",
    "$2.00",
]
MUST_NOT_HAVE = [
    "pre-wired",
    "verified in code",
    "live api key",
    "guaranteed",
    "lifetime updates",
    "ai tools",
    "scrape linkedin",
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
    return f"""<p><strong>{TITLE}</strong> is a $99 one-time n8n workflow, 500-row remote job CSV, Notion tracker and ROI calculator.</p>
<p>It pulls public Jobicy remote jobs into a normalized Google Sheet every day and gives recruiting ops teams a repeatable tracker for reviewed roles, owners and follow-ups. Free sample preview and buyer guide: <a href="{GUIDE_URL}">{GUIDE_URL}</a>.</p>
<h3>What is inside the $99 ZIP</h3>
<ul>
<li><strong>4-node n8n workflow JSON</strong> (<code>remote-jobs-ops-pack_workflow.json</code>): daily schedule trigger, Jobicy API HTTP request, a Code node that normalizes the response into one row per job, and a Google Sheets append node with a Remote Jobs tab.</li>
<li><strong>500-row remote job CSV, 13 columns</strong> (<code>remote-jobs-ops-pack_sample_500.csv</code>): 500 real public Jobicy listings fetched on 2026-12-15 with job id, title, company, category, job type, experience level, location, published date, expiry date, URL, source, tags and fetch date.</li>
<li><strong>Notion tracker blueprint</strong> (<code>NOTION_TEMPLATE.md</code>): two databases (Remote Jobs and Recruiting Pipeline), property types, formula text and three saved views for triage, pipeline and follow-ups.</li>
<li><strong>ROI calculator CSV</strong> (<code>remote-jobs-ops-pack_calculator.csv</code>): live spreadsheet formulas for monthly posting volume, review minutes, coverage share, hourly cost, tool costs and pack price. Defaults show 10.00 hours saved per month, $650.00 monthly time value, $7,512.00 net annual value, a 4.81-day payback on the $99 pack and $7,413.00 first-year net after the pack price.</li>
<li><strong>Setup playbook</strong> (<code>PLAYBOOK.md</code>): 10-minute setup, workflow steps, column dictionary, limits and refund terms.</li>
</ul>
<h3>How the workflow works</h3>
<ul>
<li><strong>Daily remote jobs sync</strong> runs once a day at 07:00.</li>
<li><strong>Fetch Jobicy remote jobs</strong> calls the public Jobicy API <code>https://jobicy.com/api/v2/remote-jobs?count=100</code> with a plain GET request and no API key.</li>
<li><strong>Normalize Jobicy rows</strong> turns each job into the 13 CSV columns, including a traceable Jobicy listing URL.</li>
<li><strong>Append to Remote Jobs sheet</strong> writes the rows to your Google Sheet. You connect your own Google Sheets credential and replace <code>YOUR_SPREADSHEET_ID</code>.</li>
</ul>
<h3>Honest comparison</h3>
<ul>
<li><strong>This pack ($99 one-time):</strong> self-owned 4-node n8n workflow, 500-row Jobicy snapshot, Notion blueprint, calculator and playbook. You run n8n and supply a Google Sheets credential.</li>
<li><strong>n8n.io community templates (free):</strong> templates such as Rank remote job leads from six boards (#22165) or Match CVs to remote jobs (#18105) require your own Apify actor, OpenAI or Groq API key, Google Sheets and Gmail or Slack setup.</li>
<li><strong>Apify Jobicy Remote Jobs Scraper (from $2.00 per 1,000 results):</strong> hosted pay-per-result Jobicy feed with keyword filtering and JSON/CSV output. Read on 15 December 2026.</li>
<li><strong>Manual spreadsheet:</strong> $0 software, but someone re-types titles, companies, locations and expiry dates for every posting.</li>
</ul>
<h3>Frequently asked questions</h3>
<p><strong>What exactly is in the ZIP?</strong><br>The 500-row Jobicy CSV, a 4-node n8n workflow JSON, a two-database Notion blueprint with three saved views, a formula ROI calculator CSV and a setup playbook.</p>
<p><strong>Do I need a paid API key to run the workflow?</strong><br>No API key is needed for the Jobicy request. You need an n8n instance (Cloud or self-hosted) and a Google Sheets credential so the append node can write to your sheet.</p>
<p><strong>Is the 500-row CSV a live feed or a sample?</strong><br>It is a real point-in-time snapshot of public Jobicy listings fetched on 2026-12-15, not a live feed. Listings expire, so open the Jobicy URL before applying or sharing a role. The workflow fetches up to 100 current Jobicy jobs per daily run.</p>
<p><strong>Does it read other job boards or replace an ATS?</strong><br>No. The workflow reads the public Jobicy API only. It is not a hosted job board, ATS or recruiting CRM; it is a self-owned n8n and Google Sheets ops template with a Notion tracker blueprint.</p>
<p><strong>What is the license and refund policy?</strong><br>One team, unlimited internal use; resale or redistribution of the files is not allowed. 60-day money-back guarantee: email {SUPPORT_EMAIL} within 60 days of purchase with your Gumroad receipt and the full amount is refunded.</p>
<p><strong>Price and delivery:</strong> $99 one time, instant ZIP download. Gumroad is the merchant of record and issues the VAT or sales-tax invoice at checkout. Support: {SUPPORT_EMAIL}.</p>"""


def plain_text(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def verify_product(live: dict) -> list[str]:
    bad: list[str] = []
    if live.get("name") != TITLE:
        bad.append(f"title is {live.get('name')!r}, expected {TITLE!r}")
    if (live.get("custom_summary") or "") != SUBTITLE:
        bad.append(f"subtitle is {live.get('custom_summary')!r}, expected {SUBTITLE!r}")
    if int(live.get("price") or 0) != PRICE_CENTS:
        bad.append(f"price is {live.get('price')} cents, expected {PRICE_CENTS}")
    if int(live.get("price") or 0) != pack.PRICE_USD * 100:
        bad.append("live price differs from the pack build price")
    if not live.get("published"):
        bad.append("the product is not published")
    short_url = str(live.get("short_url") or "")
    if short_url and not short_url.endswith("/wbpri"):
        bad.append(f"short_url is {short_url}, expected the /wbpri listing")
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
    if re.search(r"&(?!amp;|lt;|gt;|quot;|#\d+;)", desc):
        bad.append("description has an unescaped ampersand")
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


def attach_cover() -> dict:
    req = request("PUT", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}", [("cover_url", COVER_PUBLIC_URL)])
    if not req.get("success"):
        raise SystemExit(f"Gumroad refused the cover update: {req.get('message')}")
    live = product()
    covers = live.get("covers") or []
    return {"ok": bool(req.get("success")), "cover_url": COVER_PUBLIC_URL,
            "live_cover": covers[0].get("url") if covers else None}


def execute() -> dict:
    if not ZIP_PATH.is_file():
        pack.build(write=True)
    url = upload(ZIP_PATH)
    pairs = [
        ("name", TITLE),
        ("custom_summary", SUBTITLE),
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
        "custom_summary": live.get("custom_summary"),
        "price": live.get("price"),
        "findings": verify_product(live),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--execute", action="store_true", help="upload ZIP and write listing copy/tags")
    ap.add_argument("--check", action="store_true", help="read-only: exit 1 when live product differs from plan")
    ap.add_argument("--links", action="store_true", help="also HEAD-check links in the live description")
    ap.add_argument("--cover", action="store_true", help="attach the committed 2000x2000 cover URL after Pages is live")
    args = ap.parse_args(argv)
    if args.cover:
        print(json.dumps(attach_cover(), indent=2))
        return 0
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
                "subtitle": SUBTITLE,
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
                "subtitle": live.get("custom_summary"),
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
