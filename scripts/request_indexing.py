#!/usr/bin/env python3
"""Audit indexing readiness for a page on benthepythondev00.github.io and request indexing.

Dry-run by default: checks local HTML (noindex, canonical, robots.txt, sitemap.xml, internal links,
IndexNow key file) and prints the exact IndexNow, Google Search Console sitemap, and Bing Webmaster
requests without mutating external services.

With --apply (after GitHub Pages deploy):
  1. Verifies live HTTP 200 on the target URL, robots.txt, sitemap.xml, IndexNow key, BingSiteAuth.xml.
  2. Pings IndexNow (api.indexnow.org/indexnow) with the target URL + updated internal-linking URLs.
  3. Resubmits sitemap.xml in Google Search Console (via service account) and reads back sitemap + URL inspection.
  4. Registers/verifies root property in Bing Webmaster Tools (if not yet registered), submits sitemap + target URL,
     and reads back URL info.

Usage:
  python3 scripts/request_indexing.py --dry-run
  python3 scripts/request_indexing.py --apply
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = "benthepythondev00.github.io"
BASE = f"https://{HOST}/"
TARGET_REL = "how-to-get-craigslist-real-estate-listings-data.html"
TARGET_URL = f"{BASE}{TARGET_REL}"
INDEXNOW_KEY = "a3ab643955c6b2e0a81a1b27035a56ae"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
SECRETS_DIR = Path("/home/paseo/.secrets")

LINKING_URLS = [
    BASE,
    f"{BASE}feeds/",
    f"{BASE}custom.html",
    f"{BASE}sf-rental-price-drops.html",
    f"{BASE}how-to-get-zumper-rental-listing-data.html",
    f"{BASE}how-to-get-padmapper-rental-listing-data.html",
    f"{BASE}how-to-get-redfin-rental-listing-data.html",
    f"{BASE}zillow-detail-scraper-property-details-api-guide.html",
    f"{BASE}inmuebles24-scraper-mexico-real-estate-api-guide.html",
]


def audit_local(target_rel: str = TARGET_REL) -> dict:
    target_path = ROOT / target_rel
    if not target_path.is_file():
        raise FileNotFoundError(f"Missing target file: {target_path}")
    html = target_path.read_text(encoding="utf-8")
    target_url = f"{BASE}{target_rel}"

    robots_meta = re.findall(r'<meta\s+name=["\']robots["\']\s+content=["\']([^"\']+)["\']', html, re.I)
    has_noindex = any("noindex" in m.lower() for m in robots_meta)

    canonical_matches = re.findall(r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)["\']', html, re.I)
    canonical_ok = canonical_matches == [target_url]

    robots_txt = (ROOT / "robots.txt").read_text(encoding="utf-8")
    robots_has_sitemap = f"Sitemap: {BASE}sitemap.xml" in robots_txt
    robots_blocks_target = bool(re.search(rf"Disallow:\s*/{re.escape(target_rel)}", robots_txt, re.I))

    sm_root = ET.fromstring((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sitemap_entry = None
    for url_el in sm_root.findall("sm:url", ns):
        loc_el = url_el.find("sm:loc", ns)
        if loc_el is not None and loc_el.text == target_url:
            lastmod_el = url_el.find("sm:lastmod", ns)
            sitemap_entry = {
                "loc": loc_el.text,
                "lastmod": lastmod_el.text if lastmod_el is not None else None,
            }
            break

    key_file = ROOT / f"{INDEXNOW_KEY}.txt"
    indexnow_key_ok = key_file.is_file() and key_file.read_text(encoding="utf-8").strip() == INDEXNOW_KEY
    bing_auth_ok = (ROOT / "BingSiteAuth.xml").is_file()

    # Count static HTML internal links pointing to target_rel
    link_re = re.compile(rf"""<a\b[^>]*\bhref\s*=\s*["'](?:\./|\.\./|/|{re.escape(BASE)})?{re.escape(target_rel)}["']""", re.I)
    internal_linkers = []
    for p in sorted(ROOT.rglob("*.html")):
        if ".git" in p.parts or "node_modules" in p.parts or p == target_path:
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith("previews/"):
            continue
        if link_re.search(p.read_text(encoding="utf-8", errors="ignore")):
            internal_linkers.append(rel)

    llms_has_target = target_url in (ROOT / "llms.txt").read_text(encoding="utf-8")

    return {
        "target_url": target_url,
        "robots_meta": robots_meta,
        "has_noindex": has_noindex,
        "canonical_matches": canonical_matches,
        "canonical_ok": canonical_ok,
        "robots_has_sitemap": robots_has_sitemap,
        "robots_blocks_target": robots_blocks_target,
        "sitemap_entry": sitemap_entry,
        "indexnow_key_ok": indexnow_key_ok,
        "bing_auth_ok": bing_auth_ok,
        "internal_linker_count": len(internal_linkers),
        "internal_linkers": internal_linkers,
        "llms_has_target": llms_has_target,
    }


def _http_status(url: str) -> tuple[int, dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "benthepythondev-indexing-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}


def _gsc_token() -> str:
    sa = json.loads((SECRETS_DIR / "google-search-sa.json").read_text(encoding="utf-8"))
    b64u = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
    now = int(time.time())
    header = b64u(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    claims = b64u(json.dumps({
        "iss": sa["client_email"],
        "scope": "https://www.googleapis.com/auth/webmasters",
        "aud": sa["token_uri"],
        "iat": now,
        "exp": now + 3600,
    }).encode())
    signing_input = f"{header}.{claims}".encode()
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=True) as kf:
        kf.write(sa["private_key"])
        kf.flush()
        sig = subprocess.check_output(["openssl", "dgst", "-sha256", "-sign", kf.name], input=signing_input)
    assertion = f"{header}.{claims}.{b64u(sig)}"
    req = urllib.request.Request(
        sa["token_uri"],
        data=urllib.parse.urlencode({
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": assertion,
        }).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())["access_token"]


def _gsc_req(method: str, url: str, token: str, body: dict | None = None) -> tuple[int, dict]:
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode(errors="ignore")[:300]}


def _bing_req(method: str, api_method: str, api_key: str, params: dict | None = None, body: dict | None = None) -> tuple[int, dict]:
    q = {"apikey": api_key}
    if params:
        q.update(params)
    url = f"https://ssl.bing.com/webmaster/api.svc/json/{api_method}?{urllib.parse.urlencode(q)}"
    headers = {"Content-Type": "application/json; charset=utf-8"} if body is not None else {}
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode(errors="ignore")[:300]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="Audit locally and print planned requests without sending")
    ap.add_argument("--apply", action="store_true", help="Verify live pages and send IndexNow + GSC sitemap + Bing Webmaster requests")
    args = ap.parse_args()
    if args.dry_run and args.apply:
        raise SystemExit("Pass either --dry-run or --apply, not both")
    apply_mode = bool(args.apply)

    audit = audit_local()
    urls_to_ping = [TARGET_URL] + LINKING_URLS
    indexnow_payload = {
        "host": HOST,
        "key": INDEXNOW_KEY,
        "keyLocation": f"{BASE}{INDEXNOW_KEY}.txt",
        "urlList": urls_to_ping,
    }
    report: dict = {"mode": "apply" if apply_mode else "dry-run", "local_audit": audit}

    ok_local = (
        not audit["has_noindex"]
        and audit["canonical_ok"]
        and audit["robots_has_sitemap"]
        and not audit["robots_blocks_target"]
        and audit["sitemap_entry"] is not None
        and audit["indexnow_key_ok"]
        and audit["internal_linker_count"] >= 8
    )
    report["local_audit_pass"] = ok_local

    if not apply_mode:
        report["planned_actions"] = {
            "indexnow_post": {"endpoint": INDEXNOW_ENDPOINT, "url_count": len(urls_to_ping), "urls": urls_to_ping},
            "gsc_sitemap_put": f"https://www.googleapis.com/webmasters/v3/sites/{urllib.parse.quote(BASE, safe='')}/sitemaps/{urllib.parse.quote(BASE + 'sitemap.xml', safe='')}",
            "gsc_inspect_post": TARGET_URL,
            "bing_webmaster": ["AddSite(root)", "SubmitFeed(sitemap.xml)", "SubmitUrl(target)"],
        }
        print(json.dumps(report, indent=2))
        return 0 if ok_local else 1

    # Live HTTP verification
    live_checks = {}
    for check_url in [TARGET_URL, f"{BASE}robots.txt", f"{BASE}sitemap.xml", f"{BASE}{INDEXNOW_KEY}.txt", f"{BASE}BingSiteAuth.xml"]:
        code, hdrs = _http_status(check_url)
        live_checks[check_url] = {
            "status": code,
            "x_robots_tag": hdrs.get("x-robots-tag"),
            "last_modified": hdrs.get("last-modified"),
        }
    report["live_checks"] = live_checks

    # 1. IndexNow ping
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(indexnow_payload).encode(),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            report["indexnow"] = {"status": r.status, "body": r.read().decode()[:200], "urls_sent": len(urls_to_ping)}
    except urllib.error.HTTPError as e:
        report["indexnow"] = {"status": e.code, "error": e.read().decode(errors="ignore")[:300]}

    # 2. GSC sitemap resubmit + read back
    tok = _gsc_token()
    enc_site = urllib.parse.quote(BASE, safe="")
    enc_sm = urllib.parse.quote(f"{BASE}sitemap.xml", safe="")
    put_code, put_body = _gsc_req("PUT", f"https://www.googleapis.com/webmasters/v3/sites/{enc_site}/sitemaps/{enc_sm}", tok)
    sm_code, sm_body = _gsc_req("GET", f"https://www.googleapis.com/webmasters/v3/sites/{enc_site}/sitemaps/{enc_sm}", tok)
    insp_code, insp_body = _gsc_req(
        "POST",
        "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
        tok,
        {"inspectionUrl": TARGET_URL, "siteUrl": BASE},
    )
    report["gsc"] = {
        "sitemap_put_status": put_code,
        "sitemap_put_body": put_body,
        "sitemap_readback_status": sm_code,
        "sitemap_readback": sm_body,
        "url_inspect_status": insp_code,
        "url_inspect_index_status": (insp_body.get("inspectionResult") or {}).get("indexStatusResult"),
    }

    # 3. Bing Webmaster API (AddSite if needed, SubmitFeed, SubmitUrl, read back)
    bing_key_file = SECRETS_DIR / "bing-webmaster-key.txt"
    if bing_key_file.is_file():
        bkey = bing_key_file.read_text(encoding="utf-8").strip()
        sites_code, sites_body = _bing_req("GET", "GetUserSites", bkey)
        have_urls = {s.get("Url") for s in (sites_body.get("d") or []) if isinstance(s, dict)}
        bing_out: dict = {"had_root_site": BASE in have_urls}
        if BASE not in have_urls:
            add_code, add_body = _bing_req("POST", "AddSite", bkey, body={"siteUrl": BASE})
            bing_out["add_site"] = {"status": add_code, "body": add_body}
            ver_code, ver_body = _bing_req("POST", "VerifySite", bkey, body={"siteUrl": BASE})
            bing_out["verify_site"] = {"status": ver_code, "body": ver_body}
        feed_code, feed_body = _bing_req("POST", "SubmitFeed", bkey, body={"siteUrl": BASE, "feedUrl": f"{BASE}sitemap.xml"})
        bing_out["submit_feed"] = {"status": feed_code, "body": feed_body}
        sub_code, sub_body = _bing_req("POST", "SubmitUrl", bkey, body={"siteUrl": BASE, "url": TARGET_URL})
        bing_out["submit_url"] = {"status": sub_code, "body": sub_body}
        info_code, info_body = _bing_req("GET", "GetUrlInfo", bkey, params={"siteUrl": BASE, "url": TARGET_URL})
        bing_out["url_info_readback"] = {"status": info_code, "body": info_body}
        report["bing_webmaster"] = bing_out

    print(json.dumps(report, indent=2))
    return 0 if ok_local and report["indexnow"].get("status") in (200, 202) and put_code in (200, 204) else 1


if __name__ == "__main__":
    sys.exit(main())
