#!/usr/bin/env python3
"""Deploy the Books NLWeb static site and Netlify functions.

Usage:
  python3 scripts/deploy_books_nlweb.py --dry-run
  python3 scripts/deploy_books_nlweb.py --apply
  python3 scripts/deploy_books_nlweb.py --dry-run --verify

The Netlify token is read from ~/.secrets/netlify-token.txt and is never printed.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NLWEB_DIR = ROOT / "books" / "nlweb"
SITE_NAME = "benthepythondev-books-nlweb"
SITE_URL = f"https://{SITE_NAME}.netlify.app"
TOKEN_PATH = Path.home() / ".secrets" / "netlify-token.txt"
API = "https://api.netlify.com/api/v1"
ROUTES = ("ask", "await", "mcp", "who", "sites", "health")
ZIP_DATE = (2026, 12, 15, 0, 0, 0)


def read_bytes(path: Path) -> bytes:
    if not path.is_file():
        raise FileNotFoundError(path)
    return path.read_bytes()


def build_static_files() -> dict[str, bytes]:
    data = json.loads((NLWEB_DIR / "data.json").read_text(encoding="utf-8"))
    files: dict[str, bytes] = {
        "/index.html": read_bytes(NLWEB_DIR / "index.html"),
        "/style.css": read_bytes(ROOT / "books" / "style.css"),
        "/attrib.js": read_bytes(ROOT / "books" / "attrib.js"),
        "/favicon.ico": read_bytes(ROOT / "favicon.ico"),
        "/llms.txt": read_bytes(NLWEB_DIR / "llms.txt"),
        "/agents.md": read_bytes(NLWEB_DIR / "agents.md"),
        "/openapi.json": read_bytes(NLWEB_DIR / "openapi.json"),
        "/robots.txt": read_bytes(NLWEB_DIR / "robots.txt"),
        "/sitemap.xml": read_bytes(NLWEB_DIR / "sitemap.xml"),
        "/.well-known/nlweb.json": read_bytes(NLWEB_DIR / ".well-known" / "nlweb.json"),
        "/catalog.json": read_bytes(ROOT / "books" / "catalog.json"),
    }
    redirects = []
    for route in ROUTES:
        redirects.append(f"/{route} /.netlify/functions/{route} 200!")
    files["/_redirects"] = ("\n".join(redirects) + "\n").encode("utf-8")
    for twin_file in sorted(data["twins"].keys()):
        files[f"/books/{twin_file}"] = read_bytes(ROOT / "books" / twin_file)
    return files


def build_function_zips() -> dict[str, bytes]:
    core = read_bytes(NLWEB_DIR / "core.cjs")
    data = read_bytes(NLWEB_DIR / "data.json")
    out: dict[str, bytes] = {}
    for route in ROUTES:
        entry = (
            "'use strict';\n"
            "const { createNetlifyHandler } = require('./core.cjs');\n"
            f"exports.handler = createNetlifyHandler('{route}');\n"
        ).encode("utf-8")
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for name, payload in ((f"{route}.js", entry), ("core.cjs", core), ("data.json", data)):
                info = zipfile.ZipInfo(name, date_time=ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, payload)
        out[route] = buf.getvalue()
    return out


def sha1(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def describe_plan(files: dict[str, bytes], zips: dict[str, bytes]) -> str:
    lines = [
        f"site: {SITE_NAME} ({SITE_URL})",
        f"static files: {len(files)} ({sum(len(v) for v in files.values())} bytes)",
        f"functions: {len(zips)} ({sum(len(v) for v in zips.values())} bytes)",
    ]
    for path in sorted(files):
        lines.append(f"  file {path} sha1={sha1(files[path])[:12]} bytes={len(files[path])}")
    for name in sorted(zips):
        lines.append(f"  function {name} sha256={sha256(zips[name])[:12]} bytes={len(zips[name])}")
    return "\n".join(lines)


def api_request(token: str, method: str, path: str, payload: bytes | None = None, content_type: str | None = None):
    headers = {"Authorization": f"Bearer {token}", "User-Agent": "BooksNLWebDeploy/1.0"}
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(f"{API}{path}", data=payload, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
        return resp.status, (json.loads(raw) if raw else None)


def find_or_create_site(token: str) -> dict:
    _, sites = api_request(token, "GET", "/sites?per_page=100")
    for site in sites or []:
        if site.get("name") == SITE_NAME:
            return site
    _, accounts = api_request(token, "GET", "/accounts")
    slug = None
    if isinstance(accounts, list) and accounts:
        slug = accounts[0].get("slug")
    if slug:
        _, created = api_request(
            token,
            "POST",
            f"/{urllib.parse.quote(slug)}/sites",
            json.dumps({"name": SITE_NAME}).encode("utf-8"),
            "application/json",
        )
    else:
        _, created = api_request(
            token,
            "POST",
            "/sites",
            json.dumps({"name": SITE_NAME}).encode("utf-8"),
            "application/json",
        )
    return created


def deploy(token: str, files: dict[str, bytes], zips: dict[str, bytes]) -> dict:
    site = find_or_create_site(token)
    site_id = site["id"]
    payload = {
        "files": {path: sha1(content) for path, content in files.items()},
        "functions": {name: sha256(content) for name, content in zips.items()},
    }
    _, created = api_request(
        token,
        "POST",
        f"/sites/{site_id}/deploys",
        json.dumps(payload).encode("utf-8"),
        "application/json",
    )
    deploy_id = created["id"]
    required = set(created.get("required") or [])
    required_functions = set(created.get("required_functions") or [])
    for path, content in files.items():
        if required and sha1(content) not in required:
            continue
        encoded = urllib.parse.quote(path.lstrip("/"), safe="/.-_~")
        api_request(token, "PUT", f"/deploys/{deploy_id}/files/{encoded}", content, "application/octet-stream")
    for name, content in zips.items():
        if required_functions and sha256(content) not in required_functions:
            continue
        api_request(token, "PUT", f"/deploys/{deploy_id}/functions/{name}?runtime=js", content, "application/octet-stream")
    state = None
    for _ in range(30):
        _, info = api_request(token, "GET", f"/sites/{site_id}/deploys/{deploy_id}")
        state = (info or {}).get("state")
        if state == "ready":
            break
        if state in ("error", "failed"):
            raise RuntimeError(f"Netlify deploy failed with state {state}")
        time.sleep(2)
    if state != "ready":
        raise RuntimeError(f"Netlify deploy did not become ready (last state: {state})")
    return {"siteId": site_id, "deployId": deploy_id, "url": SITE_URL, "state": state}


def verify_live(timeout: float = 30.0) -> None:
    headers = {"User-Agent": "BooksNLWebDeploy/1.0", "X-IE-Probe": "1"}
    def request(path: str, method: str = "GET", body: dict | None = None):
        data = None
        h = dict(headers)
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            h["Content-Type"] = "application/json"
        req = urllib.request.Request(f"{SITE_URL}{path}", data=data, method=method, headers=h)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    status, raw = request("/health")
    if status != 200 or json.loads(raw).get("status") != "healthy":
        raise RuntimeError(f"health check failed: {status} {raw[:200]!r}")
    status, raw = request("/ask", "POST", {"query": {"text": "printable maze book for kids under $10"}})
    answer = json.loads(raw)
    if status != 200 or answer.get("_meta", {}).get("response_type") != "answer" or not answer.get("results"):
        raise RuntimeError(f"ask check failed: {status} {raw[:300]!r}")
    status, raw = request("/mcp", "POST", {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    mcp = json.loads(raw)
    if status != 200 or not mcp.get("result", {}).get("tools"):
        raise RuntimeError(f"mcp check failed: {status} {raw[:300]!r}")
    for path in ("/", "/llms.txt", "/agents.md", "/openapi.json", "/style.css", "/attrib.js", "/favicon.ico", "/books/big-mazes-kids-4-8.md"):
        status, _ = request(path)
        if status != 200:
            raise RuntimeError(f"{path} returned {status}")
    print(f"LIVE OK {SITE_URL}/ (health, /ask, /mcp, docs and assets verified)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Build and hash the bundle without network calls.")
    parser.add_argument("--apply", action="store_true", help="Deploy to Netlify and wait until ready.")
    parser.add_argument("--verify", action="store_true", help="Read back the live endpoints after apply (or check the live site in dry-run).")
    parser.add_argument("--token-file", default=str(TOKEN_PATH))
    args = parser.parse_args(argv)
    if not args.dry_run and not args.apply:
        parser.error("choose --dry-run or --apply")

    files = build_static_files()
    zips = build_function_zips()
    print(describe_plan(files, zips))
    if args.dry_run:
        if args.verify:
            print(f"dry-run: skipping live verification of {SITE_URL}")
        return 0
    token = Path(args.token_file).read_text(encoding="utf-8").strip()
    if not token:
        raise RuntimeError("Netlify token file is empty")
    result = deploy(token, files, zips)
    print(f"DEPLOYED {result['url']} deploy={result['deployId']} state={result['state']}")
    if args.verify:
        verify_live()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
