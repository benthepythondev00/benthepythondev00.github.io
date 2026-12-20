"""Checks the Local SEO & AEO Agency Audit Pack localization asset and docs."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "i18n-local-seo-aeo-agency-audit-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/pmtpup"
BASE = "https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/"
STARTER = "https://github.com/benthepythondev00/oss-local-seo-aeo-agency-audit-pack"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL = ("en", "de", "es", "fr", "pt-BR", "ja", "ko")
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
FOUR = {"de": "vier", "es": "cuatro", "fr": "quatre", "pt-BR": "quatro", "ja": "4", "ko": "4"}
DOCS = ROOT / "docs" / "packs" / "local-seo-aeo-agency-audit-pack"
SITE_LLMS = ROOT / "local-seo-aeo-agency-audit-pack" / "llms.txt"


class LocalSeoAeoI18nBundleTest(unittest.TestCase):
    def test_bundle_contains_localized_assets_and_no_web_ui(self):
        for rel in (
            "README.md",
            "locales.json",
            "store-listings.json",
            "hreflang.json",
            "sitemap-hreflang.xml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        for locale in ALL:
            slug = SLUGS[locale]
            self.assertTrue((ASSET / "landing" / f"{slug}.md").is_file(), slug)
            self.assertTrue((ASSET / "llms" / f"{slug}.txt").is_file(), slug)
            self.assertTrue((ASSET / "jsonld" / f"{slug}.json").is_file(), slug)
            self.assertTrue((ASSET / "store-listings" / f"{locale}.md").is_file(), locale)
        # Localization output stays in data, markdown, text, JSON and XML files only.
        for suffix in ("*.html", "*.htm", "*.css", "*.js", "*.woff", "*.woff2"):
            self.assertEqual(list(ASSET.rglob(suffix)), [])

    def test_builder_regenerates_committed_files(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_local_seo_i18n.py"), "--check"],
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
            self.assertEqual(data["price_usd"], 69)
            self.assertEqual(data["checkout_url"], f"{PRODUCT_URL}?{UTM}{locale}")
            self.assertEqual(data["docs_url"], f"{BASE}landing/{SLUGS[locale]}.md")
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
            self.assertIn("69", markdown)
            self.assertIn("450", markdown)
            self.assertIn("10", markdown)
            self.assertIn("900", markdown)
            self.assertIn("810", markdown)
            self.assertIn("START-HERE", markdown)
            self.assertIn("local_audit.py", markdown)
            decimal = lambda a, b: self.assertTrue((a in markdown) or (b in markdown), markdown[:80])
            decimal("67.0", "67,0")
            self.assertIn(FOUR[locale], markdown.lower() if locale not in ("ja", "ko") else markdown)
            for stale in ("PLAYBOOK.md", "NOTION_TEMPLATE.md", "metric_value", "Schedule Trigger", "Upsert Sheet", "ROI spreadsheet calculator", "Notion workspace blueprint", "60-day"):
                self.assertNotIn(stale, markdown)

    def test_landing_docs_have_meta_faq_cta_free_starter_and_language_nav(self):
        locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        for locale in ALL:
            data = locales[locale]
            doc = (ASSET / "landing" / f"{SLUGS[locale]}.md").read_text(encoding="utf-8")
            self.assertIn(data["title"], doc)
            self.assertIn(data["meta_title"], doc)
            self.assertIn(data["meta_description"], doc)
            self.assertIn(data["hero_lede"], doc)
            self.assertIn(data["hero_notes"], doc)
            self.assertIn(f"[{data['cta_label']}]({PRODUCT_URL}?{UTM}{locale})", doc)
            self.assertIn("450", doc)
            self.assertIn("START-HERE", doc)
            self.assertIn("69", doc)
            self.assertIn("local_audit.py", doc)
            if locale in ("de", "es", "fr", "pt-BR"):
                self.assertIn("67,0", doc)
                self.assertIn("41,7", doc)
                self.assertIn("25,3", doc)
            else:
                self.assertIn("67.0", doc)
                self.assertIn("41.7", doc)
                self.assertIn("25.3", doc)
            self.assertIn(f"{BASE}llms/{SLUGS[locale]}.txt", doc)
            self.assertIn(f"{BASE}jsonld/{SLUGS[locale]}.json", doc)
            self.assertIn(STARTER, doc)
            for other in ALL:
                self.assertIn(f"{BASE}landing/{SLUGS[other]}.md", doc)
            for faq in data["faqs"]:
                self.assertIn(faq["q"], doc)
                self.assertIn(faq["a"], doc)
            for stale in ("PLAYBOOK.md", "NOTION_TEMPLATE.md", "metric_value", "Schedule Trigger", "Upsert Sheet", "ROI spreadsheet calculator", "Notion workspace blueprint", "60-day"):
                self.assertNotIn(stale, doc)

    def test_jsonld_and_hreflang_are_valid_and_complete(self):
        mapping = json.loads((ASSET / "hreflang.json").read_text(encoding="utf-8"))["alternates"]
        self.assertEqual(set(mapping), {"en", "x-default", *LOCALES})
        self.assertEqual(mapping["x-default"], mapping["en"])
        self.assertEqual(mapping["en"], f"{BASE}landing/en.md")
        for locale in LOCALES:
            self.assertEqual(mapping[locale], f"{BASE}landing/{SLUGS[locale]}.md")

        root = ET.fromstring((ASSET / "sitemap-hreflang.xml").read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xh": "http://www.w3.org/1999/xhtml"}
        urls = root.findall("sm:url", ns)
        self.assertEqual(len(urls), len(ALL))
        for url in urls:
            links = url.findall("xh:link", ns)
            self.assertEqual(len(links), len(ALL) + 1)
            hrefs = {link.attrib["hreflang"]: link.attrib["href"] for link in links}
            self.assertEqual(set(hrefs), {"en", "x-default", *LOCALES})
            self.assertEqual(hrefs["x-default"], hrefs["en"])
            for locale in ALL:
                self.assertEqual(hrefs[locale], f"{BASE}landing/{SLUGS[locale]}.md")

        for locale in ALL:
            graph = json.loads((ASSET / "jsonld" / f"{SLUGS[locale]}.json").read_text(encoding="utf-8"))
            self.assertEqual(graph["@context"], "https://schema.org")
            types = {node["@type"] for node in graph["@graph"]}
            self.assertEqual(types, {"WebPage", "SoftwareApplication", "FAQPage", "BreadcrumbList"})
            self.assertNotIn("Product", types)
            for node in graph["@graph"]:
                if node["@type"] == "FAQPage":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(len(node["mainEntity"]), 6)
                if node["@type"] == "SoftwareApplication":
                    self.assertEqual(node["offers"]["price"], "69")
                    self.assertEqual(node["offers"]["priceCurrency"], "USD")
                    self.assertEqual(node["operatingSystem"], "n8n")
                    self.assertEqual(len(node["featureList"]), 6)
                if node["@type"] == "WebPage":
                    self.assertEqual(node["url"], f"{BASE}landing/{SLUGS[locale]}.md")

    def test_llms_references_carry_product_and_localized_copy(self):
        for locale in ALL:
            slug = SLUGS[locale]
            text = (ASSET / "llms" / f"{slug}.txt").read_text(encoding="utf-8")
            self.assertIn(f"{BASE}landing/{slug}.md", text)
            self.assertIn(f"utm_content={locale}", text)
            self.assertIn("69", text)
            self.assertIn("450", text)
            self.assertIn("START-HERE", text)
            self.assertIn("local_audit.py", text)
            self.assertIn(STARTER, text)
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn("$69", readme)
        self.assertIn("12,144", readme)
        self.assertIn(STARTER, readme)
        for locale in LOCALES:
            self.assertIn(f"store-listings/{locale}.md", readme)
            self.assertIn(f"landing/{SLUGS[locale]}.md", readme)

    def test_internal_bundle_links_resolve(self):
        for path in sorted(ASSET.rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".txt", ".json", ".xml"):
                continue
            text = path.read_text(encoding="utf-8")
            for url in set(re.findall(re.escape(BASE) + r"([A-Za-z0-9_./-]+)", text)):
                relative = url.rstrip(".,;)")
                self.assertTrue((ASSET / relative).is_file(), f"{path.name} links missing {url}")

    def test_site_llms_and_starter_docs_link_localized_docs_and_live_facts(self):
        llms = SITE_LLMS.read_text(encoding="utf-8")
        self.assertIn("# Local SEO & AEO Agency Audit Pack", llms)
        self.assertIn(STARTER, llms)
        self.assertIn(PRODUCT_URL, llms)
        self.assertIn("$69", llms)
        self.assertIn("12 fictional local businesses", llms)
        self.assertIn("67.0", llms)
        self.assertIn("openapi-3.1.json", llms)
        self.assertIn("postman_collection.json", llms)
        self.assertIn(f"{BASE}README.md", llms)
        for locale in ALL:
            self.assertIn(f"{BASE}landing/{SLUGS[locale]}.md", llms)
        self.assertIn("450 synthetic observations", llms)
        self.assertIn("four built-in observations", llms)
        self.assertIn("START-HERE", llms)
        self.assertIn("10 % or more", llms)
        self.assertIn("No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration", llms)
        for stale in ("PLAYBOOK.md", "NOTION_TEMPLATE.md", "metric_value", "ROI spreadsheet calculator", "Notion workspace blueprint"):
            self.assertNotIn(stale, llms)

    def test_listing_research_and_launch_plan_are_committed(self):
        research = (DOCS / "listing-research.md").read_text(encoding="utf-8")
        launch = (DOCS / "launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline", "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, research)
        self.assertGreaterEqual(research.count("rank before: not found of"), 3)
        rival_urls = re.findall(r"https://[a-z0-9.-]+\.gumroad\.com/l/[A-Za-z0-9_./-]+", research.split("## Applied")[0])
        self.assertGreaterEqual(len(set(rival_urls)), 3)
        self.assertIn(PRODUCT_URL, research)
        self.assertIn("450 synthetic observations", research)
        self.assertIn("10%", research)
        self.assertIn("12,144", research)
        self.assertIn("## Feature baseline", research)
        for item in ("Importable n8n workflow", "Third-party accounts or API keys", "Digital download delivered through Gumroad", "Course, coaching or done-for-you", "Search-click 10% change flags", "Localized metadata", "Free MIT CLI"):
            self.assertIn(item, research)
        for url in rival_urls:
            self.assertRegex(url, r"^https://[a-z0-9.-]+\.gumroad\.com/l/[A-Za-z0-9_./-]+$")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)
        self.assertIn("/record_route", launch)
        self.assertIn(f"{BASE}landing/en.md", launch)
        self.assertIn(STARTER, launch)

    def test_no_em_en_dashes_or_hidden_characters(self):
        files = list(ASSET.rglob("*")) + [SITE_LLMS, DOCS / "listing-research.md", DOCS / "launch-plan.md", ROOT / "scripts" / "build_local_seo_i18n.py"]
        for path in sorted(files):
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)
                for ch in text:
                    self.assertFalse(0x200B <= ord(ch) <= 0x200F or 0x202A <= ord(ch) <= 0x202E or 0x2060 <= ord(ch) <= 0x206F, f"{path} hidden {hex(ord(ch))}")


if __name__ == "__main__":
    unittest.main()
