#!/usr/bin/env python3
"""Build localized landing docs, store listing drafts, LLM references and JSON-LD.

Reads i18n-local-seo-aeo-agency-audit-pack/locales.json and store-listings.json
and writes:
  i18n-local-seo-aeo-agency-audit-pack/landing/<dir>.md
  i18n-local-seo-aeo-agency-audit-pack/llms/<dir>.txt
  i18n-local-seo-aeo-agency-audit-pack/jsonld/<dir>.json
  i18n-local-seo-aeo-agency-audit-pack/store-listings/<locale>.md
  i18n-local-seo-aeo-agency-audit-pack/hreflang.json
  i18n-local-seo-aeo-agency-audit-pack/sitemap-hreflang.xml
  i18n-local-seo-aeo-agency-audit-pack/README.md

Usage:
  python3 scripts/build_local_seo_i18n.py
  python3 scripts/build_local_seo_i18n.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET = ROOT / "i18n-local-seo-aeo-agency-audit-pack"
LOCALES_PATH = ASSET / "locales.json"
STORE_PATH = ASSET / "store-listings.json"
BASE_URL = "https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/pmtpup"
STARTER_URL = "https://github.com/benthepythondev00/oss-local-seo-aeo-agency-audit-pack"
ENGLISH_LANDING = "https://benthepythondev00.github.io/local-seo-aeo-agency-audit-pack/"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL = ("en", "de", "es", "fr", "pt-BR", "ja", "ko")
DIRS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM_QUERY = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
CHECKOUT_BASE = f"{PRODUCT_URL}?{UTM_QUERY}"
PRICE = "69"


def checkout_link(locale: str) -> str:
    return f"{CHECKOUT_BASE}{'en' if locale == 'en' else locale}"


def landing_url(locale: str) -> str:
    return f"{BASE_URL}landing/{DIRS[locale]}.md"


def llms_url(locale: str) -> str:
    return f"{BASE_URL}llms/{DIRS[locale]}.txt"


def jsonld_url(locale: str) -> str:
    return f"{BASE_URL}jsonld/{DIRS[locale]}.json"


def store_listing_url(locale: str) -> str:
    return f"{BASE_URL}store-listings/{'en' if locale == 'en' else locale}.md"


def localized_store(locales: dict, store: dict, locale: str) -> dict:
    """Return one merged store-listing record for any of the seven locales."""
    if locale == "en":
        data = locales["en"]
        return {
            "locale": "en",
            "native_name": "English",
            "docs_url": landing_url("en"),
            "llms_url": llms_url("en"),
            "checkout_url": checkout_link("en"),
            "price_usd": 69,
            "product_title": data["title"],
            "subtitle": data["meta_title"],
            "meta_title": data["meta_title"],
            "meta_description": data["meta_description"],
            "summary": data["what"]["p1"],
            "whats_inside": data["whats_inside"],
            "honest_limits": data["honest_limits"],
            "tags": [
                "local seo",
                "search traffic",
                "n8n workflow",
                "n8n template",
                "aeo",
                "search click review",
                "10 percent flag",
                "expected csv",
                "review worksheet",
                "notion",
                "time budget",
                "local seo agency",
            ],
            "cta_label": data["cta_label"],
            "price_display": data["price_display"],
        }
    item = dict(store[locale])
    item["docs_url"] = landing_url(locale)
    item["llms_url"] = llms_url(locale)
    return item


def lang_nav_markdown(locales: dict) -> str:
    links = []
    for code in ALL:
        name = locales[code]["native_name"]
        links.append(f"[{name}]({landing_url(code)})")
    return " | ".join(links)


def render_landing(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = localized_store(locales, store, locale)
    labels = data["labels"]
    lines = [
        f"# {data['title']}",
        "",
        f"> {data['meta_description']}",
        "",
        f"- **{labels['meta_title']}:** {s['meta_title']}",
        f"- **{labels['meta_description']}:** {s['meta_description']}",
        f"- **{labels['languages']}:** {lang_nav_markdown(locales)}",
        f"- **{labels['price']}:** {s['price_display']}",
        f"- **{labels['product_url']}:** {checkout_link(locale)}",
        f"- **{labels['store_listing']}:** {store_listing_url(locale)}",
        f"- **{labels['llm_reference']}:** {llms_url(locale)}",
        f"- **English landing:** {ENGLISH_LANDING}",
        "",
        data["hero_lede"],
        "",
        data["hero_notes"],
        "",
        f"## {data['what']['h2']}",
        "",
        data["what"]["p1"],
        "",
        data["what"]["p2"],
        "",
        f"## {data['inside_h2']}",
        "",
    ]
    lines.extend(f"- {item}" for item in s["whats_inside"])
    lines.extend(["", f"## {data['steps']['h2']}", ""])
    for step in data["steps"]["items"]:
        lines.extend([f"### {step['h3']}", "", step["p"], ""])
    ex = data["example"]
    lines.extend([f"## {ex['h2']}", "", ex["p"], ""])
    lines.append("| " + " | ".join(ex["table_head"]) + " |")
    lines.append("| " + " | ".join("---" for _ in ex["table_head"]) + " |")
    for row in ex["rows"]:
        lines.append("| " + " | ".join(row) + " |")
    lines.extend(["", ex["note"], ""])
    free = data["free"]
    lines.extend([
        f"## {free['h2']}",
        "",
        free["p"],
        "",
        "```bash",
        free["cmd"],
        "```",
        "",
        free["note"],
        "",
        f"- {labels['free_starter']}: {STARTER_URL}",
        "",
        f"## {data['limits_h2']}",
        "",
        s["honest_limits"],
        "",
        f"## {labels['faq']}",
        "",
    ])
    for item in data["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    lines.extend([
        f"## {labels['cta']}",
        "",
        f"[{s['cta_label']}]({s['checkout_url']})",
        "",
        f"- {labels['search_tags']}: {', '.join(s['tags'])}",
        f"- {labels['llm_reference']}: {llms_url(locale)}",
        f"- JSON-LD: {jsonld_url(locale)}",
        "",
    ])
    return "\n".join(lines).rstrip() + "\n"


def render_store_listing(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = localized_store(locales, store, locale)
    labels = data["labels"]
    lines = [
        f"# {s['product_title']} ({locale})",
        "",
        f"- **{labels['locale']}:** `{locale}` ({data['native_name']})",
        f"- **{labels['product_url']}:** {s['checkout_url']}",
        f"- **{labels['price']}:** {s['price_display']}",
        f"- **{labels['docs_url']}:** {s['docs_url']}",
        f"- **{labels['meta_title']}:** {s['meta_title']}",
        f"- **{labels['meta_description']}:** {s['meta_description']}",
        f"- **Starter repo:** {STARTER_URL}",
        "",
        f"## {labels['subtitle']}",
        "",
        s["subtitle"],
        "",
        f"## {labels['store_description']}",
        "",
        s["summary"],
        "",
        f"### {labels['included']}",
        "",
    ]
    lines.extend(f"- {item}" for item in s["whats_inside"])
    free = data["free"]
    lines.extend([
        "",
        f"### {labels['free_starter']}",
        "",
        free["p"],
        "",
        "```bash",
        free["cmd"],
        "```",
        "",
        free["note"],
        "",
        f"### {labels['limits']}",
        "",
        s["honest_limits"],
        "",
        f"## {labels['cta']}",
        "",
        f"[{s['cta_label']}]({s['checkout_url']})",
        "",
        f"## {labels['search_tags']}",
        "",
        ", ".join(s["tags"]),
        "",
        f"## {labels['faq']} ({locale})",
        "",
    ])
    for item in data["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    return "\n".join(lines).rstrip() + "\n"


def render_llms(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = localized_store(locales, store, locale)
    lines = [
        f"# {s['product_title']}",
        "",
        f"> {s['meta_description']}",
        "",
        f"- locale: {locale} ({data['native_name']})",
        f"- landing: {s['docs_url']}",
        f"- store listing: {store_listing_url(locale)}",
        f"- paid pack ($69 one-time): {s['checkout_url']}",
        f"- JSON-LD: {jsonld_url(locale)}",
        f"- price: {s['price_display']}",
        f"- free MIT starter repo: {STARTER_URL}",
        f"- English landing page: {ENGLISH_LANDING}",
        "",
        f"## {data['what']['h2']}",
        "",
        data["what"]["p1"],
        "",
        data["what"]["p2"],
        "",
        f"## {data['inside_h2']}",
        "",
    ]
    lines.extend(f"- {item}" for item in s["whats_inside"])
    free = data["free"]
    lines.extend([
        "",
        f"## {free['h2']}",
        "",
        free["p"],
        "",
        "```bash",
        free["cmd"],
        "```",
        "",
        free["note"],
        "",
        f"## {data['limits_h2']}",
        "",
        s["honest_limits"],
        "",
        f"## {data['labels']['faq']} ({locale})",
        "",
    ])
    for item in data["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    lines.extend([f"## {data['labels']['search_tags']}", "", ", ".join(s["tags"]), ""])
    return "\n".join(lines).rstrip() + "\n"


def render_jsonld(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = localized_store(locales, store, locale)
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": s["meta_title"],
                "description": s["meta_description"],
                "url": s["docs_url"],
                "inLanguage": data["hreflang"],
                "isPartOf": {
                    "@type": "WebSite",
                    "url": BASE_URL,
                    "name": "benthepythondev00.github.io",
                },
            },
            {
                "@type": "SoftwareApplication",
                "name": data["title"],
                "description": s["summary"],
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n",
                "url": s["docs_url"],
                "inLanguage": data["hreflang"],
                "keywords": ", ".join(s["tags"]),
                "featureList": s["whats_inside"],
                "offers": {
                    "@type": "Offer",
                    "price": PRICE,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": s["checkout_url"],
                },
            },
            {
                "@type": "FAQPage",
                "inLanguage": data["hreflang"],
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": item["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
                    }
                    for item in data["faqs"]
                ],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": "Local SEO search traffic review for n8n (manual kit)",
                        "item": PRODUCT_URL,
                    },
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": data["native_name"],
                        "item": s["docs_url"],
                    },
                ],
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2) + "\n"


def render_hreflang() -> str:
    alternates = {code: landing_url(code) for code in ALL}
    alternates["x-default"] = landing_url("en")
    data = {
        "note": "Reciprocal hreflang map for the localized landing docs under i18n-local-seo-aeo-agency-audit-pack/landing/.",
        "alternates": alternates,
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def render_sitemap() -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for code in ALL:
        lines.append("  <url>")
        lines.append(f"    <loc>{landing_url(code)}</loc>")
        for other in ALL:
            lines.append(f'    <xhtml:link rel="alternate" hreflang="{other}" href="{landing_url(other)}"/>')
        lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{landing_url("en")}"/>')
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def render_readme() -> str:
    lines = [
        "# Local SEO & AEO Agency Audit Pack localized assets",
        "",
        "Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD",
        "for the Local SEO search traffic review for n8n (manual kit) in de, es, fr, pt-BR, ja and ko.",
        "",
        f"- Live Gumroad listing: {PRODUCT_URL} ($69 one-time)",
        f"- English landing copy: {BASE_URL}landing/en.md",
        f"- English starter page: {ENGLISH_LANDING}",
        f"- Free MIT starter repo: {STARTER_URL}",
        "",
        "| Locale | hreflang | Landing copy | Store listing | LLM reference | JSON-LD |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    labels = {
        "de": "Deutsch",
        "es": "Español",
        "fr": "Français",
        "pt-BR": "Português (BR)",
        "ja": "日本語",
        "ko": "한국어",
    }
    for code in LOCALES:
        d = DIRS[code]
        lines.append(
            f"| {labels[code]} (`{code}`) | `{code}` | [landing/{d}.md](landing/{d}.md) | "
            f"[store-listings/{code}.md](store-listings/{code}.md) | [llms/{d}.txt](llms/{d}.txt) | "
            f"[jsonld/{d}.json](jsonld/{d}.json) |"
        )
    lines.extend([
        "",
        "English source copy: [landing/en.md](landing/en.md), [store-listings/en.md](store-listings/en.md), [llms/en.txt](llms/en.txt), [jsonld/en.json](jsonld/en.json).",
        "",
        "## Files",
        "",
        "- `locales.json`: title, meta, hero, steps, example, free starter section, limits labels and buyer Q&A for en plus the six localized locales.",
        "- `store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and price for the six localized locales.",
        "- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.",
        "- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.",
        "- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, FAQPage, BreadcrumbList).",
        "- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English landing doc.",
        "- `scripts/build_local_seo_i18n.py` regenerates every generated file; run `python3 scripts/build_local_seo_i18n.py --check` to verify the committed copies.",
        "",
        "## Product facts",
        "",
        "- Manual n8n change review for search clicks: 450 synthetic observations, four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.",
        "- Location landing page 1: 900 clicks, 1,080 (+20%), flat at 1,080, then 810 (-25%). Keep query group, country and device fixed and check impressions before attributing a change to ranking.",
        "- Delivered download: two ZIP files totaling 12,144 bytes as read from the live Gumroad product page on 2026-12-20, with an inactive n8n workflow, 450 synthetic observations, expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide and START-HERE archive. The original archive remains for reference and its workflow has empty settings.",
        "- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own CSV export and map fields. Created with AI assistance.",
        "- Free MIT starter CLI: local_audit.py scores a local business snapshot CSV for Local SEO (60 points) and AEO readiness (40 points) with Python 3.9+ and the standard library, plus a local read-only JSON API. The 12 fictional sample businesses average 67.0 / 100 (Local SEO 41.7 / 60, AEO 25.3 / 40).",
        f"- Price and checkout: $69 one-time at {PRODUCT_URL}.",
        "",
    ])
    return "\n".join(lines).rstrip() + "\n"


def _expected() -> dict[Path, str]:
    locales = json.loads(LOCALES_PATH.read_text(encoding="utf-8"))
    store = json.loads(STORE_PATH.read_text(encoding="utf-8"))
    expected: dict[Path, str] = {}
    for code in ALL:
        d = DIRS[code]
        expected[ASSET / "landing" / f"{d}.md"] = render_landing(code, locales, store)
        expected[ASSET / "llms" / f"{d}.txt"] = render_llms(code, locales, store)
        expected[ASSET / "jsonld" / f"{d}.json"] = render_jsonld(code, locales, store)
        expected[ASSET / "store-listings" / f"{code}.md"] = render_store_listing(code, locales, store)
    expected[ASSET / "hreflang.json"] = render_hreflang()
    expected[ASSET / "sitemap-hreflang.xml"] = render_sitemap()
    expected[ASSET / "README.md"] = render_readme()
    return expected


def build() -> list[Path]:
    files = _expected()
    written: list[Path] = []
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written


def check() -> list[Path]:
    files = _expected()
    stale: list[Path] = []
    for path, content in files.items():
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            stale.append(path)
    return stale


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify committed generated files match the builder output")
    args = parser.parse_args()
    if args.check:
        stale = check()
        if stale:
            for path in stale:
                print(f"STALE {path.relative_to(ROOT)}", file=sys.stderr)
            sys.exit(1)
        print(f"OK {len(ALL)} locale sets current")
    else:
        written = build()
        print(f"Built {len(written)} files under {ASSET.relative_to(ROOT)}")
