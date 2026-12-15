#!/usr/bin/env python3
"""Deploy the Factory Bundles NLWeb + Schema.org MCP site to Netlify and verify it live.

Usage:
  python3 scripts/deploy_nlweb_netlify.py --dry-run
  python3 scripts/deploy_nlweb_netlify.py --apply
  python3 scripts/deploy_nlweb_netlify.py --verify-only

The Netlify token is read from NETLIFY_AUTH_TOKEN or ~/.secrets/netlify-token.txt and never printed.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NLWEB_DIR = ROOT / "nlweb"
SITE_DIR = NLWEB_DIR / "site"
FUNCTIONS_DIR = NLWEB_DIR / "functions"
SITE_NAME = "factory-bundles-nlweb"
ORIGIN = f"https://{SITE_NAME}.netlify.app"
ACCOUNT_SLUG = "benthepythondev0"
API = "https://api.netlify.com/api/v1"
TOKEN_FILE = Path.home() / ".secrets" / "netlify-token.txt"
USER_AGENT = "FactoryBundlesNLWebDeploy/1.0"

REQUIRED_SITE_FILES = [
    "index.html",
    "style.css",
    "app.js",
    "favicon.svg",
    "llms.txt",
    "agents.md",
    "robots.txt",
    "sitemap.xml",
    "_redirects",
    "catalog.json",
    ".well-known/mcp/server-card.json",
]
FUNCTION_FILES = {
    "ask": ["ask.mjs", "core.mjs", "catalog.mjs"],
    "mcp": ["mcp.mjs", "core.mjs", "catalog.mjs"],
}


def read_token() -> str:
    token = os.environ.get("NETLIFY_AUTH_TOKEN", "").strip()
    if token:
        return token
    if TOKEN_FILE.is_file():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    return ""


def validate_local() -> list[Path]:
    missing = [str(SITE_DIR / rel) for rel in REQUIRED_SITE_FILES if not (SITE_DIR / rel).is_file()]
    for name, files in FUNCTION_FILES.items():
        for filename in files:
            if not (FUNCTIONS_DIR / filename).is_file():
                missing.append(str(FUNCTIONS_DIR / filename))
    if missing:
        print("Missing local artifacts:", file=sys.stderr)
        for path in missing:
            print(f"  {path}", file=sys.stderr)
        sys.exit(1)
    return [SITE_DIR / rel for rel in REQUIRED_SITE_FILES]


def site_files_digest() -> dict:
    files = {}
    contents = {}
    for path in sorted(SITE_DIR.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(SITE_DIR).as_posix()
        data = path.read_bytes()
        files[f"/{rel}"] = hashlib.sha1(data).hexdigest()
        contents[rel] = data
    return {"digest": files, "contents": contents}


def function_zips() -> dict:
    zips = {}
    for name, filenames in FUNCTION_FILES.items():
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for filename in filenames:
                zf.write(FUNCTIONS_DIR / filename, arcname=filename)
        data = buf.getvalue()
        zips[name] = {"zip": data, "sha256": hashlib.sha256(data).hexdigest()}
    return zips


def api_request(method: str, path: str, token: str, *, body: bytes | None = None, content_type: str | None = None) -> tuple[int, bytes]:
    url = API + path
    headers = {"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT}
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def get_site_id(token: str) -> str | None:
    status, body = api_request("GET", "/sites?per_page=100", token)
    if status == 200:
        for site in json.loads(body):
            if site.get("name") == SITE_NAME or site.get("custom_domain") == SITE_NAME:
                return site.get("id")
    status, body = api_request("GET", f"/sites/{SITE_NAME}", token)
    if status == 200:
        return json.loads(body).get("id")
    if status == 404:
        return None
    raise RuntimeError(f"Netlify site lookup failed: HTTP {status}: {body[:300]!r}")


def deploy(token: str) -> dict:
    site_id = get_site_id(token)
    if not site_id:
        payload = json.dumps({"name": SITE_NAME}).encode()
        status, body = api_request("POST", f"/{ACCOUNT_SLUG}/sites", token, body=payload, content_type="application/json")
        if status not in (200, 201):
            status, body = api_request("POST", "/sites", token, body=payload, content_type="application/json")
        if status not in (200, 201):
            existing = get_site_id(token)
            if existing:
                site_id = existing
                print(f"Using existing Netlify site {SITE_NAME} ({site_id})")
                return _deploy_to_site(token, site_id)
            raise RuntimeError(f"Could not create Netlify site {SITE_NAME}: HTTP {status}: {body[:300]!r}")
        site_id = json.loads(body)["id"]
        print(f"Created Netlify site {SITE_NAME} ({site_id})")
    else:
        print(f"Using existing Netlify site {SITE_NAME} ({site_id})")

    return _deploy_to_site(token, site_id)


def _deploy_to_site(token: str, site_id: str) -> dict:
    files = site_files_digest()
    funcs = function_zips()
    manifest = {
        "files": files["digest"],
        "functions": {name: meta["sha256"] for name, meta in funcs.items()},
    }
    status, body = api_request(
        "POST", f"/sites/{site_id}/deploys", token,
        body=json.dumps(manifest).encode(), content_type="application/json",
    )
    if status not in (200, 201):
        raise RuntimeError(f"Netlify deploy creation failed: HTTP {status}: {body[:400]!r}")
    deploy_info = json.loads(body)
    deploy_id = deploy_info["id"]
    required = deploy_info.get("required") or []
    required_functions = deploy_info.get("required_functions") or []

    by_hash = {}
    for rel, digest in files["digest"].items():
        by_hash.setdefault(digest, []).append(rel)
    uploaded_hashes = set()
    for digest in required:
        if digest in uploaded_hashes:
            continue
        uploaded_hashes.add(digest)
        rels = by_hash.get(digest) or []
        if not rels:
            raise RuntimeError(f"Netlify requested unknown file digest {digest}")
        rel = rels[0].lstrip("/")
        status, body = api_request(
            "PUT", f"/deploys/{deploy_id}/files/{urllib.parse.quote(rel, safe='/')}", token,
            body=files["contents"][rel], content_type="application/octet-stream",
        )
        if status not in (200, 201, 202, 204):
            raise RuntimeError(f"File upload failed for {rel}: HTTP {status}: {body[:300]!r}")

    for name, meta in funcs.items():
        if meta["sha256"] not in required_functions:
            continue
        status, body = api_request(
            "PUT", f"/deploys/{deploy_id}/functions/{name}?runtime=js", token,
            body=meta["zip"], content_type="application/octet-stream",
        )
        if status not in (200, 201, 202, 204):
            raise RuntimeError(f"Function upload failed for {name}: HTTP {status}: {body[:300]!r}")

    deadline = time.time() + 90
    state = deploy_info.get("state")
    while time.time() < deadline:
        status, body = api_request("GET", f"/sites/{site_id}/deploys/{deploy_id}", token)
        if status == 200:
            info = json.loads(body)
            state = info.get("state")
            if state == "ready":
                return {"id": deploy_id, "site_id": site_id, "state": state, "url": ORIGIN}
            if state in ("error", "failed"):
                raise RuntimeError(f"Netlify deploy {deploy_id} failed: {json.dumps(info)[:400]}")
        time.sleep(2)
    raise RuntimeError(f"Netlify deploy {deploy_id} did not reach ready state in time (last state: {state})")


def http_json(url: str, *, method: str = "GET", payload: dict | None = None) -> tuple[int, dict | None, str]:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url, data=data, method=method,
        headers={
            "User-Agent": "FactoryBundlesVerify/1.0",
            "X-IE-Probe": "1",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            text = resp.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                parsed = None
            return resp.status, parsed, text
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            parsed = None
        return exc.code, parsed, text


def verify_live() -> None:
    failures: list[str] = []

    def check(ok: bool, label: str, detail: str = "") -> None:
        if ok:
            print(f"OK   {label}")
        else:
            failures.append(f"{label}: {detail}")
            print(f"FAIL {label}: {detail}", file=sys.stderr)

    status, _, text = http_json(f"{ORIGIN}/")
    check(status == 200, "GET /", f"HTTP {status}")
    check("Factory Bundles NLWeb API" in text, "landing page title", "missing title")
    check("GTM-PQG7BMFT" in text, "landing page GTM", "missing GTM container")
    check('"@type": "WebAPI"' in text, "landing page WebAPI JSON-LD", "missing WebAPI JSON-LD")
    check('"@type": "FAQPage"' in text, "landing page FAQPage JSON-LD", "missing FAQPage JSON-LD")

    status, _, text = http_json(f"{ORIGIN}/llms.txt")
    check(status == 200 and "POST https://factory-bundles-nlweb.netlify.app/ask" in text, "GET /llms.txt", f"HTTP {status}")

    status, parsed, _ = http_json(f"{ORIGIN}/catalog.json")
    check(status == 200 and (parsed or {}).get("count") == 13, "GET /catalog.json", f"HTTP {status}")

    status, parsed, _ = http_json(f"{ORIGIN}/.well-known/mcp/server-card.json")
    check(status == 200 and (parsed or {}).get("transport", {}).get("endpoint") == f"{ORIGIN}/mcp", "MCP server card", f"HTTP {status}")

    status, _, _ = http_json(f"{ORIGIN}/ask")
    check(status == 405, "GET /ask is 405", f"HTTP {status}")
    status, _, _ = http_json(f"{ORIGIN}/mcp")
    check(status == 405, "GET /mcp is 405", f"HTTP {status}")

    status, parsed, _ = http_json(
        f"{ORIGIN}/ask", method="POST",
        payload={"query": {"text": "freight broker carrier onboarding under $100"}, "prefer": {"mode": "list, summarize"}},
    )
    results = (parsed or {}).get("results") or []
    items = [r for r in results if isinstance(r, dict) and r.get("@type") == "SoftwareApplication"]
    check(status == 200 and (parsed or {}).get("_meta", {}).get("response_type") == "answer", "POST /ask answer", f"HTTP {status}")
    check(bool(items) and items[0].get("identifier") == "fmcsa-freight-broker-intake-pack", "POST /ask freight match", f"items={len(items)}")
    checkout = items[0].get("offers", {}).get("url", "") if items else ""
    check("benthepythondev.gumroad.com" in checkout and "utm_source=nlweb" in checkout, "POST /ask attributed checkout", checkout)

    status, parsed, _ = http_json(
        f"{ORIGIN}/mcp", method="POST",
        payload={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
    )
    check(status == 200 and (parsed or {}).get("result", {}).get("serverInfo", {}).get("name") == "factory-bundles-schema-mcp", "POST /mcp initialize", f"HTTP {status}")

    status, parsed, _ = http_json(f"{ORIGIN}/mcp", method="POST", payload={"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    names = [t.get("name") for t in ((parsed or {}).get("result", {}).get("tools") or [])]
    check(status == 200 and names == ["search_packs", "get_pack", "list_packs", "recommend_pack"], "POST /mcp tools/list", str(names))

    status, parsed, _ = http_json(
        f"{ORIGIN}/mcp", method="POST",
        payload={"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "search_packs", "arguments": {"query": "construction bid tracking", "limit": 3}}},
    )
    structured = (parsed or {}).get("result", {}).get("structuredContent", {})
    check(status == 200 and structured.get("@type") == "ItemList" and structured.get("numberOfItems", 0) >= 1, "POST /mcp search_packs", f"HTTP {status}")

    if failures:
        print("\nLive verification failed:", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
        sys.exit(1)
    print(f"Verified live: {ORIGIN}/ (landing, /ask, /mcp, catalog, llms.txt, server card)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Validate local artifacts and print the deploy plan without network writes")
    parser.add_argument("--apply", action="store_true", help="Create/update the Netlify site, deploy, and verify live")
    parser.add_argument("--verify-only", action="store_true", help="Only verify the live endpoints")
    args = parser.parse_args()
    if args.verify_only:
        verify_live()
        return
    if not args.dry_run and not args.apply:
        parser.error("Pass --dry-run, --apply, or --verify-only")

    files = validate_local()
    files_digest = site_files_digest()
    funcs = function_zips()
    if args.dry_run:
        token_ready = bool(read_token())
        print(f"[DRY-RUN] Validated {len(REQUIRED_SITE_FILES)} site files under {SITE_DIR.relative_to(ROOT)}")
        print(f"[DRY-RUN] Static file digests: {len(files_digest['digest'])}")
        for name, meta in funcs.items():
            print(f"[DRY-RUN] Function {name}: zip {len(meta['zip'])} bytes, sha256 {meta['sha256'][:16]}...")
        print(f"[DRY-RUN] Netlify token available: {token_ready}")
        print(f"[DRY-RUN] Target site: {SITE_NAME} ({ORIGIN})")
        print("[DRY-RUN] Would deploy with Netlify file-digest API and function uploads, then verify /ask and /mcp live.")
        return

    token = read_token()
    if not token:
        print("Netlify token missing: set NETLIFY_AUTH_TOKEN or create ~/.secrets/netlify-token.txt", file=sys.stderr)
        sys.exit(1)
    info = deploy(token)
    print(f"Deployed {info['id']} state={info['state']} url={info['url']}")
    verify_live()


if __name__ == "__main__":
    main()
