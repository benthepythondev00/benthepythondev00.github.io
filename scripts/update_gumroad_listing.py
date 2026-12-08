#!/usr/bin/env python3
"""Set the Cellwork Good/Better/Best price ladder, the $49 Commercial License and the 60-day
guarantee on the Gumroad listings, and keep the listing copy in step.

Live products (ids below, read back before and after any write):
  bundle  Complete 3-Suite Collection, $19.99 base price and two License variants:
          Personal Use +$0 and Commercial License +$29.01 (so $49.00 at checkout).
  suite   Debt Snowball & Annual Family Finance Suite, $9.99.

The Commercial License is a variant on the bundle, not a separate product: the Gumroad API can
add variants to a product that already holds the download, but it cannot attach files to a new
product, and a $49 listing that delivers nothing would be a worse deal than no listing.

The listing text is what Google and the AI crawlers read, because Gumroad renders the description
server-side and copies its first sentence into the meta description. The copy carries the ladder,
the guarantee and a comparison with real competitor prices, and it never claims a saving against
three single-suite listings that are not for sale (only the Debt Snowball suite is listed alone).

Dry run by default:
  python3 scripts/update_gumroad_listing.py
  python3 scripts/update_gumroad_listing.py --execute
  python3 scripts/update_gumroad_listing.py --check     (read-only, exit 1 on any live mismatch)

Token: GUMROAD_TOKEN, else ~/.secrets/gumroad-token.txt. Never printed.

Facts: product specs come from the bundle ZIP and the live descriptions (37 tabs = 14 + 11 + 12,
three 100-page A4 PDFs, English and German). Competitor prices were read on 2026-12-08 from the
pages in VERTEX42_* and TILLER_URL.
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

BUNDLE_ID = "O9DywgJVvQH1q8aaanp02A=="
SUITE_ID = "eBZ100VgyVHTjkLcBioP_w=="
BUNDLE_URL = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
SUITE_URL = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"

# Cents. The ladder: Good $9.99 single, Better $19.99 collection, Best $49.00 commercial.
SINGLE_CENTS = 999
BUNDLE_CENTS = 1999
COMMERCIAL_CENTS = 4900
LICENSE_DIFF = COMMERCIAL_CENTS - BUNDLE_CENTS  # the variant adds this to the base price
LICENSE_CATEGORY = "License"
PERSONAL_VARIANT = "Personal Use"
COMMERCIAL_VARIANT = "Commercial License"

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
CALCULATOR_URL = "http://cellwork.45-81-7-108.nip.io/calculators/wedding-budget"
DEBT_CALCULATOR_URL = "http://cellwork.45-81-7-108.nip.io/calculators/debt-snowball"

BUNDLE_DESCRIPTION = f"""The Complete Cellwork 3-Suite Collection is a planning bundle of three spreadsheet suites in Microsoft Excel, Google Sheets and printable PDF.

It combines the Wedding Budget & Planning Suite, the Small Business & Trade Bookkeeping Suite, and the Debt Snowball & Annual Family Finance Suite: 37 linked spreadsheet tabs (14 wedding, 11 trade bookkeeping, 12 debt snowball) and three 100-page printable PDF workbooks, 300 A4 pages in total.

The download holds 3 Excel workbooks (.xlsx), 3 Google Sheets import files with the same tabs and formulas, and 3 printable PDF workbooks at 100 A4 pages each. Every suite comes in English and German, in one ZIP file downloaded after checkout.

Pricing: the Debt Snowball suite on its own is $9.99, the complete three-suite collection is $19.99, and the Commercial License that covers unlimited client work is $49.00. Pick Personal Use or the Commercial License in the License menu at checkout. Each is a one-time payment with no subscription and no per-client fee.

The 60-day money-back guarantee: if the collection does not do what this page says, ask for a refund within 60 days of purchase and you get your money back, no questions asked.

The wedding suite covers a guest list, seating chart, vendor bids, payment schedule and 12-month timeline. The trade bookkeeping suite covers job costing, an estimate calculator, income and expense ledgers, monthly P&L, a tax and VAT reserve, invoices and receivables, and a crew timesheet. The debt suite covers a debt inventory, snowball schedule, avalanche comparison, annual budget, monthly cash flow, sinking funds, net worth and an emergency fund.

For comparison, Vertex42 sells its Wedding Planner template at $9.95 for personal use and $97 for professional use (checked 2026-12-08): {VERTEX42_WEDDING_URL}. Its Debt Reduction Calculator Extended version costs $9.95 and its commercial use license costs $39.95 (checked 2026-12-08): {VERTEX42_DEBT_URL}. Tiller charges $99 a year for its bank-synced budget spreadsheets (checked 2026-12-08): {TILLER_URL}. MonsterOne sells a Life Organizer Bundle of Excel and Google Sheets spreadsheet templates: {MONSTERONE_URL}. MintDownloads sells an Ultimate Goal-Setting and Productivity Spreadsheet Bundle: {MINTDOWNLOADS_URL}. The Cellwork collection is sold directly on Gumroad, adds 300 A4 pages of printable PDF workbooks to the Excel and Google Sheets files, and charges once.

The usual questions: which formats are included? Microsoft Excel (.xlsx), Google Sheets import files and printable PDF. How many tabs? 37 across the three suites, in English and German. Is it a book or a spreadsheet? It is a spreadsheet bundle with printable PDF workbooks; no paperback ships from this page, and the A4 PDFs print at home. Is it a subscription? No, the collection is a one-time $19.99 purchase and the Commercial License is a one-time $49.00. Can I use it with clients? Yes, with the Commercial License, for unlimited clients. What if it does not work for me? Ask for a refund within 60 days and you get your money back. Can I try a calculator first? Yes, the free wedding budget calculator runs in the browser: {CALCULATOR_URL}

Product facts on this page: {BUNDLE_URL}"""

SUITE_DESCRIPTION = f"""The Cellwork Debt Snowball & Annual Family Finance Suite is a debt-payoff and budget planning spreadsheet for Microsoft Excel, Google Sheets and printable PDF.

It covers a debt inventory, a snowball payoff schedule for up to 25 debts with automatic monthly roll-over and interest saved, an avalanche comparison, a 12-month cash flow, sinking funds, net worth and an emergency fund, plus a 100-page household budget and payoff workbook PDF at A4 size.

The download holds the Excel workbook (.xlsx), the Google Sheets import file with the same tabs and formulas, and the printable PDF, in English and German, in one ZIP file downloaded after checkout.

Pricing: this suite on its own is $9.99, the complete three-suite collection is $19.99, and the Commercial License that covers unlimited client work is $49.00. Each is a one-time payment with no subscription.

The 60-day money-back guarantee: if the suite does not do what this page says, ask for a refund within 60 days of purchase and you get your money back, no questions asked.

Try the free interactive browser calculator first: {DEBT_CALCULATOR_URL}

Product facts on this page: {SUITE_URL}"""

# Claims each live description must carry, and claims neither may carry. --check applies the same.
MUST_HAVE = {
    "bundle": [
        "Complete Cellwork 3-Suite Collection",
        "Wedding Budget & Planning Suite",
        "Small Business & Trade Bookkeeping Suite",
        "Debt Snowball & Annual Family Finance Suite",
        "37",
        "300 A4 pages",
        "English and German",
        "$19.99",
        "$9.99",
        "$49.00",
        "Commercial License",
        GUARANTEE,
        VERTEX42_WEDDING_URL,
        VERTEX42_DEBT_URL,
        TILLER_URL,
        MONSTERONE_URL,
        MINTDOWNLOADS_URL,
        CALCULATOR_URL,
        BUNDLE_URL,
    ],
    "suite": [
        "Debt Snowball & Annual Family Finance Suite",
        "25 debts",
        "100-page",
        "English and German",
        "$9.99",
        "$19.99",
        "$49.00",
        "Commercial License",
        GUARANTEE,
        DEBT_CALCULATOR_URL,
        SUITE_URL,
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
STALE_PRICE = re.compile(r"\$(?:79|29)(?:\.00)?(?!\d)(?!\.\d)")

OPENING = {
    "bundle": "The Complete Cellwork 3-Suite Collection is",
    "suite": "The Cellwork Debt Snowball & Annual Family Finance Suite is",
}
EXPECTED_PRICE = {"bundle": BUNDLE_CENTS, "suite": SINGLE_CENTS}


def token() -> str:
    tok = os.environ.get("GUMROAD_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    raise SystemExit(f"no Gumroad token: set GUMROAD_TOKEN or write {TOKEN_FILE}")


def money(cents: int) -> str:
    return f"${cents / 100:,.2f}"


def normalize(description: str) -> str:
    """Gumroad stores an ampersand as &amp;, so compare and check the decoded text, not the stored bytes."""
    return html.unescape(description or "").strip()


def verify(description: str, key: str) -> list[str]:
    """Problems with a live or would-be description: missing facts, banned claims, weak opening."""
    d = normalize(description)
    problems = [f"missing: {s}" for s in MUST_HAVE[key] if s not in d]
    problems += [f"banned claim: {s}" for s in MUST_NOT_HAVE if s in d]
    problems += [f"stale price: {m.group(0)}" for m in STALE_PRICE.finditer(d)]
    problems += [f"fake anchor: {m.group(0)}" for m in FAKE_ANCHOR.finditer(d)]
    first = d.split("\n")[0]
    if len(first) > 160:
        problems.append(f"first sentence is {len(first)} chars, meta description clips at about 160")
    if not first.startswith(OPENING[key]):
        problems.append(f"first sentence must define the product and start with {OPENING[key]!r}")
    if money(EXPECTED_PRICE[key]) not in d:
        problems.append(f"missing the listing price {money(EXPECTED_PRICE[key])}")
    return problems


def price_problems(product: dict, key: str) -> list[str]:
    want = EXPECTED_PRICE[key]
    got = product.get("price")
    if got != want:
        return [f"price is {got} cents, expected {want}"]
    return []


def plan_variants(existing: list[dict]) -> dict:
    """What to do with the License variants: (create|update|keep) per name, and the final list.

    Pure so the plan is unit-tested without the API. `existing` holds dicts with `name` and
    `price_difference_cents`, as GET /variant_categories/:id/variants returns them.
    """
    want = {PERSONAL_VARIANT: 0, COMMERCIAL_VARIANT: LICENSE_DIFF}
    by_name = {v.get("name"): v for v in existing}
    ops = []
    for name, diff in want.items():
        current = by_name.get(name)
        if current is None:
            ops.append({"op": "create", "name": name, "price_difference_cents": diff})
        elif current.get("price_difference_cents") != diff:
            ops.append({"op": "update", "name": name, "price_difference_cents": diff})
        else:
            ops.append({"op": "keep", "name": name, "price_difference_cents": diff})
    extra = [name for name in by_name if name not in want]
    return {"ops": ops, "extra": extra}


def variant_problems(variants: list[dict]) -> list[str]:
    plan = plan_variants(variants)
    problems = [f"variant {o['name']} needs {o['op']}" for o in plan["ops"] if o["op"] != "keep"]
    problems += [f"unexpected variant: {name}" for name in plan["extra"]]
    return problems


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


def put_product(tok: str, pid: str, fields: dict) -> dict:
    return _call("PUT", f"/products/{urllib.parse.quote(pid, safe='')}", tok, fields)["product"]


def variant_categories(tok: str, pid: str) -> list[dict]:
    return _call(
        "GET", f"/products/{urllib.parse.quote(pid, safe='')}/variant_categories", tok
    ).get("variant_categories", [])


def create_variant_category(tok: str, pid: str, title: str) -> dict:
    return _call(
        "POST",
        f"/products/{urllib.parse.quote(pid, safe='')}/variant_categories",
        tok,
        {"title": title},
    )["variant_category"]


def variants_of(tok: str, pid: str, category_id: str) -> list[dict]:
    return _call(
        "GET",
        f"/products/{urllib.parse.quote(pid, safe='')}/variant_categories/"
        f"{urllib.parse.quote(category_id, safe='')}/variants",
        tok,
    ).get("variants", [])


def create_variant(tok: str, pid: str, category_id: str, name: str, diff: int) -> dict:
    return _call(
        "POST",
        f"/products/{urllib.parse.quote(pid, safe='')}/variant_categories/"
        f"{urllib.parse.quote(category_id, safe='')}/variants",
        tok,
        {"name": name, "price_difference_cents": diff},
    )["variant"]


def update_variant(tok: str, pid: str, category_id: str, variant_id: str, diff: int) -> dict:
    return _call(
        "PUT",
        f"/products/{urllib.parse.quote(pid, safe='')}/variant_categories/"
        f"{urllib.parse.quote(category_id, safe='')}/variants/{urllib.parse.quote(variant_id, safe='')}",
        tok,
        {"price_difference_cents": diff},
    )["variant"]


def ensure_license(tok: str, pid: str, execute: bool) -> list[str]:
    """Plan or apply the two License variants; returns one line per action."""
    lines: list[str] = []
    categories = variant_categories(tok, pid)
    category = next((c for c in categories if c.get("title") == LICENSE_CATEGORY), None)
    if category is None:
        lines.append(f"create variant category {LICENSE_CATEGORY!r}")
        if execute:
            category = create_variant_category(tok, pid, LICENSE_CATEGORY)
    if category is None:
        lines.append("create variants: " + ", ".join(f"{n} +{money(d)}" for n, d in
                                                    ((PERSONAL_VARIANT, 0), (COMMERCIAL_VARIANT, LICENSE_DIFF))))
        return lines
    existing = variants_of(tok, pid, category["id"])
    plan = plan_variants(existing)
    by_name = {v.get("name"): v for v in existing}
    for op in plan["ops"]:
        verb = op["op"]
        lines.append(f"{verb} variant {op['name']!r} at +{money(op['price_difference_cents'])}")
        if not execute or verb == "keep":
            continue
        if verb == "create":
            create_variant(tok, pid, category["id"], op["name"], op["price_difference_cents"])
        else:
            update_variant(tok, pid, category["id"], by_name[op["name"]]["id"], op["price_difference_cents"])
    for name in plan["extra"]:
        lines.append(f"keep existing variant {name!r} (not part of the ladder)")
    return lines


def summary(old: str, new: str) -> str:
    first = new.strip().split("\n")[0]
    return (
        f"old: {len(old.split())} words, {len(old)} chars\n"
        f"new: {len(new.split())} words, {len(new)} chars\n"
        f"meta description ({len(first)} chars): {first}\n"
        f"first line changed: {first != old.strip().split(chr(10))[0]}"
    )


def diff(old: str, new: str) -> str:
    return "\n".join(
        difflib.unified_diff(old.splitlines(), new.splitlines(), "live", "new", lineterm="", n=1)
    )


PRODUCTS = {
    "bundle": {"id": BUNDLE_ID, "url": BUNDLE_URL, "description": BUNDLE_DESCRIPTION},
    "suite": {"id": SUITE_ID, "url": SUITE_URL, "description": SUITE_DESCRIPTION},
}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--execute", action="store_true", help="write prices, variants and descriptions")
    g.add_argument("--check", action="store_true", help="read the live listings, verify, change nothing")
    args = ap.parse_args(argv)

    tok = token()
    live = {key: get_product(tok, p["id"]) for key, p in PRODUCTS.items()}

    if args.check:
        problems: dict[str, list[str]] = {}
        for key, product in live.items():
            found = verify(product.get("description") or "", key)
            found += price_problems(product, key)
            if key == "bundle":
                found += variant_problems(
                    [v for c in variant_categories(tok, BUNDLE_ID) if c.get("title") == LICENSE_CATEGORY
                     for v in variants_of(tok, BUNDLE_ID, c["id"])]
                )
            problems[key] = found
        ok = not any(problems.values())
        print(json.dumps({"ok": ok, "problems": problems,
                          "prices": {k: money(p.get("price") or 0) for k, p in live.items()}}, indent=2))
        return 0 if ok else 1

    planned: list[str] = []
    for key, product in live.items():
        want = EXPECTED_PRICE[key]
        if product.get("price") != want:
            planned.append(f"{key}: price {money(product.get('price') or 0)} -> {money(want)}")
        else:
            planned.append(f"{key}: price already {money(want)}")
    planned.append(f"bundle: License variants {PERSONAL_VARIANT} +$0.00, "
                   f"{COMMERCIAL_VARIANT} +{money(LICENSE_DIFF)} (={money(COMMERCIAL_CENTS)})")
    for key, product in live.items():
        print("=" * 70)
        print(key, product.get("short_url"))
        print(summary(product.get("description") or "", PRODUCTS[key]["description"]))
        print(diff(product.get("description") or "", PRODUCTS[key]["description"]))
    print("=" * 70)
    print("\n".join(planned))

    bad = [f"{key}: {p}" for key, p in
           ((key, verify(PRODUCTS[key]["description"], key)) for key in PRODUCTS) if p]
    if bad:
        print("refusing to write, the new text fails its own check:", *bad, sep="\n  ")
        return 1
    if not args.execute:
        print("\ndry run: pass --execute to write these to the two listings above")
        return 0

    if live["bundle"].get("published") is not True or live["suite"].get("published") is not True:
        raise SystemExit("refusing to write: a product is not published")
    # Refuse if a product price is neither the known old price nor the new one (someone else changed it).
    known_old = {"bundle": 7900, "suite": 2900}
    for key, product in live.items():
        if product.get("price") not in (known_old[key], EXPECTED_PRICE[key]):
            raise SystemExit(f"refusing to write {key}: live price {product.get('price')} is neither "
                             f"{known_old[key]} nor {EXPECTED_PRICE[key]}")

    # Prices first: if a later step fails, the visible price is still the intended one.
    for key, product in live.items():
        if product.get("price") != EXPECTED_PRICE[key]:
            put_product(tok, product["id"], {"price": EXPECTED_PRICE[key]})

    for line in ensure_license(tok, BUNDLE_ID, execute=True):
        print(line)

    for key, product in live.items():
        put_product(tok, product["id"], {"description": PRODUCTS[key]["description"]})

    read_back = {key: get_product(tok, p["id"]) for key, p in PRODUCTS.items()}
    problems: dict[str, list[str]] = {}
    for key, product in read_back.items():
        found = verify(product.get("description") or "", key)
        found += price_problems(product, key)
        problems[key] = found
    problems["bundle"] += variant_problems(
        [v for c in variant_categories(tok, BUNDLE_ID) if c.get("title") == LICENSE_CATEGORY
         for v in variants_of(tok, BUNDLE_ID, c["id"])]
    )
    ok = not any(problems.values())
    print(json.dumps({
        "wrote": {key: p["url"] for key, p in PRODUCTS.items()},
        "prices": {k: money(p.get("price") or 0) for k, p in read_back.items()},
        "read_back_matches": ok,
        "problems": problems,
    }, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
