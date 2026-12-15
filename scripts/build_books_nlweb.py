#!/usr/bin/env python3
"""Build the NLWeb index snapshot for Ben's books catalog.

Reads books/catalog.json and the Markdown twins, then writes
books/nlweb/data.json. The NLWeb server and MCP server serve this
deterministic snapshot without any network call or API key.

Usage:
  python3 scripts/build_books_nlweb.py --dry-run
  python3 scripts/build_books_nlweb.py --check
  python3 scripts/build_books_nlweb.py
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOKS_DIR = ROOT / "books"
NLWEB_DIR = BOOKS_DIR / "nlweb"
DATA_PATH = NLWEB_DIR / "data.json"

STORE_ORIGIN = "https://benthepythondev.gumroad.com/"
LIVE_ORIGIN = "https://benthepythondev-books-nlweb.netlify.app"
CATALOG_URL = f"{LIVE_ORIGIN}/catalog.json"
SOURCE_REPO = "https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/books/nlweb"
ATTRIBUTION_QUERY = "utm_source=nlweb&utm_medium=agent_discovery&utm_campaign=books"
SCHEMA_TYPES = {
    "activity-books": "Book",
    "spreadsheets": "CreativeWork",
    "organizers": "Book",
    "developer-kits": "SoftwareSourceCode",
}
EXPECTED_PRODUCTS = 15


def load_catalog() -> dict:
    return json.loads((BOOKS_DIR / "catalog.json").read_text(encoding="utf-8"))


def twin_filename(product: dict) -> str:
    return product["markdownUrl"].rsplit("/", 1)[-1]


def build_data() -> dict:
    catalog = load_catalog()
    if catalog.get("storeUrl") != STORE_ORIGIN:
        raise ValueError(f"unexpected storeUrl: {catalog.get('storeUrl')}")
    products = catalog.get("products") or []
    if len(products) != EXPECTED_PRODUCTS:
        raise ValueError(f"expected {EXPECTED_PRODUCTS} products, found {len(products)}")

    twins: dict[str, dict] = {}
    out_products: list[dict] = []
    for item in products:
        twin_file = twin_filename(item)
        twin_path = BOOKS_DIR / twin_file
        if not twin_path.is_file():
            raise FileNotFoundError(f"missing Markdown twin {twin_path}")
        twins[twin_file] = {
            "markdownUrl": f"{LIVE_ORIGIN}/books/{twin_file}",
            "sourceUrl": item["markdownUrl"],
            "text": twin_path.read_text(encoding="utf-8"),
        }
        schema_type = SCHEMA_TYPES.get(item["category"])
        if not schema_type:
            raise ValueError(f"unknown category {item['category']} for {item['id']}")
        out_products.append(
            {
                "id": item["id"],
                "slug": item["slug"],
                "title": item["title"],
                "category": item["category"],
                "schemaType": schema_type,
                "audience": item.get("audience") or [],
                "priceUsd": item["priceUsd"],
                "formats": item.get("formats") or [],
                "summary": item["summary"],
                "gumroadUrl": item["gumroadUrl"],
                "tags": item.get("tags") or [],
                "markdownUrl": item["markdownUrl"],
                "twinFile": twin_file,
            }
        )

    return {
        "meta": {
            "schemaVersion": "1.0",
            "nlwebVersion": "0.55",
            "siteId": "books",
            "siteName": "Ben's Printable Books & Digital Suites",
            "storeOrigin": STORE_ORIGIN,
            "liveOrigin": LIVE_ORIGIN,
            "catalogUrl": CATALOG_URL,
            "sourceRepo": SOURCE_REPO,
            "attributionQuery": ATTRIBUTION_QUERY,
            "verifiedDate": catalog.get("updatedAt") or "2026-12-15",
            "productCount": len(out_products),
        },
        "categories": catalog.get("categories") or [],
        "products": out_products,
        "twins": twins,
    }


def render_json(payload: dict) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Exit non-zero if data.json differs from disk.")
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without writing.")
    args = parser.parse_args(argv)

    payload = build_data()
    rendered = render_json(payload)
    if args.check:
        if not DATA_PATH.is_file():
            print(f"missing {DATA_PATH}", file=sys.stderr)
            return 1
        if DATA_PATH.read_text(encoding="utf-8") != rendered:
            print(f"{DATA_PATH} is out of date; run scripts/build_books_nlweb.py", file=sys.stderr)
            return 1
        print(f"OK {DATA_PATH} matches {len(payload['products'])} products, {len(payload['twins'])} twins")
        return 0
    if args.dry_run:
        print(
            f"[dry-run] books NLWeb data: {len(payload['products'])} products, "
            f"{len(payload['twins'])} Markdown twins, {len(rendered.encode('utf-8'))} bytes"
        )
        print(f"[dry-run] live origin: {LIVE_ORIGIN}")
        print(f"[dry-run] attribution: {ATTRIBUTION_QUERY}")
        return 0

    NLWEB_DIR.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(rendered, encoding="utf-8")
    print(f"wrote {DATA_PATH} ({len(payload['products'])} products)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
