#!/usr/bin/env python3
"""Audit https://getfeedrail.com/store/packs/remote-jobs-mcp-pack and request indexing.

Dry-run by default: checks the live target URL (noindex, canonical, robots.txt, sitemaps,
internal links, server-rendered text, IndexNow key availability) and local linking pages
on benthepythondev00.github.io without mutating external services.

With --execute (post-merge, after GitHub Pages deploys):
  1. Verifies live target URL passes all 7 indexability checks via site_index_check.
  2. Verifies the 3 linking pages on benthepythondev00.github.io carry the live link.
  3. Sends an IndexNow POST for the 3 updated benthepythondev00.github.io linking pages.
  4. Probes https://getfeedrail.com/<key>.txt and pings IndexNow for the target URL only if served.
  5. Resubmits https://getfeedrail.com/store/sitemap.xml and https://getfeedrail.com/sitemap.xml
     in Google Search Console (sc-domain:getfeedrail.com) and reads back sitemap + URL inspection.

Usage:
  python3 scripts/request_indexing_remote_jobs_mcp.py
  python3 scripts/request_indexing_remote_jobs_mcp.py --execute
"""
from __future__ import annotations

import argparse
import base64
import json
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import site_index_check as sic  # noqa: E402

TARGET_URL = "https://getfeedrail.com/store/packs/remote-jobs-mcp-pack"
GSC_PROPERTY = "sc-domain:getfeedrail.com"
GSC_SITEMAPS = [
    "https://getfeedrail.com/store/sitemap.xml",
    "https://getfeedrail.com/sitemap.xml",
]
OWNED_HOST = "benthepythondev00.github.io"
OWNED_BASE = f"https://{OWNED_HOST}/"
INDEXNOW_KEY = "a3ab643955c6b2e0a81a1b27035a56ae"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
GSC_SA_PATH = Path("/home/paseo/.secrets/google-search-sa.json")

LINKING_FILES = [
    "remote-jobs-aggregator-api-worldwide-eligibility-proof.html",
    "how-to-get-remote-job-listings-from-six-job-boards.html",
    "how-to-get-remote-job-listings-from-remotive.html",
]


def _gsc_token() -> str:
    sa = json.loads(GSC_SA_PATH.read_text(encoding="utf-8"))
    b64u = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()
    now = int(time.time())
    hdr = b64u(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    clm = b64u(json.dumps({
        "iss": sa["client_email"],
        "scope": "https://www.googleapis.com/auth/webmasters",
        "aud": sa["token_uri"],
        "iat": now,
        "exp": now + 3600,
    }).encode())
    signing_input = f"{hdr}.{clm}".encode()
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=True) as kf:
        kf.write(sa["private_key"])
        kf.flush()
        sig = subprocess.check_output(["openssl", "dgst", "-sha256", "-sign", kf.name], input=signing_input)
    req = urllib.request.Request(
        sa["token_uri"],
        data=urllib.parse.urlencode({
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": f"{hdr}.{clm}.{b64u(sig)}",
        }).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())["access_token"]


def _gsc_req(method: str, url: str, token: str, body: dict | None = None) -> tuple[int, dict]:
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode("utf-8", errors="ignore")
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", errors="ignore")[:300]}


def _check_local_links() -> dict[str, bool]:
    out = {}
    for rel in LINKING_FILES:
        p = ROOT / rel
        out[rel] = p.is_file() and TARGET_URL in p.read_text(encoding="utf-8")
    return out


def _post_indexnow(host: str, urls: list[str]) -> dict:
    key_url = f"https://{host}/{INDEXNOW_KEY}.txt"
    payload = {"host": host, "key": INDEXNOW_KEY, "keyLocation": key_url, "urlList": urls}
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return {"submitted": True, "status": r.status, "host": host, "url_count": len(urls)}
    except urllib.error.HTTPError as e:
        return {"submitted": False, "status": e.code, "host": host, "error": e.read().decode("utf-8", errors="ignore")[:300]}


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit and request indexing for remote-jobs-mcp-pack.")
    parser.add_argument("--execute", action="store_true", help="Send IndexNow pings and GSC sitemap resubmissions")
    args = parser.parse_args()

    target_audit = sic.check(TARGET_URL, key=INDEXNOW_KEY)
    local_links = _check_local_links()
    linking_urls = [f"{OWNED_BASE}{rel}" for rel in LINKING_FILES]

    report: dict = {
        "mode": "execute" if args.execute else "dry-run",
        "target_audit": target_audit,
        "local_linking_pages": local_links,
    }

    if not args.execute:
        report["planned_actions"] = {
            "indexnow_owned_linking_pages": {
                "endpoint": INDEXNOW_ENDPOINT,
                "host": OWNED_HOST,
                "urls": linking_urls,
            },
            "indexnow_target_host": (
                "will submit" if (target_audit.get("indexnow_key") or {}).get("served") else "skipped: host does not serve IndexNow key"
            ),
            "gsc_sitemaps_put": GSC_SITEMAPS,
            "gsc_inspect": TARGET_URL,
        }
        print(json.dumps(report, indent=2))
        return 0 if target_audit["audit_passed"] and all(local_links.values()) else 1

    # Verify live linking pages on benthepythondev00.github.io contain TARGET_URL
    live_links = {}
    for u in linking_urls:
        st, hdrs, body = sic.http_get(u)
        live_links[u] = {"status": st, "has_target_link": st == 200 and TARGET_URL in sic._text(body, hdrs)}
    report["live_linking_pages"] = live_links

    report["indexnow_owned"] = _post_indexnow(OWNED_HOST, linking_urls)
    report["indexnow_target"] = sic.indexnow(TARGET_URL, INDEXNOW_KEY, sic.http_get)

    tok = _gsc_token()
    enc_prop = urllib.parse.quote(GSC_PROPERTY, safe="")
    gsc_sitemaps = {}
    for sm in GSC_SITEMAPS:
        enc_sm = urllib.parse.quote(sm, safe="")
        put_st, put_body = _gsc_req("PUT", f"https://www.googleapis.com/webmasters/v3/sites/{enc_prop}/sitemaps/{enc_sm}", tok)
        get_st, get_body = _gsc_req("GET", f"https://www.googleapis.com/webmasters/v3/sites/{enc_prop}/sitemaps/{enc_sm}", tok)
        gsc_sitemaps[sm] = {"put_status": put_st, "readback_status": get_st, "readback": get_body}
    insp_st, insp_body = _gsc_req(
        "POST",
        "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
        tok,
        {"inspectionUrl": TARGET_URL, "siteUrl": GSC_PROPERTY},
    )
    report["gsc"] = {
        "property": GSC_PROPERTY,
        "sitemaps": gsc_sitemaps,
        "url_inspect_status": insp_st,
        "index_status": (insp_body.get("inspectionResult") or {}).get("indexStatusResult"),
    }

    print(json.dumps(report, indent=2))
    ok = (
        target_audit["audit_passed"]
        and all(v["has_target_link"] for v in live_links.values())
        and report["indexnow_owned"].get("submitted", False)
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
