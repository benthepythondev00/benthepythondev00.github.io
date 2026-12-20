"""Tests for the localized metadata, landing copy, store listings and sample rule."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / "i18n"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL_LOCALES = ("en",) + LOCALES
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/hngpcu"
BASE = "https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/"
I18N_BASE = BASE + "i18n/"
RELATED_API_URL = "https://api.market/store/benthepythondev/instagram-video-downloader"
RELATED_APIFY_URL = "https://apify.com/benthepythondev/instagram-video-downloader"
CHECKOUT_QUERY = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="


def leaves(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from leaves(child, f"{path}/{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from leaves(child, f"{path}/{index}")
    elif isinstance(value, str):
        yield path, value


class LocalizationAssetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.locales = json.loads((I18N / "locales.json").read_text(encoding="utf-8"))
        cls.store = json.loads((I18N / "store-listings.json").read_text(encoding="utf-8"))
        cls.facts = json.loads((ROOT / "examples" / "product_facts_2026-12-20.json").read_text(encoding="utf-8"))

    def test_locale_set_parity_and_language_codes(self):
        self.assertEqual(tuple(self.locales), ALL_LOCALES)
        self.assertEqual(tuple(self.store), ALL_LOCALES)
        en_keys = {path for path, _ in leaves(self.locales["en"])}
        for locale in LOCALES:
            data = self.locales[locale]
            self.assertEqual(data["code"], locale)
            self.assertEqual(data["hreflang"], locale)
            self.assertEqual(data["dir"], SLUGS[locale])
            current = {path for path, _ in leaves(data)}
            self.assertEqual(current, en_keys, locale)
        for path, text in leaves(self.locales["en"]):
            if "{prefix}" in text:
                for locale in LOCALES:
                    self.assertIn("{prefix}", dict(leaves(self.locales[locale]))[path])

    def test_only_code_and_command_strings_are_untranslated(self):
        allow = re.compile(
            r"^(?:[\w./\-]+|\{.*|https?://.*|"
            r".*(?:Instagram Video Downloader Ops Pack|review_workflow\.json|observations\.csv|"
            r"expected\.csv|review_queue\.csv|time_budget\.csv|START_HERE\.md|START-HERE|"
            r"n8n|YouTube|Vimeo|Notion|Google Sheets|Code|Flag material changes|Sample observations|"
            r"minimumPercent|video_plays|entity_name|captured_at|id|unit|plays|status|unreviewed changes|"
            r"Studio reel 1|=B2\*B3/60\*B4-B5).*)$"
        )
        en = dict(leaves(self.locales["en"]))
        same_unexpected = []
        for locale in LOCALES:
            current = dict(leaves(self.locales[locale]))
            for path, text in current.items():
                if len(text) > 20 and text == en[path] and "\n" not in text:
                    if not allow.match(text):
                        same_unexpected.append((locale, path, text[:80]))
        self.assertEqual(same_unexpected, [])

    def test_store_listing_metadata_is_complete_for_all_locales(self):
        required = {
            "locale", "native_name", "docs_url", "llms_url", "checkout_url", "price_usd",
            "price_display", "product_title", "subtitle", "meta_title", "meta_description",
            "summary", "whats_inside", "honest_limits", "tags", "cta_label", "labels", "faqs",
        }
        label_keys = {
            "locale", "product_url", "price", "docs_url", "english_copy", "store_listing", "llms",
            "meta_title", "meta_description", "subtitle", "store_description", "included",
            "limits", "cta", "search_tags", "faq",
        }
        for locale in ALL_LOCALES:
            data = self.store[locale]
            self.assertEqual(set(data), required, locale)
            self.assertEqual(data["locale"], locale)
            self.assertEqual(data["price_usd"], 59)
            for field in ("subtitle", "meta_title", "meta_description", "price_display"):
                self.assertIn("59", data[field], f"{locale} {field}")
            for key in ("docs_url", "llms_url"):
                # Derived per-locale URLs live in the generated markdown; JSON keeps empty placeholders only for en.
                self.assertIn(key, data)
            self.assertEqual(set(data["labels"]), label_keys, locale)
            self.assertEqual(len(data["whats_inside"]), 6, locale)
            self.assertGreaterEqual(len(data["tags"]), 10, locale)
            self.assertTrue(all(len(tag) <= 20 for tag in data["tags"]), f"{locale} tag over 20 chars")
            self.assertEqual(len(data["faqs"]), 5, locale)
            for item in data["faqs"]:
                self.assertTrue(item["q"].strip() and item["a"].strip(), locale)

    def test_store_listing_claims_match_verified_gumroad_facts(self):
        for locale, data in self.store.items():
            payload = json.dumps(
                {k: data[k] for k in ("product_title", "subtitle", "meta_title", "meta_description",
                                      "summary", "whats_inside", "honest_limits", "tags", "cta_label")},
                ensure_ascii=False,
            )
            for needle in ("400", "10%", "expected.csv", "review_queue.csv", "time_budget.csv",
                           "START_HERE.md", "review_workflow.json", "observations.csv", "59"):
                self.assertIn(needle, payload, f"{locale} missing {needle}")
            for stale in ("500", "open_roles", "PLAYBOOK.md", "metric_value", "Notion workspace blueprint",
                          "download the video", "live feed is included"):
                self.assertNotIn(stale, payload, f"{locale} stale claim {stale}")
            blob = json.dumps(data, ensure_ascii=False)
            self.assertIn("59", blob, locale)
        for needle in ("400 synthetic observations", "10% or more in either direction",
                       "5,000 plays", "6,000 (+20%)", "4,500 (-25%)", "START-HERE ZIP",
                       "without credentials", "review worksheet for spreadsheets or Notion",
                       "time budget calculator", "setup guide", "No live feed, scraper, downloader",
                       "Created with AI assistance"):
            self.assertIn(needle, " ".join(self.facts["description_facts"]), needle)
        self.assertEqual(self.facts["price_cents"], 5900)
        self.assertEqual(self.facts["permalink"], "hngpcu")

    def test_generated_markdown_llms_jsonld_hreflang_match_builder(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_i18n_docs.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for locale in ALL_LOCALES:
            slug = SLUGS[locale]
            expected_checkout = f"{PRODUCT_URL}?{CHECKOUT_QUERY}{locale}"
            listing = (I18N / "store-listings" / f"{locale}.md").read_text(encoding="utf-8")
            self.assertIn(self.store[locale]["product_title"], listing)
            self.assertIn(self.store[locale]["meta_title"], listing)
            self.assertIn(expected_checkout, listing)
            self.assertIn(f"{I18N_BASE}landing/{slug}.md", listing)
            for item in self.store[locale]["faqs"]:
                self.assertIn(item["q"], listing)
            landing = (I18N / "landing" / f"{slug}.md").read_text(encoding="utf-8")
            self.assertIn(self.locales[locale]["hero"]["h1"], landing)
            self.assertIn(expected_checkout, landing)
            self.assertIn(f"landing/{slug}.md", landing)
            llms = (I18N / "llms" / f"{slug}.txt").read_text(encoding="utf-8")
            self.assertIn(self.store[locale]["product_title"], llms)
            self.assertIn(f"locale: {locale}", llms)
            self.assertIn(f"{I18N_BASE}landing/{slug}.md", llms)
            self.assertIn(f"store-listings/{locale}.md", llms)
            self.assertIn(expected_checkout, llms)
            graph = json.loads((I18N / "jsonld" / f"{slug}.json").read_text(encoding="utf-8"))
            self.assertEqual(graph["@context"], "https://schema.org")
            nodes = {node["@type"]: node for node in graph["@graph"]}
            self.assertEqual(set(nodes), {"WebPage", "SoftwareApplication", "HowTo", "FAQPage", "BreadcrumbList"})
            self.assertEqual(nodes["WebPage"]["inLanguage"], locale)
            self.assertEqual(nodes["SoftwareApplication"]["offers"]["price"], "59")
            self.assertEqual(nodes["SoftwareApplication"]["offers"]["priceCurrency"], "USD")
            self.assertEqual(nodes["SoftwareApplication"]["offers"]["url"], expected_checkout)
            self.assertEqual(len(nodes["HowTo"]["step"]), 5)
            self.assertEqual(len(nodes["FAQPage"]["mainEntity"]), 5)
            self.assertNotIn("aggregateRating", json.dumps(graph))
            self.assertNotIn("Product", nodes)

    def test_hreflang_map_and_sitemap_alternates(self):
        mapping = json.loads((I18N / "hreflang.json").read_text(encoding="utf-8"))
        alts = mapping["alternates"]
        expected_keys = {"en", "x-default", *LOCALES}
        self.assertEqual(set(alts), expected_keys)
        for locale in ALL_LOCALES:
            self.assertEqual(alts[locale], f"{I18N_BASE}landing/{SLUGS[locale]}.md")
        self.assertEqual(alts["x-default"], f"{I18N_BASE}landing/en.md")
        root = ET.fromstring((I18N / "sitemap-hreflang.xml").read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xh": "http://www.w3.org/1999/xhtml"}
        urls = root.findall("sm:url", ns)
        self.assertEqual(len(urls), len(ALL_LOCALES))
        locs = {u.find("sm:loc", ns).text for u in urls}
        self.assertEqual(locs, {alts[k] for k in ALL_LOCALES})
        for url in urls:
            links = url.findall("xh:link", ns)
            self.assertEqual(len(links), len(ALL_LOCALES) + 1)
            hreflangs = {link.attrib["hreflang"] for link in links}
            self.assertEqual(hreflangs, expected_keys)
            loc = url.find("sm:loc", ns).text
            self.assertIn(loc, {link.attrib["href"] for link in links})

    def test_public_docs_are_truthful_and_linked(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        for text in (readme, llms):
            self.assertIn(BASE + "i18n/README.md", text)
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$59 one-time", text)
            self.assertNotIn("/products/instagram-video-downloader-ops-pack/de/", text)
            self.assertNotIn("/products/instagram-video-downloader-ops-pack/ja/", text)
            self.assertIn("review_workflow.json", text)
            self.assertIn("observations.csv", text)
            self.assertIn("expected.csv", text)
            self.assertIn("review_queue.csv", text)
            self.assertIn("time_budget.csv", text)
            self.assertIn("START_HERE.md", text)
            self.assertNotIn("PLAYBOOK.md", text)
            self.assertNotIn("Notion workspace blueprint", text)
        self.assertIn(RELATED_API_URL, readme + llms)
        self.assertIn(RELATED_APIFY_URL, readme + llms)
        self.assertIn("python3 scripts/verify_sample.py", readme)
        for locale in ALL_LOCALES:
            self.assertIn(f"i18n/landing/{SLUGS[locale]}.md", readme)
            self.assertIn(f"{I18N_BASE}landing/{SLUGS[locale]}.md", llms)
        for locale in LOCALES:
            self.assertIn(f"{I18N_BASE}store-listings/{locale}.md", llms)
            self.assertIn(f"{I18N_BASE}llms/{SLUGS[locale]}.txt", llms)

    def test_sample_verifier_reports_the_documented_example(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "verify_sample.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "rows": 4,
            "flags": 2,
            "flag_percents": [20.0, -25.0],
            "default_net_usd": 0.0,
            "example_net_usd": 250.0,
        })

    def test_no_em_en_dashes_or_hidden_characters(self):
        paths = sorted(I18N.rglob("*")) + [
            ROOT / "README.md", ROOT / "llms.txt", ROOT / "scripts" / "build_i18n_docs.py",
            ROOT / "scripts" / "verify_sample.py",
        ]
        for path in paths:
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)
                for ch in text:
                    self.assertNotIn(ord(ch), set(range(0x200B, 0x2010)), f"hidden {hex(ord(ch))}")

    def test_generated_links_resolve_to_committed_files(self):
        prefix = BASE
        repo_root = ROOT.parents[1]
        urls = set()
        for path in sorted(I18N.rglob("*.md")) + sorted(I18N.rglob("*.txt")):
            text = path.read_text(encoding="utf-8")
            urls.update(re.findall(r"https://benthepythondev00\.github\.io/products/instagram-video-downloader-ops-pack/[^\s)\]`|]+", text))
        self.assertTrue(urls)
        for url in sorted(urls):
            rel = url[len(prefix):]
            self.assertTrue((repo_root / "products" / "instagram-video-downloader-ops-pack" / rel).is_file(), url)
        readme = (I18N / "README.md").read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", readme):
            if target.startswith("http"):
                continue
            self.assertTrue((I18N / target).is_file(), target)

    def test_no_html_or_font_assets_added_by_localization(self):
        for suffix in ("*.html", "*.css", "*.woff", "*.woff2", "*.jsx", "*.tsx", "*.vue"):
            self.assertEqual(list((ROOT / "i18n").rglob(suffix)), [])
        self.assertEqual(list(ROOT.glob("*.html")), [])


if __name__ == "__main__":
    unittest.main()
