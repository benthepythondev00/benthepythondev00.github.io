#!/usr/bin/env python3
"""Apply the Cellwork / ClearLedger positioning split and the three $0+ lead magnets on Gumroad.

Two listings, two audiences, one store:

  ClearLedger 2027 (gumroad:KnaTu7OZrRIyaqDb1_W10w==)  ->  one person tracking monthly cash flow and net worth
  Cellwork Debt Snowball (gumroad:eBZ100VgyVHTjkLcBioP_w==)  ->  a couple or family running a 12-month payoff plan

Both listings sold a 25-debt payoff engine and both said "personal finance", so a buyer could not tell which
one to open. The copy now names the audience in the first sentence, cross-links the other build, and compares
one named rival with a real number (Tiller $99/yr for the solo tracker, Vertex42's 10-creditor free limit and
$9.95 Extended for the family payoff). "debt snowball" moves off ClearLedger's tags and onto Cellwork's.

Then three $0+ pay-what-you-want starters, each with files attached and each pointing at its own paid build:
  Free 10-Creditor Debt Snowball Sheet     -> Cellwork suite $29
  Free 72-Hour Emergency Estate Checklist  -> LegacyVault 2027 $27
  Free 3-Page Large-Print Mandala Sampler  -> Bold & Easy Mandalas $5.99

Gumroad's workflow emails are gated (help center 131: no email sends until the account has earned $100 after
fees and received a payout, and this store has zero sales), so the day-0 step rides in the product's receipt
text, which always sends. The day-3 and day-7 emails ship as copy in docs/workflow-emails.md, ready to paste
the day the gate lifts; the script reports that gate instead of pretending the series is live.

Never sends a price for the two existing listings: pricing is Ben's, not this script's.

  python3 scripts/apply_gumroad_funnel.py             # dry run: read the live store, print the diff
  python3 scripts/apply_gumroad_funnel.py --execute   # write the changes and read them back
  python3 scripts/apply_gumroad_funnel.py --verify    # read-only drift check, exit 1 when the live store is off
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.gumroad.com/v2"
ROOT = Path(__file__).resolve().parent.parent
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
RECORD_PATH = ROOT / "data" / "gumroad-funnel.json"

CLEARLEDGER_ID = "KnaTu7OZrRIyaqDb1_W10w=="
CELLWORK_DEBT_ID = "eBZ100VgyVHTjkLcBioP_w=="

CELLWORK_DEBT_URL = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"
CLEARLEDGER_URL = "https://benthepythondev.gumroad.com/l/fumlx"
LEGACYVAULT_URL = "https://benthepythondev.gumroad.com/l/azdvsl"
MANDALA_BOOK_URL = "https://benthepythondev.gumroad.com/l/dkonga"
VERTEX42_URL = "https://www.vertex42.com/Calculators/debt-reduction-calculator.html"
TILLER_URL = "https://www.tillerhq.com/pricing/"

CLEARLEDGER_NAME = (
    "ClearLedger 2027 — Automated Monthly Cashflow & Net Worth Tracker (Excel + Google Sheets)"
)
CELLWORK_DEBT_NAME = (
    "Cellwork — Debt Snowball & Family Budget Suite for Couples (Excel + Google Sheets + PDF)"
)

CLEARLEDGER_DESCRIPTION = f"""ClearLedger 2027 is a personal finance spreadsheet for one person: twelve months of cash flow and a net worth line you update once a month, in Microsoft Excel or Google Sheets, with no bank login and no macros. It costs $39 once. Tiller costs $99 every year and needs your bank credentials.

What you get in the download:
- 8-tab workbook (.xlsx), a pre-filled demo and a blank starter, 6,354 formulas in each, locale-safe for US and EU number formats
- Monthly cash flow tab: income, fixed costs, variable costs, and the one number that is actually left over
- Net worth tab: assets and liabilities month by month, with the chart that shows the trend
- 25-debt Avalanche vs Snowball calculator with the exact debt-free month and the interest saved
- 15-minute quick start and one-click Google Sheets import guide (PDF)
- Monthly Money Date Notion companion (.md)
- Optional Tier 2 edition ($58) adds a couples proportional split dashboard and shared expense log

Who it is for: one person who wants the numbers without connecting a bank account. Two people running one household budget want a different build. The Cellwork Debt Snowball & Family Budget Suite tracks up to 25 debts, sinking funds and a 12-month family cash flow for $29: {CELLWORK_DEBT_URL}

How it compares with Tiller ({TILLER_URL}): Tiller pulls transactions from your bank automatically and bills $99 a year. ClearLedger is a file you own: you enter the month's numbers yourself, so nothing is linked to your accounts.

Questions buyers ask:
- Do I need to give it my bank login? No. There is no connection to any bank.
- Is it a subscription? No, $39 once, and the file keeps working.
- Does it work in Google Sheets? Yes, an import file is included next to the .xlsx.
- Can it handle debt payoff? Yes, up to 25 debts, avalanche and snowball side by side.
- Can my partner use the same copy? Yes, but the household build is the Cellwork suite above.
- What if I use a comma decimal separator? The formulas are locale-safe for US and EU formats.

Organizational spreadsheet for personal household use only. Not financial, tax or investment advice."""

CELLWORK_DEBT_DESCRIPTION = f"""Cellwork Debt Snowball is the household version of a payoff spreadsheet: one 12-month plan for every debt in the house, sinking funds for the bills you already know are coming, and a monthly cash flow a couple can fill in together. Microsoft Excel, Google Sheets and a 100-page printable PDF, $29 once, English and German in the same download.

What is in the 12 tabs:
- Debt inventory and snowball cascade for up to 25 debts: order, monthly roll-over, the month each one clears, interest saved
- Avalanche comparison next to the snowball, so you can see what the order costs or saves
- Annual family budget and a 12-month cash flow that handles school terms, insurance renewals and holidays
- Sinking funds for the irregular bills: car service, gifts, school, insurance excess, one tab per fund with a monthly target
- Net worth and an emergency fund tracker
- 100-page A4 printable workbook: 12-month budget ledgers, debt milestone checklists, sinking fund and emergency trackers

Who it is for: two people running one household, or a family with irregular bills. If you are one person tracking your own cash flow and net worth, the ClearLedger 2027 tracker is the solo build instead: {CLEARLEDGER_URL}

How it compares with the free Vertex42 Debt Reduction Calculator ({VERTEX42_URL}): Vertex42's free sheet holds 10 creditors and its Extended version is $9.95 for a payoff schedule alone. Cellwork holds 25 debts in Excel, Google Sheets and a printable PDF, and adds sinking funds, the annual family budget and net worth in the same $29 purchase, in English and German.

Questions buyers ask:
- Excel or Google Sheets? Both, plus the A4 PDF workbook.
- How many debts? Up to 25. A second file covers a larger year, or write to the store.
- Is it a subscription? No, $29 once.
- Does it connect to my bank? No. You type the balances in once a month, so no credentials leave your house.
- Can we start free? Yes, the 10-creditor starter sheet is $0, pay what you want: https://benthepythondev.gumroad.com/l/free-debt-snowball-sheet
- Does it work in German? The download includes English and German editions.

Organizational spreadsheet for personal household use only. Not financial, tax or investment advice."""

CLEARLEDGER_TAGS = [
    "personal finance",
    "budget spreadsheet",
    "google sheets",
    "excel budget",
    "net worth tracker",
    "cash flow tracker",
    "tiller alternative",
]
CELLWORK_DEBT_TAGS = [
    "personal finance",
    "couples budget",
    "debt snowball",
    "sinking funds",
    "family budget",
    "google sheets",
    "debt payoff sheet",
]

MAGNETS = [
    {
        "slug": "free-debt-snowball-sheet",
        "name": "Free 10-Creditor Debt Snowball Sheet (Excel + Google Sheets)",
        "permalink": "free-debt-snowball-sheet",
        "file": "lead-magnets/free-10-creditor-debt-snowball.xlsx",
        "file_name": "free-10-creditor-debt-snowball.xlsx",
        "cover": "https://benthepythondev00.github.io/covers/free-debt-snowball-sheet.png",
        "tags": ["debt snowball", "debt payoff", "budget spreadsheet", "google sheets", "excel budget", "free budget"],
        "receipt": (
            "Thanks for downloading the free 10-creditor debt snowball sheet. The file is attached to this receipt "
            "and is also on the product page, so you can re-download it any time.\n\n"
            "First ten minutes: open the Snowball Plan tab, type the smallest balance first, and read column E. "
            "That number is the debt to attack. Column F is the real amortisation for each debt at its own minimum.\n\n"
            "What this sheet leaves out: the month-by-month cascade where a cleared payment rolls onto the next debt, "
            f"more than ten creditors, and a printable workbook. The Cellwork suite does all three for up to 25 debts ($29): {CELLWORK_DEBT_URL}\n\n"
            f"If you are one person tracking cash flow rather than a household payoff plan, ClearLedger 2027 is the other build ($39): {CLEARLEDGER_URL}"
        ),
        "description": (
            "A free ten-creditor debt payoff sheet for Microsoft Excel and Google Sheets. Type a balance, an APR and a "
            "minimum payment for each debt, and the sheet works out the snowball order, the months each debt takes at "
            "its own minimum, and the interest those minimum payments cost. Pay $0, or leave a tip.\n\n"
            "What is in the file:\n"
            "- 10 creditor rows with balance, APR and minimum payment\n"
            "- Snowball order: RANK puts the smallest balance first, which is the order to attack\n"
            "- Months at minimums: NPER does the real amortisation, not a rule of thumb\n"
            "- A flag when a minimum payment does not cover that month's interest\n"
            "- A debt-free month and a place for the extra you could add\n"
            "- Excel .xlsx plus a Google Sheets import, no macros\n\n"
            "What it does not do: it stops at ten creditors and it does not run the month-by-month cascade where a "
            f"cleared payment rolls onto the next debt. The Cellwork suite does both for up to 25 debts ($29): {CELLWORK_DEBT_URL}\n\n"
            f"If you are one person tracking cash flow rather than a household payoff plan, ClearLedger 2027 is the other build ($39): {CLEARLEDGER_URL}"
        ),
        "must_have": ["10 creditor rows", "NPER", "RANK", CELLWORK_DEBT_URL, "Pay $0"],
    },
    {
        "slug": "free-estate-checklist",
        "name": "Free 72-Hour Emergency Estate Checklist (Printable PDF)",
        "permalink": "free-estate-checklist",
        "file": "lead-magnets/free-72-hour-estate-checklist.pdf",
        "file_name": "free-72-hour-estate-checklist.pdf",
        "cover": "https://benthepythondev00.github.io/covers/free-estate-checklist.png",
        "tags": ["estate planning", "checklist", "will", "family organizer", "printable pdf", "emergency binder"],
        "receipt": (
            "Thanks for downloading the 72-hour emergency estate checklist. The three A4 pages are attached to this "
            "receipt and on the product page, so you can print them again any time.\n\n"
            "Start with page 1: the six documents, and the one address where the originals live. Then page 2, the twelve "
            "calls in rough order. Page 3 is the table you will be glad you filled in.\n\n"
            f"The full 10-section organizer, with every account, policy, recurring bill and digital pointer in one fillable kit, is LegacyVault 2027 ($27): {LEGACYVAULT_URL}"
        ),
        "description": (
            "A free three-page printable checklist for the first days after someone dies, or for the weekend you finally "
            "write it down: the six documents to find, the twelve calls to make in order, and one table for the accounts. "
            "A4 PDF, 13 pt print. Pay $0, or leave a tip.\n\n"
            "What is in it:\n"
            "- Page 1: the six documents to locate today, from the will to the password manager recovery kit, plus the address where the originals live\n"
            "- Page 2: twelve calls in a rough order, each with a line for the date and reference number\n"
            "- Page 3: an eight-row table for accounts, where the paperwork is, and who can access it\n"
            "- Large print, black on white, no colour printing needed\n\n"
            "It is an organizing worksheet, not legal advice: wills, beneficiary forms and probate rules differ by state "
            "and country.\n\n"
            f"The full 10-section organizer, with every bank account, policy, recurring bill and digital pointer in one fillable kit, is LegacyVault 2027 ($27): {LEGACYVAULT_URL}"
        ),
        "must_have": ["three-page", "twelve calls", LEGACYVAULT_URL, "not legal advice", "Pay $0"],
    },
    {
        "slug": "free-mandala-sampler",
        "name": "Free 3-Page Large-Print Mandala Sampler (A4 Coloring PDF)",
        "permalink": "free-mandala-sampler",
        "file": "lead-magnets/free-large-print-mandala-sampler.pdf",
        "file_name": "free-large-print-mandala-sampler.pdf",
        "cover": "https://benthepythondev00.github.io/covers/free-mandala-sampler.png",
        "tags": ["coloring pages", "mandala", "large print", "adult coloring", "printable pdf", "senior activity"],
        "receipt": (
            "Thanks for downloading the three-page large-print mandala sampler. The A4 pages are attached to this receipt "
            "and on the product page, so you can print them again any time.\n\n"
            "Print at 100% and do not let the printer scale to fit: the lines are 2.6 to 3.4 pt, so they stay inside the "
            "lines even with a broad marker. Page 1 is the easiest, page 3 the most detailed.\n\n"
            f"The full book has 50 printable pages at 300 DPI ($5.99): {MANDALA_BOOK_URL}"
        ),
        "description": (
            "Three free A4 mandala coloring pages at 2.6 to 3.4 pt line weight: thick enough to colour with a marker, a "
            "brush pen or a shaky hand, and large enough to see without leaning in. Print at 100% and you have three "
            "finished pages in an afternoon. Pay $0, or leave a tip.\n\n"
            "What is in it:\n"
            "- Page 1: twelve petals and a six-point star, the easiest to start with\n"
            "- Page 2: six leaves inside one wave ring\n"
            "- Page 3: a sixteen-point star, a petal band and an eight-point centre\n"
            "- A4, black lines on white, no colour printing, no bleed settings to change. On US Letter paper pick Fit to page.\n\n"
            "Drawn as vector paths, so the lines stay crisp at any print size.\n\n"
            f"The full book has 50 printable pages at 300 DPI ($5.99): {MANDALA_BOOK_URL}"
        ),
        "must_have": ["2.6", "3.4", MANDALA_BOOK_URL, "A4", "Pay $0"],
    },
]

# Every magnet is $0 with pay-what-you-want open, so a tip is possible but never required.
MAGNET_PRICE = 0
STORE_URL = "https://benthepythondev.gumroad.com/l"


class GumroadError(RuntimeError):
    pass


def token() -> str:
    tok = os.environ.get("GUMROAD_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.is_file():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    raise SystemExit(f"no Gumroad token at {TOKEN_FILE}")


def _form(pairs: list[tuple[str, str]]) -> bytes:
    return urllib.parse.urlencode(pairs).encode()


def http_json(method: str, url: str, data: bytes | None = None, headers: dict | None = None, timeout: int = 60) -> dict:
    """One JSON call to the Gumroad API. Tests replace this with a fake, so no test touches the network."""
    request = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:300]
        raise GumroadError(f"{method} {url.split('?')[0]} answered {exc.code}: {body}") from exc


def http_probe(url: str, timeout: int = 10) -> int:
    """The HTTP status of a public asset. A cover can only be attached once GitHub Pages serves it, which is
    after the merge and the Pages deploy; this is how the script knows rather than guessing."""
    request = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except urllib.error.URLError:
        return 0


def http_put_part(url: str, body: bytes, timeout: int = 180) -> str:
    """PUT one presigned part and return its ETag. Its own function so a test can stub the byte transfer."""
    request = urllib.request.Request(url, data=body, method="PUT")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return (response.headers.get("etag") or "").strip('"')


def list_products(tok: str, call=http_json) -> list[dict]:
    """Every product. The v2 list is paginated by page_key (10 per page) and ignores ?page=."""
    products: list[dict] = []
    key = ""
    for _ in range(20):
        url = f"{API}/products?access_token={urllib.parse.quote(tok)}"
        if key:
            url += f"&page_key={urllib.parse.quote(key)}"
        payload = call("GET", url)
        page = payload.get("products") or []
        products += page
        key = payload.get("next_page_key") or ""
        if not key or not page:
            break
    return products


def get_product(product_id: str, tok: str, call=http_json) -> dict:
    payload = call("GET", f"{API}/products/{urllib.parse.quote(product_id)}?access_token={urllib.parse.quote(tok)}")
    if not payload.get("success") or not payload.get("product"):
        raise GumroadError(f"no product {product_id}: {payload.get('message')}")
    return payload["product"]


def update_product(product_id: str, fields: list[tuple[str, str]], tok: str, call=http_json) -> dict:
    """PUT one product. `fields` is ordered pairs, so repeated keys (tags[], files[][url]) survive encoding."""
    payload = call(
        "PUT",
        f"{API}/products/{urllib.parse.quote(product_id)}",
        data=_form([("access_token", tok)] + fields),
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    if not payload.get("success"):
        raise GumroadError(f"update of {product_id} refused: {payload.get('message')}")
    return payload.get("product") or {}


def upload_file(path: Path, tok: str, call=http_json) -> str:
    """presign -> PUT each part -> complete, the same four-step flow the engine's books listing uses."""
    path = Path(path)
    if not path.is_file():
        raise GumroadError(f"missing file to upload: {path}")
    presign = call(
        "POST",
        f"{API}/files/presign",
        data=_form([("access_token", tok), ("filename", path.name), ("file_size", str(path.stat().st_size))]),
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    if not presign.get("success") or not presign.get("parts"):
        raise GumroadError(f"presign refused {path.name}: {presign.get('message') or presign.get('error')}")
    body = path.read_bytes()
    parts: list[tuple[str, str]] = []
    for part in presign["parts"]:
        etag = http_put_part(part["presigned_url"], body)
        if not etag:
            raise GumroadError(f"upload of {path.name} returned no ETag")
        parts.append((str(part.get("part_number")), etag))
    complete_fields = [("access_token", tok), ("upload_id", presign["upload_id"]), ("key", presign["key"])]
    for number, etag in parts:
        complete_fields += [("parts[][part_number]", number), ("parts[][etag]", etag)]
    done = call(
        "POST",
        f"{API}/files/complete",
        data=_form(complete_fields),
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    if not done.get("success") or not done.get("file_url"):
        raise GumroadError(f"complete refused {path.name}: {done.get('message') or done.get('error')}")
    return done["file_url"]


def describe(product: dict) -> dict:
    return {
        "id": product.get("id"),
        "name": product.get("name"),
        "price": product.get("price"),
        "customizable_price": product.get("customizable_price"),
        "published": product.get("published"),
        "tags": product.get("tags") or [],
        "files": [f.get("name") for f in (product.get("files") or [])],
        "url": product.get("short_url") or "",
        "description": product.get("description") or "",
        "receipt": product.get("custom_receipt") or product.get("custom_receipt_text") or "",
    }


def diff_text(before: str, after: str, label: str) -> str:
    if before == after:
        return f"{label}: unchanged"
    diff = difflib.unified_diff(
        before.splitlines(), after.splitlines(), fromfile=f"{label} (live)", tofile=f"{label} (new)", lineterm="", n=0
    )
    return "\n".join(diff)


def tag_problems(product: dict, wanted: list[str], forbidden: list[str] | None = None) -> list[str]:
    """Tags decide which search a listing can be found in, so a rewrite that leaves the old tag is not done."""
    have = {str(t).strip().lower() for t in (product.get("tags") or [])}
    problems = [f"tag {tag} missing" for tag in wanted if tag.strip().lower() not in have]
    problems += [f"tag {tag} still present" for tag in (forbidden or []) if tag.strip().lower() in have]
    return problems


def problem_list(product: dict, must_have: list[str]) -> list[str]:
    """Facts the live listing must carry. A miss means the copy drifted or the write did not land."""
    text = " ".join([product.get("name") or "", product.get("description") or ""]).lower()
    return [claim for claim in must_have if claim.lower() not in text]


def plan_listings(products: list[dict]) -> list[dict]:
    """The two existing listings, with the copy this job applies."""
    by_id = {p.get("id"): p for p in products}
    plans = []
    for product_id, name, description, tags, must, forbidden in (
        (CLEARLEDGER_ID, CLEARLEDGER_NAME, CLEARLEDGER_DESCRIPTION, CLEARLEDGER_TAGS, ["Tiller", "one person"], ["debt snowball"]),
        (CELLWORK_DEBT_ID, CELLWORK_DEBT_NAME, CELLWORK_DEBT_DESCRIPTION, CELLWORK_DEBT_TAGS, ["couple", "Vertex42"], []),
    ):
        live = by_id.get(product_id)
        if not live:
            raise GumroadError(f"product {product_id} is not in the store list")
        plans.append(
            {
                "id": product_id,
                "name": name,
                "description": description,
                "tags": tags,
                "must_have": must,
                "must_not_have_tags": forbidden,
                "live": live,
            }
        )
    return plans


def find_magnet(products: list[dict], spec: dict) -> dict | None:
    """Match on the listing name or its permalink, so a second run updates instead of creating a twin."""
    for product in products:
        name = (product.get("name") or "").strip().lower()
        permalink = product.get("custom_permalink") or ""
        if name == spec["name"].strip().lower() or permalink == spec["permalink"]:
            return product
    return None


def apply_listing(plan: dict, tok: str, execute: bool, call=http_json) -> dict:
    live = plan["live"]
    fields: list[tuple[str, str]] = [("name", plan["name"]), ("description", plan["description"])]
    fields += [("tags[]", tag) for tag in plan["tags"]]
    if execute:
        updated = update_product(plan["id"], fields, tok, call)
        product = updated
    else:
        product = live  # a dry run reads the store as it is, never a pretend post-update version
    return {
        "id": plan["id"],
        "action": "updated" if execute else "would update",
        "name_changed": (live.get("name") or "") != plan["name"],
        "old_name": live.get("name"),
        "name": product.get("name") or "",
        "tags": product.get("tags") or [],
        "missing_claims": problem_list(product, plan["must_have"])
        + tag_problems(product, plan["tags"], plan.get("must_not_have_tags")),
        "diff": diff_text(live.get("description") or "", plan["description"], "description"),
    }


def apply_magnet(spec: dict, products: list[dict], tok: str, execute: bool, call=http_json, probe=None) -> dict:
    existing = find_magnet(products, spec)
    out: dict = {"slug": spec["slug"], "action": "", "id": "", "missing_claims": []}

    if existing:
        product_id = existing.get("id")
        fields: list[tuple[str, str]] = [
            ("name", spec["name"]),
            ("description", spec["description"]),
            ("customizable_price", "true"),
            ("custom_receipt", spec["receipt"]),
        ]
        fields += [("tags[]", tag) for tag in spec["tags"]]
        out["action"] = "updated" if execute else "would update"
        if execute:
            product = update_product(product_id, fields, tok, call)
        else:
            product = {**existing, "name": spec["name"], "description": spec["description"], "tags": spec["tags"]}
    else:
        out["action"] = "created" if execute else "missing"
        product = {"name": spec["name"], "description": spec["description"], "price": MAGNET_PRICE}
        if not execute:
            # nothing to verify against: the listing does not exist on the store
            out.update({"id": "", "price": None, "published": False, "files": [],
                        "url": f"{STORE_URL}/{spec['permalink']}",
                        "missing_claims": ["listing absent from the store"]})
            return out
        if execute:
            created = call(
                "POST",
                f"{API}/products",
                data=_form(
                    [
                        ("access_token", tok),
                        ("name", spec["name"]),
                        ("price", str(MAGNET_PRICE)),
                        ("description", spec["description"]),
                        ("native_type", "digital"),
                    ]
                ),
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            if not created.get("success") or not (created.get("product") or {}).get("id"):
                raise GumroadError(f"Gumroad refused the product {spec['slug']}: {created.get('message')}")
            product_id = created["product"]["id"]
            file_url = upload_file(ROOT / spec["file"], tok, call)
            tag_fields = [("access_token", tok), ("files[][url]", file_url), ("files[][name]", spec["file_name"])]
            tag_fields += [("tags[]", tag) for tag in spec["tags"]]
            tag_fields += [("customizable_price", "true"), ("custom_permalink", spec["permalink"]), ("custom_receipt", spec["receipt"])]
            product = update_product(product_id, tag_fields[1:], tok, call)
            out["cover"] = attach_cover(product_id, spec, tok, call, probe)
            enabled = call(
                "PUT",
                f"{API}/products/{urllib.parse.quote(product_id)}/enable",
                data=_form([("access_token", tok)]),
                headers={"content-type": "application/x-www-form-urlencoded"},
            )
            if not enabled.get("success"):
                out["enable_refused"] = str(enabled.get("message") or "")[:160]
            product = get_product(product_id, tok, call)

    out["id"] = product.get("id") or ""
    out["price"] = product.get("price")
    out["published"] = product.get("published")
    out["customizable_price"] = product.get("customizable_price")
    out["files"] = [f.get("name") for f in (product.get("files") or [])]
    out["url"] = product.get("short_url") or ""
    missing = problem_list(product, spec["must_have"]) + tag_problems(product, spec["tags"])
    attached = [f.get("name") for f in (product.get("files") or [])]
    if spec["file_name"] not in attached:
        missing.append(f'file {spec["file_name"]} not attached')
    if str(product.get("customizable_price")).lower() not in ("true", "1"):
        missing.append("pay-what-you-want is not open")
    if not product.get("covers"):
        missing.append("listing cover not attached")
    if not product.get("published"):
        missing.append("listing is not published")
    out["missing_claims"] = missing
    return out


def attach_cover(product_id: str, spec: dict, tok: str, call=http_json, probe=None) -> str:
    """Attach the listing cover once its public URL answers. Returns a short status for the report."""
    status = (probe or http_probe)(spec["cover"])
    if status != 200:
        return f"skipped: {spec['cover']} answered {status or 'no connection'}, not public yet"
    payload = call(
        "POST",
        f"{API}/products/{urllib.parse.quote(product_id)}/covers",
        data=_form([("access_token", tok), ("url", spec["cover"])]),
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    return "attached" if payload.get("success") else f"refused: {str(payload.get('message'))[:120]}"


def covers_only(products: list[dict], tok: str, call=http_json, probe=None) -> list[dict]:
    """Attach any missing covers to listings that already exist. Idempotent, and the step to run after the
    GitHub Pages deploy publishes /covers/free-*.png (Gumroad fetches the image itself)."""
    out: list[dict] = []
    for spec in MAGNETS:
        found = find_magnet(products, spec)
        if not found:
            out.append({"slug": spec["slug"], "status": "listing absent from the store"})
            continue
        out.append({"slug": spec["slug"], "status": attach_cover(found["id"], spec, tok, call, probe),
                    "id": found["id"], "url": found.get("short_url") or ""})
    return out


def workflow_gate(tok: str, call=http_json) -> dict:
    """Gumroad will not send workflow or broadcast email until the account has earned $100 after fees and been
    paid out (help center article 131). Read the sales list and report the gate instead of scheduling emails."""
    payload = call("GET", f"{API}/sales?access_token={urllib.parse.quote(tok)}&page=1")
    sales = payload.get("sales") or []
    return {
        "sales_seen": len(sales),
        "emails_gated": len(sales) == 0,
        "gate": "no workflow email sends until the account has earned $100 after fees and received a payout",
        "day0_carried_by": "product receipt text (custom_receipt), which always sends",
    }


def run(execute: bool, call=None, probe=None, tok: str = "") -> dict:
    call = call or http_json
    tok = tok or token()
    products = list_products(tok, call)
    plans = plan_listings(products)
    report: dict = {"success": True, "execute": execute, "listings": [], "magnets": [], "workflow": {}}
    for plan in plans:
        report["listings"].append(apply_listing(plan, tok, execute, call))
    if execute:
        products = list_products(tok, call)  # re-read so a just-created magnet is found, not duplicated
    for spec in MAGNETS:
        report["magnets"].append(apply_magnet(spec, products, tok, execute, call, probe))
    report["workflow"] = workflow_gate(tok, call)
    missing = [
        {"item": entry["slug"] if "slug" in entry else entry["id"], "missing": entry["missing_claims"]}
        for entry in report["listings"] + report["magnets"]
        if entry["missing_claims"]
    ]
    report["missing_claims"] = missing
    report["ok"] = not missing
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--execute", action="store_true", help="write the changes (default is a dry run)")
    ap.add_argument("--verify", action="store_true", help="read-only: fail when the live store does not carry the copy")
    ap.add_argument("--json", action="store_true", help="print the report as one JSON object")
    ap.add_argument("--covers-only", action="store_true",
                    help="attach any missing listing covers to listings that already exist (run after the Pages deploy)")
    args = ap.parse_args(argv)

    if args.covers_only:
        tok = token()
        covers = covers_only(list_products(tok), tok)
        print(json.dumps(covers, indent=2))
        return 0 if all(entry["status"] in ("attached", "skipped") for entry in covers) else 1

    try:
        report = run(execute=args.execute)
    except GumroadError as exc:
        # a store that is missing one of the two listings is a failure of the live state, not a crash
        print(f"live store is off: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for entry in report["listings"]:
            print(f'[listing] {entry["action"]} {entry["id"]}')
            print(entry["diff"] or "(no description change)")
            print(f'  tags: {", ".join(entry["tags"])}')
            if entry["missing_claims"]:
                print(f'  MISSING: {entry["missing_claims"]}')
        for entry in report["magnets"]:
            print(f'[magnet] {entry["action"]} {entry["slug"]} price={entry.get("price")} files={entry.get("files")}')
            if entry.get("cover"):
                print(f'  cover: {entry["cover"]}')
            if entry["missing_claims"]:
                print(f'  MISSING: {entry["missing_claims"]}')
        print(f'[workflow] {report["workflow"]["gate"]}; day 0 rides in {report["workflow"]["day0_carried_by"]}')
    if args.verify and not report["ok"]:
        print("live copy is off: " + json.dumps(report["missing_claims"]), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
