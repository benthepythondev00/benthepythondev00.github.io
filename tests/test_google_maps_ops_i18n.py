"""Checks the Google Maps Ops Pack localization asset and its OSS starter mirror."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss" / "google-maps-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/boyksz"
BASE = "https://benthepythondev00.github.io/oss/google-maps-ops-pack/"
DOCS = BASE + "README.md"
STARTER = "https://github.com/benthepythondev00/google-maps-ops-pack-starter"
POSTMAN = "https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/e8194de6-cabc-4563-ba1c-b2c7c93a21d3"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
SLUGS = {"de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}


class GoogleMapsI18nBundleTest(unittest.TestCase):
    def test_starter_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_bundle_contains_cli_docs_schemas_i18n_and_no_new_web_ui(self):
        for rel in (
            "README.md",
            "SKILL.md",
            "skills/google-maps-ops-pack/SKILL.md",
            "llms.txt",
            "LICENSE",
            ".gitignore",
            "context7.json",
            "apis.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "mapsops.py",
            "examples/businesses.csv",
            "scripts/build_i18n_docs.py",
            "tests/test_mapsops.py",
            "tests/test_i18n.py",
            ".github/workflows/ci.yml",
            "i18n/README.md",
            "i18n/locales.json",
            "i18n/store-listings.json",
            "i18n/hreflang.json",
            "i18n/sitemap-hreflang.xml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        for locale in LOCALES:
            self.assertTrue((ASSET / "i18n" / "store-listings" / f"{locale}.md").is_file(), locale)
            slug = SLUGS[locale]
            self.assertTrue((ASSET / "i18n" / "landing" / f"{slug}.md").is_file(), slug)
            self.assertTrue((ASSET / "i18n" / "llms" / f"{slug}.txt").is_file(), slug)
            self.assertTrue((ASSET / "i18n" / "jsonld" / f"{slug}.json").is_file(), slug)
        # Localization output stays in data, markdown, text, JSON and XML files only.
        for suffix in ("*.html", "*.htm", "*.css", "*.woff", "*.woff2"):
            self.assertEqual(list((ASSET / "i18n").rglob(suffix)), [])

    def test_builder_regenerates_committed_i18n_docs(self):
        result = subprocess.run(
            [sys.executable, str(ASSET / "scripts" / "build_i18n_docs.py"), "--check"],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_docs_link_live_product_starter_and_localized_assets(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "google-maps-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$79", text)
            self.assertIn(DOCS, text)
            self.assertIn(BASE + "i18n/README.md", text)
            self.assertNotIn("benthepythondev00.github.io/google-maps-ops-pack/", text)
            self.assertNotIn("benthepythondev00.github.io/oss/google-maps-ops-pack/de/", text)
            self.assertNotIn("benthepythondev00.github.io/oss/google-maps-ops-pack/ja/", text)
        for text in (readme, llms):
            self.assertIn(STARTER, text)
            self.assertIn(POSTMAN, text)
        for locale in LOCALES:
            self.assertIn(f"i18n/landing/{SLUGS[locale]}.md", readme)
            self.assertIn(f"{BASE}i18n/landing/{SLUGS[locale]}.md", llms)
            self.assertIn(f"{BASE}i18n/store-listings/{locale}.md", llms)
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("i18n", json.dumps(context7))
        self.assertIn("google-maps-ops-pack/i18n/", json.dumps(context7))

    def test_store_listings_parse_and_match_price_and_utm(self):
        store = json.loads((ASSET / "i18n" / "store-listings.json").read_text(encoding="utf-8"))
        self.assertEqual(tuple(store), LOCALES)
        for locale, data in store.items():
            self.assertEqual(data["price_usd"], 79)
            self.assertEqual(
                data["checkout_url"],
                f"{PRODUCT_URL}?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content={locale}",
            )
            self.assertEqual(data["docs_url"], f"{BASE}i18n/landing/{SLUGS[locale]}.md")
            self.assertEqual(data["llms_url"], f"{BASE}i18n/llms/{SLUGS[locale]}.txt")
            self.assertEqual(len(data["faqs"]), 5)
            self.assertGreaterEqual(len(data["tags"]), 10)
            markdown = (ASSET / "i18n" / "store-listings" / f"{locale}.md").read_text(encoding="utf-8")
            self.assertIn(data["product_title"], markdown)
            self.assertIn(data["cta_label"], markdown)
            self.assertIn(data["checkout_url"], markdown)
            self.assertIn("450", markdown)
            self.assertNotIn("PLAYBOOK.md", markdown)
            self.assertNotIn("metric_value", markdown.split("## ", 1)[0])

    def test_jsonld_and_hreflang_are_valid_and_complete(self):
        mapping = json.loads((ASSET / "i18n" / "hreflang.json").read_text(encoding="utf-8"))["alternates"]
        expected = {"en", "x-default", *LOCALES}
        self.assertEqual(set(mapping), expected)
        self.assertEqual(mapping["en"], DOCS)
        self.assertEqual(mapping["x-default"], DOCS)
        root = ET.fromstring((ASSET / "i18n" / "sitemap-hreflang.xml").read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xh": "http://www.w3.org/1999/xhtml"}
        urls = root.findall("sm:url", ns)
        self.assertEqual(len(urls), 7)
        for url in urls:
            self.assertEqual(len(url.findall("xh:link", ns)), 8)
        for locale in LOCALES:
            graph = json.loads((ASSET / "i18n" / "jsonld" / f"{SLUGS[locale]}.json").read_text(encoding="utf-8"))
            self.assertEqual(graph["@context"], "https://schema.org")
            types = {node["@type"] for node in graph["@graph"]}
            self.assertEqual(types, {"WebPage", "SoftwareApplication", "FAQPage", "BreadcrumbList"})
            for node in graph["@graph"]:
                if node["@type"] == "FAQPage":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(len(node["mainEntity"]), 5)
                if node["@type"] == "SoftwareApplication":
                    self.assertEqual(node["offers"]["price"], "0")
                    self.assertEqual(node["license"], "https://opensource.org/license/mit")

    def test_docs_and_research_match_the_live_pack(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        research = (ROOT / "docs" / "google-maps-ops-pack" / "listing-research.md").read_text(encoding="utf-8")
        plan = (ROOT / "docs" / "google-maps-ops-pack" / "launch-plan.md").read_text(encoding="utf-8")
        for needle in (
            "450 synthetic observations",
            "direction_requests",
            "expected.csv",
            "review_queue.csv",
            "time_budget.csv",
            "START_HERE.md",
            "review_workflow.json",
            "10%",
            "no live feed",
        ):
            self.assertIn(needle.lower(), readme.lower())
        for stale in (
            "Notion workspace blueprint",
            "ROI spreadsheet calculator",
            "PLAYBOOK.md",
            "metric_value",
            "google-maps-ops-pack_sample_450.csv",
            "60-day money-back guarantee",
        ):
            self.assertNotIn(stale, readme)
        self.assertIn("## Search terms", research)
        self.assertIn("## Rivals", research)
        self.assertIn("## Applied", research)
        self.assertIn("## Feature baseline", research)
        self.assertIn("## AI search (GEO/AEO)", research)
        self.assertIn("## Rank after live", research)
        self.assertGreaterEqual(research.count("- ["), 3)
        self.assertIn("## Day 1", plan)
        self.assertIn("## Measure", plan)
        self.assertIn("prd_ae5597c0c1924d96", plan)

    def test_no_em_en_dashes_in_bundle(self):
        for path in sorted(ASSET.rglob("*")):
            if (
                not path.is_file()
                or "__pycache__" in path.parts
                or path.suffix in (".pyc", ".woff2", ".png", ".jpg", ".gif")
            ):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
