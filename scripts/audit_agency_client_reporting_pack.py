#!/usr/bin/env python3
"""Audit the live Agency Automated Client KPI & Alerting Pack like a buyer: read the listing,
download the ZIP it delivers, and check every claim against the files inside.

The product is a Gumroad pack, so "what a screen shows" is the listing page and the delivered report,
and "the known answer" is the CSV the same ZIP ships. This catches the class of bug the quality audit
exists for: a listing that sells an "importable workflow" whose nodes carry no parameters, a 300-row
dataset with no client or metric in it, a calculator of pasted numbers, and a report that disagrees
with the file beside it.

  python3 scripts/audit_agency_client_reporting_pack.py            # read the live product and ZIP (no writes)
  python3 scripts/audit_agency_client_reporting_pack.py --json     # one machine-readable report
  python3 scripts/audit_agency_client_reporting_pack.py --zip f.zip --product p.json [--no-page]

Exit code 0 only when every check passes. The token is read from GUMROAD_TOKEN or
~/.secrets/gumroad-token.txt and never printed.
"""
from __future__ import annotations

import argparse
import ast
import csv
import html
import io
import json
import os
import re
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "products" / "agency-client-reporting-pack"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
API = "https://api.gumroad.com/v2"
PRODUCT_ID = "Jpw_9w_cEYuk_1r10oFmBA=="
TITLE = "Agency Automated Client KPI & Alerting Pack"
PRICE_CENTS = 4900
LISTING_URL = "https://benthepythondev.gumroad.com/l/vqblwh"
TAGS = ["agency reporting", "client kpi", "n8n workflow", "csv dataset", "marketing report"]
SAMPLE = "agency-client-reporting-pack_sample_300.csv"
CALC = "agency-client-reporting-pack_calculator.csv"
WORKFLOW = "agency-client-reporting-pack_workflow.json"
ALERTS = "agency-client-reporting-pack_alerts.json"
INDEX = "report/index.html"
ZIP_NAME = "agency-client-reporting-pack.zip"
PACK_FILES = ["NOTION_TEMPLATE.md", "PLAYBOOK.md", SAMPLE, WORKFLOW, CALC, ALERTS, INDEX,
              "report/app.css", "report/app.js"]
SAMPLE_COLUMNS = ["date", "client", "channel", "impressions", "clicks", "cost_usd", "conversions", "revenue_usd"]
PLACEHOLDER = re.compile(r"Dev Data Record|Proptech .* Record|metric_value|entity_name|sample row|lorem ipsum", re.I)
MIN_ZIP_BYTES = 40_000
VERDANT = {9: 2.5, 10: 18.5, 11: 1202.5, 12: 14430.0, 14: 49 / 1202.5, 15: 49 / 1202.5 * 30, 16: 14430.0 / 49}


def token() -> str:
    env = os.environ.get("GUMROAD_TOKEN")
    return env.strip() if env else TOKEN_FILE.read_text().strip()


def api_product(product_id: str = PRODUCT_ID) -> dict:
    req = urllib.request.Request(f"{API}/products/{urllib.parse.quote(product_id, safe='')}",
                                 headers={"Authorization": f"Bearer {token()}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["product"]


def fetch(url: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ie-audit/1.0)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# --------------------------------------------------------------------------------------------------
# the delivered files
# --------------------------------------------------------------------------------------------------
def calculator_values(rows: list[list[str]]) -> dict[int, float]:
    """Evaluate column C the way a spreadsheet would: numbers or =C<row> arithmetic."""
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
        tree = ast.parse(expr, mode="eval")
        allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
                   ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.Load)
        if any(not isinstance(n, allowed) for n in ast.walk(tree)):
            raise ValueError(f"row {i} is not plain arithmetic: {cell}")
        values[i] = float(eval(compile(tree, "<calc>", "eval")))  # noqa: S307 - arithmetic only
    return values


def sample_findings(sample: str) -> list[str]:
    bad: list[str] = []
    rows = list(csv.DictReader(io.StringIO(sample)))
    header = [h.strip() for h in sample.splitlines()[0].split(",")]
    if header != SAMPLE_COLUMNS:
        bad.append(f"the sample header is {header}, the report needs {SAMPLE_COLUMNS}")
        return bad
    if len(rows) != 300:
        bad.append(f"the sample holds {len(rows)} rows, the listing sells 300")
    if PLACEHOLDER.search(sample):
        bad.append("the sample still holds invented placeholder rows")
    if len({r["client"] for r in rows}) != 5:
        bad.append(f"the sample covers {len({r['client'] for r in rows})} clients, the pack ships 5")
    if {r["channel"] for r in rows} != {"Google Ads", "Meta Ads"}:
        bad.append("the sample is missing a channel the report splits on")
    for r in rows:
        try:
            impressions, clicks = int(r["impressions"]), int(r["clicks"])
            cost, leads = float(r["cost_usd"]), int(r["conversions"])
            revenue = float(r["revenue_usd"])
        except (KeyError, TypeError, ValueError):
            bad.append(f"row {r.get('date')} has a non-numeric measure")
            return bad
        if impressions <= 0 or clicks <= 0 or clicks > impressions or cost <= 0 or leads < 0 or revenue < 0:
            bad.append(f"row {r['date']} {r['client']} has an impossible measure")
            return bad
    return bad


def workflow_findings(workflow: dict) -> list[str]:
    bad: list[str] = []
    if workflow.get("active") is not False:
        bad.append("the workflow starts active, so a buyer's first import can send mail")
    if workflow.get("pinData"):
        bad.append("the workflow ships pinned data")
    nodes = {n.get("name"): n for n in workflow.get("nodes") or []}
    required = {"Monthly schedule": "scheduleTrigger", "Targets and thresholds": "code",
                "Fetch KPI rows": "httpRequest", "Parse KPI CSV": "code",
                "Compute KPIs and alerts": "code", "Any alerts?": "if", "Email the digest": "emailSend",
                "Append alert log": "googleSheets"}
    for name, kind in required.items():
        node = nodes.get(name)
        if not node:
            bad.append(f"the workflow has no {name} node")
        elif kind not in str(node.get("type")):
            bad.append(f"{name} is a {node.get('type')}, expected {kind}")
    for name, node in nodes.items():
        if node.get("type") == "n8n-nodes-base.stickyNote":
            continue
        params = node.get("parameters") or {}
        if not params:
            bad.append(f"{name} has no parameters, so importing it does nothing")
            continue
        for key, value in params.items():
            if key != "options" and value in ({}, [], ""):
                bad.append(f"{name}.{key} is empty")
    fetch_node = nodes.get("Fetch KPI rows") or {}
    url = str((fetch_node.get("parameters") or {}).get("url") or "")
    if not re.match(r"https://benthepythondev00\.github\.io/products/agency-client-reporting-pack/.+\.csv$", url):
        bad.append(f"the fetch node reads {url!r}, not the pack's public sample CSV")
    code = str(((nodes.get("Compute KPIs and alerts") or {}).get("parameters") or {}).get("jsCode") or "")
    if "function summarise" not in code or "// <core>" not in code:
        bad.append("the compute node has no shared core to test")
    for name in ("Email the digest", "Append alert log"):
        if not (nodes.get(name) or {}).get("disabled"):
            bad.append(f"{name} is enabled on import, before a buyer adds credentials")
    conns = workflow.get("connections") or {}
    wired = set(conns)
    for outputs in conns.values():
        for branch in outputs.get("main") or []:
            for link in branch:
                wired.add(str(link.get("node")))
                if link.get("node") not in nodes:
                    bad.append(f"a connection points at a missing node {link.get('node')!r}")
    for name, node in nodes.items():
        if node.get("type") == "n8n-nodes-base.stickyNote":
            continue
        if name not in wired:
            bad.append(f"{name} is not wired to anything")
    return bad


def report_findings(zf: zipfile.ZipFile, sample: str) -> list[str]:
    """The delivered report has to show the numbers the delivered CSV produces."""
    bad: list[str] = []
    page = zf.read(INDEX).decode("utf-8", errors="ignore")
    match = re.search(r'<script type="application/json" id="kpi-data">(.*?)</script>', page, re.S)
    if not match:
        return ["the report carries no computed payload"]
    try:
        payload = json.loads(match.group(1))
    except ValueError as exc:
        return [f"the report's payload is not valid JSON: {exc}"]
    rows = list(csv.DictReader(io.StringIO(sample)))
    spend = round(sum(float(r["cost_usd"]) for r in rows), 2)
    leads = sum(int(r["conversions"]) for r in rows)
    revenue = round(sum(float(r["revenue_usd"]) for r in rows), 2)
    shown = payload.get("views", {}).get("all", {}).get("kpis") or []
    if [k.get("value") for k in shown] != [f"${spend:,.2f}", f"{leads:,}", f"${spend / leads:,.2f}", f"${revenue:,.2f}"]:
        bad.append("the report's headline figures do not match the CSV in the same ZIP")
    for row in payload.get("clients") or []:
        mine = [r for r in rows if r["client"] == row["name"]]
        if not mine:
            bad.append(f"the report lists a client the CSV does not carry: {row['name']}")
            continue
        if row["spend"] != f"${round(sum(float(r['cost_usd']) for r in mine), 2):,.2f}":
            bad.append(f"the report's spend for {row['name']} does not match the CSV")
    if "unordered" in (payload.get("meta") or {}):
        bad.append("the report payload is a placeholder")
    if "<h1" not in page:
        bad.append("the report has no h1")
    if re.search(r'(src|href)="https?://', page):
        bad.append("the report loads a file from the network, so it breaks offline")
    for name in ("report/app.css", "report/app.js"):
        if not zf.read(name).strip():
            bad.append(f"{name} is empty")
    return bad


def audit_pack(zip_bytes: bytes) -> list[str]:
    bad: list[str] = []
    try:
        zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except zipfile.BadZipFile:
        return ["the delivered file is not a readable ZIP"]
    names = set(zf.namelist())
    if names != set(PACK_FILES):
        missing, extra = set(PACK_FILES) - names, names - set(PACK_FILES)
        return [f"ZIP contents differ from the listing: missing {sorted(missing)}, unexpected {sorted(extra)}"]
    for name in names:
        if not zf.read(name).strip():
            bad.append(f"{name} is empty")
    sample = zf.read(SAMPLE).decode("utf-8")
    bad.extend(sample_findings(sample))
    bad.extend(workflow_findings(json.loads(zf.read(WORKFLOW))))
    if not bad or all("header" not in b for b in bad):
        bad.extend(report_findings(zf, sample))
    try:
        values = calculator_values(list(csv.reader(io.StringIO(zf.read(CALC).decode("utf-8")))))
    except (ValueError, SyntaxError, TypeError, ZeroDivisionError) as exc:
        bad.append(f"the calculator does not recompute: {exc}")
        values = {}
    if values:
        model_rows = [i for i, r in enumerate(csv.reader(io.StringIO(zf.read(CALC).decode("utf-8"))), start=1)
                      if i > 1 and r and r[0] in ("Model", "Summary") and not r[2].strip().startswith("=")]
        if model_rows:
            bad.append(f"calculator rows {model_rows} are pasted numbers, not formulas a buyer can change")
        for row, want in VERDANT.items():
            if abs(values.get(row, -999) - want) > 0.01:
                bad.append(f"calculator row {row} is {values.get(row)}, worked out by hand it is {want}")
    notion = zf.read("NOTION_TEMPLATE.md").decode("utf-8")
    for view in ("Clients this month", "Open alerts", "Month summary"):
        if view not in notion:
            bad.append(f"the Notion blueprint has no {view} view")
    for prop in ("CPL", "Variance", "Status", "Severity"):
        if prop not in notion:
            bad.append(f"the Notion blueprint has no {prop} property")
    playbook = zf.read("PLAYBOOK.md").decode("utf-8")
    for claim in ("300 channel-days", "18 and 19 November", "cpl_over_target", "Honest limits"):
        if claim not in playbook:
            bad.append(f"the playbook does not state {claim!r}")
    for name in PACK_FILES:
        if name.split("/")[-1] not in playbook:
            bad.append(f"the playbook does not list {name}")
    return bad


def listing_findings(product: dict, page_html: str = "") -> list[str]:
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
    if tags and sorted(tags) != sorted(TAGS):
        bad.append(f"tags are {tags}, expected {TAGS}")
    zips = [f for f in product.get("files") or [] if str(f.get("name", "")).endswith(".zip")]
    if len(zips) != 1:
        bad.append(f"the product attaches {len(zips)} ZIP files, expected exactly one")
    elif int(zips[0].get("size") or 0) < MIN_ZIP_BYTES:
        bad.append(f"the attached ZIP is {zips[0].get('size')} bytes, which is the old placeholder pack")
    desc = str(product.get("description") or "")
    text = html.unescape(re.sub(r"<[^>]+>", " ", desc))
    if not text.strip():
        bad.append("the listing has no description")
    else:
        low = text.lower()
        for claim in (TITLE, "300 rows", "n8n", "notion", "calculator", "playbook"):
            if claim.lower() not in low:
                bad.append(f"the listing description does not mention {claim!r}")
    if page_html:
        visible = re.sub(r"<script.*?</script>", " ", page_html, flags=re.S | re.I)
        visible = html.unescape(re.sub(r"<[^>]+>", " ", visible))
        for needle in (TITLE, "$49", "n8n", "KPI"):
            if needle not in visible:
                bad.append(f"the public page does not show {needle!r}")
        if "undefined" in visible.lower():
            bad.append("the public page renders the word 'undefined'")
    return bad


def audit(product: dict, zip_bytes: bytes, page_html: str = "") -> list[str]:
    return listing_findings(product, page_html) + audit_pack(zip_bytes)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="print one JSON report")
    ap.add_argument("--product", type=Path, help="a saved product JSON instead of the live API")
    ap.add_argument("--zip", type=Path, help="a saved ZIP instead of downloading the live attachment")
    ap.add_argument("--no-page", action="store_true", help="skip the public page read")
    args = ap.parse_args(argv)
    product = json.loads(args.product.read_text()) if args.product else api_product()
    product = product.get("product", product)  # accept the API envelope or the bare product
    if args.zip:
        blob = args.zip.read_bytes()
    else:
        urls = [f["url"] for f in product.get("files") or [] if str(f.get("name", "")).endswith(".zip")]
        if not urls:
            raise SystemExit("the live product attaches no ZIP")
        blob = fetch(urls[0])
    page = "" if args.no_page else fetch(LISTING_URL).decode("utf-8", errors="ignore")
    findings = audit(product, blob, page)
    report = {"ok": not findings, "product": product.get("name"), "price": product.get("price"),
              "tags": product.get("tags"), "zip_bytes": len(blob), "findings": findings}
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['product']} | ${(report['price'] or 0) / 100:.2f} | zip {len(blob)} bytes")
        print("tags: " + ", ".join(report["tags"] or []))
        print("PASS" if report["ok"] else "FAIL")
        for finding in findings:
            print(f"  - {finding}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
