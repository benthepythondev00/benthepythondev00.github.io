#!/usr/bin/env python3
"""Check one page of any site for the five reasons a URL stays out of the index, then ping IndexNow.

The checks run against the live page, not a local checkout, so they also work for a site published from
another repo (gettideline.app, flockpetcare.com): noindex (meta robots or X-Robots-Tag), a self-referencing
canonical, robots.txt allowing the path, the URL listed in a sitemap robots.txt declares (following one level
of sitemap index), and the pages that link to it (the directory index and the site root by default, or for a
site root itself the other pages listed in the sitemap).

IndexNow only accepts a URL whose host serves the sender's key at https://<host>/<key>.txt, so --key is the
site's own key and the key file is probed before the POST.

Dry-run by default: reads live pages and prints the ping it would send. --execute sends it only when every
check passes and the host serves the key.

Usage:
  python3 scripts/site_index_check.py https://gettideline.app/reads/apps-to-track-pmdd.html --key fda2...
  python3 scripts/site_index_check.py <url> --key <key> --execute [--link-source <url> ...]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from audit_store_listing import (
    _link_hrefs,
    _text,
    body_text,
    http_get,
    listing_in_sitemaps,
    robots_rules,
)

INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
MIN_BODY_TEXT = 200
MAX_SITEMAPS = 20
MAX_LINK_SOURCES = 8


def _sitemap_locs(body: bytes, headers: dict) -> list[str]:
    return [u.strip() for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", _text(body, headers))]


def url_in_sitemaps(url: str, sitemaps: list[str], fetch) -> dict:
    """robots.txt declared sitemaps, plus one level of sitemap index children."""
    read, children = 0, []
    for sm in sitemaps:
        if read >= MAX_SITEMAPS:
            break
        status, headers, body = fetch(sm)
        read += 1
        if status != 200:
            continue
        text = _text(body, headers)
        locs = _sitemap_locs(body, headers)
        if "<sitemapindex" in text:
            children += locs
        elif any(u.rstrip("/") == url.rstrip("/") for u in locs):
            return {"found": True, "sitemap": sm, "sitemaps_read": read, "urls": locs[:MAX_LINK_SOURCES]}
    for sm in children[:MAX_SITEMAPS]:
        status, headers, body = fetch(sm)
        read += 1
        locs = _sitemap_locs(body, headers) if status == 200 else []
        if any(u.rstrip("/") == url.rstrip("/") for u in locs):
            return {"found": True, "sitemap": sm, "sitemaps_read": read, "urls": locs[:MAX_LINK_SOURCES]}
    return {"found": False, "declared": sitemaps, "sitemaps_read": read}


def inbound_links(url: str, sources: list[str], fetch) -> dict:
    """Pages that link to the URL, and how many links each one carries."""
    target = url.rstrip("/")
    pages, total = {}, 0
    for src in sources:
        status, headers, body = fetch(src)
        if status != 200:
            continue
        hrefs = [urllib.parse.urljoin(src, h) for h in re.findall(r"""\bhref\s*=\s*["']([^"']+)["']""", _text(body, headers), re.I)]
        # A profile grid links /l/dkonga?layout=profile: the query string is not a different page.
        n = sum(1 for h in hrefs if h.split("#")[0].split("?")[0].rstrip("/") == target)
        if n:
            pages[src] = n
            total += n
    return {"count": total, "pages": pages, "sources_read": len(sources)}


def key_probe(url: str, key: str, fetch) -> dict:
    """IndexNow's only host requirement: https://<host>/<key>.txt answers with the key itself."""
    host = urllib.parse.urlsplit(url).netloc
    key_url = f"https://{host}/{key}.txt"
    status, headers, body = fetch(key_url)
    return {"key_url": key_url, "status": status, "served": status == 200 and _text(body, headers).strip() == key}


def indexnow(url: str, key: str, fetch, post=urllib.request.urlopen) -> dict:
    probe = key_probe(url, key, fetch)
    if not probe["served"]:
        return {"submitted": False, "reason": f"{probe['key_url']} answers {probe['status']}, so this host does not serve the key",
                "key_url": probe["key_url"]}
    host = urllib.parse.urlsplit(url).netloc
    key_url = probe["key_url"]
    payload = {"host": host, "key": key, "keyLocation": key_url, "urlList": [url]}
    req = urllib.request.Request(INDEXNOW_ENDPOINT, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with post(req, timeout=20) as r:
            return {"submitted": True, "status": r.status, "body": r.read().decode("utf-8", errors="ignore")}
    except urllib.error.HTTPError as e:
        return {"submitted": False, "status": e.code, "body": e.read().decode("utf-8", errors="ignore")}


def check(url: str, key: str | None = None, fetch=http_get, link_sources: list[str] | None = None) -> dict:
    parts = urllib.parse.urlsplit(url)
    origin = f"{parts.scheme}://{parts.netloc}"
    path = parts.path or "/"

    status, headers, body = fetch(url)
    html = _text(body, headers)

    meta_robots = re.findall(r"""<meta\b[^>]*\bname\s*=\s*["']robots["'][^>]*\bcontent\s*=\s*["']([^"']+)["']""", html, re.I)
    meta_robots += re.findall(r"""<meta\b[^>]*\bcontent\s*=\s*["']([^"']+)["'][^>]*\bname\s*=\s*["']robots["']""", html, re.I)
    x_robots = headers.get("X-Robots-Tag", headers.get("x-robots-tag", "")) or ""
    noindex = any("noindex" in r.lower() for r in meta_robots) or "noindex" in x_robots.lower()

    canonicals = _link_hrefs(html, "canonical")

    robots_status, _, robots_body = fetch(f"{origin}/robots.txt")
    disallow, sitemaps = robots_rules(_text(robots_body, {})) if robots_status == 200 else ([], [])
    # Storefronts declare their product sitemaps on the apex domain, not on the seller subdomain:
    # benthepythondev.gumroad.com/robots.txt names none of the 385 that gumroad.com names.
    labels = parts.netloc.split(".")
    if not sitemaps and len(labels) > 2:
        apex_status, _, apex_body = fetch(f"{parts.scheme}://{'.'.join(labels[-2:])}/robots.txt")
        if apex_status == 200:
            sitemaps = robots_rules(_text(apex_body, {}))[1]
    blocked_by = next((d for d in disallow if path.startswith(d)), None)

    # A dated product sitemap (Gumroad's YYYY/MM/sitemapN.xml.gz shards) needs the newest months first;
    # reading the 385 declared sitemaps in declared order never reaches the current products.
    if any("/sitemap/products/monthly/" in s for s in sitemaps):
        sitemap = listing_in_sitemaps(url, sitemaps, fetch, 2, MAX_SITEMAPS)
    else:
        sitemap = url_in_sitemaps(url, sitemaps, fetch)

    # A site root has no enclosing page, so the pages that can link to it are the site's own other
    # pages: read them from the sitemap that lists it. A deeper page is read from its parent directory.
    if path in ("", "/"):
        sources = link_sources or sitemap.get("urls", [])
    else:
        parent = path.rstrip("/").rsplit("/", 1)[0] + "/"
        default_sources = [f"{origin}{parent}"]
        if parent != "/":
            default_sources.append(f"{origin}{parent.rstrip('/')}")
        default_sources.append(origin + "/")
        sources = link_sources or default_sources
    sources = [s for s in dict.fromkeys(sources) if s.rstrip("/") != url.rstrip("/")]
    links = inbound_links(url, sources, fetch)

    text = body_text(html)
    checks = {
        "http_200": status == 200,
        "no_noindex": not noindex,
        "self_canonical": bool(canonicals) and canonicals[0].rstrip("/") == url.rstrip("/"),
        "robots_allows_path": blocked_by is None,
        "in_sitemap": sitemap["found"],
        "internal_links": links["count"] > 0,
        "server_rendered_text": len(text) >= MIN_BODY_TEXT,
    }
    out = {
        "url": url,
        "http_status": status,
        "meta_robots": meta_robots,
        "x_robots_tag": x_robots or None,
        "canonical": canonicals[0] if canonicals else None,
        "robots_status": robots_status,
        "declared_sitemaps": sitemaps,
        "sitemap": sitemap,
        "inbound_links": links,
        "body_text_chars": len(text),
        "checks": checks,
        "audit_passed": all(checks.values()),
        "failing_checks": [k for k, v in checks.items() if not v],
    }
    if key:
        out["indexnow_key"] = key_probe(url, key, fetch)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Check one page for indexability and ping IndexNow with the host's key.")
    parser.add_argument("url", help="Page URL, e.g. https://example.app/reads/page.html")
    parser.add_argument("--key", help="The site's own IndexNow key (the https://<host>/<key>.txt file)")
    parser.add_argument("--execute", action="store_true", help="Send the IndexNow ping after a passing audit")
    parser.add_argument("--link-source", action="append", default=[], help="Page expected to link to the URL (repeatable)")
    args = parser.parse_args()

    result = check(args.url, key=args.key, link_sources=args.link_source or None)
    if args.execute:
        if not args.key:
            parser.error("--execute needs --key")
        result["indexnow"] = indexnow(args.url, args.key, http_get) if result["audit_passed"] else {
            "submitted": False, "reason": "not sent: " + ", ".join(result["failing_checks"])}
    else:
        result["indexnow"] = {"submitted": False, "reason": "not attempted: dry run"}
    print(json.dumps(result, indent=2))
    return 0 if result["audit_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
