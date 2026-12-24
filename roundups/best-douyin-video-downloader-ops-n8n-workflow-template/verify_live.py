#!/usr/bin/env python3
"""Re-check every live claim made by this comparison guide.

Usage:
  python3 verify_live.py --dry-run   # validate facts.json only, no network
  python3 verify_live.py             # fetch all cited pages and verify facts
  python3 verify_live.py --json      # same checks with a JSON report

The script sends X-IE-Probe: 1 on live requests and exits non-zero if any
fact changed, a page stopped answering HTTP 200, or a price moved.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
FACTS = HERE / "facts.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; douyin-roundup-check/1.0)",
    "X-IE-Probe": "1",
}


def fetch(url: str, timeout: int = 30) -> tuple[int, str]:
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")


def plain_text(page: str) -> str:
    page = re.sub(r"<script.*?</script>", " ", page, flags=re.S | re.I)
    page = re.sub(r"<style.*?</style>", " ", page, flags=re.S | re.I)
    page = re.sub(r"<[^>]+>", " ", page)
    page = html.unescape(page)
    return re.sub(r"\s+", " ", page).strip()


def missing_phrases(text: str, phrases: list[str]) -> list[str]:
    haystack = text.casefold()
    return [phrase for phrase in phrases if phrase.casefold() not in haystack]


def validate_facts(data: dict) -> list[str]:
    problems: list[str] = []
    guide = data.get("guide") or {}
    for key in ("slug", "title", "verified_on", "disclosure"):
        if not guide.get(key):
            problems.append(f"guide.{key} is missing")
    if "Disclosure: I built and run" not in str(guide.get("disclosure") or ""):
        problems.append("guide.disclosure lacks the required disclosure sentence")
    templates = data.get("n8n_templates") or []
    if len(templates) != 2:
        problems.append(f"expected 2 n8n templates, found {len(templates)}")
    for item in templates:
        for key in ("id", "url", "title", "creator", "text_contains"):
            if not item.get(key):
                problems.append(f"n8n template {item.get('id') or '?'} missing {key}")
        if not str(item.get("url") or "").startswith("https://n8n.io/workflows/"):
            problems.append(f"unexpected n8n URL: {item.get('url')}")
    if not (data.get("n8n_pricing") or {}).get("url"):
        problems.append("n8n_pricing.url is missing")
    if not (data.get("justoneapi") or {}).get("url"):
        problems.append("justoneapi.url is missing")
    repos = data.get("github_repos") or []
    if len(repos) != 2:
        problems.append(f"expected 2 GitHub repos, found {len(repos)}")
    for item in repos:
        for key in ("id", "url", "raw_readme_url", "page_text_contains", "readme_text_contains"):
            if not item.get(key):
                problems.append(f"GitHub repo {item.get('id') or '?'} missing {key}")
    oas = data.get("openagentskill") or {}
    if not oas.get("blog_url"):
        problems.append("openagentskill.blog_url is missing")
    if len(oas.get("articles") or []) != 2:
        problems.append("expected 2 OpenAgentSkill articles")
    actors = data.get("apify_actors") or []
    if len(actors) != 5:
        problems.append(f"expected 5 Apify actors, found {len(actors)}")
    for item in actors:
        for key in ("id", "url", "title", "developer", "text_contains"):
            if not item.get(key):
                problems.append(f"Apify actor {item.get('id') or '?'} missing {key}")
        if not str(item.get("url") or "").startswith("https://apify.com/"):
            problems.append(f"unexpected Apify URL: {item.get('url')}")
    products = data.get("gumroad_products") or []
    if len(products) != 6:
        problems.append(f"expected 6 Gumroad products, found {len(products)}")
    for item in products:
        for key in ("code", "url", "name", "price_cents", "file_bytes", "file_count", "description_contains"):
            if item.get(key) in (None, "", []):
                problems.append(f"Gumroad product {item.get('code') or '?'} missing {key}")
        if not str(item.get("url") or "").startswith("https://benthepythondev.gumroad.com/l/"):
            problems.append(f"unexpected Gumroad URL: {item.get('url')}")
    pages = data.get("owned_pages") or []
    if len(pages) != 2:
        problems.append(f"expected 2 owned pages, found {len(pages)}")
    return problems


def check_text_page(kind: str, item: dict, url_key: str = "url", phrases_key: str = "text_contains") -> dict:
    status, page = fetch(item[url_key])
    text = plain_text(page)
    missing = missing_phrases(text, item[phrases_key])
    ok = status == 200 and not missing
    return {
        "kind": kind,
        "id": item["id"],
        "url": item[url_key],
        "http": status,
        "ok": ok,
        "missing": missing,
        "detail": f"HTTP {status}, all phrases present" if ok else f"HTTP {status}; missing {missing}",
    }


def check_n8n_template(item: dict) -> dict:
    result = check_text_page("n8n_template", item)
    result["detail"] = (f"creator {item['creator']}; {result['detail']}")
    return result


def check_github(item: dict) -> list[dict]:
    page_check = check_text_page("github_page", {
        "id": item["id"], "url": item["url"], "text_contains": item["page_text_contains"],
    })
    readme_check = check_text_page("github_readme", {
        "id": item["id"], "url": item["raw_readme_url"], "text_contains": item["readme_text_contains"],
    })
    return [page_check, readme_check]


def gumroad_product(page: str) -> dict:
    match = re.search(r'data-page="([^"]+)"', page)
    if not match:
        raise ValueError("Gumroad page has no data-page payload")
    payload = json.loads(html.unescape(match.group(1)))
    product = (payload.get("props") or {}).get("product")
    if not isinstance(product, dict):
        raise ValueError("Gumroad data-page payload has no product")
    return product


def check_gumroad(item: dict) -> dict:
    status, page = fetch(item["url"])
    problems: list[str] = []
    if status != 200:
        problems.append(f"HTTP {status}")
    else:
        try:
            product = gumroad_product(page)
            if product.get("name") != item["name"]:
                problems.append(f"name is {product.get('name')!r}")
            if product.get("price_cents") != item["price_cents"]:
                problems.append(f"price_cents is {product.get('price_cents')!r}")
            if product.get("is_published") is not True:
                problems.append("listing is not published")
            if product.get("native_type") != "digital":
                problems.append(f"native_type is {product.get('native_type')!r}")
            ratings = product.get("ratings") or {}
            if ratings.get("count") != 0:
                problems.append(f"ratings count changed to {ratings.get('count')!r}")
            summary = ((product.get("file_summaries") or {}).get("product") or {})
            if summary.get("total_size") != item["file_bytes"]:
                problems.append(f"file_bytes is {summary.get('total_size')!r}")
            if summary.get("count") != item["file_count"]:
                problems.append(f"file_count is {summary.get('count')!r}")
            copy = plain_text(str(product.get("description_html") or ""))
            problems.extend(f"missing {phrase!r}" for phrase in missing_phrases(copy, item["description_contains"]))
        except (ValueError, json.JSONDecodeError) as exc:
            problems.append(str(exc))
    ok = not problems
    return {
        "kind": "gumroad_product",
        "id": item["code"],
        "url": item["url"],
        "http": status,
        "ok": ok,
        "problems": problems,
        "detail": f"${item['price_cents'] / 100:.0f}, {item['file_bytes']} bytes, {item['file_count']} file(s), 0 ratings"
                  if ok else "; ".join(problems),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="validate facts.json without network calls")
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    args = parser.parse_args(argv)

    data = json.loads(FACTS.read_text(encoding="utf-8"))
    problems = validate_facts(data)
    if problems:
        print("FAIL facts.json:")
        for problem in problems:
            print(f"- {problem}")
        return 1
    if args.dry_run:
        planned = {
            "n8n_templates": len(data["n8n_templates"]),
            "n8n_pricing": 1,
            "justoneapi": 1,
            "github_pages_and_readmes": len(data["github_repos"]) * 2,
            "openagentskill_blog_and_articles": 1 + len(data["openagentskill"]["articles"]),
            "apify_actors": len(data["apify_actors"]),
            "gumroad_products": len(data["gumroad_products"]),
            "owned_pages": len(data["owned_pages"]),
        }
        result = {"ok": True, "mode": "dry-run", "guide": data["guide"], "planned_checks": planned,
                  "planned_total": sum(planned.values())}
        print(json.dumps(result, indent=2) if args.json else
              f"PASS dry-run: {result['planned_total']} planned checks across 8 groups")
        return 0

    checks: list[dict] = []
    checks.extend(check_n8n_template(item) for item in data["n8n_templates"])
    for key, kind in (("n8n_pricing", "n8n_pricing"), ("justoneapi", "justoneapi")):
        item = dict(data[key])
        item.setdefault("id", key)
        checks.append(check_text_page(kind, item))
    for repo in data["github_repos"]:
        checks.extend(check_github(repo))
    blog = {"id": "openagentskill-blog", "url": data["openagentskill"]["blog_url"],
            "text_contains": data["openagentskill"]["blog_text_contains"]}
    checks.append(check_text_page("blog_index", blog))
    for article in data["openagentskill"]["articles"]:
        checks.append(check_text_page("blog_article", article))
    for actor in data["apify_actors"]:
        check = check_text_page("apify_actor", actor)
        check["detail"] = f"developer {actor['developer']}; {check['detail']}"
        checks.append(check)
    checks.extend(check_gumroad(item) for item in data["gumroad_products"])
    for page in data["owned_pages"]:
        checks.append(check_text_page("owned_page", page))

    ok = all(check["ok"] for check in checks)
    report = {
        "ok": ok,
        "mode": "live",
        "verified_on": data["guide"]["verified_on"],
        "checked": len(checks),
        "checks": checks,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for check in checks:
            print(f"{'PASS' if check['ok'] else 'FAIL'} {check['kind']} {check['id']}: {check['detail']}")
        print(f"{'PASS' if ok else 'FAIL'} {sum(c['ok'] for c in checks)}/{len(checks)} live checks")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
