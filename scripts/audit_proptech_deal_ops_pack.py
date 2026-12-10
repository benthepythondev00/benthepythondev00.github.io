#!/usr/bin/env python3
"""Audit the live PropTech Rental Deal & Comps Ops Pack like a buyer: read the listing, download the ZIP
it delivers, and check every claim against the files inside.

The product is a Gumroad digital pack, so "what a screen shows" is the listing page and "the known
answer" is the committed pack in products/proptech-deal-ops-pack/. This script catches the class of
bug the quality audit exists for: a listing that sells "500 rows" of rental comps while the ZIP holds
500 invented placeholder rows, a price printed in the copy that no longer matches the product, a tag
cut off at the 20-character limit, an "importable" workflow whose nodes have no parameters.

  python3 scripts/audit_proptech_deal_ops_pack.py            # read the live product and the ZIP (no writes)
  python3 scripts/audit_proptech_deal_ops_pack.py --json     # machine-readable report
  python3 scripts/audit_proptech_deal_ops_pack.py --zip path/to/file.zip --product path/to/product.json

Exit code 0 only when every check passes. The token is read from GUMROAD_TOKEN or
~/.secrets/gumroad-token.txt and never printed.
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "products" / "proptech-deal-ops-pack"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
API = "https://api.gumroad.com/v2"

PRODUCT_ID = "1RdSuUWPNCkAMQO-Q6BhcA=="
TITLE = "PropTech Rental Deal & Comps Ops Pack"
PRICE_CENTS = 7900
LISTING_URL = "https://benthepythondev.gumroad.com/l/pulrzq"
# The tags set by scripts/update_proptech_deal_ops_pack.py. Every one is a whole phrase under Gumroad's
# 20-character cap; "proptech real" (a cut "proptech real estate") is what the audit exists to catch.
TAGS = ["proptech", "real estate", "rental comps", "n8n workflow", "csv dataset"]
PACK_FILES = {
    "NOTION_TEMPLATE.md",
    "PLAYBOOK.md",
    "proptech-deal-ops-pack_calculator.csv",
    "proptech-deal-ops-pack_sample_500.csv",
    "proptech-deal-ops-pack_workflow.json",
}
SAMPLE = "proptech-deal-ops-pack_sample_500.csv"
CALC = "proptech-deal-ops-pack_calculator.csv"
WORKFLOW = "proptech-deal-ops-pack_workflow.json"
SAMPLE_COLUMNS = [
    "metro", "zip", "property_name", "beds", "sqft", "asking_rent", "concession_text",
    "free_weeks", "net_effective_rent", "rent_per_sqft", "monthly_concession_value_usd",
    "snapshot_date", "concession_verified", "concession_type", "already_net", "listing_id", "listing_url",
]
PLACEHOLDER = re.compile(r"Proptech Real Estate Record|metric_value|Entity Name|sample row", re.I)
COVER = ROOT / "covers" / "proptech-deal-ops-pack.png"


def dhash(blob: bytes) -> str:
    """Perceptual hash, so a Gumroad re-encode of the same cover still matches the committed file."""
    from PIL import Image
    with Image.open(io.BytesIO(blob)) as im:
        pixels = list(im.convert("L").resize((9, 8)).getdata())
    bits = "".join("1" if pixels[y * 9 + x] > pixels[y * 9 + x + 1] else "0" for y in range(8) for x in range(8))
    return f"{int(bits, 2):016x}"


def cover_findings(page_html: str) -> list[str]:
    """The image the listing actually shows must be the cover this job built, not the old collage."""
    if not COVER.is_file():
        return [f"no committed cover at {COVER}"]
    match = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', page_html)
    if not match:
        return ["the public page has no og:image"]
    url = html.unescape(match.group(1))
    try:
        live = fetch(url)
    except Exception as e:  # noqa: BLE001 - a broken cover link is the finding
        return [f"the listing's cover image does not load ({url}): {e}"]
    want, got = dhash(COVER.read_bytes()), dhash(live)
    if bin(int(want, 16) ^ int(got, 16)).count("1") > 10:
        return [f"the listing's cover {url} is not the committed cover (dHash {got} vs {want})"]
    return []


def token() -> str:
    env = os.environ.get("GUMROAD_TOKEN")
    if env:
        return env.strip()
    return TOKEN_FILE.read_text().strip()


def api_product(product_id: str = PRODUCT_ID) -> dict:
    req = urllib.request.Request(f"{API}/products/{urllib.parse.quote(product_id, safe='')}",
                                 headers={"Authorization": f"Bearer {token()}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["product"]


def fetch(url: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ie-audit/1.0)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _calc_rows(zf: zipfile.ZipFile) -> list[list[str]]:
    return list(csv.reader(io.StringIO(zf.read(CALC).decode("utf-8"))))


def evaluate_calculator(rows: list[list[str]]) -> dict[int, float]:
    """Evaluate the Model rows in column C the way a spreadsheet would: C<row> refs, + - * / ^, parentheses."""
    values: dict[int, float] = {}
    for i, row in enumerate(rows, start=1):
        if i == 1 or len(row) < 3:
            continue
        cell = row[2].strip()
        if not cell.startswith("="):
            values[i] = float(cell)
            continue
        expr = cell[1:]
        for ref in sorted({int(m) for m in re.findall(r"C(\d+)", expr)}, reverse=True):
            if ref not in values:
                raise ValueError(f"row {i} refers to C{ref} before it is computed")
            expr = re.sub(rf"C{ref}(?!\d)", repr(values[ref]), expr)
        if not re.fullmatch(r"[0-9eE+\-*/(). ^]+", expr):
            raise ValueError(f"row {i} has an unsupported formula: {cell}")
        values[i] = float(eval(expr.replace("^", "**")))  # noqa: S307 - digits and operators only, checked above
    return values


def audit(product: dict, zip_bytes: bytes, page_html: str = "", expected_tags: list[str] | None = None) -> list[str]:
    """Every finding, empty when the live listing and the delivered pack agree with the committed pack."""
    bad: list[str] = []
    if product.get("name") != TITLE:
        bad.append(f"title is {product.get('name')!r}, the product is {TITLE!r}")
    if int(product.get("price") or 0) != PRICE_CENTS:
        bad.append(f"price is {product.get('price')} cents, the listing sells {PRICE_CENTS}")
    if product.get("short_url") and LISTING_URL not in str(product.get("short_url")):
        bad.append(f"short_url is {product.get('short_url')}, expected {LISTING_URL}")
    if not product.get("published"):
        bad.append("the product is not published")
    tags = [str(t) for t in product.get("tags") or []]
    if not tags:
        bad.append("the product has no tags")
    for tag in tags:
        if not tag.strip() or len(tag) > 19:
            bad.append(f"tag {tag!r} breaks Gumroad's 20-character tag limit or is empty")
    want = expected_tags if expected_tags is not None else TAGS
    if want and sorted(tags) != sorted(want):
        bad.append(f"tags are {tags}, expected {want}")
    files = product.get("files") or []
    zips = [f for f in files if str(f.get("name", "")).endswith(".zip")]
    if len(zips) != 1:
        bad.append(f"the product attaches {len(zips)} ZIP files, expected exactly one")
    elif int(zips[0].get("size") or 0) < 20_000:
        bad.append(f"the attached ZIP is {zips[0].get('size')} bytes, which is the old placeholder pack")
    desc = str(product.get("description") or "")
    if not desc.strip():
        bad.append("the listing has no description")
    elif not re.search(r"PropTech Rental Deal &amp; Comps Ops Pack|PropTech Rental Deal & Comps Ops Pack", desc):
        bad.append("the description does not open with the product's own name")
    if page_html:
        text = re.sub(r"<script.*?</script>", " ", page_html, flags=re.S | re.I)
        text = html.unescape(re.sub(r"<[^>]+>", " ", text))
        for needle in ("PropTech Rental Deal & Comps Ops Pack", "$79", "n8n", "Comps"):
            if needle not in text:
                bad.append(f"the public page does not show {needle!r}")
        if "undefined" in text.lower():
            bad.append("the public page renders the word 'undefined'")
    bad.extend(audit_pack(zip_bytes))
    return bad


def audit_pack(zip_bytes: bytes) -> list[str]:
    bad: list[str] = []
    try:
        zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except zipfile.BadZipFile:
        return ["the delivered file is not a readable ZIP"]
    names = set(zf.namelist())
    if names != PACK_FILES:
        missing, extra = PACK_FILES - names, names - PACK_FILES
        bad.append(f"ZIP contents differ from the listing: missing {sorted(missing)}, unexpected {sorted(extra)}")
        return bad
    for name in names:
        if not zf.read(name).strip():
            bad.append(f"{name} is empty")
    sample = zf.read(SAMPLE).decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(sample)))
    if len(rows) != 500:
        bad.append(f"the sample holds {len(rows)} rows, the listing sells 500")
    header = sample.splitlines()[0].split(",")
    if [h.strip() for h in header] != SAMPLE_COLUMNS:
        bad.append(f"the sample header is {header}, expected {SAMPLE_COLUMNS}")
    if PLACEHOLDER.search(sample):
        bad.append("the sample still holds invented placeholder rows")
    metros = {r.get("metro") for r in rows}
    if len(metros) != 5:
        bad.append(f"the sample covers {len(metros)} markets, the pack names 5")
    if "listing_id" in (rows[0] if rows else {}) and len({r.get("listing_id") for r in rows}) != len(rows):
        bad.append("the sample repeats a listing id")
    for r in rows:
        if not str(r.get("listing_url", "")).startswith("https://www.apartments.com/"):
            bad.append(f"row {r.get('listing_id')} has no traceable listing url")
            break
        try:
            asking, net, sqft = float(r["asking_rent"]), float(r["net_effective_rent"]), float(r["sqft"])
            psf, saving = float(r["rent_per_sqft"]), float(r["monthly_concession_value_usd"])
        except (KeyError, TypeError, ValueError):
            bad.append(f"row {r.get('listing_id')} has a non-numeric rent, size or value")
            break
        if abs(psf - asking / sqft) > 0.006:
            bad.append(f"row {r.get('listing_id')} rent per sqft {psf} does not match {asking}/{sqft}")
            break
        if net > asking + 0.01:
            bad.append(f"row {r.get('listing_id')} net-effective rent is above the asking rent")
            break
        if abs(saving - max(0.0, asking - net)) > 0.01:
            bad.append(f"row {r.get('listing_id')} concession value does not match asking minus net")
            break
    if {r.get("snapshot_date") for r in rows} != {"2026-12-06"}:
        bad.append("the sample rows are not all from the 2026-12-06 snapshot")
    workflow = json.loads(zf.read(WORKFLOW))
    if workflow.get("active") is not False:
        bad.append("the workflow starts active, so a buyer's first import can write to a sheet")
    if workflow.get("pinData"):
        bad.append("the workflow ships pinned data")
    nodes = workflow.get("nodes") or []
    by_name = {n.get("name"): n for n in nodes}
    for name in ("Weekly schedule", "Fetch rent comps", "Parse comps CSV", "Append to Comps sheet"):
        if name not in by_name:
            bad.append(f"the workflow has no {name} node")
    http = by_name.get("Fetch rent comps") or {}
    url = str((http.get("parameters") or {}).get("url") or "")
    if not re.match(r"https://benthepythondev00\.github\.io/.+\.csv$", url):
        bad.append(f"the HTTP node reads {url!r}, not the pack's public sample CSV")
    code = (by_name.get("Parse comps CSV") or {}).get("parameters") or {}
    js_code = str(code.get("jsCode") or "")
    if "return" not in js_code:
        bad.append("the Code node has no parsing code")
    missing_fields = [col for col in SAMPLE_COLUMNS if not re.search(rf"\b{re.escape(col)}\s*:", js_code)]
    if missing_fields:
        bad.append(f"the Code node output omits columns: {', '.join(missing_fields)}")
    sheet = (by_name.get("Append to Comps sheet") or {}).get("parameters") or {}
    for param in ("documentId", "sheetName"):
        if not str((sheet.get(param) or {}).get("value") or "").strip():
            bad.append(f"the Google Sheets node has no {param}")
    if sheet.get("operation") != "append":
        bad.append("the Google Sheets node does not append")
    conns = workflow.get("connections") or {}
    for name, node in by_name.items():
        if node.get("type") == "n8n-nodes-base.stickyNote":
            continue
        if name not in conns and name != "Append to Comps sheet":
            bad.append(f"node {name} is not wired to anything")
    calc = _calc_rows(zf)
    try:
        values = evaluate_calculator(calc)
    except (ValueError, SyntaxError, TypeError, ZeroDivisionError) as e:
        bad.append(f"the calculator does not recompute: {e}")
        values = {}
    model_rows = [i for i, r in enumerate(calc, start=1) if i > 1 and len(r) > 2 and r[0] == "Model"]
    static = [i for i in model_rows if not calc[i - 1][2].strip().startswith("=")]
    if static:
        bad.append(f"calculator rows {static} are pasted numbers, not formulas a buyer can change")
    expected = {14: 72.0, 15: 10.8, 16: 7.56, 17: 491.4, 19: 1995.0, 21: 1260.0, 22: 15120.0,
                23: 0.06048, 25: 1216.12, 26: 43.88, 29: 0.008425, 30: 1.0361}
    for row, want in expected.items():
        if abs(values.get(row, -999) - want) > 0.01:
            bad.append(f"calculator row {row} is {values.get(row)}, worked out by hand it is {want}")
    notion = zf.read("NOTION_TEMPLATE.md").decode("utf-8")
    for view in ("Active Comps Table", "Deal Underwriting", "Price-Drop Alerts"):
        if view not in notion:
            bad.append(f"the Notion blueprint has no {view} view")
    playbook = zf.read("PLAYBOOK.md").decode("utf-8")
    for claim in ("500", "100 per market", "52 ZIP codes", "2026-12-06"):
        if claim not in playbook:
            bad.append(f"the playbook does not state {claim!r}")
    for name in PACK_FILES:
        if name not in playbook:
            bad.append(f"the playbook does not list {name}")
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="print one JSON report")
    ap.add_argument("--product", type=Path, help="a saved product JSON instead of the live API")
    ap.add_argument("--zip", type=Path, help="a saved ZIP instead of downloading the live attachment")
    ap.add_argument("--no-page", action="store_true", help="skip the public page read")
    args = ap.parse_args(argv)
    product = json.loads(args.product.read_text()) if args.product else api_product()
    if args.zip:
        blob = args.zip.read_bytes()
    else:
        files = product.get("files") or []
        urls = [f["url"] for f in files if str(f.get("name", "")).endswith(".zip")]
        if not urls:
            raise SystemExit("the live product attaches no ZIP")
        blob = fetch(urls[0])
    page = "" if args.no_page else fetch(LISTING_URL).decode("utf-8", errors="ignore")
    findings = audit(product, blob, page)
    if page:
        findings += cover_findings(page)
    report = {
        "ok": not findings,
        "product": product.get("name"),
        "price": product.get("price"),
        "tags": product.get("tags"),
        "zip_bytes": len(blob),
        "findings": findings,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['product']} | ${(report['price'] or 0) / 100:.2f} | zip {len(blob)} bytes")
        print("tags: " + ", ".join(report["tags"] or []))
        print("PASS" if report["ok"] else "FAIL")
        for f in findings:
            print(f"  - {f}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
