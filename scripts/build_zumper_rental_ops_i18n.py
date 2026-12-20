#!/usr/bin/env python3
"""Build the Zumper Rental Ops Pack localization asset.

Reads i18n-zumper-rental-ops-pack/locales.json and store-listings.json and writes:
  i18n-zumper-rental-ops-pack/landing/<dir>.md
  i18n-zumper-rental-ops-pack/llms/<dir>.txt
  i18n-zumper-rental-ops-pack/jsonld/<dir>.json
  i18n-zumper-rental-ops-pack/store-listings/<locale>.md
  i18n-zumper-rental-ops-pack/hreflang.json
  i18n-zumper-rental-ops-pack/sitemap-hreflang.xml
  i18n-zumper-rental-ops-pack/README.md

Usage:
  python3 scripts/build_zumper_rental_ops_i18n.py
  python3 scripts/build_zumper_rental_ops_i18n.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET = ROOT / "i18n-zumper-rental-ops-pack"
LOCALES_PATH = ASSET / "locales.json"
STORE_PATH = ASSET / "store-listings.json"
BASE_URL = "https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/qulzg"
STARTER_URL = "https://github.com/benthepythondev00/zumper-rental-ops-pack-starter"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL_LOCALES = ("en",) + LOCALES
DIRS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM_QUERY = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
CHECKOUT_BASE = f"{PRODUCT_URL}?{UTM_QUERY}"


def checkout_link(locale: str) -> str:
    return f"{CHECKOUT_BASE}{locale}"


def landing_url(locale: str) -> str:
    return f"{BASE_URL}landing/{DIRS[locale]}.md"


def llms_url(locale: str) -> str:
    return f"{BASE_URL}llms/{DIRS[locale]}.txt"


def jsonld_url(locale: str) -> str:
    return f"{BASE_URL}jsonld/{DIRS[locale]}.json"


def store_listing_url(locale: str) -> str:
    return f"{BASE_URL}store-listings/{'en' if locale == 'en' else locale}.md"


def lang_nav_markdown(locales: dict) -> str:
    return " | ".join(
        f"[{locales[code]['native_name']}]({landing_url(code)})" for code in ALL_LOCALES
    )


def render_landing(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    labels = s["labels"]
    lines = [
        f"# {data['title']}",
        "",
        f"> {data['meta_description']}",
        "",
        f"- **{labels['meta_title']}:** {s['meta_title']}",
        f"- **{labels['meta_description']}:** {s['meta_description']}",
        f"- **{data['lang_nav_label']}:** {lang_nav_markdown(locales)}",
        f"- **{labels['price']}:** {s['price_display']}",
        f"- **{labels['product_url']}:** {checkout_link(locale)}",
        f"- **{labels['store_listing']}:** {store_listing_url(locale)}",
        f"- **{labels['llms']}:** {llms_url(locale)}",
        "",
        data["hero"]["lede"],
        "",
        f"**{data['hero']['notes']}**",
        "",
        f"## {data['what']['h2']}",
        "",
        data["what"]["answer"],
        "",
        f"### {data['what']['files_h3']}",
        "",
    ]
    lines.extend(f"- {item}" for item in s["whats_inside"])
    ex = data["example"]
    lines.extend(["", f"## {ex['h2']}", "", ex["p1"], "", ex["p2"], "", f"## {data['quickstart']['h2']}", ""])
    for step in data["quickstart"]["steps"]:
        lines.extend([f"### {step['h3']}", "", step["p"], ""])
    lines.extend([f"## {data['limits']['h2']}", ""])
    lines.extend(f"- {item}" for item in data["limits"]["items"])
    lines.extend(["", f"## {labels['faq']} ({locale})", ""])
    for item in s["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    lines.extend(
        [
            f"## {data['cta']['h2']}",
            "",
            data["cta"]["p"],
            "",
            f"- **{data['cta']['primary']}:** {checkout_link(locale)}",
            f"- **{labels['search_tags']}:** {', '.join(s['tags'])}",
            f"- **{labels['llms']}:** {llms_url(locale)}",
            f"- **{labels['starter_cli']}:** {STARTER_URL}",
            f"- JSON-LD: {jsonld_url(locale)}",
            "",
            data["footer"]["note"],
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def render_store_listing(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    labels = s["labels"]
    lines = [
        f"# {s['product_title']} ({locale})",
        "",
        f"- **{labels['locale']}:** `{locale}` ({data['native_name']})",
        f"- **{labels['product_url']}:** {checkout_link(locale)}",
        f"- **{labels['price']}:** {s['price_display']}",
        f"- **{labels['docs_url']}:** {landing_url(locale)}",
        f"- **{labels['llms']}:** {llms_url(locale)}",
        f"- **{labels['starter_cli']}:** {STARTER_URL}",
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
    lines.extend(
        [
            "",
            f"### {labels['limits']}",
            "",
            s["honest_limits"],
            "",
            f"## {labels['cta']}",
            "",
            f"[{s['cta_label']}]({checkout_link(locale)})",
            "",
            f"## {labels['search_tags']}",
            "",
            ", ".join(s["tags"]),
            "",
            f"## {labels['faq']} ({locale})",
            "",
        ]
    )
    for item in s["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    return "\n".join(lines).rstrip() + "\n"


def render_llms(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    lines = [
        f"# {s['product_title']}",
        "",
        f"> {s['meta_description']}",
        "",
        f"- locale: {locale} ({data['native_name']})",
        f"- landing: {landing_url(locale)}",
        f"- store listing: {store_listing_url(locale)}",
        f"- paid pack ($99 one-time): {checkout_link(locale)}",
        f"- JSON-LD: {jsonld_url(locale)}",
        f"- free MIT starter CLI: {STARTER_URL}",
        "",
        f"## {data['what']['h2']}",
        "",
        data["what"]["answer"],
        "",
        f"## {s['labels']['included']}",
        "",
    ]
    lines.extend(f"- {item}" for item in s["whats_inside"])
    ex = data["example"]
    lines.extend(["", f"## {ex['h2']}", "", ex["p1"], "", ex["p2"], ""])
    lines.extend([f"## {data['limits']['h2']}", ""])
    lines.extend(f"- {item}" for item in data["limits"]["items"])
    lines.extend(["", f"## {s['labels']['faq']} ({locale})", ""])
    for item in s["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    lines.extend([f"## {s['labels']['search_tags']}", "", ", ".join(s["tags"]), ""])
    return "\n".join(lines).rstrip() + "\n"


def render_jsonld(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": s["meta_title"],
                "description": s["meta_description"],
                "url": landing_url(locale),
                "inLanguage": data["hreflang"],
                "isPartOf": {
                    "@type": "WebSite",
                    "url": "https://benthepythondev00.github.io/",
                    "name": "benthepythondev00.github.io",
                },
            },
            {
                "@type": "SoftwareApplication",
                "name": s["product_title"],
                "description": s["summary"],
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n",
                "url": landing_url(locale),
                "inLanguage": data["hreflang"],
                "keywords": ", ".join(s["tags"]),
                "featureList": s["whats_inside"],
                "offers": {
                    "@type": "Offer",
                    "price": "99",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": checkout_link(locale),
                },
                "sameAs": [STARTER_URL],
            },
            {
                "@type": "HowTo",
                "name": data["quickstart"]["h2"],
                "description": s["summary"],
                "inLanguage": data["hreflang"],
                "step": [
                    {
                        "@type": "HowToStep",
                        "position": index,
                        "name": step["h3"],
                        "text": step["p"],
                    }
                    for index, step in enumerate(data["quickstart"]["steps"], 1)
                ],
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
                    for item in s["faqs"]
                ],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": "benthepythondev00.github.io",
                        "item": "https://benthepythondev00.github.io/",
                    },
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": s["product_title"],
                        "item": landing_url(locale),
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
        "note": "Reciprocal hreflang map for the localized landing docs under i18n-zumper-rental-ops-pack/landing/.",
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
    names = {
        "de": "Deutsch",
        "es": "Español",
        "fr": "Français",
        "pt-BR": "Português (BR)",
        "ja": "日本語",
        "ko": "한국어",
    }
    lines = [
        "# Zumper Rental Ops Pack localized assets",
        "",
        "Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD",
        "for the Zumper rent revision review for n8n (manual kit) in de, es, fr, pt-BR, ja and ko.",
        "",
        f"- Live Gumroad listing: {PRODUCT_URL} ($99 one-time)",
        f"- English landing copy: {BASE_URL}landing/en.md",
        f"- Free MIT starter CLI: {STARTER_URL}",
        "",
        "| Locale | hreflang | Landing copy | Store listing | LLM reference | JSON-LD |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for code in LOCALES:
        d = DIRS[code]
        lines.append(
            f"| {names[code]} (`{code}`) | `{code}` | [landing/{d}.md](landing/{d}.md) | "
            f"[store-listings/{code}.md](store-listings/{code}.md) | [llms/{d}.txt](llms/{d}.txt) | "
            f"[jsonld/{d}.json](jsonld/{d}.json) |"
        )
    lines.extend(
        [
            "",
            "English source copy: [landing/en.md](landing/en.md), [store-listings/en.md](store-listings/en.md), [llms/en.txt](llms/en.txt), [jsonld/en.json](jsonld/en.json).",
            "",
            "## Files",
            "",
            "- `locales.json`: title, meta, hero, steps, example, limits, CTA and footer for en plus the six localized locales.",
            "- `store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA, labels and buyer Q&A.",
            "- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.",
            "- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.",
            "- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, HowTo, FAQPage, BreadcrumbList).",
            "- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English landing doc.",
            "- `scripts/build_zumper_rental_ops_i18n.py` regenerates every generated file; run `python3 scripts/build_zumper_rental_ops_i18n.py --check` to verify the committed copies.",
            "",
            "## Product facts",
            "",
            "- Live Gumroad facts checked on 2026-12-20: title \"Zumper rent revision review for n8n (manual kit)\", $99 one-time (price_cents 9900, USD), ZIP attachments count 2 total 14,097 bytes, 0 ratings.",
            "- Manual n8n change review for monthly rent: 600 synthetic observations (300 flags across the full file), four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.",
            "- Harbor studio 1 example: 1,800 USD, 2,160 (+20%), flat, then 1,620 (-25%).",
            "- Delivered START-HERE ZIP: review_workflow.json, observations.csv (600 rows), expected.csv, review_queue.csv, time_budget.csv and START_HERE.md. The original archive remains for reference and its workflow has empty settings.",
            "- Time budget: 120 reviews, 5 minutes saved each, 30 USD per hour and 50 USD costs give 250 USD net via the =B2*B3/60*B4-B5 formula.",
            "- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own CSV export and map fields.",
            f"- Price and checkout: $99 one-time at {PRODUCT_URL}.",
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def expected_files() -> dict[Path, str]:
    locales = json.loads(LOCALES_PATH.read_text(encoding="utf-8"))
    store = json.loads(STORE_PATH.read_text(encoding="utf-8"))
    if tuple(locales) != ALL_LOCALES or tuple(store) != ALL_LOCALES:
        raise ValueError("locales.json and store-listings.json must contain en plus the six target locales")
    out: dict[Path, str] = {}
    for code in ALL_LOCALES:
        d = DIRS[code]
        out[ASSET / "landing" / f"{d}.md"] = render_landing(code, locales, store)
        out[ASSET / "llms" / f"{d}.txt"] = render_llms(code, locales, store)
        out[ASSET / "jsonld" / f"{d}.json"] = render_jsonld(code, locales, store)
        out[ASSET / "store-listings" / f"{code}.md"] = render_store_listing(code, locales, store)
    out[ASSET / "hreflang.json"] = render_hreflang()
    out[ASSET / "sitemap-hreflang.xml"] = render_sitemap()
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Fail when a generated file is stale")
    args = parser.parse_args(argv)
    outputs = expected_files()
    changed = []
    for path, content in sorted(outputs.items()):
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        changed.append(path)
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    readme = ASSET / "README.md"
    if args.check:
        if not readme.is_file() or readme.read_text(encoding="utf-8") != render_readme():
            changed.append(readme)
        if changed:
            for path in changed:
                print(f"STALE {path.relative_to(ROOT)}", file=sys.stderr)
            return 1
        print(f"OK {len(ALL_LOCALES)} locale sets current")
        return 0
    readme.write_text(render_readme(), encoding="utf-8")
    print(json.dumps({"written": len(outputs) + 1, "changed": len(changed) + 1}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
