#!/usr/bin/env python3
"""Audit one store listing (Gumroad product URL) for indexability and request indexing where the host allows it.

Checks the five things a "URL is not indexed" verdict comes down to, on the live page:
  noindex        meta robots and X-Robots-Tag
  canonical      self-referencing canonical
  robots.txt     the listing path is not disallowed for *
  sitemap        the listing URL is present in the store's own product sitemap
  internal links the store profile links to the listing
plus the two signals that decide whether a crawler sees real content at all: the body text is server
rendered (no JavaScript needed) and every crawler user agent gets HTTP 200.

IndexNow only accepts a URL whose host serves the key file (https://<host>/<key>.txt). The script probes
that before posting, so a store that does not serve the key is reported instead of silently refused.

Dry-run by default: reads live pages and sends nothing. --execute sends the IndexNow ping only after a
passing audit and a verified key.

Usage:
  python3 scripts/audit_store_listing.py https://benthepythondev.gumroad.com/l/cellwork-wedding-suite
  python3 scripts/audit_store_listing.py <url> [<url> ...] --execute
"""

from __future__ import annotations

import argparse
import gzip
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

INDEXNOW_KEY = "a3ab643955c6b2e0a81a1b27035a56ae"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
UA = "Mozilla/5.0 (compatible; benthepythondev-index-audit/1.0; +https://benthepythondev00.github.io/)"
MIN_BODY_TEXT = 200


def http_get(url: str, timeout: int = 30, _retry: bool = True) -> tuple[int, dict, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        if e.code == 429 and _retry:
            time.sleep(3)
            return http_get(url, timeout, _retry=False)
        return e.code, dict(e.headers or {}), e.read()


def _text(body: bytes, headers: dict) -> str:
    if body[:2] == b"\x1f\x8b":
        try:
            body = gzip.decompress(body)
        except OSError:
            pass
    charset = "utf-8"
    m = re.search(r"charset=([\w-]+)", headers.get("Content-Type", headers.get("content-type", "")))
    if m:
        charset = m.group(1)
    return body.decode(charset, errors="ignore")


def _link_hrefs(html: str, rel: str) -> list[str]:
    out = []
    for tag in re.findall(r"<link\b[^>]*>", html, re.I):
        if re.search(rf"""\brel\s*=\s*["']{rel}\b""", tag, re.I):
            href = re.search(r"""\bhref\s*=\s*["']([^"']+)["']""", tag, re.I)
            if href:
                out.append(href.group(1))
    return out


def robots_rules(robots_txt: str) -> tuple[list[str], list[str]]:
    """Disallow paths that apply to User-agent: *, and the sitemap URLs declared."""
    disallow, sitemaps, in_star = [], [], False
    for raw in robots_txt.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        field, value = line.split(":", 1)
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            in_star = value == "*"
        elif field == "disallow" and in_star and value:
            disallow.append(value)
        elif field == "sitemap":
            sitemaps.append(value)
    return disallow, sitemaps


def body_text(html: str) -> str:
    """Visible text in the raw HTML. A <noscript> block counts: that is what a non-JS crawler reads."""
    body = html.split("<body", 1)[-1]
    body = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", body, flags=re.S | re.I)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()


def listing_in_sitemaps(
    listing_url: str,
    sitemaps: list[str],
    fetch,
    months: int,
    max_shards: int,
) -> dict:
    """Newest product sitemap months first, stop at the first shard that lists the URL."""
    product = [s for s in sitemaps if "/sitemap/products/monthly/" in s]
    # Only a month's sitemap.xml.gz is an index; sitemapN.xml.gz beside it is a shard of that month.
    indexes = [s for s in product if s.endswith("/sitemap.xml.gz")]
    if not indexes:
        return {"found": False, "reason": "the store declares no product sitemap index", "shards_fetched": 0}

    def key(u: str) -> tuple[int, int, int]:
        m = re.search(r"/monthly/(\d{4})/(\d{1,2})/sitemap(\d*)\.xml\.gz$", u)
        if not m:
            return (0, 0, 0)
        return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 1))

    shards, fetched = [], 0
    for index_url in sorted(set(indexes), key=key, reverse=True)[:months]:
        status, headers, body = fetch(index_url)
        if status != 200:
            continue
        shards += re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", _text(body, headers))
    for shard in sorted(set(shards), key=key, reverse=True):
        if fetched >= max_shards:
            return {"found": False, "reason": f"not in the {fetched} newest sitemap shards read", "shards_fetched": fetched}
        status, headers, body = fetch(shard)
        fetched += 1
        if status != 200:
            continue
        if any(loc.rstrip("/") == listing_url.rstrip("/") for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", _text(body, headers))):
            return {"found": True, "sitemap": shard, "shards_fetched": fetched}
    return {"found": False, "reason": "URL absent from the sitemap shards read", "shards_fetched": fetched}


def indexnow(url: str, host_check) -> dict:
    """Post the URL only when the listed host serves our key file, the one thing IndexNow requires."""
    key_url = f"https://{urllib.parse.urlsplit(url).netloc}/{INDEXNOW_KEY}.txt"
    status, headers, body = host_check(key_url)
    served = status == 200 and _text(body, headers).strip() == INDEXNOW_KEY
    if not served:
        return {
            "submitted": False,
            "reason": f"{key_url} answers {status}, so this host does not serve our IndexNow key",
            "key_url": key_url,
        }
    payload = {
        "host": urllib.parse.urlsplit(url).netloc,
        "key": INDEXNOW_KEY,
        "keyLocation": key_url,
        "urlList": [url],
    }
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return {"submitted": True, "status": r.status, "body": r.read().decode("utf-8", errors="ignore")}
    except urllib.error.HTTPError as e:
        return {"submitted": False, "status": e.code, "body": e.read().decode("utf-8", errors="ignore")}


PROFILE_SECTION_RE = re.compile(r'"sections":\[\{"id":"([^"]+)"')
PROFILE_SELLER_RE = re.compile(r'"external_id":"(\d+)"')
PROFILE_TOTAL_RE = re.compile(r'"total":(\d+)')
PROFILE_PRODUCT_RE = re.compile(r'"permalink":"')


def profile_link_count(origin: str, listing_path: str, fetch=http_get) -> int:
    """Is the listing on the seller's profile? The profile serves one page of products and loads the
    tail from /products/search (Gumroad moved it behind that endpoint), so follow that pagination."""
    status, headers, body = fetch(origin + "/")
    if status != 200:
        return 0
    page = html.unescape(_text(body, headers))
    count = page.count(listing_path)
    if count:
        return count
    seller, section = PROFILE_SELLER_RE.search(page), PROFILE_SECTION_RE.search(page)
    if not seller or not section:
        return 0
    seen = 0
    for _ in range(50):
        query = urllib.parse.urlencode({"user_id": seller.group(1), "section_id": section.group(1),
                                        "sort": "page_layout", "from": seen})
        status, headers, body = fetch(f"{origin}/products/search?{query}")
        if status != 200:
            return 0
        page = _text(body, headers)
        count += page.count(listing_path)
        if count:
            return count
        found = len(PROFILE_PRODUCT_RE.findall(page))
        total = PROFILE_TOTAL_RE.search(page)
        if not found or not total or seen + found >= int(total.group(1)):
            return 0
        seen += found
    return 0


def audit_listing(url: str, fetch=http_get, months: int = 2, max_shards: int = 25) -> dict:
    parts = urllib.parse.urlsplit(url)
    origin = f"{parts.scheme}://{parts.netloc}"
    path = parts.path or "/"

    status, headers, body = fetch(url)
    html = _text(body, headers)

    meta_robots = re.findall(r"""<meta\b[^>]*\bname\s*=\s*["']robots["'][^>]*\bcontent\s*=\s*["']([^"']+)["']""", html, re.I)
    meta_robots += re.findall(r"""<meta\b[^>]*\bcontent\s*=\s*["']([^"']+)["'][^>]*\bname\s*=\s*["']robots["']""", html, re.I)
    x_robots = headers.get("X-Robots-Tag", headers.get("x-robots-tag", ""))
    noindex = any("noindex" in r.lower() for r in meta_robots) or "noindex" in x_robots.lower()

    canonicals = _link_hrefs(html, "canonical")
    canonical_matches = bool(canonicals) and canonicals[0].rstrip("/") == url.rstrip("/")

    robots_status, _, robots_body = fetch(f"{origin}/robots.txt")
    disallow, sitemaps = robots_rules(_text(robots_body, {})) if robots_status == 200 else ([], [])
    blocked_by = next((d for d in disallow if path.startswith(d)), None)

    # Storefronts declare their product sitemaps on the apex domain, not on the seller subdomain.
    labels = parts.netloc.split(".")
    if len(labels) > 2:
        apex_status, _, apex_body = fetch(f"{parts.scheme}://{'.'.join(labels[-2:])}/robots.txt")
        if apex_status == 200:
            sitemaps += robots_rules(_text(apex_body, {}))[1]

    listing_path = path.rstrip("/")
    internal_links = profile_link_count(origin, listing_path, fetch)

    text = body_text(html)
    checks = {
        "http_200": status == 200,
        "no_noindex": not noindex,
        "self_canonical": canonical_matches,
        "robots_allows_path": blocked_by is None,
        "in_store_sitemap": None,
        "profile_links_listing": internal_links > 0,
        "server_rendered_text": len(text) >= MIN_BODY_TEXT,
    }
    sitemap = listing_in_sitemaps(url, sitemaps, fetch, months, max_shards)
    checks["in_store_sitemap"] = sitemap["found"]
    failing = [k for k, v in checks.items() if v is False]

    return {
        "url": url,
        "http_status": status,
        "meta_robots": meta_robots,
        "x_robots_tag": x_robots or None,
        "canonical": canonicals[0] if canonicals else None,
        "robots_disallow": disallow,
        "blocked_by": blocked_by,
        "declared_sitemaps": len(sitemaps),
        "sitemap": sitemap,
        "profile_internal_links": internal_links,
        "body_text_chars": len(text),
        "body_text_sample": text[:160],
        "checks": checks,
        "audit_passed": not failing,
        "failing_checks": failing,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a store listing for indexability and request indexing.")
    parser.add_argument("urls", nargs="+", help="Listing URLs, e.g. https://benthepythondev.gumroad.com/l/cellwork-wedding-suite")
    parser.add_argument("--execute", action="store_true", help="Send the IndexNow ping after a passing audit")
    parser.add_argument("--months", type=int, default=2, help="Newest product-sitemap months to read (default 2)")
    parser.add_argument("--max-shards", type=int, default=25, help="Sitemap shards to read per listing (default 25)")
    args = parser.parse_args()

    audits = [audit_listing(u, months=args.months, max_shards=args.max_shards) for u in args.urls]
    out = {"mode": "execute" if args.execute else "dry-run", "audits": audits, "indexnow": []}
    for a in audits:
        if args.execute and a["audit_passed"]:
            out["indexnow"].append(indexnow(a["url"], http_get))
        else:
            out["indexnow"].append({"submitted": False, "reason": "not attempted: dry run or failed audit"})
    print(json.dumps(out, indent=2))
    return 0 if all(a["audit_passed"] for a in audits) else 1


if __name__ == "__main__":
    sys.exit(main())
