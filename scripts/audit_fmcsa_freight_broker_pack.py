#!/usr/bin/env python3
"""Audit the live FMCSA Freight Broker Intake & Carrier Ops Pack like a buyer: read the Gumroad listing,
download the ZIP it delivers, and check the workflow sample and every claim against the committed pack.

  python3 scripts/audit_fmcsa_freight_broker_pack.py            # live seller download and public page
  python3 scripts/audit_fmcsa_freight_broker_pack.py --json     # machine-readable report
  python3 scripts/audit_fmcsa_freight_broker_pack.py --zip path.zip --product product.json
  python3 scripts/audit_fmcsa_freight_broker_pack.py --links    # also open description links cold

Exit code 0 only when every check passes. The token is read from GUMROAD_TOKEN or
~/.secrets/gumroad-token.txt and never printed.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_fmcsa_freight_broker_pack as B  # noqa: E402
import update_fmcsa_freight_broker_listing as L  # noqa: E402

API = "https://api.gumroad.com/v2"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
NODE_HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
PACK_ZIP = B.ZIP_PATH
PACK_FILES = set(B.PACK_FILES.values())
SAMPLE = "fmcsa-freight-broker-intake-pack_sample_600.csv"
CALC = "fmcsa-freight-broker-intake-pack_calculator.csv"
WORKFLOW = "fmcsa-freight-broker-intake-pack_workflow.json"
NOTION = "NOTION_TEMPLATE.md"
PLAYBOOK = "PLAYBOOK.md"
PLACEHOLDER = re.compile(r"Freight Logistics Record|Carrier Name|Employee ID|metric_value|sample row", re.I)
BANNED = ("pre-wired", "verified in code", "live FMCSA leads", "guaranteed approval", "lifetime updates")


def token() -> str:
    env = os.environ.get("GUMROAD_TOKEN")
    if env:
        return env.strip()
    return TOKEN_FILE.read_text().strip()


def api_product() -> dict:
    req = urllib.request.Request(
        f"{API}/products/{urllib.parse.quote(L.PRODUCT_ID, safe='')}",
        headers={"Authorization": f"Bearer {token()}"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["product"]


def fetch(url: str, headers: dict[str, str] | None = None, timeout: int = 120) -> bytes:
    h = {"User-Agent": "Mozilla/5.0 (compatible; ie-audit/1.0)"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def seller_zip(product: dict) -> tuple[str, str]:
    files = [f for f in product.get("files") or [] if str(f.get("name", "")).endswith(".zip")]
    if len(files) != 1:
        raise ValueError(f"the live product attaches {len(files)} ZIP files, expected one")
    f = files[0]
    name = str(f.get("name") or "")
    url = str(f.get("url") or "")
    if name != L.FILE_NAME:
        raise ValueError(f"the attached ZIP is {name!r}, expected {L.FILE_NAME!r}")
    if not url.startswith("https://"):
        raise ValueError("the attached ZIP has no HTTPS download URL")
    return name, url


def download_seller_zip(product: dict, opener=fetch) -> bytes:
    _name, url = seller_zip(product)
    try:
        return opener(url, {"Authorization": f"Bearer {token()}"})
    except Exception:  # noqa: BLE001 - Gumroad also serves the file URL without the bearer header
        return opener(url)


def calculator_values(text: str) -> dict[int, float]:
    rows = list(csv.reader(io.StringIO(text)))
    values: dict[int, float] = {}
    for i, row in enumerate(rows, start=1):
        if i == 1 or len(row) < 3:
            continue
        cell = row[2].strip()
        if not cell.startswith("="):
            values[i] = float(cell)
            continue
        expr = cell[1:]
        for ref in sorted({int(m) for m in re.findall(r"B(\d+)", expr)}, reverse=True):
            if ref not in values:
                raise ValueError(f"row {i} refers to B{ref} before it is computed")
            expr = re.sub(rf"B{ref}(?!\d)", repr(values[ref]), expr)
        tree = ast.parse(expr, mode="eval")
        allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
                   ast.Mult, ast.Div, ast.USub, ast.UAdd, ast.Load)
        if any(not isinstance(n, allowed) for n in ast.walk(tree)):
            raise ValueError(f"row {i} is not plain arithmetic: {cell}")
        values[i] = float(eval(compile(tree, "<calc>", "eval")))  # noqa: S307 - arithmetic only
    return values


def run_code_node(workflow: dict, rows: list[dict]) -> tuple[list[dict] | None, str]:
    node = next((n for n in workflow.get("nodes") or []
                 if n.get("name") == "Score & Decide" and n.get("type") == "n8n-nodes-base.code"), None)
    if node is None:
        return None, "the workflow has no Code node named Score & Decide"
    if not NODE_HARNESS.is_file():
        return None, "scripts/run_n8n_code_node.mjs is missing"
    with tempfile.TemporaryDirectory() as td:
        wf = Path(td) / "workflow.json"
        rp = Path(td) / "rows.json"
        sp = Path(td) / "settings.json"
        wf.write_text(json.dumps(workflow), encoding="utf-8")
        rp.write_text(json.dumps(rows), encoding="utf-8")
        sp.write_text(json.dumps(B.RULES), encoding="utf-8")
        r = subprocess.run(["node", str(NODE_HARNESS), str(wf), "Score & Decide", str(rp), str(sp)],
                           capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return None, f"the n8n sample Code node failed: {r.stderr.strip()[:200]}"
    try:
        return [item["json"] for item in json.loads(r.stdout)], ""
    except (TypeError, ValueError, KeyError) as exc:
        return None, f"the n8n sample Code node returned invalid JSON: {exc}"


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
    for name in sorted(names):
        if len(zf.read(name)) < 200:
            bad.append(f"{name} is empty or a stub")
    built = B.build(write=False)
    sha = hashlib.sha256(zip_bytes).hexdigest()
    if sha != built["zip"]:
        bad.append(f"the delivered ZIP SHA-256 {sha} is not the current deterministic build {built['zip']}")
    if not PACK_ZIP.is_file():
        bad.append(f"no committed pack at {PACK_ZIP}")
    elif zip_bytes != PACK_ZIP.read_bytes():
        bad.append("the delivered ZIP bytes differ from the committed pack file")

    sample = zf.read(SAMPLE).decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(sample)))
    if len(rows) != 600:
        bad.append(f"the sample holds {len(rows)} rows, the listing sells 600")
    header = sample.splitlines()[0].split(",")
    header_ok = [h.strip() for h in header] == B.COLUMNS
    if not header_ok:
        bad.append(f"the sample header is {header}, expected {B.COLUMNS}")
    if PLACEHOLDER.search(sample):
        bad.append("the sample still holds placeholder rows")
    if not header_ok:
        return bad
    if len({r.get("intake_id") for r in rows}) != len(rows):
        bad.append("the sample repeats an intake_id")
    if len({r.get("mc_number") for r in rows}) != len(rows):
        bad.append("the sample repeats an MC number")
    if len({r.get("dot_number") for r in rows}) != len(rows):
        bad.append("the sample repeats a DOT number")
    rules_seen = set()
    for row in rows:
        decision, score, reason = B.evaluate(row)
        if row.get("vetting_decision") != decision:
            bad.append(f"row {row.get('intake_id')} vetting_decision is {row.get('vetting_decision')}, rules give {decision}")
            break
        if row.get("risk_score") != str(score):
            bad.append(f"row {row.get('intake_id')} risk_score is {row.get('risk_score')}, rules give {score}")
            break
        if row.get("hold_reason") != reason:
            bad.append(f"row {row.get('intake_id')} hold_reason is {row.get('hold_reason')!r}, rules give {reason!r}")
            break
        rules_seen.update(part.strip() for part in reason.split(";") if part.strip())
    for needle in ("authority revoked", "authority pending", "authority inactive",
                   "missing insurance certificate", "insurance expired",
                   "insurance limit below $750k", "insurance limit below $1M underwriting target",
                   "new authority under 90 days", "small fleet under 3 power units"):
        if needle not in rules_seen:
            bad.append(f"the sample does not exercise rule {needle!r}")
    reasons = {r["vetting_decision"] for r in rows}
    if reasons != {"PASS", "REVIEW", "HOLD"}:
        bad.append(f"the sample decisions are {sorted(reasons)}, expected PASS, REVIEW and HOLD")

    try:
        calc_text = zf.read(CALC).decode("utf-8")
        values = calculator_values(calc_text)
    except (ValueError, SyntaxError, TypeError, ZeroDivisionError) as exc:
        bad.append(f"the calculator does not recompute: {exc}")
        values = {}
    calc_rows = list(csv.reader(io.StringIO(calc_text)))
    model = [i for i, r in enumerate(calc_rows, start=1) if i > 1 and len(r) > 2 and r[0] == "Model"]
    static = [i for i in model if not calc_rows[i - 1][2].strip().startswith("=")]
    if static:
        bad.append(f"calculator rows {static} are pasted numbers, not formulas a buyer can change")
    expected = {7: 100.0, 8: 3200.0, 9: 3700.0, 11: 99 / (3700 / 30), 12: 44301.0, 13: 7200.0}
    for row, want in expected.items():
        if abs(values.get(row, -999) - want) > 0.01:
            bad.append(f"calculator row {row} is {values.get(row)}, worked out by hand it is {want}")

    workflow = json.loads(zf.read(WORKFLOW).decode("utf-8"))
    if workflow.get("active") is not False:
        bad.append("the workflow starts active, so a buyer's first import can run before configuration")
    if workflow.get("pinData"):
        bad.append("the workflow ships pinned data")
    nodes = workflow.get("nodes") or []
    by_name = {n.get("name"): n for n in nodes}
    if len(nodes) != 7 or len(by_name) != 7 or len({n.get("id") for n in nodes}) != 7:
        bad.append(f"the workflow holds {len(nodes)} nodes, expected 7 uniquely named and identified nodes")
    for node in nodes:
        if not str(node.get("type", "")).startswith("n8n-nodes-base."):
            bad.append(f"node {node.get('name')!r} is not a core n8n node")
        if not node.get("parameters"):
            bad.append(f"node {node.get('name')!r} has empty parameters")
    chain = ["Daily Intake Sync", "Vetting Rules", "Read Carrier Intake", "Score & Decide", "Is Hold?"]
    conns = workflow.get("connections") or {}
    for source, target in zip(chain, chain[1:]):
        try:
            got = conns[source]["main"][0][0]["node"]
        except (KeyError, IndexError, TypeError):
            got = None
        if got != target:
            bad.append(f"workflow connection {source} -> {target} is missing")
    try:
        holds = conns["Is Hold?"]["main"]
        if holds[0][0]["node"] != "Append Hold Queue" or holds[1][0]["node"] != "Append Vetting Log":
            bad.append("the Is Hold? branches do not target Hold Queue and Vetting Log")
    except (KeyError, IndexError, TypeError):
        bad.append("the Is Hold? node has no wired branches")
    rules = (by_name.get("Vetting Rules") or {}).get("parameters", {}).get("assignments", {}).get("assignments", [])
    rule_values = {a.get("name"): a.get("value") for a in rules}
    if rule_values != B.RULES:
        bad.append(f"the Vetting Rules node values {rule_values} differ from the pack rules {B.RULES}")
    for name, sheet in (("Read Carrier Intake", "Carrier Intake"), ("Append Hold Queue", "Hold Queue"),
                        ("Append Vetting Log", "Vetting Log")):
        params = (by_name.get(name) or {}).get("parameters") or {}
        if (params.get("documentId") or {}).get("value") != "YOUR_SPREADSHEET_ID":
            bad.append(f"node {name} does not point at YOUR_SPREADSHEET_ID")
        if (params.get("sheetName") or {}).get("value") != sheet:
            bad.append(f"node {name} does not target sheet {sheet}")
    code = str(((by_name.get("Score & Decide") or {}).get("parameters") or {}).get("jsCode") or "")
    for col in ("vetting_decision", "risk_score", "hold_reason", "insurance_limit_usd", "authority_status"):
        if col not in code:
            bad.append(f"the Score & Decide Code node never reads or writes {col}")
    output, err = run_code_node(workflow, rows)
    if err:
        bad.append(err)
    elif output is not None:
        if len(output) != len(rows):
            bad.append(f"the n8n Code node scored {len(output)} rows, expected {len(rows)}")
        else:
            mismatches = []
            for src, item in zip(rows, output):
                if (item.get("vetting_decision") != src.get("vetting_decision")
                        or str(item.get("risk_score")) != src.get("risk_score")
                        or item.get("hold_reason") != src.get("hold_reason")):
                    mismatches.append(src.get("intake_id"))
            if mismatches:
                bad.append(f"the n8n Code node disagrees with the sample CSV on {len(mismatches)} rows, "
                           f"first {mismatches[0]}")

    notion = zf.read(NOTION).decode("utf-8")
    for database in ("Database 1: Carrier Intake Pipeline", "Database 2: Vetting Log",
                     "Database 3: Insurance & Authority Follow-Ups"):
        if database not in notion:
            bad.append(f"the Notion blueprint has no {database}")
    for view in ("Needs Review", "Hold Queue", "Insurance Expiring Soon", "Active Passed Carriers",
                 "Intake Source Breakdown", "High-Risk New Authorities"):
        if view not in notion:
            bad.append(f"the Notion blueprint has no {view} view")
    for prop in ("Carrier Legal Name", "MC Number", "DOT Number", "Authority Status",
                 "Insurance Limit USD", "Insurance Expiry", "Vetting Decision", "Risk Score"):
        if prop not in notion:
            bad.append(f"the Notion blueprint has no {prop} property")
    if 'dateBetween(now(), prop("Authority Granted Date"), "days")' not in notion:
        bad.append("the Notion blueprint is missing the authority age formula")

    playbook = zf.read(PLAYBOOK).decode("utf-8")
    for name in PACK_FILES:
        if name not in playbook:
            bad.append(f"the playbook does not list {name}")
    for claim in ("600", "17 columns", "7-node", "$99", "60-day money-back guarantee",
                  B.SUPPORT_EMAIL, "not legal advice", "synthetic", "FMCSA SAFER"):
        if claim not in playbook:
            bad.append(f"the playbook does not state {claim!r}")
    for banned in BANNED:
        if banned.lower() in playbook.lower():
            bad.append(f"the playbook carries banned claim {banned!r}")
    if "100.00 hours" not in playbook or "$3,700.00" not in playbook or "$44,301.00" not in playbook:
        bad.append("the playbook numbers do not match the calculator")
    return bad


def page_findings(page_html: str, product: dict) -> list[str]:
    bad: list[str] = []
    match = re.search(r'data-page="([^"]+)"', page_html)
    if not match:
        return ["the public page has no product data"]
    try:
        public = json.loads(html.unescape(match.group(1)))["props"]["product"]
    except (ValueError, TypeError, KeyError) as exc:
        return [f"the public page product data is invalid: {exc}"]
    checks = (
        ("id", product.get("id")), ("long_url", L.LISTING_URL), ("name", product.get("name")),
        ("is_published", True), ("price_cents", int(product.get("price") or 0)),
        ("currency_code", "usd"), ("native_type", "digital"),
    )
    for key, want in checks:
        if public.get(key) != want:
            bad.append(f"the public page {key} is {public.get(key)!r}, the seller API says {want!r}")
    # Gumroad wraps an email in a mailto link on the public page, which turns "name@example.com." into
    # "name@example.com ." after tag stripping; compare the words and punctuation, not that auto-link spacing.
    def plain(value: str) -> str:
        return re.sub(r"\s+([.,;:])", r"\1", L.plain_text(value))

    api_desc = plain(str(product.get("description") or ""))
    pub_desc = plain(str(public.get("description_html") or ""))
    if api_desc != pub_desc:
        bad.append("the public page description differs from the seller API description")
    summary = (public.get("file_summaries") or {}).get("product") or {}
    files = product.get("files") or []
    if summary.get("count") != len(files):
        bad.append(f"the public page reports {summary.get('count')} files, the seller API has {len(files)}")
    if summary.get("total_size") != sum(int(f.get("size") or 0) for f in files):
        bad.append("the public page total file size differs from the seller API")
    covers = [c for c in public.get("covers") or []
              if isinstance(c, dict) and c.get("type") == "image"
              and str(c.get("url") or "").startswith("https://")
              and int(c.get("width") or 0) > 0 and int(c.get("height") or 0) > 0]
    if not covers:
        bad.append("the public page has no cover image")
    return bad


def audit(product: dict, zip_bytes: bytes, page_html: str = "", *, links: bool = False) -> list[str]:
    bad: list[str] = list(L.verify_product(product))
    bad.extend(audit_pack(zip_bytes))
    if page_html:
        bad.extend(page_findings(page_html, product))
    if links:
        bad.extend(L.link_problems(str(product.get("description") or "")))
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="print one JSON report")
    ap.add_argument("--product", type=Path, help="a saved product JSON instead of the live API")
    ap.add_argument("--zip", type=Path, help="a saved ZIP instead of downloading the live attachment")
    ap.add_argument("--links", action="store_true", help="also open every description link cold")
    ap.add_argument("--no-page", action="store_true", help="skip the public page read")
    args = ap.parse_args(argv)
    product = json.loads(args.product.read_text()) if args.product else api_product()
    if args.zip:
        blob = args.zip.read_bytes()
    else:
        blob = download_seller_zip(product)
    page = "" if args.no_page else fetch(L.LISTING_URL).decode("utf-8", errors="ignore")
    findings = audit(product, blob, page, links=args.links)
    report = {
        "ok": not findings,
        "product": product.get("name"),
        "price": product.get("price"),
        "tags": product.get("tags"),
        "zip_bytes": len(blob),
        "zip_sha256": hashlib.sha256(blob).hexdigest(),
        "findings": findings,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['product']} | ${(report['price'] or 0) / 100:.2f} | zip {len(blob)} bytes "
              f"sha256 {report['zip_sha256']}")
        print("tags: " + ", ".join(report["tags"] or []))
        print("PASS" if report["ok"] else "FAIL")
        for finding in findings:
            print(f"  - {finding}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
