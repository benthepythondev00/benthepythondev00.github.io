#!/usr/bin/env python3
"""Keep the four live Cellwork Gumroad listings' copy accurate for buyers and AI answer engines.

Listings (product id, live price):
  bundle       Complete 3-Suite Collection           $79.00  O9DywgJVvQH1q8aaanp02A==
  wedding      Wedding Budget & Planning Suite        $39.00  65w8VoIqle6-zyDntX0gGA==
  bookkeeping  Small Business & Trade Bookkeeping     $29.00  D68dp6QdXhRmq6cTPsKCIQ==
  debt         Debt Snowball & Annual Family Finance  $29.00  eBZ100VgyVHTjkLcBioP_w==

This tool writes NO price and NO variant. The copy names each live price, states the real bundle
anchor ($97 for the three suites separately against $79 for the collection, $18 less) and fails its
own check if a live price stops matching the copy, so a later price move cannot silently leave the
page lying. The Good/Better/Best ladder that would move these prices is a separate, approved job.

Gumroad copies a description's first sentence into the meta description, so every description opens
with a one-sentence definition of the product. Facts come from the bundle ZIP and the live
descriptions: 37 tabs (14 + 11 + 12), three 100-page A4 PDFs, English and German. Competitor prices
were read on 2026-12-08 from the pages linked in VERTEX42_* and TILLER_URL.

Dry run by default:
  python3 scripts/update_gumroad_listing.py
  python3 scripts/update_gumroad_listing.py --execute
  python3 scripts/update_gumroad_listing.py --check      (read-only, exit 1 on any live mismatch)

Token: GUMROAD_TOKEN, else ~/.secrets/gumroad-token.txt. Never printed.
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.gumroad.com/v2"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"

BUNDLE_CENTS = 7900
WEDDING_CENTS = 3900
BOOKKEEPING_CENTS = 2900
DEBT_CENTS = 2900
SINGLES_TOTAL = WEDDING_CENTS + BOOKKEEPING_CENTS + DEBT_CENTS  # $97.00
SAVING = SINGLES_TOTAL - BUNDLE_CENTS  # $18.00

GUARANTEE = "60-day money-back guarantee"

MONSTERONE_URL = (
    "https://monsterone.com/google-sheets/life-organizer-bundle-spreadsheet-templates-excel-and-google-sheets-o548327/"
)
MINTDOWNLOADS_URL = (
    "https://www.mintdownloads.com/items/the-ultimate-goal-setting-productivity-spreadsheet-bundle/1027"
)
VERTEX42_WEDDING_URL = "https://www.vertex42.com/ExcelTemplates/wedding-planner.html"
VERTEX42_DEBT_URL = "https://www.vertex42.com/Calculators/debt-reduction-calculator.html"
TILLER_URL = "https://tiller.com/pricing/"
# The calculators are pages in this repo (cellwork/calculators/), not a job's temporary server: the
# old http://cellwork.45-81-7-108.nip.io links answered 200 for one day and then 502, and every
# listing still promised them.
SITE = "https://benthepythondev00.github.io"
REPO = Path(__file__).resolve().parent.parent
WEDDING_CALC = f"{SITE}/cellwork/calculators/wedding-budget/"
TRADE_CALC = f"{SITE}/cellwork/calculators/trade-profit/"
DEBT_CALC = f"{SITE}/cellwork/calculators/debt-snowball/"

BUNDLE_URL = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
WEDDING_URL = "https://benthepythondev.gumroad.com/l/cellwork-wedding-suite"
BOOKKEEPING_URL = "https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite"
DEBT_URL = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"

PRODUCTS = {
    "bundle": {"id": "O9DywgJVvQH1q8aaanp02A==", "price": BUNDLE_CENTS, "url": BUNDLE_URL},
    "wedding": {"id": "65w8VoIqle6-zyDntX0gGA==", "price": WEDDING_CENTS, "url": WEDDING_URL},
    "bookkeeping": {"id": "D68dp6QdXhRmq6cTPsKCIQ==", "price": BOOKKEEPING_CENTS, "url": BOOKKEEPING_URL},
    "debt": {"id": "eBZ100VgyVHTjkLcBioP_w==", "price": DEBT_CENTS, "url": DEBT_URL},
}

_BUNDLE_INTRO = (
    "The Complete Cellwork 3-Suite Collection is a planning bundle of three spreadsheet suites in "
    "Microsoft Excel, Google Sheets and printable PDF.\n\n"
    "It combines the Wedding Budget & Planning Suite, the Small Business & Trade Bookkeeping Suite, "
    "and the Debt Snowball & Annual Family Finance Suite: 37 linked spreadsheet tabs (14 wedding, 11 "
    "trade bookkeeping, 12 debt snowball) and three 100-page printable PDF workbooks, 300 A4 pages in "
    "total.\n\n"
    "The download holds 3 Excel workbooks (.xlsx), 3 Google Sheets import files with the same tabs and "
    "formulas, and 3 printable PDF workbooks at 100 A4 pages each. Every suite comes in English and "
    "German, in one ZIP file downloaded after checkout."
)

_PRICE_BUNDLE = (
    f"The price is $79 as a one-time purchase. Bought on their own, the three suites cost $97 ($39 for "
    f"the Wedding Budget & Planning Suite, $29 for the Small Business & Trade Bookkeeping Suite and "
    f"$29 for the Debt Snowball & Annual Family Finance Suite), so the collection is $18 less and "
    f"arrives in one download."
)

_GUARANTEE_BUNDLE = (
    f"The {GUARANTEE}: if the collection does not do what this page says, ask for a refund within 60 "
    f"days of purchase and you get your money back, no questions asked."
)

_GUARANTEE_SINGLE = (
    f"The {GUARANTEE}: if the suite does not do what this page says, ask for a refund within 60 days "
    f"of purchase and you get your money back, no questions asked."
)

_BUNDLE_CONTENTS = (
    "The wedding suite covers a guest list, seating chart, vendor bids, payment schedule and 12-month "
    "timeline. The trade bookkeeping suite covers job costing, an estimate calculator, income and "
    "expense ledgers, monthly P&L, a tax and VAT reserve, invoices and receivables, and a crew "
    "timesheet. The debt suite covers a debt inventory, snowball schedule, avalanche comparison, "
    "annual budget, monthly cash flow, sinking funds, net worth and an emergency fund."
)

BUNDLE_DESCRIPTION = (
    f"{_BUNDLE_INTRO}\n\n{_PRICE_BUNDLE}\n\n{_GUARANTEE_BUNDLE}\n\n{_BUNDLE_CONTENTS}\n\n"
    f"For comparison, Vertex42 sells its Wedding Planner template at $9.95 for personal use and $97 "
    f"for professional use (checked 2026-12-08): {VERTEX42_WEDDING_URL}. Its Debt Reduction Calculator "
    f"Extended version costs $9.95 and its commercial use license costs $39.95 (checked 2026-12-08): "
    f"{VERTEX42_DEBT_URL}. Tiller's yearly plan costs $99 for its bank-synced budget spreadsheets "
    f"(checked 2026-12-08): {TILLER_URL}. MonsterOne sells a Life Organizer Bundle of Excel and Google "
    f"Sheets spreadsheet templates: {MONSTERONE_URL}. MintDownloads sells an Ultimate Goal-Setting and "
    f"Productivity Spreadsheet Bundle: {MINTDOWNLOADS_URL}. The Cellwork collection is sold directly on "
    f"Gumroad, adds 300 A4 pages of printable PDF workbooks to the Excel and Google Sheets files, and "
    f"charges once.\n\n"
    f"The usual questions: which formats are included? Microsoft Excel (.xlsx), Google Sheets import "
    f"files and printable PDF. How many tabs? 37 across the three suites, in English and German. Is it "
    f"a book or a spreadsheet? It is a spreadsheet bundle with printable PDF workbooks; no paperback "
    f"ships from this page, and the A4 PDFs print at home. Is it a subscription? No, the collection is "
    f"a one-time $79 purchase. Can I buy one suite on its own? Yes, each suite is also sold separately "
    f"from $29. What if it does not work for me? Ask for a refund within 60 days and you get your money "
    f"back. Can I try a calculator first? Yes, the free wedding budget calculator runs in the browser: "
    f"{WEDDING_CALC}\n\nProduct facts on this page: {BUNDLE_URL}"
)

WEDDING_DESCRIPTION = (
    f"The Cellwork Wedding Budget & Planning Suite is a wedding budget and planning spreadsheet in "
    f"Microsoft Excel, Google Sheets and printable PDF.\n\n"
    f"It runs on 14 linked tabs that cover the guest list and RSVPs, the seating chart, vendor bids, the "
    f"payment schedule and a 12-month timeline, with an automatic per-guest cost breakdown, a "
    f"contingency reserve and a payment due calendar. The download also holds a 100-page printable "
    f"planning binder PDF for venue walk-throughs.\n\n"
    f"The download holds the Excel workbook (.xlsx), the Google Sheets import file with the same tabs "
    f"and formulas, the printable PDF, and a standalone LICENSE file, in English and German, in one ZIP "
    f"file downloaded after checkout.\n\n"
    f"The price is $39 as a one-time purchase. The complete three-suite collection is $79: bought on "
    f"their own the three suites cost $97, so the collection is $18 less.\n\n"
    f"Buyer license: one-time purchase for personal and single-business use (your own wedding or one "
    f"independent planning practice), zero subscription, no resale or redistribution of the template "
    f"files. Full terms are in the LICENSE file inside the ZIP.\n\n"
    f"{_GUARANTEE_SINGLE}\n\n"
    f"Try the free interactive browser calculator first: {WEDDING_CALC}\n\n"
    f"Product facts on this page: {WEDDING_URL}"
)

BOOKKEEPING_DESCRIPTION = (
    f"The Cellwork Small Business & Trade Bookkeeping Suite is a job-costing and bookkeeping "
    f"spreadsheet for Microsoft Excel, Google Sheets and printable PDF.\n\n"
    f"It runs on 11 linked tabs that cover job costing, materials markup, labor burden, a VAT and tax "
    f"reserve, income and expense ledgers, monthly P&L, invoices and receivables, a crew timesheet and "
    f"a per-job profit margin that allocates materials, crew hours and overhead. The download also "
    f"holds a 100-page printable job-site estimate and invoice logbook PDF.\n\n"
    f"The download holds the Excel workbook (.xlsx), the Google Sheets import file with the same tabs "
    f"and formulas, and the printable PDF, in English and German, in one ZIP file downloaded after "
    f"checkout.\n\n"
    f"The price is $29 as a one-time purchase. The complete three-suite collection is $79: bought on "
    f"their own the three suites cost $97, so the collection is $18 less.\n\n"
    f"{_GUARANTEE_SINGLE}\n\n"
    f"Try the free interactive browser calculator first: {TRADE_CALC}\n\n"
    f"Product facts on this page: {BOOKKEEPING_URL}"
)

DEBT_DESCRIPTION = (
    f"The Cellwork Debt Snowball & Annual Family Finance Suite is a debt-payoff and budget planning "
    f"spreadsheet for Microsoft Excel, Google Sheets and printable PDF.\n\n"
    f"It runs on 12 linked tabs that cover a debt inventory, a snowball payoff schedule for up to 25 "
    f"debts with automatic monthly roll-over and interest saved, an avalanche comparison, a 12-month "
    f"cash flow, sinking funds, net worth and an emergency fund, plus a 100-page household budget and "
    f"payoff workbook PDF at A4 size.\n\n"
    f"The download holds the Excel workbook (.xlsx), the Google Sheets import file with the same tabs "
    f"and formulas, and the printable PDF, in English and German, in one ZIP file downloaded after "
    f"checkout.\n\n"
    f"The price is $29 as a one-time purchase. The complete three-suite collection is $79: bought on "
    f"their own the three suites cost $97, so the collection is $18 less.\n\n"
    f"{_GUARANTEE_SINGLE}\n\n"
    f"Try the free interactive browser calculator first: {DEBT_CALC}\n\n"
    f"Product facts on this page: {DEBT_URL}"
)

DESCRIPTIONS = {
    "bundle": BUNDLE_DESCRIPTION,
    "wedding": WEDDING_DESCRIPTION,
    "bookkeeping": BOOKKEEPING_DESCRIPTION,
    "debt": DEBT_DESCRIPTION,
}

# Claims each description must carry. --check applies the same, against the live price.
MUST_HAVE = {
    "bundle": [
        "Complete Cellwork 3-Suite Collection",
        "Wedding Budget & Planning Suite",
        "Small Business & Trade Bookkeeping Suite",
        "Debt Snowball & Annual Family Finance Suite",
        "37",
        "300 A4 pages",
        "English and German",
        "$79",
        "$97",
        "$18",
        GUARANTEE,
        VERTEX42_WEDDING_URL,
        VERTEX42_DEBT_URL,
        TILLER_URL,
        MONSTERONE_URL,
        MINTDOWNLOADS_URL,
        WEDDING_CALC,
        BUNDLE_URL,
    ],
    "wedding": [
        "Wedding Budget & Planning Suite",
        "14 linked tabs",
        "100-page",
        "English and German",
        "$39",
        "one-time purchase",
        "personal and single-business use",
        "no resale or redistribution",
        "LICENSE",
        "$79",
        "$97",
        "$18",
        GUARANTEE,
        WEDDING_CALC,
        WEDDING_URL,
    ],
    "bookkeeping": [
        "Small Business & Trade Bookkeeping Suite",
        "11 linked tabs",
        "100-page",
        "English and German",
        "$29",
        "$79",
        "$97",
        "$18",
        GUARANTEE,
        TRADE_CALC,
        BOOKKEEPING_URL,
    ],
    "debt": [
        "Debt Snowball & Annual Family Finance Suite",
        "12 linked tabs",
        "25 debts",
        "100-page",
        "English and German",
        "$29",
        "$79",
        "$97",
        "$18",
        GUARANTEE,
        DEBT_CALC,
        DEBT_URL,
    ],
}
MUST_NOT_HAVE = [
    "French",
    "Spanish",
    "EN/DE/FR/ES",
    "lifetime updates",
    "\u2014",  # em dash in prose
    "was $",
    "originally",
    "% off",
    "limited time",
    "~~",
]
FAKE_ANCHOR = re.compile(r"(was \$|originally \$|% off|limited time|only .* left|~~)", re.I)

OPENING = {
    "bundle": "The Complete Cellwork 3-Suite Collection is",
    "wedding": "The Cellwork Wedding Budget & Planning Suite is",
    "bookkeeping": "The Cellwork Small Business & Trade Bookkeeping Suite is",
    "debt": "The Cellwork Debt Snowball & Annual Family Finance Suite is",
}


def token() -> str:
    tok = os.environ.get("GUMROAD_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    raise SystemExit(f"no Gumroad token: set GUMROAD_TOKEN or write {TOKEN_FILE}")


def money(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def price_label(cents: int) -> str:
    """How the listing shows the price: whole dollars without cents, as Gumroad prints them."""
    return f"${cents // 100}" if cents % 100 == 0 else money(cents)


def normalize(description: str) -> str:
    """Gumroad stores an ampersand as &amp;, so compare and check the decoded text, not the stored bytes."""
    return html.unescape(description or "").strip()


URL_RE = re.compile(r"https?://[^\s<>()\[\]]+")


def links(description: str) -> list[str]:
    """Every link the copy promises, without trailing punctuation."""
    return [u.rstrip(".,;:") for u in URL_RE.findall(normalize(description))]


def site_file(url: str) -> Path | None:
    """The file in this repo a benthepythondev00.github.io URL must resolve to, or None for another host."""
    parts = urllib.parse.urlsplit(url)
    if f"{parts.scheme}://{parts.netloc}" != SITE:
        return None
    rel = urllib.parse.unquote(parts.path).strip("/")
    target = REPO / rel if rel else REPO / "index.html"
    return target / "index.html" if parts.path.endswith("/") else target


def http_status(url: str) -> int:
    """The page's status, 0 when nothing answered. A bot wall (403/429) is not a dead page."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def dead_link(status: int) -> bool:
    return status == 0 or status in (404, 410) or status >= 500


def link_problems(descriptions: dict[str, str], status=http_status) -> dict[str, list[str]]:
    """A link in the copy is a promise. Every one must answer, and a page of ours must exist in this repo."""
    problems: dict[str, list[str]] = {}
    checked: dict[str, int] = {}
    for key, text in descriptions.items():
        for url in links(text):
            if url not in checked:
                page = site_file(url)
                checked[url] = (200 if page.is_file() else 404) if page is not None else status(url)
            if dead_link(checked[url]):
                problems.setdefault(key, []).append(
                    f"dead link: {url} answered {checked[url] or 'nothing'}")
    return problems


def verify(description: str, key: str, price_cents: int) -> list[str]:
    """Problems with a live or would-be description: missing facts, banned claims, weak opening,
    and a stated price that no longer matches the listing."""
    d = normalize(description)
    problems = [f"missing: {s}" for s in MUST_HAVE[key] if s not in d]
    problems += [f"banned claim: {s}" for s in MUST_NOT_HAVE if s in d]
    problems += [f"fake anchor: {m.group(0)}" for m in FAKE_ANCHOR.finditer(d)]
    first = d.split("\n")[0]
    if len(first) > 160:
        problems.append(f"first sentence is {len(first)} chars, meta description clips at about 160")
    if not first.startswith(OPENING[key]):
        problems.append(f"first sentence must define the product and start with {OPENING[key]!r}")
    if price_label(price_cents) not in d:
        problems.append(f"missing the live price {price_label(price_cents)}")
    for url in links(d):
        if url.startswith("http://"):
            problems.append(f"insecure link (http): {url}")
        page = site_file(url)
        if page is not None and not page.is_file():
            problems.append(f"link to a page this repo does not ship: {url}")
    return problems


def price_problems(product: dict, key: str) -> list[str]:
    want = PRODUCTS[key]["price"]
    got = product.get("price")
    if got != want:
        return [f"price is {got} cents, the copy is written for {want}"]
    return []


def _call(method: str, path: str, tok: str, fields: dict | None = None) -> dict:
    url = f"{API}{path}"
    data = None
    if fields is not None:
        data = urllib.parse.urlencode({**fields, "access_token": tok}).encode()
    else:
        url += "?" + urllib.parse.urlencode({"access_token": tok})
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/x-www-form-urlencoded"} if data else {},
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            body = json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Gumroad refused {method} {path}: HTTP {e.code}")
    if not body.get("success"):
        raise SystemExit(f"Gumroad refused {method} {path}: {body.get('message')}")
    return body


def get_product(tok: str, pid: str) -> dict:
    return _call("GET", f"/products/{urllib.parse.quote(pid, safe='')}", tok)["product"]


def put_description(tok: str, pid: str, description: str) -> dict:
    return _call("PUT", f"/products/{urllib.parse.quote(pid, safe='')}", tok, {"description": description})["product"]


def summary(old: str, new: str) -> str:
    first = new.strip().split("\n")[0]
    return (
        f"old: {len(old.split())} words, {len(old)} chars\n"
        f"new: {len(new.split())} words, {len(new)} chars\n"
        f"meta description ({len(first)} chars): {first}\n"
        f"first line changed: {first != old.strip().split(chr(10))[0]}"
    )


def diff(old: str, new: str) -> str:
    return "\n".join(difflib.unified_diff(old.splitlines(), new.splitlines(), "live", "new", lineterm="", n=1))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--execute", action="store_true", help="write the descriptions to the live listings")
    g.add_argument("--check", action="store_true", help="read the live listings, verify, change nothing")
    args = ap.parse_args(argv)

    tok = token()
    live = {key: get_product(tok, p["id"]) for key, p in PRODUCTS.items()}

    if args.check:
        problems: dict[str, list[str]] = {}
        for key, product in live.items():
            found = verify(product.get("description") or "", key, product.get("price") or 0)
            found += price_problems(product, key)
            problems[key] = found
        for key, found in link_problems({k: p.get("description") or "" for k, p in live.items()}).items():
            problems[key].extend(found)
        print(json.dumps({"ok": not any(problems.values()), "problems": problems,
                          "prices": {k: money(p.get("price") or 0) for k, p in live.items()}}, indent=2))
        return 0 if not any(problems.values()) else 1

    planned = []
    for key, product in live.items():
        print("=" * 70)
        print(key, product.get("short_url"), "live price", money(product.get("price") or 0))
        print(summary(product.get("description") or "", DESCRIPTIONS[key]))
        print(diff(product.get("description") or "", DESCRIPTIONS[key]))
        if product.get("price") != PRODUCTS[key]["price"]:
            planned.append(f"{key}: live price {product.get('price')} is not {PRODUCTS[key]['price']}, "
                           f"the copy would be wrong")
    print("=" * 70)
    print(f"bundle anchor: {money(SINGLES_TOTAL)} for the three suites, {money(BUNDLE_CENTS)} for the "
          f"collection, {money(SAVING)} less")
    bad = [f"{key}: {p}" for key in PRODUCTS for p in
           verify(DESCRIPTIONS[key], key, PRODUCTS[key]["price"])]
    if bad:
        print("refusing to write, the new text fails its own check:", *bad, sep="\n  ")
        return 1
    if planned:
        print("refusing to write:", *planned, sep="\n  ")
        return 1
    if not args.execute:
        print("\ndry run: pass --execute to write these to the four listings above")
        return 0

    for key, product in live.items():
        if product.get("published") is not True:
            raise SystemExit(f"refusing to write {key}: the listing is not published")
    for key, product in live.items():
        if product.get("description") and normalize(product["description"]) == normalize(DESCRIPTIONS[key]):
            continue
        put_description(tok, product["id"], DESCRIPTIONS[key])

    read_back = {key: get_product(tok, p["id"]) for key, p in PRODUCTS.items()}
    problems: dict[str, list[str]] = {}
    for key, product in read_back.items():
        found = verify(product.get("description") or "", key, product.get("price") or 0)
        found += price_problems(product, key)
        problems[key] = found
    print(json.dumps({
        "wrote": {key: p["url"] for key, p in PRODUCTS.items()},
        "prices": {k: money(p.get("price") or 0) for k, p in read_back.items()},
        "read_back_matches": not any(problems.values()),
        "problems": problems,
    }, indent=2))
    return 0 if not any(problems.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
