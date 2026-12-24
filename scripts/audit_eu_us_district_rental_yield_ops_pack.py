#!/usr/bin/env python3
"""Audit the live EU & US District Rental Yield Ops Pack delivery and its V2 domain refresh like a buyer.

Reads the Gumroad seller product and public page, downloads the attached ZIP files, rebuilds the
isolated n8n example from the delivered workflow's Code nodes, and checks the domain pack files
against config/eu-us-district-rental-yield-ops-pack.json and products/eu-us-district-rental-yield-ops-pack/.

  python3 scripts/audit_eu_us_district_rental_yield_ops_pack.py              # live seller + public page
  python3 scripts/audit_eu_us_district_rental_yield_ops_pack.py --json       # machine-readable report
  python3 scripts/audit_eu_us_district_rental_yield_ops_pack.py --product saved.json --page saved.html \
      --original-zip original.zip --v2-zip V2-eu-us-district-rental-yield-ops-pack.zip
  python3 scripts/audit_eu_us_district_rental_yield_ops_pack.py --skip-assets
  python3 scripts/audit_eu_us_district_rental_yield_ops_pack.py --ocr-cover  # also check stale cover claims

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
import math
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "products" / "eu-us-district-rental-yield-ops-pack"
CONFIG = ROOT / "config" / "eu-us-district-rental-yield-ops-pack.json"
NODE_HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
API = "https://api.gumroad.com/v2"

FACTORS = {
    "monthly": 12,
    "month": 12,
    "annual": 1,
    "yearly": 1,
    "year": 1,
    "quarterly": 4,
    "weekly": 52,
}
LEGACY_GENERIC_FINGERPRINTS = {"548ca2c083cc8de2", "331c42c4efcb13b6"}
KNOWN_DEFECT_FINGERPRINTS = {"804b900c58d4c780", "69c96f9591589bd7"}
OVERCLAIMS = (
    "ready-to-deploy",
    "scheduled cron trigger",
    "daily sync pipeline",
    "automation pipeline",
    "live http data pull",
    "auto-synced table rows",
    "verified csv rows",
    "60-day guarantee",
)
STALE_COVER_PATTERNS = (
    (re.compile(r"automated\s+daily\s+sync", re.I), "cover claims an Automated Daily Sync Pipeline"),
    (re.compile(r"automation\s+pipeline", re.I), "cover claims an automation pipeline"),
    (re.compile(r"6[0o@][\s-]*day\s+guarantee", re.I), "cover promises a 60-day guarantee the offline kit does not provide"),
    (re.compile(r"scheduled\s+(?:cron\s+trigger|feed)", re.I), "cover claims a scheduled feed"),
    (re.compile(r"cron\s+trigger", re.I), "cover claims a Scheduled cron trigger"),
    (re.compile(r"live\s+http\s+data\s+pull?", re.I), "cover claims a Live HTTP data pull"),
    (re.compile(r"synced\s+table\s+rows", re.I), "cover claims Auto-synced table rows"),
    (re.compile(r"verified\s+csv\s+rows", re.I), "cover claims verified CSV rows"),
    (re.compile(r"comps\s+sync", re.I), "cover claims n8n comps sync"),
    (re.compile(r"deal\s+hub", re.I), "cover claims a Notion Deal Hub"),
    (re.compile(r"pipeline\s*&\s*alerts", re.I), "cover claims tables, pipeline and alerts"),
    (re.compile(r"flag\s+material\s+changes", re.I), "cover shows the legacy Flag material changes node"),
    (re.compile(r"sample\s+observations", re.I), "cover shows the legacy Sample observations node"),
    (re.compile(r"eu-us-district_(?:workflow|sample|calc)", re.I), "cover names legacy non-pack filenames"),
    (re.compile(r"\b(?:entity_name|metric_value|captured_at)\b", re.I), "cover shows legacy generic schema columns"),
    (re.compile(r"ready[\s-]*to[\s-]*deploy", re.I), "cover claims ready-to-deploy"),
)
COVER_DHASH_MAX_DISTANCE = 10


def load_config(path: Path | None = None) -> dict:
    return json.loads((path or CONFIG).read_text(encoding="utf-8"))


def token() -> str:
    env = os.environ.get("GUMROAD_TOKEN")
    if env:
        return env.strip()
    return TOKEN_FILE.read_text(encoding="utf-8").strip()


def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 120, method: str = "GET"):
    h = {"User-Agent": "Mozilla/5.0 (compatible; ie-audit/1.0)", "X-IE-Probe": "1"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers or {}), exc.read()


def api_product(product_id: str, get=http_get) -> dict:
    url = f"{API}/products/{urllib.parse.quote(product_id, safe='')}"
    status, _headers, body = get(url, headers={"Authorization": f"Bearer {token()}"})
    if status != 200:
        raise SystemExit(f"Gumroad seller read failed: HTTP {status}")
    payload = json.loads(body)
    if not payload.get("success") or not isinstance(payload.get("product"), dict):
        raise SystemExit("Gumroad seller read returned no product")
    return payload["product"]


def download_seller_file(meta: dict, get=http_get) -> bytes:
    url = str(meta.get("url") or "")
    if not url.startswith("https://"):
        raise ValueError("seller attachment has no HTTPS URL")
    status, _headers, body = get(url, headers={"Authorization": f"Bearer {token()}"})
    if status != 200:
        status, _headers, body = get(url)
    if status != 200:
        raise ValueError(f"seller attachment download answered HTTP {status}")
    return body


def plain(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value or ""))).strip()


def image_size_and_dhash(blob: bytes) -> tuple[tuple[int, int], str]:
    """Return image dimensions and 64-bit dHash for an encoded image body."""
    from PIL import Image

    with Image.open(io.BytesIO(blob)) as im:
        width, height = im.size
        gray = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(gray.tobytes())
        bits = sum(
            (1 << (r * 8 + c))
            for r in range(8)
            for c in range(8)
            if px[r * 9 + c] > px[r * 9 + c + 1]
        )
    return (width, height), f"{bits:016x}"


def dhash_distance(a: str, b: str) -> int:
    return (int(a, 16) ^ int(b, 16)).bit_count()


def parse_public_product(page_html: str) -> dict:
    match = re.search(r'data-page="([^"]+)"', page_html)
    if not match:
        raise ValueError("public page has no product data")
    payload = json.loads(html.unescape(match.group(1)))
    public = (payload.get("props") or {}).get("product")
    if not isinstance(public, dict):
        raise ValueError("public page product data is invalid")
    return public


def workflow_logic_fingerprint(workflow: dict) -> str:
    raw_nodes = workflow.get("nodes") or []
    norm_nodes = []
    name_to_idx: dict[str, int] = {}
    for idx, node in enumerate(raw_nodes):
        name_to_idx[str(node.get("name") or f"node-{idx}")] = idx
        params = dict(node.get("parameters") or {})
        if "jsCode" in params:
            params["jsCode"] = "\n".join(line.rstrip() for line in str(params["jsCode"]).strip().splitlines())
        norm_nodes.append(
            {
                "type": str(node.get("type") or ""),
                "typeVersion": int(node.get("typeVersion") or 1),
                "parameters": params,
            }
        )
    raw_conns = workflow.get("connections") or {}
    norm_edges = []
    for src, payload in sorted(raw_conns.items()):
        for branches in (payload or {}).values():
            for branch in branches or []:
                for target in branch or []:
                    norm_edges.append(
                        (
                            name_to_idx.get(src, src),
                            name_to_idx.get(str(target.get("node") or ""), str(target.get("node") or "")),
                            str(target.get("type") or "main"),
                            int(target.get("index") or 0),
                        )
                    )
    blob = json.dumps({"nodes": norm_nodes, "edges": norm_edges}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def process_code_fingerprint(js_code: str) -> str:
    normalized = "\n".join(line.rstrip() for line in str(js_code or "").strip().splitlines())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def _js_number(value) -> float:
    """Emulate JavaScript Number(value)."""
    if value is None or value is False:
        return 0.0
    if value is True:
        return 1.0
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip()
        if text == "":
            return 0.0
        try:
            return float(text)
        except ValueError:
            return math.nan
    return math.nan


def _raw_number(value) -> float:
    """Emulate the process node's blank/null guard before Number(value)."""
    if value is None or value == "":
        return math.nan
    return _js_number(value)


def _text(value) -> str:
    if value is None or value is False:
        return ""
    return str(value).strip()


def _round2(value: float) -> float:
    if not math.isfinite(value):
        return math.nan
    return float(f"{value:.2f}")


def _number_out(value: float):
    if not math.isfinite(value):
        return None
    return int(value) if float(value).is_integer() else value


def reference_outcomes(rows: list[dict]) -> list[dict]:
    """Independent Python implementation of the district gross rental yield rules."""
    district_currency: dict[str, str] = {}
    for row in rows:
        district = _text(row.get("district"))
        ccy = _text(row.get("base_currency") or row.get("currency") or "").upper()
        price = _js_number(row.get("purchase_price"))
        if district and ccy and math.isfinite(price) and price > 0 and district not in district_currency:
            district_currency[district] = ccy
    out: list[dict] = []
    for row in rows:
        listing_id = _text(row.get("listing_id"))
        district = _text(row.get("district"))
        ccy = _text(row.get("currency") or "").upper()
        interval = _text(row.get("rent_interval") or "").lower()
        price = _raw_number(row.get("purchase_price"))
        rent = _raw_number(row.get("rent_amount"))
        if not listing_id or not district:
            raise ValueError("Require listing_id and district")
        base_ccy = _text(row.get("base_currency") or district_currency.get(district) or "").upper()
        reason = None
        if not ccy:
            reason = "missing_currency"
        elif base_ccy and ccy != base_ccy:
            reason = "incomparable_currency"
        elif not math.isfinite(price) or price <= 0:
            reason = "invalid_or_zero_purchase_price"
        elif interval not in FACTORS:
            reason = "missing_or_unsupported_rent_interval"
        elif not math.isfinite(rent) or rent <= 0:
            reason = "invalid_or_zero_rent_amount"
        if reason:
            out.append(
                {
                    "listing_id": listing_id,
                    "district": district,
                    "currency": ccy or None,
                    "included": False,
                    "exclude_reason": reason,
                    "annual_rent": None,
                    "gross_yield_pct": None,
                }
            )
        else:
            annual_rent = _round2(rent * FACTORS[interval])
            gross_yield = _round2((100 * annual_rent) / price)
            out.append(
                {
                    "listing_id": listing_id,
                    "district": district,
                    "currency": ccy,
                    "included": True,
                    "exclude_reason": None,
                    "annual_rent": _number_out(annual_rent),
                    "gross_yield_pct": _number_out(gross_yield),
                }
            )
    return out


def run_code_node(workflow: dict, node_name: str, rows: list[dict]) -> list[dict]:
    if not NODE_HARNESS.is_file():
        raise ValueError(f"missing n8n Code node harness {NODE_HARNESS.relative_to(ROOT)}")
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        workflow_path = base / "workflow.json"
        rows_path = base / "rows.json"
        settings_path = base / "settings.json"
        workflow_path.write_text(json.dumps(workflow), encoding="utf-8")
        rows_path.write_text(json.dumps(rows), encoding="utf-8")
        settings_path.write_text("{}", encoding="utf-8")
        proc = subprocess.run(
            ["node", str(NODE_HARNESS), str(workflow_path), node_name, str(rows_path), str(settings_path)],
            capture_output=True, text=True, timeout=60,
        )
    if proc.returncode != 0:
        raise ValueError(f"n8n Code node {node_name!r} failed: {proc.stderr.strip()[:240]}")
    try:
        result = json.loads(proc.stdout)
    except ValueError as exc:
        raise ValueError(f"n8n Code node {node_name!r} returned invalid JSON: {exc}") from exc
    if not isinstance(result, list):
        raise ValueError(f"n8n Code node {node_name!r} returned no item list")
    return [item["json"] for item in result]


def evaluate_calculator(rows: list[list[str]], overrides: dict[tuple[str, int], float] | None = None) -> dict[tuple[str, int], float]:
    overrides = overrides or {}
    memo: dict[tuple[str, int], float] = {}
    visiting: set[tuple[str, int]] = set()

    def cell_text(col: str, row: int) -> str:
        if row < 1 or row > len(rows):
            raise ValueError(f"formula references missing row {row}")
        idx = ord(col) - ord("A")
        if idx < 0 or idx >= len(rows[row - 1]):
            raise ValueError(f"formula references missing cell {col}{row}")
        return rows[row - 1][idx].strip()

    def resolve(col: str, row: int) -> float:
        key = (col, row)
        if key in overrides:
            return float(overrides[key])
        if key in memo:
            return memo[key]
        if key in visiting:
            raise ValueError(f"circular spreadsheet reference at {col}{row}")
        raw = cell_text(col, row)
        if raw.startswith("="):
            visiting.add(key)
            expr = re.sub(
                r"\b([A-Z]{1,2})(\d+)\b",
                lambda match: repr(resolve(match.group(1), int(match.group(2)))),
                raw[1:],
            )
            tree = ast.parse(expr, mode="eval")
            allowed = (
                ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
                ast.Mult, ast.Div, ast.USub, ast.UAdd, ast.Load,
            )
            if any(not isinstance(node, allowed) for node in ast.walk(tree)):
                raise ValueError(f"spreadsheet formula is not plain arithmetic: {raw!r}")
            value = float(eval(compile(tree, "<calculator>", "eval")))  # noqa: S307 - arithmetic only
            visiting.remove(key)
        else:
            value = float(raw) if raw else 0.0
        memo[key] = value
        return value

    for col in ("A", "B", "C", "D"):
        for row in range(2, len(rows) + 1):
            raw = cell_text(col, row)
            if raw.startswith("="):
                resolve(col, row)
            elif raw:
                try:
                    float(raw)
                except ValueError:
                    continue
                resolve(col, row)
    return memo


def calculator_values(text: str, overrides: dict[tuple[str, int], float] | None = None) -> dict[tuple[str, int], float]:
    rows = list(csv.reader(io.StringIO(text)))
    return evaluate_calculator(rows, overrides)


def _read_zip(blob: bytes) -> tuple[zipfile.ZipFile | None, str]:
    try:
        return zipfile.ZipFile(io.BytesIO(blob)), ""
    except zipfile.BadZipFile:
        return None, "the delivered file is not a readable ZIP"


def _sample_row(row: dict) -> dict:
    normalized = dict(row)
    for col in ("purchase_price", "rent_amount"):
        if col not in normalized:
            continue
        raw = normalized.get(col)
        if raw in ("", None):
            normalized[col] = None
            continue
        try:
            number = float(raw)
        except (TypeError, ValueError):
            continue
        normalized[col] = int(number) if number.is_integer() else number
    return normalized


def audit_original_archive(cfg: dict, blob: bytes) -> list[str]:
    bad: list[str] = []
    expected = cfg["originalArchive"]
    digest = hashlib.sha256(blob).hexdigest()
    if len(blob) != expected["bytes"] or digest != expected["sha256"]:
        bad.append(
            f"original archive is {len(blob)} bytes / {digest}, expected the reviewed attachment "
            f"{expected['bytes']} bytes / {expected['sha256']}"
        )
    zf, error = _read_zip(blob)
    if error:
        return bad + [error]
    with zf:
        names = set(zf.namelist())
        want = set(expected["files"])
        if names != want:
            bad.append(f"original archive contents differ: missing {sorted(want - names)}, unexpected {sorted(names - want)}")
        for name in sorted(names & want):
            if not zf.read(name):
                bad.append(f"original archive file {name} is empty")
        workflow_name = f"{cfg['slug']}_workflow.json"
        if workflow_name in names:
            try:
                workflow = json.loads(zf.read(workflow_name).decode("utf-8"))
            except ValueError as exc:
                bad.append(f"original workflow JSON is invalid: {exc}")
            else:
                nodes = workflow.get("nodes") or []
                node_specs = [
                    ("Run example", "n8n-nodes-base.manualTrigger"),
                    ("Sample observations", "n8n-nodes-base.code"),
                    ("Flag material changes", "n8n-nodes-base.code"),
                ]
                if [(node.get("name"), node.get("type")) for node in nodes] != node_specs:
                    bad.append("original archive workflow is not the preserved manual change-review kit")
                if workflow.get("active") is not False:
                    bad.append("original archive workflow is not inactive")
                if (workflow.get("meta") or {}).get("instanceId") != "factory-core-" + cfg["slug"]:
                    bad.append("original archive workflow is not the factory-core legacy kit")
                if workflow_logic_fingerprint(workflow) not in LEGACY_GENERIC_FINGERPRINTS:
                    bad.append("original archive workflow is not the legacy generic change-review template")
        else:
            bad.append(f"original archive is missing {workflow_name}")
        playbook = zf.read("PLAYBOOK.md").decode("utf-8") if "PLAYBOOK.md" in names else ""
        if "flags +10% and -25.45%" not in playbook or "No live feed" not in playbook:
            bad.append("original archive playbook no longer states the offline change-review example")
    return bad


def audit_refresh_archive(cfg: dict, blob: bytes) -> list[str]:
    bad: list[str] = []
    expected_meta = cfg["refreshArchive"]
    digest = hashlib.sha256(blob).hexdigest()
    if len(blob) != expected_meta["bytes"] or digest != expected_meta["sha256"]:
        bad.append(
            f"V2 archive is {len(blob)} bytes / {digest}, expected the reviewed refresh "
            f"{expected_meta['bytes']} bytes / {expected_meta['sha256']}"
        )
    zf, error = _read_zip(blob)
    if error:
        return bad + [error]
    with zf:
        names = set(zf.namelist())
        want = set(expected_meta["files"])
        if names != want:
            bad.append(f"V2 archive contents differ: missing {sorted(want - names)}, unexpected {sorted(names - want)}")
        for name in sorted(names):
            if not zf.read(name):
                bad.append(f"V2 archive file {name} is empty")

        workflow_name = cfg["workflowFilename"]
        workflow = None
        if workflow_name in names:
            try:
                workflow = json.loads(zf.read(workflow_name).decode("utf-8"))
            except ValueError as exc:
                bad.append(f"V2 workflow JSON is invalid: {exc}")
        else:
            bad.append(f"V2 workflow file {workflow_name} is missing")

        sample_rows: list[dict] | None = None
        all_rows: list[dict] | None = None
        csv_name = f"{cfg['slug']}_sample_{cfg['datasetRows']}.csv"
        if csv_name in names:
            try:
                raw = zf.read(csv_name).decode("utf-8")
                parsed_rows = list(csv.reader(io.StringIO(raw)))
            except (UnicodeDecodeError, csv.Error) as exc:
                bad.append(f"V2 sample CSV cannot be parsed: {exc}")
            else:
                if not parsed_rows:
                    bad.append("V2 sample CSV is empty")
                else:
                    header = parsed_rows[0]
                    if header != cfg["datasetColumns"]:
                        bad.append(f"V2 sample columns are {header}, expected {cfg['datasetColumns']}")
                    body = parsed_rows[1:]
                    if len(body) != cfg["datasetRows"]:
                        bad.append(f"V2 sample holds {len(body)} rows, the listing sells {cfg['datasetRows']}")
                    if any(len(row) != len(cfg["datasetColumns"]) for row in body):
                        bad.append("V2 sample has rows with the wrong column count")
                    if body:
                        sample_count = len(cfg["sampleRows"])
                        all_rows = [dict(zip(cfg["datasetColumns"], row)) for row in body]
                        sample_rows = all_rows[:sample_count]
                        if len(sample_rows) != sample_count:
                            bad.append(f"V2 sample does not hold the {sample_count} workflow example rows")
                        elif [_sample_row(row) for row in sample_rows] != cfg["sampleRows"]:
                            bad.append("V2 sample rows disagree with the reviewed workflow example rows")
        else:
            bad.append(f"V2 sample CSV {csv_name} is missing")

        expected_name = f"{cfg['slug']}_expected_output.json"
        expected_output: list | None = None
        if expected_name in names:
            try:
                expected_output = json.loads(zf.read(expected_name).decode("utf-8"))
            except ValueError as exc:
                bad.append(f"V2 expected output JSON is invalid: {exc}")
            else:
                if expected_output != cfg["sampleExpectedOutput"]:
                    bad.append("V2 expected output differs from the reviewed sample output")
        else:
            bad.append(f"V2 expected output {expected_name} is missing")

        if sample_rows is not None:
            try:
                reference = reference_outcomes(sample_rows)
            except ValueError as exc:
                bad.append(f"V2 sample rows fail the district rental yield rules: {exc}")
            else:
                if expected_output is not None and reference != expected_output:
                    bad.append("V2 expected output disagrees with the independent district rental yield calculation")
                if reference != cfg["sampleExpectedOutput"]:
                    bad.append("V2 sample rules do not reproduce the reviewed expected output")

        if workflow is not None:
            if workflow.get("active") is not False:
                bad.append("V2 workflow does not ship inactive")
            if workflow.get("pinData"):
                bad.append("V2 workflow ships pinned data")
            nodes = workflow.get("nodes") or []
            node_specs = [
                ("Run example", "n8n-nodes-base.manualTrigger"),
                (cfg["sampleNodeName"], "n8n-nodes-base.code"),
                (cfg["processNodeName"], "n8n-nodes-base.code"),
            ]
            if [(node.get("name"), node.get("type")) for node in nodes] != node_specs:
                bad.append(
                    "V2 workflow nodes are "
                    + repr([(node.get("name"), node.get("type")) for node in nodes])
                    + ", expected the three-node District Gross Rental Yield workflow"
                )
            elif not str((nodes[2].get("parameters") or {}).get("jsCode") or "").strip():
                bad.append("V2 workflow process Code node has no code")
            else:
                fingerprint = workflow_logic_fingerprint(workflow)
                if fingerprint in LEGACY_GENERIC_FINGERPRINTS:
                    bad.append("V2 workflow reuses the legacy generic percentage-change template")
                if fingerprint in KNOWN_DEFECT_FINGERPRINTS:
                    bad.append("V2 workflow uses a workflow processor under a known defect hold")
                if fingerprint != cfg["workflowFingerprint"]:
                    bad.append(f"V2 workflow fingerprint is {fingerprint}, expected {cfg['workflowFingerprint']}")
                proc_fp = process_code_fingerprint(str((nodes[2].get("parameters") or {}).get("jsCode") or ""))
                if cfg.get("processFingerprint") and proc_fp != cfg["processFingerprint"]:
                    bad.append(f"V2 workflow process code fingerprint is {proc_fp}, expected {cfg['processFingerprint']}")
                connections = workflow.get("connections") or {}
                for source, target in zip(
                    ["Run example", cfg["sampleNodeName"]],
                    [cfg["sampleNodeName"], cfg["processNodeName"]],
                ):
                    try:
                        got = connections[source]["main"][0][0]["node"]
                    except (KeyError, IndexError, TypeError):
                        got = None
                    if got != target:
                        bad.append(f"V2 workflow connection {source} -> {target} is missing")
                if "District Gross Rental Yield" not in str(workflow.get("name") or ""):
                    bad.append("V2 workflow name does not name the District Gross Rental Yield workflow")
                if (workflow.get("meta") or {}).get("instanceId") != f"factory-core-{cfg['slug']}":
                    bad.append("V2 workflow instanceId does not match the product")
                try:
                    runtime_rows = run_code_node(workflow, cfg["sampleNodeName"], [])
                except ValueError as exc:
                    bad.append(str(exc))
                else:
                    if runtime_rows != cfg["sampleRows"]:
                        bad.append("V2 workflow Sample district rent & price rows disagrees with the reviewed sample rows")
                    if sample_rows is not None and runtime_rows != [_sample_row(row) for row in sample_rows]:
                        bad.append("V2 workflow Sample district rent & price rows disagrees with the first CSV sample rows")
                    try:
                        runtime_output = run_code_node(workflow, cfg["processNodeName"], runtime_rows)
                    except ValueError as exc:
                        bad.append(str(exc))
                    else:
                        if expected_output is not None and runtime_output != expected_output:
                            bad.append("V2 workflow process node output disagrees with the expected output JSON")
                        if runtime_output != cfg["sampleExpectedOutput"]:
                            bad.append("V2 workflow process node output disagrees with the reviewed sample output")
                    if all_rows is not None:
                        try:
                            full_runtime = run_code_node(workflow, cfg["processNodeName"], all_rows)
                            full_reference = reference_outcomes(all_rows)
                        except ValueError as exc:
                            bad.append(f"V2 workflow fails on the full sample CSV: {exc}")
                        else:
                            if len(full_runtime) != len(full_reference):
                                bad.append(
                                    f"V2 workflow process node returned {len(full_runtime)} rows for "
                                    f"{cfg['datasetRows']} CSV rows, expected {len(full_reference)}"
                                )
                            if full_runtime != full_reference:
                                bad.append("V2 workflow process node output disagrees with the independent rules on the full sample CSV")
                    try:
                        edge_rows = [
                            {"listing_id": "EDGE-1", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-2", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 12000, "rent_interval": "annual", "currency": "EUR"},
                            {"listing_id": "EDGE-3", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 12000, "rent_interval": "yearly", "currency": "eur"},
                            {"listing_id": "EDGE-4", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 3000, "rent_interval": "quarterly", "currency": "EUR"},
                            {"listing_id": "EDGE-5", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 100, "rent_interval": "weekly", "currency": "EUR"},
                            {"listing_id": "EDGE-6", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "MONTHLY", "currency": "EUR"},
                            {"listing_id": "EDGE-7", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "", "currency": "EUR"},
                            {"listing_id": "EDGE-8", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "daily", "currency": "EUR"},
                            {"listing_id": "EDGE-9", "district": "D-EDGE", "purchase_price": 0, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-10", "district": "D-EDGE", "purchase_price": -1000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-11", "district": "D-EDGE", "purchase_price": "", "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-12", "district": "D-EDGE", "purchase_price": "abc", "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-13", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 0, "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-14", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": -100, "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-15", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": "", "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-16", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": "xyz", "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-17", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": ""},
                            {"listing_id": "EDGE-18", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "USD"},
                            {"listing_id": "EDGE-19", "district": "D-USD", "purchase_price": 300000, "rent_amount": 1000.5, "rent_interval": "monthly", "currency": "usd"},
                            {"listing_id": "EDGE-20", "district": "D-USD", "purchase_price": 300000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR", "base_currency": "USD"},
                            {"listing_id": "EDGE-21", "district": "D-BASE", "purchase_price": 300000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "USD", "base_currency": "EUR"},
                            {"listing_id": "EDGE-22", "district": "D-BASE", "purchase_price": 300000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR", "base_currency": "usd"},
                        ]
                        edge_output = run_code_node(workflow, cfg["processNodeName"], edge_rows)
                        edge_reference = reference_outcomes(edge_rows)
                        if edge_output != edge_reference:
                            bad.append("V2 workflow failed the rent interval, price, rent, currency and base-currency edge cases")
                        by_id = {item["listing_id"]: item for item in edge_output}
                        expected_edges = {
                            "EDGE-1": {"included": True, "exclude_reason": None, "annual_rent": 12000, "gross_yield_pct": 5, "currency": "EUR"},
                            "EDGE-2": {"included": True, "exclude_reason": None, "annual_rent": 12000, "gross_yield_pct": 5, "currency": "EUR"},
                            "EDGE-3": {"included": True, "exclude_reason": None, "annual_rent": 12000, "gross_yield_pct": 5, "currency": "EUR"},
                            "EDGE-4": {"included": True, "exclude_reason": None, "annual_rent": 12000, "gross_yield_pct": 5, "currency": "EUR"},
                            "EDGE-5": {"included": True, "exclude_reason": None, "annual_rent": 5200, "gross_yield_pct": 2.17, "currency": "EUR"},
                            "EDGE-6": {"included": True, "exclude_reason": None, "annual_rent": 12000, "gross_yield_pct": 5, "currency": "EUR"},
                            "EDGE-7": {"included": False, "exclude_reason": "missing_or_unsupported_rent_interval", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-8": {"included": False, "exclude_reason": "missing_or_unsupported_rent_interval", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-9": {"included": False, "exclude_reason": "invalid_or_zero_purchase_price", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-10": {"included": False, "exclude_reason": "invalid_or_zero_purchase_price", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-11": {"included": False, "exclude_reason": "invalid_or_zero_purchase_price", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-12": {"included": False, "exclude_reason": "invalid_or_zero_purchase_price", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-13": {"included": False, "exclude_reason": "invalid_or_zero_rent_amount", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-14": {"included": False, "exclude_reason": "invalid_or_zero_rent_amount", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-15": {"included": False, "exclude_reason": "invalid_or_zero_rent_amount", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-16": {"included": False, "exclude_reason": "invalid_or_zero_rent_amount", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-17": {"included": False, "exclude_reason": "missing_currency", "annual_rent": None, "gross_yield_pct": None, "currency": None},
                            "EDGE-18": {"included": False, "exclude_reason": "incomparable_currency", "annual_rent": None, "gross_yield_pct": None, "currency": "USD"},
                            "EDGE-19": {"included": True, "exclude_reason": None, "annual_rent": 12006, "gross_yield_pct": 4, "currency": "USD"},
                            "EDGE-20": {"included": False, "exclude_reason": "incomparable_currency", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                            "EDGE-21": {"included": False, "exclude_reason": "incomparable_currency", "annual_rent": None, "gross_yield_pct": None, "currency": "USD"},
                            "EDGE-22": {"included": False, "exclude_reason": "incomparable_currency", "annual_rent": None, "gross_yield_pct": None, "currency": "EUR"},
                        }
                        for listing_id, expected_item in expected_edges.items():
                            item = by_id.get(listing_id) or {}
                            subset = {k: item.get(k) for k in expected_item}
                            if subset != expected_item:
                                bad.append(f"V2 workflow edge case {listing_id} disagrees with the district rental yield rules")
                        for bad_row in (
                            {"listing_id": "", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
                            {"listing_id": "EDGE-23", "district": "", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
                        ):
                            if not any("Require listing_id and district" in str(exc) for exc in _raised(lambda: reference_outcomes([bad_row]))):
                                bad.append("independent rules did not reject a missing listing_id or district")
                            if not any("Require listing_id and district" in str(exc) for exc in _raised(lambda: run_code_node(workflow, cfg["processNodeName"], [bad_row]))):
                                bad.append("V2 workflow did not reject a missing listing_id or district")
                    except ValueError as exc:
                        bad.append(f"V2 workflow fails the district rental yield edge checks: {exc}")

        notion_name = "NOTION_TEMPLATE.md"
        if notion_name in names:
            notion = zf.read(notion_name).decode("utf-8")
            if cfg["name"] not in notion:
                bad.append("V2 Notion blueprint does not name the product")
            for view in cfg["notionViews"]:
                if f"- View: {view}" not in notion:
                    bad.append(f"V2 Notion blueprint is missing view {view!r}")

        calc_name = f"{cfg['slug']}_calculator.csv"
        if calc_name in names:
            calc_text = zf.read(calc_name).decode("utf-8")
            calc_rows = list(csv.reader(io.StringIO(calc_text)))
            if not calc_rows or calc_rows[0] != ["section", "parameter", "default_value", "formula_or_notes"]:
                bad.append("V2 calculator has an unexpected header")
            else:
                by_name = {row[1]: row for row in calc_rows[1:] if len(row) >= 4}
                defaults = {
                    "monthly_records": str(cfg["datasetRows"]),
                    "hourly_analyst_rate_usd": "65.00",
                    "minutes_saved_per_record": "0",
                    "monthly_cost_usd": "0",
                }
                for param, value in defaults.items():
                    row = by_name.get(param)
                    if not row or row[2] != value:
                        bad.append(f"V2 calculator default for {param} is wrong")
                hours_formula = (by_name.get("hours_saved_per_month") or ["", "", ""])[2]
                savings_formula = (by_name.get("net_monthly_savings_usd") or ["", "", ""])[2]
                if hours_formula != "=C2*C4/60":
                    bad.append("V2 calculator hours_saved_per_month formula is wrong")
                if savings_formula != "=C6*C3-C5":
                    bad.append("V2 calculator net_monthly_savings_usd formula is wrong")
                try:
                    default_values = calculator_values(calc_text)
                    example_values = calculator_values(calc_text, {
                        ("C", 2): float(cfg["datasetRows"]),
                        ("C", 3): 65.0,
                        ("C", 4): 1.0,
                        ("C", 5): 50.0,
                    })
                except (ValueError, SyntaxError, TypeError, ZeroDivisionError) as exc:
                    bad.append(f"V2 calculator does not recompute: {exc}")
                else:
                    if abs(default_values.get(("C", 6), 0) - 0.0) > 0.01 or abs(default_values.get(("C", 7), 0) - 0.0) > 0.01:
                        bad.append("V2 calculator defaults do not evaluate to zero")
                    expected_hours = cfg["datasetRows"] / 60.0
                    expected_net = expected_hours * 65.0 - 50.0
                    if abs(example_values.get(("C", 6), -1) - expected_hours) > 0.01:
                        bad.append("V2 calculator hours formula gives the wrong result")
                    if abs(example_values.get(("C", 7), -1) - expected_net) > 0.01:
                        bad.append("V2 calculator net savings formula gives the wrong result")

        playbook_name = "PLAYBOOK.md"
        if playbook_name in names:
            playbook = zf.read(playbook_name).decode("utf-8")
            checks = (
                "Version 2 Domain Workflow Refresh",
                "Start with this V2 archive. The original archive remains attached for reference.",
                "`domain_workflow_v2` (`district_rental_yield` v2.0)",
                "listing_id, district, purchase_price, rent_amount, rent_interval, currency",
                cfg["workflowFilename"],
                f"{cfg['slug']}_sample_{cfg['datasetRows']}.csv",
                f"{cfg['slug']}_expected_output.json",
                "Normalizes monthly (x12) and annual (x1) rent into `annual_rent` and `gross_yield_pct` (1,000/mo and 12,000/yr against 240,000 both return 5%).",
                "Excludes rows with zero/missing purchase price (`invalid_or_zero_purchase_price`) or missing rent frequency (`missing_or_unsupported_rent_interval`).",
                "Never mixes currencies across a district (`incomparable_currency`) or infers an unstated rent interval.",
                "All listings, districts, and prices are synthetic. No live property feed or currency conversion API is included.",
                "No live feed, credentials, or vendor integration is included.",
            )
            for needle in checks:
                if needle not in playbook:
                    bad.append(f"V2 playbook is missing {needle!r}")
            lowered = playbook.lower()
            for claim in OVERCLAIMS:
                if claim in lowered:
                    bad.append(f"V2 playbook carries overclaim {claim!r}")
    return bad


def _raised(fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001 - collecting validation errors for the audit report
        return [exc]
    return []


def audit_listing(cfg: dict, seller: dict, public: dict, *, get=http_get, check_assets: bool = True) -> list[str]:
    bad: list[str] = []
    expected_fields = (
        ("product id", seller.get("id"), cfg["gumroadProductId"]),
        ("title", seller.get("name"), cfg["name"]),
        ("price", seller.get("price"), cfg["priceCents"]),
        ("currency", seller.get("currency"), cfg["currency"].lower()),
        ("checkout URL", seller.get("short_url"), cfg["checkoutUrl"]),
        ("published", seller.get("published"), True),
    )
    for label, got, want in expected_fields:
        if got != want:
            bad.append(f"seller {label} is {got!r}, expected {want!r}")
    if seller.get("deleted"):
        bad.append("seller product is deleted")
    for field in ("variants", "sections", "bundle_products", "additional_details"):
        if seller.get(field):
            bad.append(f"seller product has unexpected {field}")
    for field in ("custom_delivery_url", "custom_html", "rich_content"):
        if seller.get(field):
            bad.append(f"seller product has unexpected {field}")
    if seller.get("is_tiered_membership"):
        bad.append("seller product is a tiered membership")

    want_desc = cfg["listingCopy"]["description"]
    want_summary = cfg["listingCopy"]["custom_summary"]
    seller_desc = str(seller.get("description") or "")
    if plain(seller_desc) != plain(want_desc):
        bad.append("seller description is not the V2 domain refresh copy")
    if seller.get("custom_summary") != want_summary:
        bad.append("seller custom summary is not the V2 domain refresh summary")

    expected_files = {
        cfg["originalArchive"]["name"]: cfg["originalArchive"]["bytes"],
        cfg["refreshArchive"]["name"]: cfg["refreshArchive"]["bytes"],
    }
    files = seller.get("files") or []
    actual_files = {str(f.get("name") or ""): int(f.get("size") or 0) for f in files}
    if len(files) != 2 or actual_files != expected_files:
        bad.append(
            "seller attachments are "
            + repr(sorted(actual_files.items()))
            + ", expected the preserved original archive and the additive V2 refresh "
            + repr(sorted(expected_files.items()))
        )

    if public.get("id") != cfg["gumroadProductId"]:
        bad.append(f"public page id is {public.get('id')!r}, expected {cfg['gumroadProductId']!r}")
    if public.get("long_url") != cfg["checkoutUrl"]:
        bad.append(f"public page URL is {public.get('long_url')!r}, expected {cfg['checkoutUrl']!r}")
    if public.get("is_published") is not True:
        bad.append("public page is not published")
    if public.get("name") != cfg["name"]:
        bad.append(f"public page title is {public.get('name')!r}, expected {cfg['name']!r}")
    if public.get("price_cents") != cfg["priceCents"]:
        bad.append(f"public page price is {public.get('price_cents')}, expected {cfg['priceCents']}")
    if public.get("currency_code") != cfg["currency"].lower():
        bad.append(f"public page currency is {public.get('currency_code')!r}, expected usd")
    if public.get("native_type") != "digital":
        bad.append(f"public page native type is {public.get('native_type')!r}, expected digital")
    if plain(public.get("description_html")) != plain(seller_desc):
        bad.append("public page description differs from the seller API description")
    if public.get("summary") != seller.get("custom_summary"):
        bad.append("public page summary differs from the seller custom summary")
    summary = (public.get("file_summaries") or {}).get("product") or {}
    if summary.get("count") != len(files):
        bad.append(f"public page reports {summary.get('count')} files, the seller API has {len(files)}")
    if summary.get("total_size") != sum(int(f.get("size") or 0) for f in files):
        bad.append("public page total file size differs from the seller API")

    covers = [
        cover for cover in (public.get("covers") or [])
        if isinstance(cover, dict) and cover.get("type") == "image"
        and str(cover.get("url") or "").startswith("https://")
        and int(cover.get("width") or 0) > 0 and int(cover.get("height") or 0) > 0
    ]
    if not covers:
        bad.append("public page has no cover image")
    description_lower = plain(seller_desc).lower()
    for claim in OVERCLAIMS:
        if claim in description_lower:
            bad.append(f"listing description carries overclaim {claim!r}")

    if check_assets:
        cover_assets = [a for a in (cfg.get("coverAssets") or []) if isinstance(a, dict)]
        hero_bytes: bytes | None = None
        hero_asset = next((a for a in cover_assets if a.get("role") == "hero"), None)
        if hero_asset and hero_asset.get("path"):
            hero_path = ROOT / str(hero_asset["path"])
            if hero_path.is_file():
                hero_bytes = hero_path.read_bytes()
        for asset in cover_assets:
            url = str(asset.get("url") or "")
            remote_path = ROOT / str(asset.get("path") or "")
            expected_sha = str(asset.get("sha256") or "")
            expected_size = (int(asset.get("width") or 0), int(asset.get("height") or 0))
            if not remote_path.is_file():
                bad.append(f"reviewed cover asset file {asset.get('path')!r} is missing")
            elif expected_sha and hashlib.sha256(remote_path.read_bytes()).hexdigest() != expected_sha:
                bad.append(f"reviewed cover asset file {asset.get('path')!r} does not match config sha256")
            status, headers, body = get(url)
            if status != 200:
                bad.append(f"live cover asset {url} answered HTTP {status}")
                continue
            content_type = str(headers.get("Content-Type") or headers.get("content-type") or "")
            if content_type and not content_type.lower().startswith("image/"):
                bad.append(f"live cover asset {url} is {content_type}, expected an image")
                continue
            try:
                size, _dhash = image_size_and_dhash(body)
            except Exception:  # noqa: BLE001 - an unreadable body is an audit finding
                bad.append(f"live cover asset {url} is not a readable image")
                continue
            if expected_size != (0, 0) and size != expected_size:
                bad.append(f"live cover asset {url} is {size[0]}x{size[1]}, expected {expected_size[0]}x{expected_size[1]}")
            if expected_sha and hashlib.sha256(body).hexdigest() != expected_sha:
                bad.append(f"live cover asset {url} does not match the reviewed V2 artwork")

        checked_urls = {str(a.get("url") or "") for a in cover_assets}
        for url in cfg.get("coverAssetUrls") or []:
            if url in checked_urls:
                continue
            status, headers, _body = get(url)
            if status != 200:
                bad.append(f"live cover asset {url} answered HTTP {status}")
                continue
            content_type = str(headers.get("Content-Type") or headers.get("content-type") or "")
            if content_type and not content_type.lower().startswith("image/"):
                bad.append(f"live cover asset {url} is {content_type}, expected an image")

        if covers:
            cover_url = str(covers[0]["url"])
            status, headers, body = get(cover_url)
            if status != 200:
                original = str(covers[0].get("original_url") or "")
                if original.startswith("https://") and original != cover_url:
                    status, headers, body = get(original)
            if status != 200:
                bad.append(f"live cover asset {cover_url} answered HTTP {status}")
            else:
                content_type = str(headers.get("Content-Type") or headers.get("content-type") or "")
                if content_type and not content_type.lower().startswith("image/"):
                    bad.append(f"live cover asset {cover_url} is {content_type}, expected an image")
                else:
                    try:
                        (cw, ch), cover_dhash = image_size_and_dhash(body)
                    except Exception:  # noqa: BLE001 - an unreadable body is an audit finding
                        bad.append(f"Gumroad cover {cover_url} is not a readable image")
                    else:
                        if cw != ch:
                            bad.append(f"Gumroad cover {cover_url} is not square ({cw}x{ch})")
                        if hero_bytes is not None:
                            _hero_size, hero_dhash = image_size_and_dhash(hero_bytes)
                            dist = dhash_distance(cover_dhash, hero_dhash)
                            if dist > COVER_DHASH_MAX_DISTANCE:
                                bad.append(
                                    f"Gumroad cover {cover_url} does not match the reviewed V2 hero artwork "
                                    f"(dHash distance {dist})"
                                )
    return bad


def cover_claim_findings(ocr_text: str) -> list[str]:
    """Flag stale V1 claims found in cover/preview OCR text."""
    bad: list[str] = []
    normalized = re.sub(r"\s+", " ", ocr_text or "")
    for pattern, label in STALE_COVER_PATTERNS:
        if pattern.search(normalized):
            bad.append(label)
    return bad


def ocr_image(blob: bytes) -> str:
    if not shutil.which("tesseract"):
        raise ValueError("tesseract is not installed for cover OCR")
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "cover.png"
        path.write_bytes(blob)
        proc = subprocess.run(["tesseract", str(path), "stdout"], capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise ValueError(f"tesseract failed: {proc.stderr.strip()[:200]}")
    return proc.stdout


def fetch_cover_claims(cfg: dict, public: dict, get=http_get) -> list[str]:
    """OCR the live cover, hero and preview assets and report stale V1 claims."""
    urls = list(cfg.get("coverAssetUrls") or [])
    urls.extend(
        str(cover.get("url"))
        for cover in (public.get("covers") or [])
        if isinstance(cover, dict) and str(cover.get("url") or "").startswith("https://")
    )
    bad: list[str] = []
    seen: set[str] = set()
    for url in urls:
        if url in seen:
            continue
        seen.add(url)
        status, _headers, body = get(url)
        if status != 200 or not body:
            bad.append(f"cannot OCR cover asset {url}: HTTP {status}")
            continue
        try:
            text = ocr_image(body)
        except ValueError as exc:
            bad.append(str(exc))
            continue
        for finding in cover_claim_findings(text):
            bad.append(f"{url}: {finding}")
    return bad


def audit_bundle(
    cfg: dict,
    seller: dict,
    public: dict,
    seller_files: dict[str, bytes],
    *,
    get=http_get,
    check_assets: bool = True,
) -> list[str]:
    bad = audit_listing(cfg, seller, public, get=get, check_assets=check_assets)
    original_name = cfg["originalArchive"]["name"]
    refresh_name = cfg["refreshArchive"]["name"]
    if original_name not in seller_files:
        bad.append(f"seller original archive {original_name} was not downloaded")
    else:
        bad.extend(audit_original_archive(cfg, seller_files[original_name]))
    if refresh_name not in seller_files:
        bad.append(f"seller does not attach {refresh_name}: the additive V2 domain refresh is not live")
    else:
        bad.extend(audit_refresh_archive(cfg, seller_files[refresh_name]))
    return bad


def run_audit(
    cfg: dict,
    seller: dict,
    public: dict,
    seller_files: dict[str, bytes],
    *,
    get=http_get,
    check_assets: bool = True,
    check_cover_claims: bool = False,
) -> list[str]:
    bad = audit_bundle(cfg, seller, public, seller_files, get=get, check_assets=check_assets)
    if check_cover_claims:
        bad.extend(fetch_cover_claims(cfg, public, get=get))
    return bad


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", action="store_true", help="print one JSON report")
    parser.add_argument("--product", type=Path, help="saved Gumroad product JSON instead of the live API")
    parser.add_argument("--page", type=Path, help="saved public page HTML instead of fetching it")
    parser.add_argument("--original-zip", type=Path, help="saved original seller ZIP")
    parser.add_argument("--v2-zip", type=Path, help="saved V2 refresh ZIP")
    parser.add_argument("--skip-assets", action="store_true", help="skip live cover image probes")
    parser.add_argument("--ocr-cover", action="store_true", help="also OCR cover assets for stale claims")
    args = parser.parse_args(argv)
    cfg = load_config()
    if args.product:
        seller = json.loads(args.product.read_text(encoding="utf-8"))
        if isinstance(seller.get("product"), dict):
            seller = seller["product"]
    else:
        seller = api_product(cfg["gumroadProductId"])
    if args.page:
        page_html = args.page.read_text(encoding="utf-8")
    else:
        status, _headers, body = http_get(cfg["checkoutUrl"])
        if status != 200:
            raise SystemExit(f"public checkout page answered HTTP {status}")
        page_html = body.decode("utf-8", errors="ignore")
    try:
        public = parse_public_product(page_html)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    files: dict[str, bytes] = {}
    download_errors: list[str] = []
    if args.original_zip:
        files[cfg["originalArchive"]["name"]] = args.original_zip.read_bytes()
    if args.v2_zip:
        files[cfg["refreshArchive"]["name"]] = args.v2_zip.read_bytes()
    if not args.original_zip and not args.v2_zip:
        for meta in seller.get("files") or []:
            name = str(meta.get("name") or "")
            if name in (cfg["originalArchive"]["name"], cfg["refreshArchive"]["name"]):
                try:
                    files[name] = download_seller_file(meta)
                except ValueError as exc:
                    download_errors.append(f"{name}: {exc}")
    findings = run_audit(
        cfg,
        seller,
        public,
        files,
        check_assets=not args.skip_assets,
        check_cover_claims=args.ocr_cover,
    )
    findings = [*download_errors, *findings]
    report = {
        "ok": not findings,
        "product": seller.get("name"),
        "price": seller.get("price"),
        "files": [(f.get("name"), f.get("size")) for f in seller.get("files") or []],
        "findings": findings,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{report['product']} | ${(report['price'] or 0) / 100:.2f} | {report['files']}")
        print("PASS" if report["ok"] else "FAIL")
        for finding in findings:
            print(f"  - {finding}")
    return 0 if not findings else 1


if __name__ == "__main__":
    raise SystemExit(main())
