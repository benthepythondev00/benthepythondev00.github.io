"""Checks the B2B Lead Enrichment Ops Pack localization asset and buyer pages."""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "i18n-b2b-lead-enrichment-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/rdpjif"
BASE = "https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL = ("en",) + LOCALES
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
FOUR = {"de": "vier", "es": "cuatro", "fr": "quatre", "pt-BR": "quatro", "ja": "4", "ko": "4"}
STALE_OLD_PACK = (
    "B2B Data Ops & Enrichment Automation Pack",
    "Schedule Trigger",
    "Upsert Sheet",
    "metric_value",
    "10.8 KB",
    "4-node",
    "1000-row",
    "Notion Dashboard Blueprint",
    "ROI Calculator",
    "PLAYBOOK.md",
    "NOTION_TEMPLATE.md",
)


def normalize_digits(text: str) -> str:
    return re.sub(r"[\s.,\u00a0\u202f]", "", text)


def html_url(locale: str) -> str:
    return BASE if locale == "en" else f"{BASE}{SLUGS[locale]}/"


def html_path(locale: str) -> Path:
    return ASSET / "index.html" if locale == "en" else ASSET / SLUGS[locale] / "index.html"


def compact(text: str) -> str:
    return re.sub(r"[\s\u00a0\u202f]+", "", html.unescape(text))


def visible_text(markup: str) -> str:
    body = re.sub(r"<script\b.*?</script>", " ", markup, flags=re.S | re.I)
    body = re.sub(r"<style\b.*?</style>", " ", body, flags=re.S | re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", html.unescape(body)).strip()


def link_tags(markup: str) -> list[dict[str, str]]:
    tags = []
    for raw in re.findall(r"<link\b[^>]*>", markup, flags=re.I):
        attrs = {}
        for key, value in re.findall(r'([a-zA-Z0-9:_-]+)="([^"]*)"', raw):
            attrs[key.lower()] = html.unescape(value)
        tags.append(attrs)
    return tags


class B2bLeadEnrichmentI18nBundleTest(unittest.TestCase):
    def test_bundle_contains_localized_assets_and_buyer_pages(self):
        for rel in (
            "README.md",
            "locales.json",
            "store-listings.json",
            "hreflang.json",
            "sitemap-hreflang.xml",
            "attrib.js",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        for locale in ALL:
            slug = SLUGS[locale]
            self.assertTrue((ASSET / "landing" / f"{slug}.md").is_file(), slug)
            self.assertTrue((ASSET / "llms" / f"{slug}.txt").is_file(), slug)
            self.assertTrue((ASSET / "jsonld" / f"{slug}.json").is_file(), slug)
            self.assertTrue(html_path(locale).is_file(), f"missing buyer page for {locale}")
        for locale in ALL:
            self.assertTrue((ASSET / "store-listings" / f"{locale}.md").is_file(), locale)

    def test_builder_regenerates_committed_files(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_b2b_lead_enrichment_i18n.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_store_listings_match_live_facts_price_and_utm(self):
        locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        store = json.loads((ASSET / "store-listings.json").read_text(encoding="utf-8"))
        self.assertEqual(tuple(locales), ALL)
        self.assertEqual(tuple(store), LOCALES)
        for locale in LOCALES:
            data = store[locale]
            self.assertEqual(data["price_usd"], 129)
            self.assertEqual(
                data["checkout_url"],
                f"{PRODUCT_URL}?{UTM}{locale}",
            )
            self.assertEqual(data["docs_url"], html_url(locale))
            self.assertEqual(data["llms_url"], f"{BASE}llms/{SLUGS[locale]}.txt")
            for key in ("meta_title", "meta_description", "cta_label", "price_display"):
                self.assertEqual(data[key], locales[locale][key], f"{locale} {key}")
            self.assertEqual(len(data["tags"]), 12, locale)
            for tag in data["tags"]:
                self.assertLessEqual(len(tag), 20, f"{locale} tag {tag}")
            self.assertEqual(len(data["whats_inside"]), 6, locale)
            markdown = (ASSET / "store-listings" / f"{locale}.md").read_text(encoding="utf-8")
            self.assertIn(data["product_title"], markdown)
            self.assertIn(data["cta_label"], markdown)
            self.assertIn(data["checkout_url"], markdown)
            self.assertIn(html_url(locale), markdown)
            self.assertIn("129", markdown)
            self.assertIn("1000", normalize_digits(markdown))
            self.assertIn("START-HERE", markdown)
            self.assertIn(FOUR[locale], markdown.lower() if locale not in ("ja", "ko") else markdown)
            for stale in STALE_OLD_PACK:
                self.assertNotIn(stale, markdown)

    def test_landing_docs_have_meta_faq_cta_and_language_nav(self):
        locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        for locale in ALL:
            data = locales[locale]
            slug = SLUGS[locale]
            doc = (ASSET / "landing" / f"{slug}.md").read_text(encoding="utf-8")
            self.assertIn(data["title"], doc)
            self.assertIn(data["meta_title"], doc)
            self.assertIn(data["meta_description"], doc)
            self.assertIn(data["hero_lede"], doc)
            self.assertIn(data["hero_notes"], doc)
            self.assertIn(f"[{data['cta_label']}]({PRODUCT_URL}?{UTM}{locale})", doc)
            self.assertIn(html_url(locale), doc)
            self.assertIn("1000", normalize_digits(doc))
            self.assertIn("START-HERE", doc)
            self.assertIn("129", doc)
            self.assertIn(f"{BASE}llms/{slug}.txt", doc)
            self.assertIn(f"{BASE}jsonld/{slug}.json", doc)
            for other in ALL:
                self.assertIn(html_url(other), doc)
            for faq in data["faqs"]:
                self.assertIn(faq["q"], doc)
                self.assertIn(faq["a"], doc)
            for stale in STALE_OLD_PACK:
                self.assertNotIn(stale, doc)

    def test_localized_copy_keeps_live_facts_and_is_translated(self):
        locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        store = json.loads((ASSET / "store-listings.json").read_text(encoding="utf-8"))
        en = locales["en"]
        for locale in ALL:
            data = locales[locale]
            slug = SLUGS[locale]
            blob = "\n".join(
                [
                    (ASSET / "landing" / f"{slug}.md").read_text(encoding="utf-8"),
                    (ASSET / "store-listings" / f"{locale}.md").read_text(encoding="utf-8"),
                    (ASSET / "llms" / f"{slug}.txt").read_text(encoding="utf-8"),
                    html_path(locale).read_text(encoding="utf-8"),
                ]
            )
            compact_blob = normalize_digits(blob)
            for expected in ("400", "480", "360", "1000", "500", "129"):
                self.assertIn(expected, compact_blob, f"{locale} missing {expected}")
            self.assertIn("Partner list 1", blob)
            self.assertRegex(blob, r"10\s?%")
            self.assertRegex(blob, r"\+20\s?%")
            self.assertRegex(blob, r"-25\s?%")
            self.assertIn("START-HERE", blob)
            self.assertIn("review_workflow.json", blob)
            self.assertIn("expected.csv", blob)
            self.assertIn("observations.csv", blob)
            if locale != "en":
                self.assertNotEqual(data["title"], en["title"], locale)
                self.assertNotEqual(data["meta_description"], en["meta_description"], locale)
                self.assertNotEqual(data["hero_lede"], en["hero_lede"], locale)
                self.assertNotEqual(data["faqs"][0]["q"], en["faqs"][0]["q"], locale)
                self.assertEqual(data["whats_inside"], store[locale]["whats_inside"], locale)
                self.assertEqual(data["honest_limits"], store[locale]["honest_limits"], locale)
            if locale in ("ja", "ko"):
                self.assertRegex(data["title"], r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]")
        self.assertIn("Created with AI assistance", en["hero_notes"])
        self.assertIn("Created with AI assistance", en["honest_limits"])
        for locale in ALL:
            self.assertEqual(len(locales[locale]["steps"]["items"]), 4, locale)
            self.assertEqual(len(locales[locale]["whats_inside"]), 6, locale)
            self.assertEqual(len(locales[locale]["faqs"]), 5, locale)

    def test_research_and_launch_docs_exist(self):
        research = (ROOT / "docs/packs/b2b-lead-enrichment-ops-pack/listing-research.md").read_text(encoding="utf-8")
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline", "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, research)
        for url in (
            PRODUCT_URL,
            "https://salesmagic.gumroad.com/l/gtme-bootcamp",
            "https://n8nstack.gumroad.com/l/leads-workflow",
            "https://automatewithbishal.gumroad.com/l/leadgen-automation-pack",
            "https://palawakampa.gumroad.com/l/LinkedInJob",
            "https://hubflowca.gumroad.com/l/n8n-ops-center-monitoring",
            "https://hoxy.gumroad.com/l/workflow-blueprints-25",
            "https://listingrail.com/packs/b2b-data-ops-enrichment/",
        ):
            self.assertIn(url, research)
        launch = (ROOT / "docs/packs/b2b-lead-enrichment-ops-pack/launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)
        self.assertIn(PRODUCT_URL, launch)
        self.assertIn("prd_5036ee0c8b1b42e2", launch)

    def test_jsonld_and_hreflang_are_valid_and_complete(self):
        mapping = json.loads((ASSET / "hreflang.json").read_text(encoding="utf-8"))["alternates"]
        self.assertEqual(set(mapping), {"en", "x-default", *LOCALES})
        self.assertEqual(mapping["x-default"], mapping["en"])
        self.assertEqual(mapping["en"], html_url("en"))
        for locale in LOCALES:
            self.assertEqual(mapping[locale], html_url(locale))

        root = ET.fromstring((ASSET / "sitemap-hreflang.xml").read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xh": "http://www.w3.org/1999/xhtml"}
        urls = root.findall("sm:url", ns)
        self.assertEqual(len(urls), len(ALL))
        for locale, url in zip(ALL, urls):
            self.assertEqual(url.findtext("sm:loc", namespaces=ns), html_url(locale))
            links = url.findall("xh:link", ns)
            self.assertEqual(len(links), len(ALL) + 1)
            hrefs = {link.attrib["hreflang"]: link.attrib["href"] for link in links}
            self.assertEqual(set(hrefs), {"en", "x-default", *LOCALES})
            self.assertEqual(hrefs["x-default"], hrefs["en"])
            for alt in ALL:
                self.assertEqual(hrefs[alt], html_url(alt))

        for locale in ALL:
            slug = SLUGS[locale]
            graph = json.loads((ASSET / "jsonld" / f"{slug}.json").read_text(encoding="utf-8"))
            self.assertEqual(graph["@context"], "https://schema.org")
            types = {node["@type"] for node in graph["@graph"]}
            self.assertEqual(types, {"WebPage", "SoftwareApplication", "FAQPage", "HowTo", "BreadcrumbList"})
            self.assertNotIn("Product", types)
            for node in graph["@graph"]:
                if node["@type"] == "FAQPage":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(len(node["mainEntity"]), 5)
                if node["@type"] == "SoftwareApplication":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(node["url"], html_url(locale))
                    self.assertEqual(node["offers"]["price"], "129")
                    self.assertEqual(node["offers"]["priceCurrency"], "USD")
                    self.assertEqual(node["operatingSystem"], "n8n")
                    self.assertEqual(len(node["featureList"]), 6)
                    self.assertEqual(node["sameAs"], [PRODUCT_URL])
                if node["@type"] == "HowTo":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(len(node["step"]), 4)
                if node["@type"] == "WebPage":
                    self.assertEqual(node["url"], html_url(locale))
                if node["@type"] == "BreadcrumbList":
                    self.assertEqual(node["itemListElement"][-1]["item"], html_url(locale))

    def test_llms_references_carry_product_and_localized_copy(self):
        for locale in ALL:
            slug = SLUGS[locale]
            text = (ASSET / "llms" / f"{slug}.txt").read_text(encoding="utf-8")
            self.assertIn(html_url(locale), text)
            self.assertIn(f"utm_content={locale}", text)
            self.assertIn("$129" if locale == "en" else "129", text)
            self.assertIn("1000", normalize_digits(text))
            self.assertIn("START-HERE", text)
            self.assertIn("review_workflow.json", text)
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn("$129", readme)
        for locale in LOCALES:
            self.assertIn(f"store-listings/{locale}.md", readme)
            self.assertIn(f"landing/{SLUGS[locale]}.md", readme)
            self.assertIn(html_url(locale), readme)

    def test_html_buyer_pages_have_metadata_sample_cta_and_links(self):
        locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        store = json.loads((ASSET / "store-listings.json").read_text(encoding="utf-8"))
        for locale in ALL:
            page = html_path(locale)
            markup = page.read_text(encoding="utf-8")
            data = locales[locale]
            slug = SLUGS[locale]

            self.assertRegex(markup, rf'<html\b[^>]*\blang="{re.escape(data["hreflang"])}"')
            self.assertEqual(markup.count("<h1"), 1, locale)
            self.assertIn('<meta name="robots" content="noindex,follow">', markup, locale)
            title = html.unescape(re.search(r"<title>(.*?)</title>", markup, re.S).group(1)).strip()
            self.assertEqual(title, data["meta_title"], locale)

            links = link_tags(markup)
            canon = [tag.get("href") for tag in links if tag.get("rel") == "canonical"]
            self.assertEqual(canon, [html_url(locale)], locale)
            alternates = {
                tag["hreflang"]: tag["href"]
                for tag in links
                if tag.get("rel") == "alternate" and "hreflang" in tag and tag.get("href", "").startswith(BASE)
            }
            self.assertEqual(
                alternates,
                {code: html_url(code) for code in ALL} | {"x-default": html_url("en")},
                locale,
            )
            descriptions = [
                html.unescape(re.search(r'content="([^"]*)"', raw).group(1))
                for raw in re.findall(r"<meta\b[^>]*>", markup, flags=re.I)
                if re.search(r'name="description"', raw)
            ]
            self.assertEqual(descriptions, [data["meta_description"]], locale)

            visible = visible_text(markup)
            flat = compact(visible)
            for expected in (
                data["product_title"],
                data["subtitle"],
                data["hero_lede"],
                data["hero_notes"],
                data["price_display"],
                data["cta_label"],
                data["honest_limits"],
                *data["whats_inside"],
                *(step["h3"] for step in data["steps"]["items"]),
                *(step["p"] for step in data["steps"]["items"]),
                data["example"]["note"],
                *(faq["q"] for faq in data["faqs"]),
                *(faq["a"] for faq in data["faqs"]),
            ):
                self.assertIn(compact(expected), flat, f"{locale} missing visible text: {expected[:60]}")

            digits = normalize_digits(visible)
            for fact in ("400", "480", "360", "1000", "500", "129"):
                self.assertIn(fact, digits, f"{locale} missing {fact}")
            self.assertIn("Partner list 1", visible)
            self.assertRegex(visible, r"10\s?%")
            self.assertRegex(visible, r"\+20\s?%")
            self.assertRegex(visible, r"-25\s?%")
            for file_name in ("START-HERE", "review_workflow.json", "expected.csv", "observations.csv"):
                self.assertIn(file_name, visible)
            self.assertIn("<table", markup)
            self.assertIn('aria-current="page"', markup)
            for other in ALL:
                self.assertIn(html_url(other), markup)
            for stale in STALE_OLD_PACK:
                self.assertNotIn(stale, markup)

            checkout = f"{PRODUCT_URL}?{UTM}en" if locale == "en" else store[locale]["checkout_url"]
            self.assertIn(checkout, markup, f"{locale} missing tracked checkout URL")
            self.assertIn("GTM-PQG7BMFT", markup)
            self.assertIn("attrib.js", markup)

            ld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', markup, re.S)
            self.assertEqual(len(ld_blocks), 1, locale)
            graph = json.loads(ld_blocks[0])["@graph"]
            types = {node["@type"] for node in graph}
            self.assertEqual(types, {"WebPage", "SoftwareApplication", "FAQPage", "HowTo", "BreadcrumbList"})
            self.assertNotIn("Product", types)
            for node in graph:
                self.assertEqual(node["inLanguage"], data["hreflang"], locale)
                if node["@type"] == "SoftwareApplication":
                    self.assertEqual(node["offers"]["price"], "129")
                    self.assertEqual(node["offers"]["priceCurrency"], "USD")
                    self.assertEqual(node["offers"]["url"], checkout)
                if node["@type"] == "FAQPage":
                    self.assertEqual(len(node["mainEntity"]), 5)
                if node["@type"] == "HowTo":
                    self.assertEqual(len(node["step"]), 4)
                if node["@type"] == "WebPage":
                    self.assertEqual(node["url"], html_url(locale))

            # Every local link, script and asset on the page resolves on disk.
            for attr, value in re.findall(r'(href|src)="([^"]+)"', markup):
                value = html.unescape(value)
                if not value or value.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
                    continue
                if value.startswith("//"):
                    continue
                relative = value.split("#", 1)[0].split("?", 1)[0]
                if not relative:
                    continue
                target = (ROOT / relative.lstrip("/")) if relative.startswith("/") else (page.parent / relative)
                if target.is_dir():
                    target = target / "index.html"
                self.assertTrue(target.is_file(), f"{locale}: {attr}={value} does not resolve to a file")

        attrib = (ASSET / "attrib.js").read_text(encoding="utf-8")
        for token in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "pricing_view", "checkout_start", "IEAttrib"):
            self.assertIn(token, attrib)

    def test_internal_bundle_links_resolve(self):
        for path in sorted(ASSET.rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".txt", ".json", ".xml", ".html"):
                continue
            text = path.read_text(encoding="utf-8")
            for url in set(re.findall(re.escape(BASE) + r"([A-Za-z0-9_./-]*)", text)):
                relative = url.rstrip(".,;)")
                if not relative:
                    target = ASSET / "index.html"
                else:
                    target = ASSET / relative
                    if target.is_dir():
                        target = target / "index.html"
                self.assertTrue(target.is_file(), f"{path.name} links missing {url}")

    def test_no_em_en_dashes_in_bundle(self):
        for path in sorted(ASSET.rglob("*")):
            if not path.is_file():
                continue
            self.assertNotIn(path.suffix, (".woff", ".woff2", ".png", ".jpg", ".jpeg", ".webp"))
            text = path.read_text(encoding="utf-8", errors="ignore")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
