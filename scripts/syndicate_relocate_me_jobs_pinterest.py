#!/usr/bin/env python3
"""Validate Pinterest Product + Article Rich Pin metadata and syndicate the
Relocate.me Jobs Ops Pack 2:3 visual catalog pins via Zernio API.

Strictly honors the standing 3 posts/account/UTC-day Pinterest limit:
  - Inspects both published and scheduled Pinterest posts per UTC day.
  - If the connected Pinterest account has < 3 posts on the current UTC day,
    publishes immediately (`publishNow: true`).
  - If today's 3-post quota is already reached, finds the earliest subsequent UTC
    day with < 3 posts and schedules at 01:00:00Z (`publishNow: false`).
  - Never prints or logs API keys or cookies.

Usage:
  python3 scripts/syndicate_relocate_me_jobs_pinterest.py --dry-run
  python3 scripts/syndicate_relocate_me_jobs_pinterest.py --verify-live
  python3 scripts/syndicate_relocate_me_jobs_pinterest.py --publish [--pin-index 0]
"""
from __future__ import annotations

import argparse
import html.parser
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SLUG = "relocate-me-jobs-ops"
PACK_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
SAMPLE_URL = f"{CANONICAL}sample_observations.csv"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/pnjpnt"
ZERNIO_BASE = "https://zernio.com/api/v1"
SECRETS_DIR = Path(os.environ.get("IE_SECRETS_DIR", str(Path.home() / ".secrets")))
MAX_POSTS_PER_DAY = 3

REQUIRED_PRODUCT_OG = {
    "og:type": "product",
    "og:site_name": "Listingrail",
    "og:url": CANONICAL,
    "product:price:amount": "79.00",
    "product:price:currency": "USD",
    "og:availability": "instock",
    "product:availability": "instock",
    "product:condition": "new",
}

REQUIRED_ARTICLE_OG = {
    "og:type": "article",
    "og:site_name": "Listingrail",
    "og:url": GUIDE_CANONICAL,
    "article:author": "Ben (benthepythondev)",
    "article:section": "Recruiting & Relocation Ops",
}


class _MetaParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.meta: dict[str, str] = {}
        self.jsonld: list[str] = []
        self._in_jsonld = False
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        d = {k.lower(): (v or "") for k, v in attrs}
        if tag.lower() == "meta":
            key = (d.get("property") or d.get("name") or "").strip().lower()
            if key and d.get("content"):
                self.meta[key] = d["content"].strip()
        elif tag.lower() == "script" and d.get("type", "").lower() == "application/ld+json":
            self._in_jsonld = True
            self._buf = []

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld.append("".join(self._buf).strip())


def validate_product_rich_pin_html(html_text: str) -> list[str]:
    """Validate Pinterest Product Rich Pin Open Graph + Schema.org JSON-LD tags."""
    parser = _MetaParser()
    parser.feed(html_text)
    errors: list[str] = []

    for key, expected in REQUIRED_PRODUCT_OG.items():
        actual = parser.meta.get(key)
        if actual != expected:
            errors.append(f"product meta {key}: expected {expected!r}, got {actual!r}")

    for non_empty in ("og:title", "og:description", "og:image", "og:image:width", "og:image:height"):
        if not parser.meta.get(non_empty):
            errors.append(f"product meta {non_empty}: missing or empty")

    if parser.meta.get("og:image:width") != "1400" or parser.meta.get("og:image:height") != "2100":
        errors.append(
            f"product og:image dimensions expected 1400x2100 (2:3), got "
            f"{parser.meta.get('og:image:width')}x{parser.meta.get('og:image:height')}"
        )

    if parser.meta.get("pinterest-rich-pin") != "true":
        errors.append("product meta pinterest-rich-pin must be 'true'")

    if not parser.jsonld:
        errors.append("product missing JSON-LD script block")
        return errors

    found_types: set[str] = set()
    product_ok = False
    for raw in parser.jsonld:
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"product invalid JSON-LD: {exc}")
            continue
        nodes = obj.get("@graph", [obj]) if isinstance(obj, dict) else []
        for node in nodes:
            if not isinstance(node, dict):
                continue
            t = node.get("@type")
            if isinstance(t, str):
                found_types.add(t)
            if t == "Product":
                offers = node.get("offers") or {}
                if (
                    str(offers.get("price")) == "79.00"
                    and offers.get("priceCurrency") == "USD"
                    and "InStock" in str(offers.get("availability", ""))
                    and offers.get("url") == GUMROAD_URL
                ):
                    product_ok = True

    for req_t in ("Product", "SoftwareApplication", "TechArticle", "BreadcrumbList", "FAQPage", "ImageObject"):
        if req_t not in found_types:
            errors.append(f"product JSON-LD missing @type={req_t}")
    if not product_ok:
        errors.append("product JSON-LD offer missing price=79.00 USD InStock Gumroad URL")
    return errors


def validate_article_rich_pin_html(html_text: str) -> list[str]:
    """Validate Pinterest Article Rich Pin Open Graph + Schema.org JSON-LD tags."""
    parser = _MetaParser()
    parser.feed(html_text)
    errors: list[str] = []

    for key, expected in REQUIRED_ARTICLE_OG.items():
        actual = parser.meta.get(key)
        if actual != expected:
            errors.append(f"article meta {key}: expected {expected!r}, got {actual!r}")

    for non_empty in ("og:title", "og:description", "og:image", "article:published_time", "article:modified_time"):
        if not parser.meta.get(non_empty):
            errors.append(f"article meta {non_empty}: missing or empty")

    if parser.meta.get("pinterest-rich-pin") != "true":
        errors.append("article meta pinterest-rich-pin must be 'true'")

    found_types: set[str] = set()
    for raw in parser.jsonld:
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"article invalid JSON-LD: {exc}")
            continue
        nodes = obj.get("@graph", [obj]) if isinstance(obj, dict) else []
        for node in nodes:
            if isinstance(node, dict) and isinstance(node.get("@type"), str):
                found_types.add(node["@type"])

    for req_t in ("Article", "TechArticle", "BreadcrumbList", "ImageObject"):
        if req_t not in found_types:
            errors.append(f"article JSON-LD missing @type={req_t}")
    return errors


def load_catalog() -> dict[str, Any]:
    return json.loads((PACK_DIR / "pinterest-catalog.json").read_text(encoding="utf-8"))


def _read_zernio_key() -> str:
    txt = SECRETS_DIR / "zernio-social-key.txt"
    if txt.is_file():
        val = txt.read_text(encoding="utf-8").strip()
        if val:
            return val
    js = SECRETS_DIR / "zernio-social-keys.json"
    if js.is_file():
        raw = json.loads(js.read_text(encoding="utf-8"))
        if isinstance(raw, list) and raw:
            first = raw[0]
            if isinstance(first, str):
                return first.strip()
            if isinstance(first, dict) and first.get("apiKey"):
                return str(first["apiKey"]).strip()
        if isinstance(raw, dict) and raw:
            first = next(iter(raw.values()))
            if isinstance(first, str):
                return first.strip()
            if isinstance(first, dict) and first.get("apiKey"):
                return str(first["apiKey"]).strip()
    return ""


def _zernio_req(key: str, path: str, method: str = "GET", payload: dict | None = None) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Authorization": f"Bearer {key}",
        "User-Agent": "ListingrailRichPinSync/1.0",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{ZERNIO_BASE}{path}", data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def discover_pinterest_state(key: str, now: datetime | None = None) -> dict[str, Any]:
    """Read connected Pinterest account, boards, recent/scheduled posts, and per-UTC-day counts."""
    ref = now or datetime.now(timezone.utc)
    today_str = ref.strftime("%Y-%m-%d")

    accts = _zernio_req(key, "/accounts").get("accounts", [])
    pin_acct = next(
        (a for a in accts if str(a.get("platform", "")).lower() == "pinterest" and a.get("isActive")),
        None,
    )
    if not pin_acct:
        return {"ok": False, "error": "No active Pinterest account connected in Zernio"}

    aid = str(pin_acct.get("_id") or pin_acct.get("id") or "")
    boards = _zernio_req(key, f"/accounts/{aid}/pinterest-boards").get("boards", [])
    recent_posts = _zernio_req(key, "/posts?limit=40").get("posts", [])
    sched_posts = _zernio_req(key, "/posts?status=scheduled&limit=40").get("posts", [])

    seen_ids: set[str] = set()
    posts: list[dict[str, Any]] = []
    for p in list(recent_posts) + list(sched_posts):
        pid = str(p.get("_id") or p.get("id") or "")
        if pid and pid in seen_ids:
            continue
        if pid:
            seen_ids.add(pid)
        posts.append(p)

    counts_by_day: dict[str, int] = {}
    already_posted: list[dict[str, Any]] = []
    for p in posts:
        plats = p.get("platforms") or []
        is_pin = any(str(pl.get("platform", "")).lower() == "pinterest" for pl in plats if isinstance(pl, dict))
        if not is_pin:
            continue
        if p.get("status") not in ("failed", "cancelled"):
            ts = str(p.get("scheduledFor") or p.get("publishedAt") or p.get("createdAt") or "")
            if len(ts) >= 10:
                day = ts[:10]
                counts_by_day[day] = counts_by_day.get(day, 0) + 1
        blob = json.dumps(p, default=str).lower()
        if SLUG in blob:
            already_posted.append(
                {
                    "id": p.get("_id") or p.get("id"),
                    "status": p.get("status"),
                    "scheduledFor": p.get("scheduledFor"),
                    "publishedAt": p.get("publishedAt"),
                    "platforms": p.get("platforms"),
                }
            )

    today_count = counts_by_day.get(today_str, 0)
    return {
        "ok": True,
        "accountId": aid,
        "username": pin_acct.get("username"),
        "boards": boards,
        "todayUtc": today_str,
        "todayCount": today_count,
        "remainingToday": max(0, MAX_POSTS_PER_DAY - today_count),
        "countsByDay": counts_by_day,
        "alreadyPosted": already_posted,
    }


def select_board(boards: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Pick a Recruiting Ops / B2B / workflow automation board if present, else Profile."""
    if not boards:
        return None
    preferred_tokens = ("recruiting", "hiring", "b2b", "workflow", "automation", "n8n", "ops pack")
    for b in boards:
        name = str(b.get("name", "")).lower()
        if any(tok in name for tok in preferred_tokens):
            return b
    for b in boards:
        if str(b.get("name", "")).strip().lower() == "profile":
            return b
    return boards[0]


def next_open_schedule_iso(counts_by_day: dict[str, int], now: datetime | None = None) -> str:
    """Find the earliest future UTC day with < MAX_POSTS_PER_DAY scheduled/published posts."""
    ref = now or datetime.now(timezone.utc)
    for offset in range(1, 31):
        cand = (ref + timedelta(days=offset)).replace(hour=1, minute=0, second=0, microsecond=0)
        day_str = cand.strftime("%Y-%m-%d")
        if counts_by_day.get(day_str, 0) < MAX_POSTS_PER_DAY:
            return cand.strftime("%Y-%m-%dT%H:%M:%SZ")
    fallback = (ref + timedelta(days=1)).replace(hour=1, minute=0, second=0, microsecond=0)
    return fallback.strftime("%Y-%m-%dT%H:%M:%SZ")


def build_zernio_pin_payload(
    pin: dict[str, Any],
    account_id: str,
    board_id: str,
    *,
    remaining_today: int,
    counts_by_day: dict[str, int] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Construct Zernio v1 API payload honoring the 3 posts/account/UTC-day cap."""
    suffix = f"\n\n{CANONICAL} #n8n #recruitingops #notiontemplate"
    max_body = 450 - len(suffix)
    body = f"{pin['pinTitle']} | {pin['description']}"
    if len(body) > max_body:
        body = body[: max_body - 1].rsplit(" ", 1)[0].rstrip(" .,;:-|")
        for trailing in (" and", " or", " with", " for", " the", " to", " a"):
            if body.lower().endswith(trailing):
                body = body[: -len(trailing)].rstrip(" .,;:-|")
        body += "."
    content = body + suffix
    platform_entry = {
        "platform": "pinterest",
        "accountId": account_id,
        "platformSpecificData": {
            "boardId": board_id,
            "title": pin["pinTitle"][:100],
            "link": pin["link"],
        },
    }
    payload: dict[str, Any] = {
        "content": content,
        "platforms": [platform_entry],
        "mediaItems": [{"type": "image", "url": pin["imageUrl"]}],
    }
    if remaining_today > 0:
        payload["publishNow"] = True
    else:
        payload["publishNow"] = False
        payload["scheduledFor"] = next_open_schedule_iso(counts_by_day or {}, now=now)
        payload["timezone"] = "UTC"
    return payload


def verify_live_urls() -> list[str]:
    """Verify every deployed Rich Pin URL, guide, sample CSV, 2:3 asset, and feed returns HTTP 200."""
    catalog = load_catalog()
    urls = [
        CANONICAL,
        GUIDE_CANONICAL,
        SAMPLE_URL,
        f"{SITE_ORIGIN}/packs/{SLUG}.md",
        f"{CANONICAL}pinterest-catalog.csv",
        f"{CANONICAL}catalog.xml",
        f"{CANONICAL}pinterest-catalog.json",
        f"{SITE_ORIGIN}/sitemap-packs.xml",
        f"{SITE_ORIGIN}/packs/llms.txt",
        GUMROAD_URL,
    ]
    for pin in catalog["pins"]:
        urls.append(pin["imageUrl"])
        urls.append(pin["webpUrl"])

    failures: list[str] = []
    product_html = ""
    article_html = ""
    for url in urls:
        req = urllib.request.Request(url, headers={"User-Agent": "ListingrailRichPinVerify/1.0", "X-IE-Probe": "1"})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                if resp.status != 200:
                    failures.append(f"GET {url} -> HTTP {resp.status}")
                else:
                    body = resp.read()
                    if url == CANONICAL:
                        product_html = body.decode("utf-8", errors="replace")
                    elif url == GUIDE_CANONICAL:
                        article_html = body.decode("utf-8", errors="replace")
                    print(f"OK 200 ({len(body):>6d} B) {url}")
        except Exception as exc:
            failures.append(f"GET {url} -> {exc}")

    if product_html:
        for e in validate_product_rich_pin_html(product_html):
            failures.append(f"LIVE PRODUCT META: {e}")
    if article_html:
        for e in validate_article_rich_pin_html(article_html):
            failures.append(f"LIVE ARTICLE META: {e}")
    return failures


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Validate local Rich Pin tags and preview Zernio payload")
    parser.add_argument("--verify-live", action="store_true", help="Verify deployed Listingrail Rich Pin URLs live")
    parser.add_argument("--publish", action="store_true", help="Verify live URLs then publish/schedule via Zernio")
    parser.add_argument("--pin-index", type=int, default=0, help="Pin index in pinterest-catalog.json (0..2)")
    args = parser.parse_args()

    if not any((args.dry_run, args.verify_live, args.publish)):
        parser.error("Pass --dry-run, --verify-live, or --publish")

    if args.verify_live:
        errs = verify_live_urls()
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print("LIVE VERIFY OK: Product + Article Rich Pins, sample CSV, 2:3 PNG/WebP mockups, and catalog feeds all live.")
        return

    local_product = (PACK_DIR / "index.html").read_text(encoding="utf-8")
    local_article = (PACK_DIR / "guide" / "index.html").read_text(encoding="utf-8")
    meta_errs = validate_product_rich_pin_html(local_product) + validate_article_rich_pin_html(local_article)
    if meta_errs:
        for e in meta_errs:
            print(f"FAIL LOCAL META: {e}", file=sys.stderr)
        sys.exit(1)

    catalog = load_catalog()
    pin = catalog["pins"][args.pin_index]

    key = _read_zernio_key()
    if not key:
        if args.dry_run:
            print("[DRY-RUN] Local Product + Article Rich Pin metadata valid")
            print("[DRY-RUN] No Zernio API key on this worker host (lives on OVH); previewing offline payload template.")
            preview = build_zernio_pin_payload(
                pin,
                account_id="<zernio-pinterest-account-id>",
                board_id="<zernio-pinterest-board-id>",
                remaining_today=1,
                counts_by_day={},
            )
            print(json.dumps(preview, indent=2))
            return
        print("FAIL: Missing Zernio API key in ~/.secrets/zernio-social-key.txt", file=sys.stderr)
        sys.exit(1)

    state = discover_pinterest_state(key)
    if not state.get("ok"):
        print(f"FAIL: {state.get('error')}", file=sys.stderr)
        sys.exit(1)

    board = select_board(state["boards"])
    if not board:
        print("FAIL: No Pinterest boards found on account", file=sys.stderr)
        sys.exit(1)

    payload = build_zernio_pin_payload(
        pin,
        account_id=state["accountId"],
        board_id=str(board["id"]),
        remaining_today=state["remainingToday"],
        counts_by_day=state["countsByDay"],
    )

    if args.dry_run:
        print("[DRY-RUN] Local Product + Article Rich Pin metadata valid")
        print(
            f"[DRY-RUN] Pinterest account: @{state['username']} (id={state['accountId']}) | "
            f"board={board['name']} ({board['id']})"
        )
        print(
            f"[DRY-RUN] UTC day {state['todayUtc']}: {state['todayCount']}/{MAX_POSTS_PER_DAY} posts used "
            f"(remaining={state['remainingToday']})"
        )
        print(f"[DRY-RUN] Already posted for {SLUG}: {len(state['alreadyPosted'])}")
        print("[DRY-RUN] Zernio payload:")
        print(json.dumps(payload, indent=2))
        return

    live_errs = verify_live_urls()
    if live_errs:
        for e in live_errs:
            print(f"FAIL LIVE CHECK: {e}", file=sys.stderr)
        sys.exit(1)

    if state["alreadyPosted"]:
        print("SKIP: Already posted/scheduled on Pinterest for this slug:")
        print(json.dumps(state["alreadyPosted"], indent=2))
        return

    res = _zernio_req(key, "/posts", method="POST", payload=payload)
    post = res.get("post") if isinstance(res.get("post"), dict) else res
    summary = {
        "id": post.get("_id") or post.get("id"),
        "status": post.get("status"),
        "scheduledFor": post.get("scheduledFor"),
        "platforms": post.get("platforms"),
    }
    print("PUBLISHED/SCHEDULED VIA ZERNIO:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
