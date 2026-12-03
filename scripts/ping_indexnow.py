#!/usr/bin/env python3
"""Audit a site URL for indexability and submit IndexNow + GSC sitemap ping.

Default mode is --dry-run (reads local files + live headers only, sends nothing).
Pass --execute to send the IndexNow POST and resubmit sitemap.xml in Google Search Console.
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
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HOST = "benthepythondev00.github.io"
SITE_URL = f"https://{HOST}/"
SITEMAP_URL = f"{SITE_URL}sitemap.xml"
INDEXNOW_KEY = "a3ab643955c6b2e0a81a1b27035a56ae"
INDEXNOW_KEY_LOCATION = f"{SITE_URL}{INDEXNOW_KEY}.txt"
GSC_SA_PATH = Path("/home/paseo/.secrets/google-search-sa.json")
REPO_ROOT = Path(__file__).resolve().parent.parent


def audit_url(path_rel: str) -> dict:
    url = urllib.parse.urljoin(SITE_URL, path_rel.lstrip("/"))
    html_file = REPO_ROOT / path_rel.lstrip("/")
    if not html_file.is_file():
        raise FileNotFoundError(f"Missing local file: {html_file}")
    html = html_file.read_text(encoding="utf-8")

    # Meta robots & canonical
    robots_meta = re.findall(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\']([^"\']+)["\']', html, re.I)
    canonical = re.findall(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', html, re.I)
    has_noindex = any("noindex" in r.lower() for r in robots_meta)

    # robots.txt check
    robots_txt = (REPO_ROOT / "robots.txt").read_text(encoding="utf-8")
    disallows = re.findall(r"^Disallow:\s*(\S+)", robots_txt, re.M)
    blocked_by_robots = any(("/" + path_rel.lstrip("/")).startswith(d) for d in disallows if d != "/")

    # sitemap.xml check
    tree = ET.parse(REPO_ROOT / "sitemap.xml")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sitemap_locs = {u.find("sm:loc", ns).text for u in tree.getroot().findall("sm:url", ns)}
    in_sitemap = url in sitemap_locs

    # Internal links across HTML files (excluding self)
    filename = Path(path_rel).name
    referrers = []
    for f in sorted(REPO_ROOT.rglob("*.html")):
        if f.resolve() == html_file.resolve():
            continue
        if any(part in {"node_modules", ".git", "previews"} for part in f.parts):
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if filename in txt:
            referrers.append(str(f.relative_to(REPO_ROOT)))

    # Live HTTP check
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "benthepythondev-index-audit/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        http_status = resp.status
        x_robots = resp.headers.get("X-Robots-Tag")

    return {
        "url": url,
        "http_status": http_status,
        "x_robots_tag": x_robots,
        "meta_robots": robots_meta,
        "has_noindex": has_noindex,
        "canonical": canonical[0] if canonical else None,
        "canonical_matches": (canonical[0] == url) if canonical else False,
        "blocked_by_robots": blocked_by_robots,
        "in_sitemap": in_sitemap,
        "internal_referrers": referrers,
        "internal_referrer_count": len(referrers),
    }


def _b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _gsc_token() -> str:
    sa = json.loads(GSC_SA_PATH.read_text())
    now = int(time.time())
    header = _b64u(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    claim = _b64u(json.dumps({
        "iss": sa["client_email"],
        "scope": "https://www.googleapis.com/auth/webmasters",
        "aud": sa["token_uri"],
        "iat": now,
        "exp": now + 3600,
    }).encode())
    signing_input = f"{header}.{claim}".encode()
    with tempfile.NamedTemporaryFile("w", delete=True) as kf:
        kf.write(sa["private_key"])
        kf.flush()
        sig = subprocess.check_output(["openssl", "dgst", "-sha256", "-sign", kf.name], input=signing_input)
    jwt_tok = f"{header}.{claim}.{_b64u(sig)}"
    req = urllib.request.Request(
        sa["token_uri"],
        data=urllib.parse.urlencode({
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": jwt_tok,
        }).encode(),
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())["access_token"]


def submit_indexnow(urls: list[str]) -> dict:
    payload = {
        "host": HOST,
        "key": INDEXNOW_KEY,
        "keyLocation": INDEXNOW_KEY_LOCATION,
        "urlList": urls,
    }
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return {"status": resp.status, "body": resp.read().decode("utf-8", errors="ignore")}


def resubmit_gsc_sitemap() -> dict:
    token = _gsc_token()
    site_enc = urllib.parse.quote(SITE_URL, safe="")
    sm_enc = urllib.parse.quote(SITEMAP_URL, safe="")
    req = urllib.request.Request(
        f"https://www.googleapis.com/webmasters/v3/sites/{site_enc}/sitemaps/{sm_enc}",
        headers={"Authorization": f"Bearer {token}"},
        method="PUT",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return {"status": resp.status, "sitemap": SITEMAP_URL}


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit URL indexability and ping IndexNow + GSC sitemap.")
    parser.add_argument("paths", nargs="+", help="Repo-relative HTML paths (e.g. how-to-get-best-buy-product-prices-and-deals-data.html)")
    parser.add_argument("--execute", action="store_true", help="Actually send IndexNow ping and GSC sitemap resubmission")
    args = parser.parse_args()

    audits = [audit_url(p) for p in args.paths]
    urls = [a["url"] for a in audits]
    ok = all(
        a["http_status"] == 200
        and not a["has_noindex"]
        and a["canonical_matches"]
        and not a["blocked_by_robots"]
        and a["in_sitemap"]
        for a in audits
    )

    out = {"mode": "execute" if args.execute else "dry-run", "audit_passed": ok, "audits": audits}
    if not ok:
        print(json.dumps(out, indent=2))
        return 1

    if not args.execute:
        out["planned_indexnow"] = {
            "endpoint": "https://api.indexnow.org/indexnow",
            "host": HOST,
            "keyLocation": INDEXNOW_KEY_LOCATION,
            "urlList": urls,
        }
        out["planned_gsc_sitemap_resubmit"] = SITEMAP_URL
    else:
        out["indexnow_result"] = submit_indexnow(urls)
        out["gsc_sitemap_result"] = resubmit_gsc_sitemap()

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
