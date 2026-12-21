#!/usr/bin/env python3
"""Build the localized landing docs, store listings, and llms.txt files.

Reads i18n/locales.json and i18n/store-listings.json and writes:
  i18n/store-listings/<locale>.md
  i18n/landing/<dir>.md
  i18n/llms/<dir>.txt
  i18n/jsonld/<dir>.json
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
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / "i18n"
LOCALES_PATH = I18N / "locales.json"
STORE_PATH = I18N / "store-listings.json"
TARGET_LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
BASE_URL = "https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/"
STARTER_URL = "https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack"
PACK_URL = "https://benthepythondev.gumroad.com/l/zepsx"


def html_to_md(text: str) -> str:
    text = text.replace("{prefix}", BASE_URL)
    text = re.sub(r'<a href="([^"]+)">(.*?)</a>', r"[\2](\1)", text)
    text = re.sub(r"<code>(.*?)</code>", r"`\1`", text)
    text = re.sub(r"<strong>(.*?)</strong>", r"**\1**", text)
    text = re.sub(r"<em>(.*?)</em>", r"*\1*", text)
    text = re.sub(r"<[^>]+>", "", text)
    return text.replace("|", "\\|")


def locale_dir(locale: str, data: dict) -> str:
    return data.get("dir") or locale.lower()


def render_store_listing(locale: str, data: dict) -> str:
    labels = data["labels"]
    lines = [
        f"# {data['product_title']} ({locale})",
        "",
        f"- **{labels['locale']}:** `{locale}` ({data['native_name']})",
        f"- **{labels['product_url']}:** {data['checkout_url']}",
        f"- **{labels['price']}:** {data['price_display']}",
        f"- **{labels['docs_url']}:** {data['docs_url']}",
        f"- **{labels['starter_repo']}:** {STARTER_URL}",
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
        f"[{data['cta_label']}]({data['checkout_url']})",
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
    code = data["code"]
    lang_links = []
    for other, info in locales.items():
        if other == "en":
            href = BASE_URL
        else:
            href = f"{BASE_URL}i18n/landing/{locale_dir(other, info)}.md"
        lang_links.append(f"[{info['native_name']}]({href})")
    lines = [
        f"# {data['hero']['h1']}",
        "",
        f"> {data['description']}",
        "",
        f"- **{labels['meta_title']}:** {s['meta_title']}",
        f"- **{labels['meta_description']}:** {s['meta_description']}",
        f"- **{data['lang_nav_label']}:** {' | '.join(lang_links)}",
        "",
        data["hero"]["lede"],
        "",
        data["hero"]["notes"],
        "",
        f"## {data['what']['h2']}",
        "",
        html_to_md(data["what"]["answer"]),
        "",
        f"### {data['what']['col1_h3']}",
        "",
        html_to_md(data["what"]["col1_p1"]),
        "",
        html_to_md(data["what"]["col1_p2"]),
        "",
        f"### {data['what']['col2_h3']}",
        "",
    ]
    for name, desc in data["what"]["files"]:
        lines.append(f"- `{name}`: {desc}")
    lines.extend(["", f"## {data['quickstart']['h2']}", ""])
    for step in data["quickstart"]["steps"]:
        lines.extend([
            f"### {step['h3']}",
            "",
            html_to_md(step["p"]),
            "",
            "```bash",
            step["code"],
            "```",
            "",
        ])
        if step.get("after_p"):
            lines.extend([html_to_md(step["after_p"]), ""])
        if step.get("after_code"):
            lines.extend(["```json", step["after_code"], "```", ""])
    lines.extend([
        f"## {data['sample']['h2']}",
        "",
        html_to_md(data["sample"]["p1"]),
        "",
    ])
    for value, label in data["sample"]["stats"]:
        lines.append(f"- **{value}** {label}")
    lines.extend([
        "",
        f"### {data['sample']['caption']}",
        "",
        html_to_md(data["sample"]["p2"]),
        "",
        f"## {data['outputs']['h2']}",
        "",
        f"| {data['outputs']['col_cmd']} | {data['outputs']['col_out']} |",
        "| --- | --- |",
    ])
    for cmd, desc in data["outputs"]["rows"]:
        lines.append(f"| {html_to_md(cmd)} | {html_to_md(desc)} |")
    lines.extend([
        "",
        html_to_md(data["outputs"]["p"]),
        "",
        f"## {data['payback']['h2']}",
        "",
        html_to_md(data["payback"]["p1"]),
        "",
        f"| {data['payback']['col_metric']} | {data['payback']['col_val']} |",
        "| --- | --- |",
    ])
    for metric, value in data["payback"]["rows"]:
        lines.append(f"| {metric} | {value} |")
    lines.extend([
        "",
        html_to_md(data["payback"]["p2"]),
        "",
        f"## {data['limits']['h2']}",
        "",
    ])
    lines.extend(f"- {html_to_md(item)}" for item in data["limits"]["items"])
    lines.extend(["", f"## {data['faq']['h2']}", ""])
    for question, answer in data["faq"]["items"]:
        lines.extend([f"### {question}", "", html_to_md(answer), ""])
    lines.extend([
        f"## {data['cta']['h2']}",
        "",
        html_to_md(data["cta"]["p"]),
        "",
        f"- **{data['cta']['primary']}:** {s['checkout_url']}",
        f"- **{data['cta']['secondary']}:** {BASE_URL}",
        f"- **{labels['starter_repo']}:** {STARTER_URL}",
        f"- **{labels['docs_url']}:** {s['docs_url']}",
        f"- **{labels['store_description']}:** {BASE_URL}i18n/store-listings/{locale}.md",
        "",
        f"## {data['files']['h2']}",
        "",
    ])
    for name in (
        "job_ops.py",
        "README.md",
        "SKILL.md",
        "llms.txt",
        "openapi-3.1.json",
        "postman_collection.json",
        "apis.json",
        "context7.json",
        "LICENSE",
    ):
        lines.append(f"- [{name}]({BASE_URL}{name})")
    lines.extend(["", data["footer"]["note"]])
    return "\n".join(lines) + "\n"


def render_llms(locale: str, locales: dict, store: dict) -> str:
    s = store[locale]
    labels = s["labels"]
    lines = [
        f"# {s['product_title']}",
        "",
        f"> {s['meta_description']}",
        "",
        f"- locale: {locale} ({s['native_name']})",
        f"- docs: {s['docs_url']}",
        f"- store listing: {BASE_URL}i18n/store-listings/{locale}.md",
        f"- free MIT starter repo: {STARTER_URL}",
        f"- English docs page: {BASE_URL}",
        f"- paid pack ($99 one-time): {s['checkout_url']}",
        f"- OpenAPI 3.1: {BASE_URL}openapi-3.1.json",
        f"- Postman v2.1: {BASE_URL}postman_collection.json",
        "- License: MIT",
        "- Requirements: Python 3.11+, standard library only",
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
        f"## {labels['limits']}",
        "",
        s["honest_limits"],
        "",
        f"## {labels['search_tags']}",
        "",
        ", ".join(s["tags"]),
        "",
        f"## {labels['faq']} ({locale})",
        "",
    ])
    for item in s["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    return "\n".join(lines).rstrip() + "\n"


def render_jsonld(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    slug = locale_dir(locale, data)
    page_url = f"{BASE_URL}i18n/landing/{slug}.md"
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": s["meta_title"],
                "description": s["meta_description"],
                "url": page_url,
                "inLanguage": data["hreflang"],
                "isPartOf": {"@type": "WebSite", "url": BASE_URL, "name": "benthepythondev00.github.io"},
            },
            {
                "@type": "SoftwareApplication",
                "name": data["schema"]["webpage_name"],
                "description": data["schema"]["app_desc"],
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n",
                "url": page_url,
                "inLanguage": data["hreflang"],
                "license": "https://opensource.org/license/mit",
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": BASE_URL,
                },
                "featureList": data["schema"]["features"],
            },
            {
                "@type": "FAQPage",
                "inLanguage": data["hreflang"],
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html_to_md(a)}}
                    for q, a in data["faq"]["items"]
                ],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Arbeitsagentur Jobs Ops Pack", "item": BASE_URL},
                    {"@type": "ListItem", "position": 2, "name": data["native_name"], "item": page_url},
                ],
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2) + "\n"


def alternates(locales: dict) -> dict[str, str]:
    out = {"en": BASE_URL}
    for locale in TARGET_LOCALES:
        out[locale] = f"{BASE_URL}i18n/landing/{locale_dir(locale, locales[locale])}.md"
    out["x-default"] = BASE_URL
    return out


def render_hreflang(locales: dict) -> tuple[str, str]:
    alts = alternates(locales)
    hreflang = json.dumps({
        "note": "Canonical English docs page is on GitHub Pages. Localized landing copy lives under i18n/landing/*.md.",
        "alternates": alts,
    }, ensure_ascii=False, indent=2) + "\n"
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for locale, url in alts.items():
        if locale == "x-default":
            continue
        lines.append("  <url>")
        lines.append(f"    <loc>{url}</loc>")
        for alt_code, alt_url in alts.items():
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="{alt_code}" href="{alt_url}"/>'
            )
        lines.append("  </url>")
    lines.append("</urlset>")
    return hreflang, "\n".join(lines) + "\n"


def render_index(locales: dict, store: dict) -> str:
    lines = [
        "# Arbeitsagentur Jobs Ops Pack localized assets",
        "",
        "Localized metadata, landing copy, store listing drafts and LLM reference files for the",
        "Arbeitsagentur Jobs Ops Pack in de, es, fr, pt-BR, ja and ko.",
        "",
        "| Locale | hreflang | Landing copy | Store listing | LLM reference | JSON-LD |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for locale in TARGET_LOCALES:
        info = locales[locale]
        slug = locale_dir(locale, info)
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
        "  summary, included items, limits, tags, CTA and buyer Q&A.",
        "- `store-listings/<locale>.md`: generated store listing drafts with the checkout link",
        "  carrying `utm_source=i18n_listing`, `utm_medium=localized_store`,",
        "  `utm_campaign=factory_bundles` and `utm_content=<locale>`.",
        "- `landing/<locale>.md` and `llms/<locale>.txt`: generated localized landing copy and",
        "  LLM reference documents built from `locales.json` and `store-listings.json`.",
        "- `jsonld/<locale>.json`: localized Schema.org JSON-LD graph (WebPage,",
        "  SoftwareApplication, FAQPage, BreadcrumbList) for the landing copy.",
        "- `hreflang.json` and `sitemap-hreflang.xml`: full reciprocal alternate set for en plus",
        "  the six localized landing pages, with x-default pointing at the English docs page.",
        "- `scripts/build_i18n_docs.py` in the parent folder regenerates every generated file;",
        "  run `python3 scripts/build_i18n_docs.py --check` to verify the committed copies.",
        "",
        "## Source product",
        "",
        f"- English starter docs: {BASE_URL}",
        f"- Public MIT starter repo: {STARTER_URL}",
        f"- Paid Arbeitsagentur Jobs Ops Pack ($99 one-time): {PACK_URL}",
        "",
    ])
    return "\n".join(lines)


def expected_outputs() -> dict[Path, str]:
    locales = json.loads(LOCALES_PATH.read_text(encoding="utf-8"))
    store = json.loads(STORE_PATH.read_text(encoding="utf-8"))
    out: dict[Path, str] = {}
    for locale in TARGET_LOCALES:
        out[I18N / "store-listings" / f"{locale}.md"] = render_store_listing(locale, store[locale])
        slug = locale_dir(locale, locales[locale])
        out[I18N / "landing" / f"{slug}.md"] = render_landing(locale, locales, store)
        out[I18N / "llms" / f"{slug}.txt"] = render_llms(locale, locales, store)
        out[I18N / "jsonld" / f"{slug}.json"] = render_jsonld(locale, locales, store)
    hreflang, sitemap = render_hreflang(locales)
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
