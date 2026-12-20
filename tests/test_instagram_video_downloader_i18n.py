"""Checks the Instagram video downloader ops pack localization asset at repo level."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "products" / "instagram-video-downloader-ops-pack"
DOCS = ROOT / "docs" / "instagram-video-downloader-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/hngpcu"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL_LOCALES = ("en",) + LOCALES
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}


class InstagramVideoDownloaderI18nBundleTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_bundle_contains_docs_examples_i18n_and_no_web_ui(self):
        for rel in (
            "README.md", "llms.txt",
            "scripts/build_i18n_docs.py", "scripts/verify_sample.py",
            "tests/test_i18n.py",
            "examples/studio_reel_sample.csv", "examples/expected_flags.csv",
            "examples/time_budget_template.csv", "examples/product_facts_2026-12-20.json",
            "i18n/README.md", "i18n/locales.json", "i18n/store-listings.json",
            "i18n/hreflang.json", "i18n/sitemap-hreflang.xml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        for locale in ALL_LOCALES:
            slug = SLUGS[locale]
            self.assertTrue((ASSET / "i18n" / "landing" / f"{slug}.md").is_file(), slug)
            self.assertTrue((ASSET / "i18n" / "llms" / f"{slug}.txt").is_file(), slug)
            self.assertTrue((ASSET / "i18n" / "jsonld" / f"{slug}.json").is_file(), slug)
            self.assertTrue((ASSET / "i18n" / "store-listings" / f"{locale}.md").is_file(), locale)
        for suffix in ("*.html", "*.htm", "*.css", "*.jsx", "*.tsx", "*.vue", "*.woff", "*.woff2"):
            self.assertEqual(list(ASSET.rglob(suffix)), [], suffix)

    def test_builder_and_sample_check_pass(self):
        check = subprocess.run(
            [sys.executable, str(ASSET / "scripts" / "build_i18n_docs.py"), "--check"],
            cwd=ASSET, capture_output=True, text=True,
        )
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        verify = subprocess.run(
            [sys.executable, str(ASSET / "scripts" / "verify_sample.py")],
            cwd=ASSET, capture_output=True, text=True,
        )
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        summary = json.loads(verify.stdout)
        self.assertEqual(summary["flags"], 2)
        self.assertEqual(summary["flag_percents"], [20.0, -25.0])
        self.assertEqual(summary["example_net_usd"], 250.0)

    def test_store_listings_parse_and_match_price_and_utm(self):
        store = json.loads((ASSET / "i18n" / "store-listings.json").read_text(encoding="utf-8"))
        self.assertEqual(tuple(store), ALL_LOCALES)
        for locale, data in store.items():
            self.assertEqual(data["price_usd"], 59)
            expected = (
                f"{PRODUCT_URL}?utm_source=i18n_listing&utm_medium=localized_store"
                f"&utm_campaign=factory_bundles&utm_content={locale}"
            )
            markdown = (ASSET / "i18n" / "store-listings" / f"{locale}.md").read_text(encoding="utf-8")
            self.assertIn(expected, markdown)
            self.assertIn(data["product_title"], markdown)
            self.assertIn("400", markdown)
            self.assertNotIn("PLAYBOOK.md", markdown)
            self.assertNotIn("metric_value", markdown.split("## ", 1)[0])

    def test_listing_research_and_launch_plan_follow_the_required_format(self):
        research = (DOCS / "listing-research.md").read_text(encoding="utf-8")
        launch = (DOCS / "launch-plan.md").read_text(encoding="utf-8")
        self.assertTrue(research.startswith("# Listing research: Instagram Video Downloader Ops Pack (Gumroad)"))
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline",
                        "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, research)
        self.assertGreaterEqual(research.count("- ["), 6)
        self.assertTrue(launch.startswith("# Launch week: Instagram Video Downloader Ops Pack localization (Gumroad)"))
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)
        self.assertIn(PRODUCT_URL, research)
        self.assertIn(PRODUCT_URL, launch)

    def test_no_em_en_dashes_or_hidden_characters(self):
        for path in sorted(ASSET.rglob("*")) + sorted(DOCS.rglob("*")):
            if not path.is_file() or path.suffix in (".png", ".webp", ".pyc"):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
