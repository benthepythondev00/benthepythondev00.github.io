#!/usr/bin/env python3
"""Build localized buyer pages, landing docs, store listing drafts, LLM references and JSON-LD.

Reads i18n-b2b-lead-enrichment-ops-pack/locales.json
and writes:
  i18n-b2b-lead-enrichment-ops-pack/[<dir>/]index.html
  i18n-b2b-lead-enrichment-ops-pack/{buyer.css,attrib.js,store-listings.json}
  i18n-b2b-lead-enrichment-ops-pack/landing/<dir>.md
  i18n-b2b-lead-enrichment-ops-pack/llms/<dir>.txt
  i18n-b2b-lead-enrichment-ops-pack/jsonld/<dir>.json
  i18n-b2b-lead-enrichment-ops-pack/store-listings/<locale>.md
  i18n-b2b-lead-enrichment-ops-pack/hreflang.json
  i18n-b2b-lead-enrichment-ops-pack/sitemap-hreflang.xml
  i18n-b2b-lead-enrichment-ops-pack/README.md

Usage:
  python3 scripts/build_b2b_lead_enrichment_i18n.py
  python3 scripts/build_b2b_lead_enrichment_i18n.py --check
"""
from __future__ import annotations

import argparse
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET = ROOT / "i18n-b2b-lead-enrichment-ops-pack"
LOCALES_PATH = ASSET / "locales.json"
STORE_PATH = ASSET / "store-listings.json"
BASE_URL = "https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/rdpjif"
GTM_ID = "GTM-PQG7BMFT"
PRICE_USD = 129
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL_LOCALES = ("en",) + LOCALES
DIRS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM_QUERY = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
CHECKOUT_BASE = f"{PRODUCT_URL}?{UTM_QUERY}"


def checkout_link(locale: str) -> str:
    return CHECKOUT_BASE + locale


def page_dir(locale: str) -> str:
    return "" if locale == "en" else f"{DIRS[locale]}/"


def landing_url(locale: str) -> str:
    return BASE_URL + page_dir(locale)


def markdown_url(locale: str) -> str:
    return f"{BASE_URL}landing/{DIRS[locale]}.md"


def llms_url(locale: str) -> str:
    return f"{BASE_URL}llms/{DIRS[locale]}.txt"


def jsonld_url(locale: str) -> str:
    return f"{BASE_URL}jsonld/{DIRS[locale]}.json"


def store_listing_url(locale: str) -> str:
    return f"{BASE_URL}store-listings/{locale}.md"


def localized_store(data: dict, locale: str) -> dict:
    """Derive listing fields and links from the same copy as the buyer page."""
    return {
        "locale": locale,
        "native_name": data["native_name"],
        "docs_url": landing_url(locale),
        "llms_url": llms_url(locale),
        "checkout_url": checkout_link(locale),
        "price_usd": PRICE_USD,
        **{key: data[key] for key in (
            "product_title", "subtitle", "meta_title", "meta_description", "summary",
            "whats_inside", "honest_limits", "tags", "cta_label", "price_display",
        )},
    }


def lang_nav_markdown(locales: dict) -> str:
    links = []
    for code in ALL_LOCALES:
        name = locales[code]["native_name"]
        links.append(f"[{name}]({landing_url(code)})")
    return " | ".join(links)


def render_landing(locale: str, locales: dict, store: dict) -> str:
    data = locales[locale]
    s = store[locale]
    labels = data["labels"]
    lines = [
        f"# {data['title']}",
        "",
        f"> {data['meta_description']}",
        "",
        f"- **{labels['meta_title']}:** {s['meta_title']}",
        f"- **{labels['meta_description']}:** {s['meta_description']}",
        f"- **{labels['buyer_page']}:** <{landing_url(locale)}>",
        f"- **{labels['languages']}:** {lang_nav_markdown(locales)}",
        f"- **{labels['price']}:** {s['price_display']}",
        f"- **{labels['product_url']}:** {checkout_link(locale)}",
        f"- **{labels['store_listing']}:** {store_listing_url(locale)}",
        f"- **{labels['llm_reference']}:** {llms_url(locale)}",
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
    s = store[locale]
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
    s = store[locale]
    lines = [
        f"# {s['product_title']}",
        "",
        f"> {s['meta_description']}",
        "",
        f"- locale: {locale} ({data['native_name']})",
        f"- landing: {s['docs_url']}",
        f"- Markdown: {markdown_url(locale)}",
        f"- store listing: {store_listing_url(locale)}",
        f"- paid pack ($129 one-time): {s['checkout_url']}",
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
    lines.extend([f"## {data['labels']['faq']} ({locale})", ""])
    for item in data["faqs"]:
        lines.extend([f"### {item['q']}", "", item["a"], ""])
    lines.extend([f"## {data['labels']['search_tags']}", "", ", ".join(s["tags"]), ""])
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
                "sameAs": [PRODUCT_URL],
                "inLanguage": data["hreflang"],
                "keywords": ", ".join(s["tags"]),
                "featureList": s["whats_inside"],
                "offers": {
                    "@type": "Offer",
                    "price": str(PRICE_USD),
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
                "inLanguage": data["hreflang"],
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": "benthepythondev",
                        "item": "https://benthepythondev00.github.io/",
                    },
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": data["title"],
                        "item": s["docs_url"],
                    },
                ],
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2) + "\n"


def render_sample(data: dict) -> str:
    """Plot the actual counts and classify consecutive readings, independent of translated labels."""
    ex = data["example"]
    labels = data["labels"]
    rows = ex["rows"]
    counts = [int(row[1]) for row in rows]
    high, low = max(counts), min(counts)
    points, markers, body = [], [], []
    for i, (stage, count, change) in enumerate(rows):
        value = counts[i]
        flagged = i > 0 and abs(value - counts[i - 1]) * 10 >= counts[i - 1]
        x = 36 + round(408 * i / (len(counts) - 1))
        y = 44 + round(88 * (high - value) / max(high - low, 1))
        points.append(f"{x},{y}")
        markers.append(
            f'<g transform="translate({x} {y})">'
            f'<text y="-17">{value}</text>'
            f'<circle r="6" class="{"hit" if flagged else "point"}"/></g>'
        )
        flag = ""
        if flagged:
            flag = (
                f'<svg role="img" aria-label="{escape(labels["flag"])}" width="16" height="16" '
                'viewBox="0 0 16 16"><path fill="currentColor" d="M2 1h2v1h10l-3 4 3 4H4v5H2z"/></svg>'
            )
        body.append(
            f'<tr class="{"hit" if flagged else "normal"}"><th scope="row">{escape(stage)}</th>'
            f'<td>{escape(count)}</td><td>{flag}{escape(change)}</td></tr>'
        )
    head = "".join(f'<th scope="col">{escape(label)}</th>' for label in ex["table_head"])
    return f"""<aside id="sample" aria-labelledby="sample-heading">
        <h2 id="sample-heading">{escape(ex['h2'])}</h2>
        <div data-ui>
          <svg class="chart" aria-hidden="true" viewBox="0 0 480 156">
            <polyline points="{' '.join(points)}"/>
            {''.join(markers)}
          </svg>
          <label class="filter"><input type="checkbox" aria-controls="readings">{escape(labels['filter'])}</label>
          <table id="readings" aria-labelledby="sample-heading" aria-describedby="sample-note">
            <thead><tr>{head}</tr></thead>
            <tbody>{''.join(body)}</tbody>
          </table>
        </div>
        <p id="sample-note">{escape(ex['note'])}</p>
      </aside>"""


def render_html(locale: str, locales: dict, listing: dict, graph: str) -> str:
    data = locales[locale]
    labels = data["labels"]
    prefix = "" if locale == "en" else "../"
    canonical = landing_url(locale)
    title = escape(data["product_title"])
    # Set the observation count and threshold as a second line of the full title.
    separator = "：" if locale == "ja" else ":"
    name, punctuation, suffix = title.partition(separator)
    if locale == "fr" and name.endswith(" "):
        name, last = name.rstrip().rsplit(" ", 1)
        punctuation = f' <span class="keep">{last} {punctuation}</span>'
    if locale == "ja":
        name = name.replace("・", "・<wbr>").replace("（", "<wbr>（")
    heading = f'{name}{punctuation}<span class="scope">{suffix}</span>'
    description = escape(data["meta_description"])
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{url}">'
        for code, url in alternate_urls().items()
    )
    languages = []
    for code in ALL_LOCALES:
        language = escape(locales[code]["native_name"])
        href = prefix + page_dir(code) or "./"
        current = ' aria-current="page"' if code == locale else ""
        languages.append(
            f'<a href="{href}" hreflang="{code}" lang="{code}" aria-label="{language}"{current}>'
            f'<span>{language}</span><abbr>{code.upper()}</abbr></a>'
        )

    def buy(position: str, label: str) -> str:
        return (
            f'<a class="buy" href="{escape(listing["checkout_url"])}" data-gumroad '
            f'data-cta="{position}">{escape(label)}</a>'
        )

    contents = "\n        ".join(f"<li>{escape(item)}</li>" for item in listing["whats_inside"])
    steps = "\n        ".join(
        f"<li><div><h3>{escape(step['h3'])}</h3><p>{escape(step['p'])}</p></div></li>"
        for step in data["steps"]["items"]
    )
    faq = "\n        ".join(
        f"<details open><summary>{escape(item['q'])}</summary><p>{escape(item['a'])}</p></details>"
        for item in data["faqs"]
    )
    # Avoid closing the inline JSON script if a future translation contains markup.
    safe_graph = graph.rstrip().replace("<", r"\u003c")
    return f"""<!DOCTYPE html>
<html lang="{locale}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(data['meta_title'])}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
{alternates}
<meta name="robots" content="noindex,follow">
<meta property="og:type" content="website">
<meta property="og:site_name" content="benthepythondev">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="{prefix}buyer.css">
<script>
  window.dataLayer = window.dataLayer || [];
  if (!["localhost", "127.0.0.1", "[::1]"].includes(location.hostname)) {{
    window.dataLayer.push({{"gtm.start": Date.now(), event: "gtm.js"}});
    const tag = document.createElement("script");
    tag.async = true;
    tag.src = "https://www.googletagmanager.com/gtm.js?id={GTM_ID}";
    document.head.appendChild(tag);
  }}
</script>
<script type="application/ld+json">
{safe_graph}
</script>
<script src="{prefix}attrib.js" defer></script>
</head>
<body>
<a class="skip" href="#main">{escape(labels['skip'])}</a>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" hidden title="Google Tag Manager"></iframe></noscript>
<header>
  <div class="wrap bar">
    <a class="brand" href="/">benthepythondev</a>
    <nav aria-label="{escape(labels['nav'])}">
      <a href="#sample">{escape(labels['sample'])}</a>
      <a href="#contents">{escape(labels['contents'])}</a>
      <a href="#steps">{escape(labels['setup'])}</a>
      <a href="#faq">{escape(labels['questions'])}</a>
    </nav>
    {buy('nav', labels['cta'])}
  </div>
</header>
<nav class="wrap lang-switch" aria-label="{escape(labels['languages'])}">
  {' '.join(languages)}
</nav>
<main id="main">
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{heading}</h1>
        <p class="lede">{escape(data['hero_lede'])}</p>
        <div class="purchase">
          {buy('hero', labels['cta'])}
          <strong>{escape(listing['price_display'])}</strong>
        </div>
        <p class="notes">{escape(data['hero_notes'])}</p>
      </div>
      {render_sample(data)}
    </div>
  </section>
  <div class="wrap overview">
    <section>
      <h2>{escape(data['what']['h2'])}</h2>
      <p>{escape(data['what']['p1'])}</p>
      <p>{escape(data['what']['p2'])}</p>
    </section>
    <section id="contents">
      <h2>{escape(data['inside_h2'])}</h2>
      <ul>
        {contents}
      </ul>
    </section>
  </div>
  <section id="steps">
    <div class="wrap">
      <h2>{escape(data['steps']['h2'])}</h2>
      <ol>
        {steps}
      </ol>
    </div>
  </section>
  <section class="wrap split" id="limits">
    <h2>{escape(data['limits_h2'])}</h2>
    <p>{escape(listing['honest_limits'])}</p>
  </section>
  <section id="faq">
    <div class="wrap split">
      <h2>{escape(labels['questions'])}</h2>
      <div>
        {faq}
      </div>
    </div>
  </section>
</main>
<footer>
  <div class="wrap closing">
    <div>
      <h2>{escape(listing['price_display'])}</h2>
      <p>{escape(listing['subtitle'])}</p>
    </div>
    {buy('footer', listing['cta_label'])}
  </div>
  <div class="wrap resources">
    <a href="{prefix}landing/{DIRS[locale]}.md">Markdown</a>
    <a href="{prefix}llms/{DIRS[locale]}.txt">{escape(labels['llm_reference'])}</a>
    <a href="{prefix}jsonld/{DIRS[locale]}.json">JSON-LD</a>
  </div>
</footer>
</body>
</html>
"""


ATTRIB_JS = r"""// Shared across the localized buyer pages. No network calls.
(() => {
  "use strict";
  const key = "ie_b2b_enrichment_attr";
  const fields = ["gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"];
  const query = new URLSearchParams(location.search);
  const params = {};

  function savedParams() {
    try {
      const saved = JSON.parse(localStorage.getItem(key));
      if (saved && typeof saved === "object") return saved;
    } catch { /* Storage unavailable or invalid. */ }
    try {
      const cookie = document.cookie.split("; ").find(item => item.startsWith(key + "="));
      if (cookie) return JSON.parse(decodeURIComponent(cookie.slice(key.length + 1))) || {};
    } catch { /* Cookies unavailable or invalid. */ }
    return {};
  }

  const saved = savedParams();
  for (const field of fields) {
    const value = query.get(field) || saved[field];
    if (typeof value === "string" && value.trim()) params[field] = value.trim();
  }
  if (Object.keys(params).length) {
    const raw = JSON.stringify(params);
    try { localStorage.setItem(key, raw); } catch { /* Use cookie or memory. */ }
    try {
      document.cookie = key + "=" + encodeURIComponent(raw) +
        "; Path=/i18n-b2b-lead-enrichment-ops-pack/; Max-Age=7776000; SameSite=Lax";
    } catch { /* The current page still has params. */ }
  }

  const sessionKey = "ie_b2b_enrichment_session";
  let sessionId;
  try { sessionId = localStorage.getItem(sessionKey); } catch { /* Use memory. */ }
  if (!sessionId) {
    sessionId = window.crypto?.randomUUID?.() || Date.now() + "-" + Math.random().toString(36).slice(2);
    try { localStorage.setItem(sessionKey, sessionId); } catch { /* Use memory. */ }
  }
  window.IEAttrib = { get: () => ({ ...params }) };

  function emit(event, extra = {}) {
    window.dataLayer.push({
      event, session_id: sessionId, page: location.pathname, locale: document.documentElement.lang,
      product: "b2b-lead-enrichment-ops-pack", price: 129, currency: "USD", ...params, ...extra
    });
  }

  for (const link of document.querySelectorAll("a[data-gumroad]")) {
    const url = new URL(link.href);
    for (const [field, value] of Object.entries(params)) url.searchParams.set(field, value);
    link.href = url.href;
    link.addEventListener("click", () => emit("checkout_start", { cta: link.dataset.cta }));
  }
  emit("pricing_view");
})();
"""


BUYER_CSS = """@font-face {
  font-family: "Space Grotesk"; font-weight: 300 700; font-display: swap;
  src: url("../oss/arbeitsagentur-jobs-ops-pack/fonts/space-grotesk-var.woff2") format("woff2");
}
@font-face {
  font-family: "IBM Plex Sans"; font-weight: 100 700; font-display: swap;
  src: url("../oss/arbeitsagentur-jobs-ops-pack/fonts/ibm-plex-sans-var.woff2") format("woff2");
}
@font-face {
  font-family: "JetBrains Mono"; font-weight: 100 800; font-display: swap;
  src: url("../oss/arbeitsagentur-jobs-ops-pack/fonts/jetbrains-mono-var.woff2") format("woff2");
}
:root {
  color-scheme: light dark;
  --bg: #eef3f9;
  --surface: #fff;
  --ink: #0b1a2b;
  --muted: #45576b;
  --accent: #0a4fc4;
  --hover: #073e9c;
  --on-accent: #fff;
  --board: #081422;
  --panel: #0e2136;
  --bright: #e8f0f9;
  --subtle: #b9cada;
  --line: #28415c;
  --blue: #7cc0ff;
  --flag: #ffd76a;
  --display: "Space Grotesk", "IBM Plex Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic", "Malgun Gothic", sans-serif;
  --text: "IBM Plex Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic", "Malgun Gothic", sans-serif;
  --mono: "JetBrains Mono", monospace;
  --section: clamp(2.5rem, 5vw, 4.5rem);
  --gap: clamp(2rem, 5vw, 4.5rem);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #09111c; --surface: #101b2a; --ink: #e8f0f9; --muted: #b9cada;
    --accent: #72b7ff; --hover: #a5d4ff; --on-accent: #06101c; --board: #060d17;
  }
}
* { box-sizing: border-box }
html { scroll-padding-top: 5rem; -webkit-text-size-adjust: 100% }
body {
  margin: 0; background: var(--bg); color: var(--ink);
  font: clamp(1rem, 1.22vw, 1.125rem)/1.56 var(--text); overflow-wrap: anywhere;
}
body:lang(ko) { word-break: keep-all }
body:lang(ja) { line-break: strict }
::selection { color: var(--on-accent); background: var(--accent) }
:focus-visible { outline: 3px solid var(--accent); outline-offset: 3px }
a, summary, .filter {
  display: inline-flex; align-items: center; min-height: 44px; min-width: 44px;
  color: inherit; text-decoration: none; text-underline-offset: .22em; cursor: pointer;
}
a:hover, summary:hover { color: var(--hover); text-decoration: underline }
.wrap { width: min(100% - 2.5rem, 74rem); margin-inline: auto }
.skip { position: absolute; z-index: 2; top: .5rem; left: 1rem; padding: 0 1rem; background: var(--surface) }
.skip:not(:focus) { transform: translateY(-150%) }
header { position: sticky; top: 0; z-index: 1; background: var(--surface) }
.bar, .bar nav, .lang-switch, .purchase, .resources { display: flex; align-items: center; flex-wrap: wrap }
.bar { padding-block: .625rem; gap: 0 2rem; justify-content: space-between }
.brand { font: 700 1.25rem/1.2 var(--display); letter-spacing: -.025em }
.bar nav { margin-left: auto; gap: 1.5rem; color: var(--muted); font-size: 1rem }
.bar nav a, .lang-switch a { justify-content: center }
.bar .buy { color: var(--accent); font-weight: 650 }
.lang-switch { font-size: .9375rem; color: var(--muted); gap: 0 .375rem }
.lang-switch a { padding-inline: .75rem }
.lang-switch a:first-child { margin-left: -.75rem }
.lang-switch abbr { display: none }
.lang-switch [aria-current] { color: var(--accent); font-weight: 650; text-decoration: underline 3px; text-underline-offset: .45em }
h1, h2, h3, p, ul, ol { margin: 0 }
h1, h2, h3 { font-family: var(--display); text-wrap: balance; line-height: 1.12; letter-spacing: -.03em }
h1 { font-size: clamp(2.125rem, 3.8vw, 3.375rem); line-height: 1.055; letter-spacing: -.04em }
h2 { font-size: clamp(1.75rem, 2.7vw, 2.375rem); margin-bottom: 1.25rem }
h3 { font-size: 1.25rem; letter-spacing: -.015em; line-height: 1.3; margin-bottom: .375rem }
:is(h1,h2,h3):is(:lang(ja),:lang(ko)) { line-height: 1.28; letter-spacing: -.015em }
p, li { text-wrap: pretty; max-width: 68ch }
p + p { margin-top: 1rem }
.hero, #steps, #faq { background: var(--surface) }
.hero, .overview, #steps, #limits, #faq, .closing { padding-block: var(--section) }
.hero-grid, .overview, .closing, .split { display: grid; grid-template-columns: minmax(0, 1.08fr) minmax(0, 1fr); gap: var(--gap) }
.hero-grid, .closing { align-items: center }
.keep { white-space: nowrap }
h1:lang(ja) { word-break: keep-all; font-size: clamp(1.75rem, 2.64vw, 2.375rem) }
.scope { display: block; margin-top: .75rem; font-size: clamp(1.125rem, 1.9vw, 1.625rem); line-height: 1.3; letter-spacing: -.015em }
.lede { margin-top: 1.5rem; font-size: clamp(1.0625rem, 1.36vw, 1.25rem); line-height: 1.5 }
.purchase { gap: .75rem 1.25rem; margin-block: 1.75rem 1.25rem }
.purchase strong { font-weight: 600 }
.purchase a, footer .buy {
  justify-content: center; text-align: center; text-wrap: balance; border-radius: 4px; padding: .875rem 1.5rem;
  font-weight: 650; line-height: 1.3; color: var(--on-accent); background: var(--accent);
}
.purchase a:hover, footer .buy:hover { text-decoration: none; background: var(--hover) }
.notes { font-size: 1rem; color: var(--muted) }

/* Keep all four observations in the plot while filtering the review table. */
aside, footer { background: var(--board); color: var(--bright); --accent: var(--blue); --hover: var(--bright); --on-accent: var(--board) }
aside { padding: clamp(1rem, 2.3vw, 2rem); border-radius: 6px; min-width: 0 }
aside h2 { font-size: 1.5rem; margin-bottom: 1rem }
.chart { display: block; width: 100%; max-height: 12rem; font: 600 22px var(--mono); fill: var(--bright); text-anchor: middle }
.chart polyline { stroke: var(--blue); stroke-width: 3; fill: none; stroke-linejoin: round }
.chart circle { stroke: var(--board); stroke-width: 3; fill: var(--blue) }
.chart .hit { fill: var(--flag) }
.filter { display: none }
@supports selector(:has(input:checked)) {
  .filter { display: flex; background: var(--panel); font-size: 1rem; line-height: 1.35; padding: .25rem .75rem .25rem .25rem }
  .filter:hover { color: var(--blue) }
  .filter input {
    appearance: none; width: 44px; height: 44px; margin: 0; flex: none;
    cursor: pointer; display: grid; place-items: center;
  }
  .filter input::before {
    content: ""; grid-area: 1/1; width: 30px; height: 16px;
    border-radius: 12px; border: 2px solid var(--subtle);
  }
  .filter input::after {
    content: ""; grid-area: 1/1; width: 12px; height: 12px;
    border-radius: 50%; background: var(--bright); transform: translateX(-7px);
  }
  .filter input:checked::before { background: var(--blue); border-color: var(--blue) }
  .filter input:checked::after { background: var(--board); transform: translateX(7px) }
  .filter:has(:checked) + table tr.normal { display: none }
}
@media (forced-colors: active) {
  .filter input { appearance: auto }
  .filter input::before, .filter input::after { display: none }
}
table { border-collapse: collapse; width: 100%; font-size: 1rem; line-height: 1.3 }
th, td { padding: .625rem .375rem; text-align: right; border-bottom: 1px solid var(--line) }
th { font-weight: 500 }
th:first-child { text-align: left; padding-left: 0 }
tr > :last-child { padding-right: 0 }
thead { color: var(--subtle); font-size: .9375rem }
td { font: 500 .9375rem/1.4 var(--mono); white-space: nowrap }
.hit td:last-child { color: var(--flag) }
td svg { margin-right: .4rem; vertical-align: -.1em }
#sample-note { margin-top: 1rem; font-size: .9375rem; color: var(--subtle) }

ul, ol { padding-left: 1.25rem }
li::marker { color: var(--accent) }
ul li + li { margin-top: .625rem }
ol { padding-left: 2rem; margin-top: 2rem; display: grid; gap: 1.875rem }
ol li { padding-left: .5rem; max-width: none }
ol li::marker { font: 700 1.5rem var(--display) }
ol li p { color: var(--muted) }
@media (min-width: 59rem) {
  ol li > div { display: grid; grid-template-columns: minmax(0, .45fr) minmax(0, 1fr); gap: var(--gap) }
  ol li h3 { text-wrap: pretty }
}
.split { grid-template-columns: minmax(0, .48fr) minmax(0, 1fr) }
details + details { margin-top: 1.375rem }
summary { display: flex; justify-content: space-between; gap: 1rem; font-size: 1.125rem; font-weight: 650 }
summary::-webkit-details-marker { display: none }
summary::after {
  content: ""; flex: 0 0 .55rem; height: .55rem; border: solid var(--accent);
  border-width: 0 2px 2px 0; transform: rotate(45deg); margin-right: .25rem;
}
details[open] summary::after { transform: rotate(225deg) }
details p { color: var(--muted); margin: .375rem 1.5rem 0 0 }
.closing p, .resources { color: var(--subtle) }
footer .buy { justify-self: end; max-width: 100% }
.resources { font-size: .9375rem; gap: 0 1.5rem; padding-bottom: 1.5rem }
.resources a { text-decoration: underline }

@media (max-width: 58rem) {
  .hero-grid, .overview, .closing, .split { grid-template-columns: minmax(0, 1fr); gap: 2rem }
  .split { gap: 0 }
  .hero-grid { align-items: start }
  h1:lang(ja) { font-size: clamp(1.75rem, 5.85vw, 2.75rem) }
  h1 { font-size: clamp(2.125rem, 6vw, 3rem) }
  footer .buy { justify-self: start }
  .bar nav { display: none }
  .bar { padding-block: .375rem; gap: 0 .5rem }
}
@media (max-width: 43rem) {
  .lang-switch { justify-content: space-between; gap: 0; font-size: .875rem }
  .lang-switch a { padding-inline: .25rem }
  .lang-switch a:first-child { margin: 0 }
  .lang-switch span { display: none }
  .lang-switch abbr { display: inline }
  .brand { font-size: 1.0625rem }
  .bar .buy { font-size: .9375rem }
  .purchase { gap: .75rem; margin-block: 1.5rem 1rem }
  .purchase a { padding-inline: 1rem }
  .purchase strong { font-size: .9375rem }
  .hero { padding-top: 2rem }
  .lede { margin-top: 1.25rem }
  aside h2 { font-size: 1.25rem }
  thead { font-size: .875rem }
  th, td { padding-inline: .25rem }
  thead th { text-wrap: balance }
  .resources { gap: 0 1rem }
}
@media (max-width: 30rem) {
  .wrap { width: calc(100% - 2rem) }
  h1 { font-size: clamp(1.875rem, 8.6vw, 2.5rem) }
  h1:lang(de) { font-size: clamp(1.625rem, 7.8vw, 2.25rem) }
  h1:lang(ja) { font-size: clamp(1.375rem, 6.1vw, 1.75rem) }
  .chart { font-size: 24px }
  .filter { font-size: .9375rem }
  th, td { font-size: .875rem }
  thead th { text-wrap: balance; font-size: .8125rem }
  .purchase a { padding-inline: .875rem }
}
@media (prefers-reduced-motion: no-preference) {
  html { scroll-behavior: smooth }
  a, summary, .filter { transition: color .16s, background-color .16s, transform .16s }
  .filter input::after, summary::after { transition: transform .18s ease-out }
  .buy:active { transform: translateY(1px) }
}
"""


def alternate_urls() -> dict[str, str]:
    return {code: landing_url(code) for code in ALL_LOCALES} | {"x-default": BASE_URL}


def render_hreflang() -> str:
    data = {
        "note": "Reciprocal hreflang map for the localized HTML buyer pages.",
        "alternates": alternate_urls(),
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
        for other, url in alternate_urls().items():
            lines.append(f'    <xhtml:link rel="alternate" hreflang="{other}" href="{url}"/>')
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def render_readme(locales: dict) -> str:
    lines = [
        "# B2B Lead Enrichment Ops Pack localized assets",
        "",
        "Localized HTML buyer pages, landing copy, store listing drafts, LLM reference files and JSON-LD",
        "for the B2B enrichment coverage review for n8n (manual kit) in en, de, es, fr, pt-BR, ja and ko.",
        "",
        f"- Live Gumroad listing: {PRODUCT_URL} ($129 one-time)",
        "",
        "| Locale | HTML buyer page | Landing copy | Store listing | LLM reference | JSON-LD |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for code in ALL_LOCALES:
        d = DIRS[code]
        lines.append(
            f"| {locales[code]['native_name']} | [{code}]({landing_url(code)}) | [landing/{d}.md](landing/{d}.md) | "
            f"[store-listings/{code}.md](store-listings/{code}.md) | [llms/{d}.txt](llms/{d}.txt) | "
            f"[jsonld/{d}.json](jsonld/{d}.json) |"
        )
    lines.extend([
        "",
        "## Files",
        "",
        "- `locales.json`: title, meta, hero, steps, example, limits, labels and buyer Q&A for en plus the six localized locales.",
        "- `index.html` and `<dir>/index.html` share `buyer.css`, `attrib.js` and the local fonts in `../oss/arbeitsagentur-jobs-ops-pack/fonts/`.",
        "- `store-listings.json`: generated localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and price for the six localized locales.",
        "- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.",
        "- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.",
        "- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, FAQPage, HowTo, BreadcrumbList).",
        "- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English HTML page.",
        "- `scripts/build_b2b_lead_enrichment_i18n.py` regenerates all outputs. Run `python3 scripts/build_b2b_lead_enrichment_i18n.py --check` to verify the committed copies.",
        "",
        "## Product facts",
        "",
        "- Manual n8n change review for complete accounts: 1000 synthetic observations, four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.",
        "- Complete account rows need both a domain and an industry; readings use the same account cohort. Partner list 1 example: 400 accounts, 480 (+20%), flat at 480, then 360 (-25%).",
        "- Delivered START-HERE ZIP: inactive n8n workflow (review_workflow.json), 1000 synthetic observations (500 expected flags), expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide. The original archive stays in the download for reference and its workflow has empty settings.",
        "- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own authorized CSV export and map fields. Created with AI assistance.",
        f"- Price and checkout: $129 one-time at {PRODUCT_URL}.",
        "",
    ])
    return "\n".join(lines).rstrip() + "\n"


def _render_all() -> dict[Path, str]:
    locales = json.loads(LOCALES_PATH.read_text(encoding="utf-8"))
    store = {code: localized_store(locales[code], code) for code in ALL_LOCALES}
    files = {
        STORE_PATH: json.dumps({code: store[code] for code in LOCALES}, ensure_ascii=False, indent=2) + "\n",
        ASSET / "buyer.css": BUYER_CSS,
        ASSET / "attrib.js": ATTRIB_JS,
    }
    for code in ALL_LOCALES:
        d = DIRS[code]
        files[ASSET / "landing" / f"{d}.md"] = render_landing(code, locales, store)
        files[ASSET / "llms" / f"{d}.txt"] = render_llms(code, locales, store)
        graph = render_jsonld(code, locales, store)
        files[ASSET / "jsonld" / f"{d}.json"] = graph
        files[ASSET / page_dir(code) / "index.html"] = render_html(code, locales, store[code], graph)
        files[ASSET / "store-listings" / f"{code}.md"] = render_store_listing(code, locales, store)
    files[ASSET / "hreflang.json"] = render_hreflang()
    files[ASSET / "sitemap-hreflang.xml"] = render_sitemap()
    files[ASSET / "README.md"] = render_readme(locales)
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
        if not path.is_file() or path.read_bytes() != content.encode("utf-8"):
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
