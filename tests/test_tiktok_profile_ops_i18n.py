"""Checks the TikTok Profile Ops Pack six-locale localization asset."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "i18n-tiktok-profile-ops-pack"
DOCS = ROOT / "docs" / "packs" / "tiktok-profile-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/zookrm"
STARTER_URL = "https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack"
BASE = "https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL = ("en",) + LOCALES
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="


def leaves(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from leaves(child, f"{path}/{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from leaves(child, f"{path}/{index}")
    elif isinstance(value, str):
        yield path, value


class TikTokProfileOpsI18nTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        cls.store = json.loads((ASSET / "store-listings.json").read_text(encoding="utf-8"))
        cls.facts = json.loads(
            (ASSET / "examples" / "product_facts_2026-12-20.json").read_text(encoding="utf-8")
        )

    def test_bundle_contains_localized_assets_and_no_web_ui(self):
        for rel in (
            "README.md",
            "locales.json",
            "store-listings.json",
            "hreflang.json",
            "sitemap-hreflang.xml",
            "examples/product_facts_2026-12-20.json",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        for locale in ALL:
            slug = SLUGS[locale]
            self.assertTrue((ASSET / "landing" / f"{slug}.md").is_file(), slug)
            self.assertTrue((ASSET / "llms" / f"{slug}.txt").is_file(), slug)
            self.assertTrue((ASSET / "jsonld" / f"{slug}.json").is_file(), slug)
            self.assertTrue((ASSET / "store-listings" / f"{locale}.md").is_file(), locale)
        for suffix in ("*.html", "*.htm", "*.css", "*.jsx", "*.tsx", "*.vue", "*.woff", "*.woff2"):
            self.assertEqual(list(ASSET.rglob(suffix)), [], suffix)

    def test_builder_regenerates_committed_files(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_tiktok_profile_ops_i18n.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_live_facts_fixture_matches_tested_claims(self):
        self.assertEqual(self.facts["permalink"], "zookrm")
        self.assertEqual(self.facts["price_cents"], 5900)
        self.assertEqual(self.facts["currency_code"], "usd")
        self.assertEqual(self.facts["price_formatted"], "$59")
        self.assertEqual(self.facts["name"], "TikTok profile insights review for n8n (manual kit)")
        self.assertIn("400 synthetic observations", self.facts["summary"])
        self.assertEqual(self.facts["file_summaries"]["product"]["formats"], ["ZIP"])
        self.assertEqual(self.facts["file_summaries"]["product"]["total_size"], 11156)
        self.assertEqual(self.facts["file_summaries"]["product"]["count"], 2)
        self.assertEqual(self.facts["ratings"], {"count": 0, "average": 0.0})
        joined = "\n".join(self.facts["description_facts"])
        for needle in (
            "400 synthetic observations",
            "10% or more in either direction",
            "4,500 views",
            "5,400 (+20%)",
            "4,050 (-25%)",
            "START-HERE ZIP",
            "four built-in observations",
            "expected CSV",
            "review worksheet",
            "time budget calculator",
            "setup guide",
            "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration",
            "Created with AI assistance",
        ):
            self.assertIn(needle, joined)
        self.assertEqual(self.facts["free_starter"]["url"], STARTER_URL)

    def test_worked_example_rule_matches_live_listing(self):
        readings = [4500, 5400, 5400, 4050]
        changes = []
        for previous, current in zip(readings, readings[1:]):
            pct = (current - previous) / previous * 100
            if abs(pct) >= 10:
                changes.append((round(pct, 2), current))
        self.assertEqual(changes, [(20.0, 5400), (-25.0, 4050)])
        flat_pct = (readings[2] - readings[1]) / readings[1] * 100
        self.assertEqual(flat_pct, 0.0)
        self.assertLess(abs(flat_pct), 10)

    def test_locale_set_parity_and_translation(self):
        self.assertEqual(tuple(self.locales), ALL)
        self.assertEqual(tuple(self.store), ALL)
        en_keys = {path for path, _ in leaves(self.locales["en"])}
        en_faqs = self.store["en"]["faqs"]
        for locale in LOCALES:
            data = self.locales[locale]
            self.assertEqual(data["code"], locale)
            self.assertEqual(data["hreflang"], locale)
            self.assertEqual(data["dir"], SLUGS[locale])
            self.assertEqual({path for path, _ in leaves(data)}, en_keys, locale)
            self.assertNotEqual(data["title"], self.locales["en"]["title"], locale)
            self.assertNotEqual(data["meta_description"], self.locales["en"]["meta_description"], locale)
            self.assertNotEqual(data["hero"]["lede"], self.locales["en"]["hero"]["lede"], locale)
            self.assertNotEqual(data["hero"]["h1"], self.locales["en"]["hero"]["h1"], locale)
            self.assertNotEqual(data["example"]["p1"], self.locales["en"]["example"]["p1"], locale)
            self.assertNotEqual(data["example"]["p2"], self.locales["en"]["example"]["p2"], locale)
            self.assertEqual(len(data["quickstart"]["steps"]), 5, locale)
            self.assertEqual(len(data["limits"]["items"]), 5, locale)
            for index, faq in enumerate(self.store[locale]["faqs"]):
                self.assertNotEqual(faq["q"], en_faqs[index]["q"], f"{locale} faq {index} q")
                self.assertNotEqual(faq["a"], en_faqs[index]["a"], f"{locale} faq {index} a")
            if locale in ("ja", "ko"):
                self.assertRegex(data["title"], r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]")
            if locale == "de":
                self.assertIn("Prüfung", data["title"])
            if locale == "es":
                self.assertIn("revisión", data["title"])
            if locale == "fr":
                self.assertIn("revue", data["title"])
            if locale == "pt-BR":
                self.assertIn("revisão", data["title"])

    def test_store_listings_match_live_facts_price_and_utm(self):
        required = {
            "locale", "native_name", "docs_url", "llms_url", "checkout_url", "price_usd",
            "price_display", "product_title", "subtitle", "meta_title", "meta_description",
            "summary", "whats_inside", "honest_limits", "tags", "cta_label", "labels", "faqs",
        }
        label_keys = {
            "locale", "product_url", "price", "docs_url", "english_copy", "store_listing",
            "llms", "meta_title", "meta_description", "subtitle", "store_description",
            "included", "limits", "cta", "search_tags", "faq", "starter_cli",
        }
        for locale in ALL:
            data = self.store[locale]
            self.assertEqual(set(data), required, locale)
            self.assertEqual(data["locale"], locale)
            self.assertEqual(data["price_usd"], 59)
            self.assertEqual(data["checkout_url"], f"{PRODUCT_URL}?{UTM}{locale}")
            self.assertEqual(data["docs_url"], f"{BASE}landing/{SLUGS[locale]}.md")
            self.assertEqual(data["llms_url"], f"{BASE}llms/{SLUGS[locale]}.txt")
            self.assertEqual(set(data["labels"]), label_keys, locale)
            self.assertEqual(len(data["whats_inside"]), 6, locale)
            self.assertEqual(len(data["tags"]), 12, locale)
            for tag in data["tags"]:
                self.assertLessEqual(len(tag), 20, f"{locale} tag {tag}")
            self.assertEqual(len(data["faqs"]), 5, locale)
            for field in ("subtitle", "meta_title", "meta_description", "price_display"):
                self.assertIn("59", data[field], f"{locale} {field}")
            payload = json.dumps(data, ensure_ascii=False)
            for stale in ("650", "Studio reel", "video_plays", "Instagram", "PLAYBOOK.md", "metric_value"):
                self.assertNotIn(stale, payload, f"{locale} stale claim {stale}")
            markdown = (ASSET / "store-listings" / f"{locale}.md").read_text(encoding="utf-8")
            self.assertIn(data["product_title"], markdown)
            self.assertIn(data["cta_label"], markdown)
            self.assertIn(data["checkout_url"], markdown)
            self.assertIn("59", markdown)
            self.assertIn("400", markdown)
            self.assertIn("START-HERE", markdown)
            self.assertIn(STARTER_URL, markdown)

    def test_landing_docs_have_meta_faq_cta_and_language_nav(self):
        for locale in ALL:
            data = self.locales[locale]
            s = self.store[locale]
            slug = SLUGS[locale]
            doc = (ASSET / "landing" / f"{slug}.md").read_text(encoding="utf-8")
            self.assertIn(data["title"], doc)
            self.assertIn(s["meta_title"], doc)
            self.assertIn(s["meta_description"], doc)
            self.assertIn(data["hero"]["lede"], doc)
            self.assertIn(data["hero"]["notes"], doc)
            self.assertIn(data["cta"]["primary"], doc)
            self.assertIn(f"{PRODUCT_URL}?{UTM}{locale}", doc)
            self.assertIn("400", doc)
            self.assertIn("START-HERE", doc)
            self.assertIn("59", doc)
            self.assertIn(STARTER_URL, doc)
            self.assertIn(f"{BASE}llms/{slug}.txt", doc)
            self.assertIn(f"{BASE}jsonld/{slug}.json", doc)
            for other in ALL:
                self.assertIn(f"{BASE}landing/{SLUGS[other]}.md", doc)
            for faq in s["faqs"]:
                self.assertIn(faq["q"], doc)
                self.assertIn(faq["a"], doc)
            for stale in ("650", "Studio reel", "video_plays", "Instagram"):
                self.assertNotIn(stale, doc)

    def test_localized_copy_keeps_live_facts(self):
        for locale in ALL:
            data = self.locales[locale]
            s = self.store[locale]
            slug = SLUGS[locale]
            blob = "\n".join(
                [
                    (ASSET / "landing" / f"{slug}.md").read_text(encoding="utf-8"),
                    (ASSET / "store-listings" / f"{locale}.md").read_text(encoding="utf-8"),
                    (ASSET / "llms" / f"{slug}.txt").read_text(encoding="utf-8"),
                ]
            )
            compact = re.sub(r"[\s.,\u00a0\u202f\u2009]", "", blob)
            for expected in ("400", "59", "4500", "5400", "4050"):
                self.assertIn(expected, compact, f"{locale} missing {expected}")
            self.assertIn("Maker profile 1", blob)
            self.assertRegex(blob, r"10\s?%")
            self.assertRegex(blob, r"\+20\s?%")
            self.assertRegex(blob, r"-25\s?%")
            self.assertIn("START-HERE", blob)
            self.assertEqual(len(data["quickstart"]["steps"]), 5)
            self.assertEqual(len(data["limits"]["items"]), 5)
            self.assertEqual(len(s["whats_inside"]), 6)

    def test_research_and_launch_docs_exist(self):
        research = (DOCS / "listing-research.md").read_text(encoding="utf-8")
        self.assertTrue(research.startswith("# Listing research: TikTok Profile Ops Pack (Gumroad)"))
        for heading in (
            "## Search terms",
            "## Rivals",
            "## Applied",
            "## Feature baseline",
            "## AI search (GEO/AEO)",
            "## Rank after live",
        ):
            self.assertIn(heading, research)
        for url in (
            PRODUCT_URL,
            STARTER_URL,
            "https://thelazyagent.gumroad.com/l/libggb",
            "https://lorrainekamesha.gumroad.com/l/xvaxj",
            "https://kelseyohcriner.gumroad.com/l/tklhj",
            "https://hoxy.gumroad.com/l/cwyxns",
            "https://sortedsapling.gumroad.com/l/balfm",
            "https://azmatkhan6.gumroad.com/l/tbfbqp",
        ):
            self.assertIn(url, research)
        self.assertGreaterEqual(research.count("- ["), 6)
        for term in ("tiktok profile", "tiktok analytics", "tiktok insights", "n8n tiktok", "tiktok audit", "tiktok automation"):
            self.assertIn(f"- {term}: rank before:", research)
        launch = (DOCS / "launch-plan.md").read_text(encoding="utf-8")
        self.assertTrue(launch.startswith("# Launch week: TikTok Profile Ops Pack localization (Gumroad)"))
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)
        self.assertIn(PRODUCT_URL, launch)
        self.assertIn("prd_2677ef037a42481b", launch)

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
            slug = SLUGS[locale]
            graph = json.loads((ASSET / "jsonld" / f"{slug}.json").read_text(encoding="utf-8"))
            self.assertEqual(graph["@context"], "https://schema.org")
            types = {node["@type"] for node in graph["@graph"]}
            self.assertEqual(types, {"WebPage", "SoftwareApplication", "HowTo", "FAQPage", "BreadcrumbList"})
            self.assertNotIn("Product", types)
            for node in graph["@graph"]:
                if node["@type"] == "FAQPage":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(len(node["mainEntity"]), 5)
                if node["@type"] == "SoftwareApplication":
                    self.assertEqual(node["offers"]["price"], "59")
                    self.assertEqual(node["offers"]["priceCurrency"], "USD")
                    self.assertEqual(node["operatingSystem"], "n8n")
                    self.assertEqual(len(node["featureList"]), 6)
                    self.assertIn(STARTER_URL, node["sameAs"])
                if node["@type"] == "HowTo":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(len(node["step"]), 5)
                if node["@type"] == "WebPage":
                    self.assertEqual(node["url"], f"{BASE}landing/{slug}.md")

    def test_llms_references_and_readme_carry_product_facts(self):
        for locale in ALL:
            slug = SLUGS[locale]
            text = (ASSET / "llms" / f"{slug}.txt").read_text(encoding="utf-8")
            self.assertIn(f"{BASE}landing/{slug}.md", text)
            self.assertIn(f"utm_content={locale}", text)
            self.assertIn("59", text)
            self.assertIn("400", text)
            self.assertIn("START-HERE", text)
            self.assertIn(STARTER_URL, text)
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn("$59", readme)
        self.assertIn(STARTER_URL, readme)
        self.assertIn("11,156", readme)
        for locale in LOCALES:
            self.assertIn(f"store-listings/{locale}.md", readme)
            self.assertIn(f"landing/{SLUGS[locale]}.md", readme)

    def test_internal_bundle_links_resolve(self):
        for path in sorted(ASSET.rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".txt", ".json", ".xml"):
                continue
            text = path.read_text(encoding="utf-8")
            for url in set(re.findall(re.escape(BASE) + r"([A-Za-z0-9_./#-]+)", text)):
                relative = url.rstrip(".,;)")
                self.assertTrue((ASSET / relative).exists(), f"{path.name} links missing {url}")

    def test_no_em_en_dashes_in_bundle_and_docs(self):
        files = list(ASSET.rglob("*")) + [
            ROOT / "scripts" / "build_tiktok_profile_ops_i18n.py",
            ROOT / "tests" / "test_tiktok_profile_ops_i18n.py",
        ]
        if DOCS.is_dir():
            files += list(DOCS.rglob("*"))
        for path in files:
            if not path.is_file() or path.suffix in (".pyc", ".png", ".webp"):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
