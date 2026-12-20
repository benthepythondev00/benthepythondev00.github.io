#!/usr/bin/env python3
"""Build the localized landing docs, store listings, llms references and JSON-LD.

Reads i18n/locales.json and i18n/store-listings.json and writes:
  i18n/store-listings/<locale>.md
  i18n/landing/<slug>.md
  i18n/llms/<slug>.txt
  i18n/jsonld/<slug>.json
  i18n/hreflang.json
  i18n/sitemap-hreflang.xml
  i18n/README.md

Usage:
  python3 scripts/build_i18n_docs.py
  python3 scripts/build_i18n_docs.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / "i18n"
LOCALES_PATH = I18N / "locales.json"
STORE_PATH = I18N / "store-listings.json"
ALL_LOCALES = ("en", "de", "es", "fr", "pt-BR", "ja", "ko")
TARGET_LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
BASE_URL = "https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/"
I18N_URL = BASE_URL + "i18n/"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/hngpcu"
RELATED_API_URL = "https://api.market/store/benthepythondev/instagram-video-downloader"
RELATED_APIFY_URL = "https://apify.com/benthepythondev/instagram-video-downloader"
CHECKOUT_QUERY = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="


def locale_dir(locale: str) -> str:
    return SLUGS[locale]


def landing_url(locale: str) -> str:
    return f"{I18N_URL}landing/{locale_dir(locale)}.md"


def store_listing_url(locale: str) -> str:
    return f"{I18N_URL}store-listings/{locale}.md"


def llms_url(locale: str) -> str:
    return f"{I18N_URL}llms/{locale_dir(locale)}.txt"


def checkout_url(locale: str) -> str:
    return f"{PRODUCT_URL}?{CHECKOUT_QUERY}{locale}"


def language_links(locales: dict) -> str:
    return " | ".join(
        f"[{locales[locale]['native_name']}]({landing_url(locale)})"
        for locale in ALL_LOCALES
    )


def render_store_listing(locale: str, store: dict) -> str:
    data = store[locale]
    labels = data["labels"]
    lines = [
        f"# {data['product_title']} ({locale})",
        "",
        f"- **{labels['locale']}:** `{locale}` ({data['native_name']})",
        f"- **{labels['product_url']}:** {checkout_url(locale)}",
        f"- **{labels['price']}:** {data['price_display']}",
        f"- **{labels['docs_url']}:** {landing_url(locale)}",
        f"- **{labels['llms']}:** {llms_url(locale)}",
        f"- **{labels['english_copy']}:** {landing_url('en')}",
        f"- **{labels['meta_title']}:** {data['meta_title']}",
        f"- **{labels['meta_description']}:** {data['meta_description']}",
        "",
        f"## {labels['subtitle']}",
        "",
        data["subtitle"],
        "",
        f"## {labels['store_description']}",
        "",
        data["summary"],
        "",
        f"### {labels['included']}",
        "",
    ]
    lines.extend(f"- {item}" for item in data["whats_inside"])
    lines.extend([
        "",
        f"### {labels['limits']}",
        "",
        data["honest_limits"],
        "",
        f"## {labels['cta']}",
        "",
        f"[{data['cta_label']}]({checkout_url(locale)})",
        "",
        f"## {labels['search_tags']}",
        "",
        ", ".join(data["tags"]),
        "",
        f"## {labels['faq']} ({locale})",
        "",
    ])
    for item in data["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"


def render_landing(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    labels = s["labels"]
    lines = [
        f"# {data['hero']['h1']}",
        "",
        f"> {data['og_description']}",
        "",
        f"- **{labels['locale']}:** `{locale}` ({data['native_name']})",
        f"- **{labels['product_url']}:** {checkout_url(locale)}",
        f"- **{labels['price']}:** {s['price_display']}",
        f"- **{labels['docs_url']}:** {landing_url(locale)}",
        f"- **{labels['english_copy']}:** {landing_url('en')}",
        f"- **{labels['store_listing']}:** {store_listing_url(locale)}",
        f"- **{labels['llms']}:** {llms_url(locale)}",
        f"- **{data['lang_nav_label']}:** {language_links(locales)}",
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
    lines.extend([
        "",
        f"## {data['example']['h2']}",
        "",
        data["example"]["p1"],
        "",
        data["example"]["p2"],
        "",
        f"## {data['quickstart']['h2']}",
        "",
    ])
    for step in data["quickstart"]["steps"]:
        lines.extend([f"### {step['h3']}", "", step["p"], ""])
    lines.extend([f"## {data['limits']['h2']}", ""])
    lines.extend(f"- {item}" for item in data["limits"]["items"])
    lines.extend(["", f"## {labels['faq']} ({locale})", ""])
    for item in s["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    lines.extend([
        f"## {data['cta']['h2']}",
        "",
        data["cta"]["p"],
        "",
        f"- **{data['cta']['primary']}:** {checkout_url(locale)}",
        f"- **{data['cta']['secondary']}:** {landing_url('en')}",
        "",
        data["footer"]["note"],
    ])
    return "\n".join(lines) + "\n"


def render_llms(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    labels = s["labels"]
    lines = [
        f"# {s['product_title']}",
        "",
        f"> {s['meta_description']}",
        "",
        f"- locale: {locale} ({s['native_name']})",
        f"- docs: {landing_url(locale)}",
        f"- store listing: {store_listing_url(locale)}",
        f"- English copy: {landing_url('en')}",
        f"- paid pack ($59 one-time): {checkout_url(locale)}",
        "- requirements: n8n for the workflow, spreadsheet or Notion for the worksheet",
        "",
        f"## {labels['store_description']}",
        "",
        s["summary"],
        "",
        f"## {labels['included']}",
        "",
    ]
    lines.extend(f"- {item}" for item in s["whats_inside"])
    lines.extend([
        "",
        f"## {data['quickstart']['h2']}",
        "",
    ])
    for step in data["quickstart"]["steps"]:
        lines.extend([f"### {step['h3']}", "", step["p"], ""])
    lines.extend([f"## {labels['limits']}", "", s["honest_limits"], ""])
    lines.extend([f"## {labels['search_tags']}", "", ", ".join(s["tags"]), ""])
    lines.extend([f"## {labels['faq']} ({locale})", ""])
    for item in s["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    return "\n".join(lines).rstrip() + "\n"


def render_jsonld(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    page_url = landing_url(locale)
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": data["meta_title"],
                "description": data["meta_description"],
                "url": page_url,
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
                "description": s["meta_description"],
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n",
                "url": page_url,
                "inLanguage": data["hreflang"],
                "offers": {
                    "@type": "Offer",
                    "price": "59",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": checkout_url(locale),
                },
                "featureList": list(s["whats_inside"]),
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
                        "item": page_url,
                    },
                ],
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2) + "\n"


def alternates() -> dict[str, str]:
    out = {locale: landing_url(locale) for locale in ALL_LOCALES}
    out["x-default"] = landing_url("en")
    return out


def render_hreflang() -> tuple[str, str]:
    alts = alternates()
    hreflang = json.dumps({
        "note": "English source landing copy lives at i18n/landing/en.md. Localized landing copy lives under i18n/landing/<locale>.md.",
        "alternates": alts,
    }, ensure_ascii=False, indent=2) + "\n"
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for locale in ALL_LOCALES:
        lines.append("  <url>")
        lines.append(f"    <loc>{alts[locale]}</loc>")
        for alt_code, alt_url in alts.items():
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="{alt_code}" href="{alt_url}"/>'
            )
        lines.append("  </url>")
    lines.append("</urlset>")
    return hreflang, "\n".join(lines) + "\n"


def render_index(locales: dict, store: dict) -> str:
    lines = [
        "# Instagram Video Downloader Ops Pack localized assets",
        "",
        "Localized metadata, landing copy, store listing drafts and LLM reference files for the",
        "Instagram Video Downloader Ops Pack in de, es, fr, pt-BR, ja and ko, with English source files.",
        "",
        "| Locale | hreflang | Landing copy | Store listing | LLM reference | JSON-LD |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for locale in ALL_LOCALES:
        info = locales[locale]
        slug = locale_dir(locale)
        lines.append(
            f"| {info['native_name']} (`{locale}`) | `{info['hreflang']}` | "
            f"[landing/{slug}.md](landing/{slug}.md) | "
            f"[store-listings/{locale}.md](store-listings/{locale}.md) | "
            f"[llms/{slug}.txt](llms/{slug}.txt) | "
            f"[jsonld/{slug}.json](jsonld/{slug}.json) |"
        )
    lines.extend([
        "",
        "## Files",
        "",
        "- `locales.json`: metadata and landing copy strings for en plus the six localized locales.",
        "- `store-listings.json`: localized product title, subtitle, meta title, meta description,",
        "  summary, included items, limits, tags, CTA labels and buyer questions and answers.",
        "- `store-listings/<locale>.md`: generated store listing drafts with the checkout link",
        "  carrying `utm_source=i18n_listing`, `utm_medium=localized_store`,",
        "  `utm_campaign=factory_bundles` and `utm_content=<locale>`.",
        "- `landing/<slug>.md` and `llms/<slug>.txt`: generated localized landing copy and",
        "  LLM reference documents built from `locales.json` and `store-listings.json`.",
        "- `jsonld/<slug>.json`: localized Schema.org JSON-LD graph (WebPage,",
        "  SoftwareApplication, HowTo, FAQPage, BreadcrumbList) for the landing copy.",
        "- `hreflang.json` and `sitemap-hreflang.xml`: full reciprocal alternate set for en plus",
        "  the six localized landing pages, with x-default pointing at the English landing copy.",
        "- `scripts/build_i18n_docs.py` in the parent folder regenerates every generated file;",
        "  run `python3 scripts/build_i18n_docs.py --check` to verify the committed copies.",
        "",
        "## Source product",
        "",
        f"- English landing copy: {landing_url('en')}",
        f"- Paid Instagram Video Downloader Ops Pack ($59 one-time): {PRODUCT_URL}",
        f"- Related live API (separate product): {RELATED_API_URL}",
        f"- Related live Apify actor (separate product): {RELATED_APIFY_URL}",
        "- Live English buyer guide (GitHub Pages, noindex): https://benthepythondev00.github.io/packs/short-video-rights-and-archive-checks/",
        "- Sample verification: `python3 scripts/verify_sample.py`",
        "",
    ])
    return "\n".join(lines)


def expected_outputs() -> dict[Path, str]:
    locales = json.loads(LOCALES_PATH.read_text(encoding="utf-8"))
    store = json.loads(STORE_PATH.read_text(encoding="utf-8"))
    if tuple(locales) != ALL_LOCALES or tuple(store) != ALL_LOCALES:
        raise ValueError("locales.json and store-listings.json must contain en plus the six target locales")
    for locale in ALL_LOCALES:
        stored = store[locale]
        if (stored["docs_url"], stored["llms_url"], stored["checkout_url"]) != (
            landing_url(locale), llms_url(locale), checkout_url(locale)
        ):
            raise ValueError(f"stored URLs differ from generated URLs for {locale}")
    out: dict[Path, str] = {}
    for locale in ALL_LOCALES:
        slug = locale_dir(locale)
        out[I18N / "store-listings" / f"{locale}.md"] = render_store_listing(locale, store)
        out[I18N / "landing" / f"{slug}.md"] = render_landing(locale, locales, store)
        out[I18N / "llms" / f"{slug}.txt"] = render_llms(locale, locales, store)
        out[I18N / "jsonld" / f"{slug}.json"] = render_jsonld(locale, locales, store)
    hreflang, sitemap = render_hreflang()
    out[I18N / "hreflang.json"] = hreflang
    out[I18N / "sitemap-hreflang.xml"] = sitemap
    out[I18N / "README.md"] = render_index(locales, store)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Fail when a generated file is stale")
    args = parser.parse_args(argv)
    outputs = expected_outputs()
    changed = []
    for path, content in sorted(outputs.items()):
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        changed.append(path)
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    if args.check and changed:
        for path in changed:
            print(f"stale: {path.relative_to(ROOT)}", file=sys.stderr)
        return 1
    print(json.dumps({"checked" if args.check else "written": len(outputs), "changed": len(changed)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
