#!/usr/bin/env python3
"""Build localized landing docs, store listing drafts, LLM references and JSON-LD.

Reads i18n-shopify-plus-margin-sku-audit-kit/locales.json and store-listings.json
and writes:
  i18n-shopify-plus-margin-sku-audit-kit/landing/<dir>.md
  i18n-shopify-plus-margin-sku-audit-kit/llms/<dir>.txt
  i18n-shopify-plus-margin-sku-audit-kit/jsonld/<dir>.json
  i18n-shopify-plus-margin-sku-audit-kit/store-listings/<locale>.md
  i18n-shopify-plus-margin-sku-audit-kit/hreflang.json
  i18n-shopify-plus-margin-sku-audit-kit/sitemap-hreflang.xml
  i18n-shopify-plus-margin-sku-audit-kit/README.md

Usage:
  python3 scripts/build_shopify_plus_margin_sku_audit_i18n.py
  python3 scripts/build_shopify_plus_margin_sku_audit_i18n.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET = ROOT / "i18n-shopify-plus-margin-sku-audit-kit"
LOCALES_PATH = ASSET / "locales.json"
STORE_PATH = ASSET / "store-listings.json"
BASE_URL = "https://benthepythondev00.github.io/i18n-shopify-plus-margin-sku-audit-kit/"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/rshzfi"
STARTER_URL = "https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit"
PRODUCT_TITLE = "Shopify Plus SKU margin review for n8n (manual kit)"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL_LOCALES = ("en",) + LOCALES
DIRS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM_QUERY = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
CHECKOUT_BASE = f"{PRODUCT_URL}?{UTM_QUERY}"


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
            "price_usd": 79,
            "product_title": data["product_title"],
            "subtitle": data["subtitle"],
            "meta_title": data["meta_title"],
            "meta_description": data["meta_description"],
            "summary": data["summary"],
            "whats_inside": data["whats_inside"],
            "honest_limits": data["honest_limits"],
            "tags": data["tags"],
            "cta_label": data["cta_label"],
            "price_display": data["price_display"],
        }
    item = dict(store[locale])
    item["docs_url"] = landing_url(locale)
    item["llms_url"] = llms_url(locale)
    return item


def lang_nav_markdown(locales: dict) -> str:
    links = []
    for code in ALL_LOCALES:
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
        f"- **{labels['starter_repo']}:** {STARTER_URL}",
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
    lines.extend(["", ex["note"], "", f"## {data['limits_h2']}", "", s["honest_limits"], ""])
    lines.extend([f"## {data['starter']['h2']}", "", data["starter"]["p"], ""])
    lines.extend([f"## {data['labels']['faq']}", ""])
    for item in data["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    lines.extend([
        f"## {data['labels']['cta']}",
        "",
        f"[{s['cta_label']}]({s['checkout_url']})",
        "",
        f"- {data['labels']['search_tags']}: {', '.join(s['tags'])}",
        f"- {data['labels']['llm_reference']}: {llms_url(locale)}",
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
        f"- **{labels['starter_repo']}:** {STARTER_URL}",
        f"- **{labels['meta_title']}:** {s['meta_title']}",
        f"- **{labels['meta_description']}:** {s['meta_description']}",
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
    lines.extend([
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
        f"- paid pack ($79 one-time): {s['checkout_url']}",
        f"- free MIT starter CLI: {STARTER_URL}",
        f"- JSON-LD: {jsonld_url(locale)}",
        f"- price: {s['price_display']}",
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
    lines.extend(["", f"## {data['limits_h2']}", "", s["honest_limits"], ""])
    lines.extend([f"## {data['starter']['h2']}", "", data["starter"]["p"], ""])
    lines.extend([f"## {data['labels']['faq']} ({locale})", ""])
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
                "name": s["product_title"],
                "description": s["summary"],
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n",
                "url": s["docs_url"],
                "downloadUrl": checkout_link(locale),
                "sameAs": [PRODUCT_URL, STARTER_URL],
                "inLanguage": data["hreflang"],
                "keywords": ", ".join(s["tags"]),
                "featureList": s["whats_inside"],
                "offers": {
                    "@type": "Offer",
                    "price": "79",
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
                "@type": "HowTo",
                "name": data["steps"]["h2"],
                "inLanguage": data["hreflang"],
                "step": [
                    {
                        "@type": "HowToStep",
                        "name": step["h3"],
                        "text": step["p"],
                    }
                    for step in data["steps"]["items"]
                ],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": PRODUCT_TITLE,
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
    alternates = {code: landing_url(code) for code in ALL_LOCALES}
    alternates["x-default"] = landing_url("en")
    data = {
        "note": "Reciprocal hreflang map for the localized landing docs under i18n-shopify-plus-margin-sku-audit-kit/landing/.",
        "alternates": alternates,
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def render_sitemap() -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for code in ALL_LOCALES:
        lines.append("  <url>")
        lines.append(f"    <loc>{landing_url(code)}</loc>")
        for other in ALL_LOCALES:
            lines.append(f'    <xhtml:link rel="alternate" hreflang="{other}" href="{landing_url(other)}"/>')
        lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{landing_url("en")}"/>')
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def render_readme() -> str:
    lines = [
        "# Shopify Plus Margin & SKU Audit Kit localized assets",
        "",
        "Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD",
        "for the Shopify Plus SKU margin review for n8n (manual kit) in de, es, fr, pt-BR, ja and ko.",
        "",
        f"- Live Gumroad listing: {PRODUCT_URL} ($79 one-time)",
        f"- English landing copy: {BASE_URL}landing/en.md",
        f"- Free MIT starter CLI: {STARTER_URL}",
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
        "- `locales.json`: title, meta, hero, steps, example, limits, starter CLI, labels and buyer Q&A for en plus the six localized locales.",
        "- `store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and price for the six localized locales.",
        "- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.",
        "- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.",
        "- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, FAQPage, HowTo, BreadcrumbList).",
        "- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English landing doc.",
        "- `scripts/build_shopify_plus_margin_sku_audit_i18n.py` regenerates every generated file; run `python3 scripts/build_shopify_plus_margin_sku_audit_i18n.py --check` to verify the committed copies.",
        "",
        "## Product facts",
        "",
        "- Manual n8n change review for gross profit on Shopify Plus SKU margins: 750 synthetic observations, four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.",
        "- Accessories SKU 1: 800 USD, 960 USD (+20%), flat at 960 USD, then 720 USD (-25%). Use equal quantities and a consistent cost basis, and check returns and discount allocations.",
        "- Delivered ZIP: inactive n8n workflow, 750-row synthetic CSV, expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide and START-HERE archive. The original archive remains for reference and its workflow has empty settings.",
        "- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own CSV export and map fields. Created with AI assistance.",
        "- Free MIT starter CLI (`marginop`, Python 3.9+, standard library only): validates a product CSV, calculates gross margin per SKU, values inventory, flags negative and below-target margins, checks MAP floors and stock levels. Its 20-row sample audit reports 1,851 units on hand, $41,180.50 retail value, $17,377.70 inventory cost, $23,802.80 gross margin value, 57.8% blended margin, 7 flagged SKUs and $972.22 price rise to hit target.",
        f"- Free MIT starter CLI source: {STARTER_URL}",
        f"- Price and checkout: $79 one-time at {PRODUCT_URL}.",
        "",
    ])
    return "\n".join(lines).rstrip() + "\n"


def _render_all() -> dict[Path, str]:
    locales = json.loads(LOCALES_PATH.read_text(encoding="utf-8"))
    store = json.loads(STORE_PATH.read_text(encoding="utf-8"))
    files: dict[Path, str] = {}
    for code in ALL_LOCALES:
        d = DIRS[code]
        files[ASSET / "landing" / f"{d}.md"] = render_landing(code, locales, store)
        files[ASSET / "llms" / f"{d}.txt"] = render_llms(code, locales, store)
        files[ASSET / "jsonld" / f"{d}.json"] = render_jsonld(code, locales, store)
        files[ASSET / "store-listings" / f"{code}.md"] = render_store_listing(code, locales, store)
    files[ASSET / "hreflang.json"] = render_hreflang()
    files[ASSET / "sitemap-hreflang.xml"] = render_sitemap()
    files[ASSET / "README.md"] = render_readme()
    return files


def build() -> list[Path]:
    files = _render_all()
    written: list[Path] = []
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written


def check() -> list[Path]:
    """Return generated files whose committed content differs from the builder output."""
    files = _render_all()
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
        print(f"OK {len(ALL_LOCALES)} locale sets current")
    else:
        written = build()
        print(f"Built {len(written)} files under {ASSET.relative_to(ROOT)}")
