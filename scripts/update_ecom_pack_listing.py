#!/usr/bin/env python3
"""Publish the SKU Audit Pack's files and buyer description to its Gumroad listing.

Gumroad's API uploads a file in three steps (presign, PUT the bytes, complete) and attaches the returned
file_url to the product, so the pack can be rebuilt and replaced from this repo without the dashboard.
The description is one source of truth too: it states the price, what is inside, the sample data caveat,
the guarantee and the license, and nothing the pack does not do.

    python3 scripts/update_ecom_pack_listing.py --build       # build the ZIP into .scratch/pack
    python3 scripts/update_ecom_pack_listing.py --execute     # upload the ZIP, replace files and description
    python3 scripts/update_ecom_pack_listing.py --cover       # attach the cover after the site is deployed
    python3 scripts/update_ecom_pack_listing.py --check       # read the live product back and verify it
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_ecom_pricing_pack as pack  # noqa: E402

CONFIG = pack.load_config()
PRODUCT_ID = CONFIG["gumroadProductId"]
API = "https://api.gumroad.com/v2"
TOKEN_FILE = Path(os.environ.get("IE_SECRETS_DIR", "/home/paseo/.secrets")) / "gumroad-token.txt"
COVER_URL = "https://benthepythondev00.github.io/covers/ecom-catalog-pricing-pack.png"
OUT = ROOT / ".scratch" / "pack"


def token() -> str:
    try:
        return TOKEN_FILE.read_text().strip()
    except OSError as exc:
        raise SystemExit(f"no Gumroad token at {TOKEN_FILE}") from exc


def _request(url: str, data: bytes | None = None, method: str | None = None, headers: dict | None = None) -> tuple[int, dict, dict]:
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
            status, head = resp.status, dict(resp.headers)
    except urllib.error.HTTPError as exc:  # a refused call still carries Gumroad's message
        raw, status, head = exc.read(), exc.code, dict(exc.headers)
    try:
        body = json.loads(raw or b"{}")
    except ValueError:
        body = {"raw": raw[:300].decode("utf-8", "replace")}
    return status, body, head


def form(pairs: list[tuple[str, str]]) -> bytes:
    # Repeated keys (files[][url], parts[][etag]) need the encoded list form, not a dict.
    return urllib.parse.urlencode(pairs).encode()


def upload(path: Path) -> str:
    pre_status, pre, _ = _request(
        f"{API}/files/presign",
        form([("access_token", token()), ("filename", path.name), ("file_size", str(path.stat().st_size))]),
        "POST",
        {"content-type": "application/x-www-form-urlencoded"},
    )
    if not pre.get("success"):
        raise SystemExit(f"presign refused {path.name}: {pre.get('message') or pre_status}")
    parts: list[tuple[str, str]] = []
    for part in pre.get("parts") or []:
        status, _, head = _request(part["presigned_url"], path.read_bytes(), "PUT")
        if status >= 400:
            raise SystemExit(f"upload of {path.name} part {part.get('part_number')} answered {status}")
        parts.append((str(part.get("part_number")), (head.get("ETag") or head.get("etag") or "").strip('"')))
    if not parts:
        raise SystemExit(f"presign gave no parts for {path.name}")
    body = [("access_token", token()), ("upload_id", pre["upload_id"]), ("key", pre["key"])]
    for number, etag in parts:
        body += [("parts[][part_number]", number), ("parts[][etag]", etag)]
    status, done, _ = _request(f"{API}/files/complete", form(body), "POST", {"content-type": "application/x-www-form-urlencoded"})
    if not done.get("success") or not done.get("file_url"):
        raise SystemExit(f"complete refused {path.name}: {done.get('message') or done.get('error') or status}")
    return done["file_url"]


def description() -> str:
    files = CONFIG["files"]
    return (
        f"<p><strong>{CONFIG['name']}</strong> is a one-time ${CONFIG['priceUsd']} kit for catalog teams: a "
        f"{CONFIG['datasetRows']}-row audit sheet, an importable n8n workflow that appends one row per store variant, "
        "a Notion tracker, an ROI calculator and a setup playbook.</p>\n"
        "<h3>What is inside the ZIP</h3>\n"
        "<ul>\n"
        f"<li><strong>SKU audit sheet, {CONFIG['datasetRows']} rows (16 columns):</strong> competitor price, our price, "
        f"landed cost, gross margin, price gap in dollars and percent, MAP price, below-MAP flag, stock state and "
        f"timestamp. <code>{files['dataset']}</code></li>\n"
        "<li><strong>n8n workflow, 5 working nodes:</strong> daily trigger, settings, Shopify catalog fetch, a Code node "
        "that builds one row per variant with the margin computed, and a Google Sheets append. Competitor prices stay "
        f"blank until you supply them. <code>{files['workflow']}</code></li>\n"
        f"<li><strong>Notion tracker:</strong> two databases, every property and the exact formula text for margin, gap "
        f"and below MAP, plus three saved views. <code>{files['notion']}</code></li>\n"
        f"<li><strong>ROI calculator:</strong> SKU review count, minutes per check and hourly rate in; hours saved, "
        f"monthly value, payback and first-year savings out, with each formula written in the last column. "
        f"<code>{files['calculator']}</code></li>\n"
        f"<li><strong>Setup playbook:</strong> the ten-minute set-up in order, how to read each column, the limits and "
        f"the guarantee. <code>{files['playbook']}</code></li>\n"
        "</ul>\n"
        "<h3>What it is not</h3>\n"
        "<ul>\n"
        "<li>It does not scrape competitor sites or monitor prices for you. You add rival prices by hand or connect a "
        "price feed you own.</li>\n"
        f"<li>{CONFIG['datasetNote']}</li>\n"
        "<li>It is not a hosted service. The workflow needs n8n, a Google Sheet and a Shopify admin API token with "
        "read_products.</li>\n"
        "</ul>\n"
        "<h3>How to start</h3>\n"
        "<ol>\n"
        "<li>Unzip the pack and open the calculator with your own review count and hourly rate.</li>\n"
        "<li>Import the workflow, set the store domain and the sheet, then run it once.</li>\n"
        "<li>Add rival prices, then open the below-MAP and margin views. The sheet flags the SKUs that need a decision.</li>\n"
        "</ol>\n"
        f"<p><strong>Price and delivery:</strong> ${CONFIG['priceUsd']} one time, instant ZIP download. Gumroad is the "
        "merchant of record and issues the VAT or sales-tax invoice at checkout.</p>\n"
        f"<p><strong>Guarantee:</strong> {CONFIG['guaranteeDays']} days. Write to {CONFIG['supportEmail']} with your "
        "Gumroad receipt and the full amount is refunded.</p>\n"
        f"<p><strong>License:</strong> {CONFIG['license']}</p>"
    )


def execute() -> dict:
    manifest = pack.build(OUT, CONFIG)
    zip_path = OUT / "files" / f"{CONFIG['slug']}.zip"
    url = upload(zip_path)
    body = [
        ("access_token", token()),
        ("description", description()),
        ("files[][url]", url),
        ("files[][name]", zip_path.name),
    ]
    status, done, _ = _request(f"{API}/products/{PRODUCT_ID}", form(body), "PUT", {"content-type": "application/x-www-form-urlencoded"})
    if not done.get("success"):
        raise SystemExit(f"Gumroad refused the update: {done.get('message') or status}")
    product = done.get("product") or {}
    return {
        "zip": str(zip_path),
        "zipBytes": manifest["zipBytes"],
        "zipSha256": manifest["zip"],
        "files": [f.get("name") for f in product.get("files") or []],
        "price": product.get("price"),
        "published": product.get("published"),
        "url": product.get("short_url"),
    }


def attach_cover() -> dict:
    status, done, _ = _request(
        f"{API}/products/{PRODUCT_ID}/covers",
        form([("access_token", token()), ("url", COVER_URL)]),
        "POST",
        {"content-type": "application/x-www-form-urlencoded"},
    )
    return {"ok": bool(done.get("success")), "message": done.get("message"), "status": status, "url": COVER_URL}


def read_back() -> dict:
    status, done, _ = _request(f"{API}/products/{PRODUCT_ID}?access_token={urllib.parse.quote(token())}")
    product = done.get("product")
    if not product:
        raise SystemExit(f"could not read the product back: HTTP {status} {done.get('message')}")
    described = product.get("description") or ""
    files = product.get("files") or []
    checks = {
        "name": product.get("name") == CONFIG["name"],
        "price": int(product.get("price") or 0) == int(CONFIG["priceUsd"]) * 100,
        "published": bool(product.get("published")),
        "one_file": len(files) == 1,
        "file_name": bool(files) and files[0].get("name") == f"{CONFIG['slug']}.zip",
        "file_size": bool(files) and int(files[0].get("size") or 0) > 20_000,
        "price_in_copy": f"${CONFIG['priceUsd']}" in described,
        "rows_in_copy": str(CONFIG["datasetRows"]) in described,
        "sample_caveat": "generated sample data" in described,
        "guarantee": f"{CONFIG['guaranteeDays']} days" in described,
        "support": CONFIG["supportEmail"] in described,
        "no_verified_claim": "verified in code" not in described,
        "no_monitoring_claim": "pre-wired" not in described,
    }
    return {"ok": all(checks.values()), "checks": checks, "url": product.get("short_url"), "files": files, "description_bytes": len(described)}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--cover", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    if args.build:
        print(json.dumps(pack.build(OUT, CONFIG), indent=2))
        return 0
    if args.execute:
        print(json.dumps(execute(), indent=2))
        return 0
    if args.cover:
        print(json.dumps(attach_cover(), indent=2))
        return 0
    if args.check:
        result = read_back()
        print(json.dumps(result, indent=2))
        return 0 if result["ok"] else 1
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
