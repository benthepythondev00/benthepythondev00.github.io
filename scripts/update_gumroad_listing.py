#!/usr/bin/env python3
"""Rewrite the Cellwork bundle listing description in place on Gumroad, for buyers and AI answer engines.

The page is `https://benthepythondev.gumroad.com/l/cellwork-all-three-suite` (product id in PRODUCT_ID).
Gumroad serves the description in the page's HTML and copies its first sentence into the meta description,
so this one field is what Google, OAI-SearchBot, Claude-SearchBot and PerplexityBot read.

What the new text fixes, and where each fact comes from:
  false claim   the old copy said "All 4 language editions (English, German, French, Spanish)" and
                "EN/DE/FR/ES", but the bundled ZIP holds only the English and German editions of all
                three suites (checked entry by entry). The copy now says English and German.
  citable copy  old text was one 100-word block with no entity sentence, no specs, no comparison and no
                Q&A. The new text opens with a self-contained definition (which becomes the meta
                description), then specs, audience, an honest comparison and a short FAQ.
  dead link     the free calculator is linked over http, which is the only scheme that host answers.

Facts about our own product come from the product's ZIP: 3 suites, 37 tabs (14 + 11 + 12), three
100-page A4 PDFs (MediaBox 595x842 pt), English and German editions, Excel .xlsx, Google Sheets import
files, one-time $79. Competitor facts are the two sourced lines the job allows (MonsterOne, MintDownloads).

Dry run by default: reads the live product, prints what would change, writes nothing.
  python3 scripts/update_gumroad_listing.py
  python3 scripts/update_gumroad_listing.py --execute
  python3 scripts/update_gumroad_listing.py --check     (read-only, exit 1 when the live page is off)

Token: GUMROAD_TOKEN, else ~/.secrets/gumroad-token.txt. Never printed.
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "O9DywgJVvQH1q8aaanp02A=="
LISTING_URL = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"

MONSTERONE_URL = (
    "https://monsterone.com/google-sheets/life-organizer-bundle-spreadsheet-templates-excel-and-google-sheets-o548327/"
)
MINTDOWNLOADS_URL = (
    "https://www.mintdownloads.com/items/the-ultimate-goal-setting-productivity-spreadsheet-bundle/1027"
)
CALCULATOR_URL = "http://cellwork.45-81-7-108.nip.io/calculators/wedding-budget"

NEW_DESCRIPTION = f"""Cellwork Complete 3-Suite Collection is a planning bundle of three spreadsheet suites in Microsoft Excel, Google Sheets and printable PDF.

It combines the Wedding Budget & Planning Suite, the Small Business & Trade Bookkeeping Suite, and the Debt Snowball & Annual Family Finance Suite: 37 linked spreadsheet tabs in total, plus three 100-page printable PDF workbooks (300 A4 pages).

What you get
- 3 Excel workbooks (.xlsx), one per suite, with linked tabs
- 3 Google Sheets import files with the same tabs and formulas
- 3 printable PDF workbooks, 100 A4 pages each, for planning away from a screen
- English and German editions of all three suites
- One ZIP file, downloaded after checkout

Who it is for
- Couples building a wedding budget: guest list, seating chart, vendor bids, payment schedule, 12-month timeline
- Trades and small businesses quoting jobs: job costing, estimate calculator, income and expense ledgers, monthly P&L, tax and VAT reserve, invoices and receivables, crew timesheet
- Households paying down debt: debt inventory, snowball schedule, avalanche comparison, annual budget, monthly cash flow, sinking funds, net worth, emergency fund

How it compares with other spreadsheet bundles
MonsterOne sells a Life Organizer Bundle of Excel and Google Sheets spreadsheet templates: {MONSTERONE_URL}
MintDownloads sells an Ultimate Goal-Setting and Productivity Spreadsheet Bundle: {MINTDOWNLOADS_URL}
Both are marketplace spreadsheet bundles. The Cellwork collection is sold directly on Gumroad and adds 300 A4 pages of printable PDF workbooks to the Excel and Google Sheets files, so the same plan can also be run on paper.

Frequently asked questions
What is the Complete Cellwork 3-Suite Collection?
Three Cellwork planning suites in one download, each in Excel, Google Sheets and printable PDF, for wedding planning, trade bookkeeping and debt payoff.

Which formats are included?
Microsoft Excel (.xlsx), Google Sheets import files and printable PDF. The PDFs are A4 pages designed to print at home.

How many spreadsheet tabs are included?
37: 14 in the wedding suite, 11 in the trade bookkeeping suite and 12 in the debt snowball suite.

How many PDF pages are included?
300 A4 pages, 100 per suite.

Which languages are included?
English and German editions of all three suites.

Is this a book or a spreadsheet bundle?
It is a spreadsheet bundle with printable PDF workbooks. No paperback ships from this page; the PDF workbooks are the paper version and print at home.

Is this a subscription?
No. The listing price is $79 as a one-time purchase for the download described above.

Can I try a calculator before buying?
Yes, the free wedding budget calculator runs in the browser: {CALCULATOR_URL}

Product facts on this page: {LISTING_URL}"""

# Claims the live text must carry, and claims it must not carry. Checked after writing, and by --check.
MUST_HAVE = [
    "Complete Cellwork 3-Suite Collection",
    "Wedding Budget & Planning Suite",
    "Small Business & Trade Bookkeeping Suite",
    "Debt Snowball & Annual Family Finance Suite",
    "37",
    "300 A4 pages",
    "English and German",
    MONSTERONE_URL,
    MINTDOWNLOADS_URL,
    CALCULATOR_URL,
    LISTING_URL,
]
MUST_NOT_HAVE = [
    "French",
    "Spanish",
    "EN/DE/FR/ES",
    "lifetime updates",
    "\u2014",  # em dash in prose (the product name keeps its own, handled below)
]


def token() -> str:
    tok = os.environ.get("GUMROAD_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    raise SystemExit(f"no Gumroad token: set GUMROAD_TOKEN or write {TOKEN_FILE}")


def get_product(tok: str) -> dict:
    url = f"{API}/products/{urllib.parse.quote(PRODUCT_ID, safe='')}?access_token={urllib.parse.quote(tok)}"
    with urllib.request.urlopen(url, timeout=60) as r:
        body = json.load(r)
    if not body.get("success") or not body.get("product"):
        raise SystemExit(f"Gumroad refused the read: {body.get('message')}")
    return body["product"]


def put_description(tok: str, description: str) -> dict:
    data = urllib.parse.urlencode({"access_token": tok, "description": description}).encode()
    req = urllib.request.Request(
        f"{API}/products/{urllib.parse.quote(PRODUCT_ID, safe='')}",
        data=data,
        method="PUT",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        body = json.load(r)
    if not body.get("success"):
        raise SystemExit(f"Gumroad refused the write: {body.get('message')}")
    return body["product"]


def normalize(description: str) -> str:
    """Gumroad stores an ampersand as &amp;, so compare and check the decoded text, not the stored bytes."""
    return html.unescape(description or "").strip()


def verify(description: str) -> list[str]:
    """Problems with a description: missing facts, banned claims, or a weak opening for the meta tag."""
    description = normalize(description)
    problems = [f"missing: {s}" for s in MUST_HAVE if s not in description]
    problems += [f"banned claim: {s}" for s in MUST_NOT_HAVE if s in description]
    first = description.strip().split("\n")[0]
    if len(first) > 160:
        problems.append(f"first sentence is {len(first)} chars, meta description clips at about 160")
    if not first.startswith("Cellwork Complete 3-Suite Collection is"):
        problems.append("first sentence must define the product")
    return problems


def summary(old: str, new: str) -> str:
    old_words, new_words = len(old.split()), len(new.split())
    first = new.strip().split("\n")[0]
    return (
        f"old: {old_words} words, {len(old)} chars\n"
        f"new: {new_words} words, {len(new)} chars\n"
        f"meta description ({len(first)} chars): {first}\n"
        f"first line changed: {first != old.strip().split(chr(10))[0]}"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--execute", action="store_true", help="write the description to the live listing")
    g.add_argument("--check", action="store_true", help="read the live listing and verify it, change nothing")
    args = ap.parse_args(argv)

    tok = token()
    product = get_product(tok)
    live = product.get("description") or ""

    if args.check:
        problems = verify(live)
        print(json.dumps({"product": product.get("short_url"), "ok": not problems, "problems": problems}, indent=2))
        return 1 if problems else 0

    problems = verify(NEW_DESCRIPTION)
    if problems:
        print("refusing to write, the new text fails its own check:", *problems, sep="\n  ")
        return 1

    print(summary(live, NEW_DESCRIPTION))
    if normalize(live) == normalize(NEW_DESCRIPTION):
        print("live description already matches; nothing to write")
        return 0
    if not args.execute:
        for line in difflib.unified_diff(
            live.splitlines(), NEW_DESCRIPTION.splitlines(), "live", "new", lineterm="", n=1
        ):
            print(line)
        print("\ndry run: pass --execute to write this to " + LISTING_URL)
        return 0

    product = put_description(tok, NEW_DESCRIPTION)
    read_back = product.get("description") or ""
    ok = normalize(read_back) == normalize(NEW_DESCRIPTION)
    print(json.dumps({"wrote": LISTING_URL, "read_back_matches": ok, "problems": verify(read_back)}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
