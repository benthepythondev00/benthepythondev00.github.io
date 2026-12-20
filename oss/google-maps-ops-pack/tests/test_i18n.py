"""Tests for the localized metadata, landing copy, store listings and manifests."""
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
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/boyksz"
BASE = "https://benthepythondev00.github.io/oss/google-maps-ops-pack/"
EN_DOCS = BASE + "README.md"
STARTER = "https://github.com/benthepythondev00/google-maps-ops-pack-starter"
POSTMAN = "https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/e8194de6-cabc-4563-ba1c-b2c7c93a21d3"
SLUGS = {"de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}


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

    def test_locale_set_parity_and_language_codes(self):
        self.assertEqual(tuple(self.locales), ALL_LOCALES)
        en_keys = {path for path, _ in leaves(self.locales["en"])}
        for locale in LOCALES:
            data = self.locales[locale]
            self.assertEqual(data["code"], locale)
            self.assertEqual(data["hreflang"], locale)
            self.assertEqual(data["dir"], SLUGS[locale])
            self.assertNotIn("store_listing", data)
            current = {path for path, _ in leaves(data)}
            self.assertEqual(current, en_keys, locale)
        for path, text in leaves(self.locales["en"]):
            self.assertIn(path, {p for p, _ in leaves(self.locales["de"])})
            if "{prefix}" in text:
                for locale in LOCALES:
                    value = dict(leaves(self.locales[locale]))[path]
                    self.assertIn("{prefix}", value, f"{locale} {path}")

    def test_only_code_and_command_strings_are_untranslated(self):
        allow = re.compile(
            r"^(?:<code>.*</code>|[\w./\-]+|\{.*|https?://.*|"
            r".*(?:python3 mapsops\.py|mapsops\.py|reports/|examples/businesses\.csv|"
            r"openapi-3\.1\.json|postman_collection\.json|SKILL\.md|context7\.json|apis\.json|"
            r"scripts/build_i18n_docs\.py|--|serve|/businesses|/summary|/schema|/health|"
            r"<code>).*)$"
        )
        en = dict(leaves(self.locales["en"]))
        for locale in LOCALES:
            current = dict(leaves(self.locales[locale]))
            same = [path for path, text in current.items() if len(text) > 20 and text == en[path]]
            unexpected = [
                path for path in same
                if not allow.match(en[path]) and "\n" not in en[path]
                and not en[path].startswith(("git clone ", "python3 "))
            ]
            self.assertEqual(unexpected, [], f"{locale} untranslated: {unexpected[:5]}")

    def test_store_listing_metadata_is_complete_for_six_locales(self):
        self.assertEqual(tuple(self.store), LOCALES)
        required = {
            "locale", "native_name", "docs_url", "llms_url", "checkout_url", "price_usd",
            "price_display", "product_title", "subtitle", "meta_title", "meta_description",
            "summary", "whats_inside", "honest_limits", "tags", "cta_label", "labels", "faqs",
        }
        label_keys = {
            "locale", "product_url", "price", "docs_url", "starter_repo", "meta_title",
            "meta_description", "subtitle", "store_description", "included", "limits", "cta",
            "search_tags", "faq",
        }
        for locale in LOCALES:
            data = self.store[locale]
            self.assertEqual(set(data), required, locale)
            self.assertEqual(data["locale"], locale)
            self.assertEqual(data["price_usd"], 79)
            self.assertIn("79", data["subtitle"] + data["meta_title"] + data["meta_description"], locale)
            self.assertEqual(
                data["checkout_url"],
                f"{PRODUCT_URL}?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content={locale}",
            )
            self.assertTrue(data["docs_url"].startswith(BASE), locale)
            self.assertTrue(data["docs_url"].endswith(f"/i18n/landing/{SLUGS[locale]}.md"), locale)
            self.assertTrue(data["llms_url"].endswith(f"/i18n/llms/{SLUGS[locale]}.txt"), locale)
            self.assertEqual(set(data["labels"]), label_keys, locale)
            self.assertEqual(len(data["whats_inside"]), 6, locale)
            self.assertGreaterEqual(len(data["tags"]), 10, locale)
            self.assertEqual(len(data["faqs"]), 5, locale)
            for item in data["faqs"]:
                self.assertTrue(item["q"].strip() and item["a"].strip(), locale)

    def test_store_listing_claims_match_live_gumroad_pack_facts(self):
        for locale, data in self.store.items():
            blob = json.dumps(data, ensure_ascii=False)
            payload = json.dumps(
                {k: data[k] for k in (
                    "product_title", "subtitle", "meta_title", "meta_description",
                    "summary", "whats_inside", "honest_limits", "tags", "cta_label",
                )},
                ensure_ascii=False,
            )
            for needle in (
                "450", "direction_requests", "unit", "expected.csv", "review_queue.csv",
                "time_budget.csv", "START_HERE.md", "review_workflow.json", "10",
            ):
                self.assertIn(needle, payload, f"{locale} missing {needle}")
            for stale in (
                "PLAYBOOK.md", "metric_value", "NOTION_TEMPLATE.md",
                "google-maps-ops-pack_workflow.json", "Notion workspace blueprint",
                "ROI spreadsheet calculator", "60-day money-back guarantee",
            ):
                self.assertNotIn(stale, blob, f"{locale} stale claim {stale}")

    def test_generated_markdown_llms_jsonld_hreflang_match_builder(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_i18n_docs.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for locale in LOCALES:
            slug = SLUGS[locale]
            listing = (I18N / "store-listings" / f"{locale}.md").read_text(encoding="utf-8")
            self.assertIn(self.store[locale]["product_title"], listing)
            self.assertIn(self.store[locale]["meta_title"], listing)
            self.assertIn(self.store[locale]["checkout_url"], listing)
            self.assertIn(STARTER, listing)
            self.assertIn(self.store[locale]["docs_url"], listing)
            for item in self.store[locale]["faqs"]:
                self.assertIn(item["q"], listing)
            landing = (I18N / "landing" / f"{slug}.md").read_text(encoding="utf-8")
            self.assertIn(self.locales[locale]["hero"]["h1"], landing)
            self.assertIn(self.store[locale]["checkout_url"], landing)
            self.assertIn(f"landing/{slug}.md", landing)
            llms = (I18N / "llms" / f"{slug}.txt").read_text(encoding="utf-8")
            self.assertIn(f"locale: {locale}", llms)
            self.assertIn(self.store[locale]["docs_url"], llms)
            self.assertIn(f"store-listings/{locale}.md", llms)
            self.assertIn(self.store[locale]["checkout_url"], llms)
            self.assertIn(POSTMAN, llms)
            graph = json.loads((I18N / "jsonld" / f"{slug}.json").read_text(encoding="utf-8"))
            self.assertEqual(graph["@context"], "https://schema.org")
            nodes = {node["@type"]: node for node in graph["@graph"]}
            self.assertEqual(set(nodes), {"WebPage", "SoftwareApplication", "FAQPage", "BreadcrumbList"})
            self.assertEqual(nodes["WebPage"]["inLanguage"], locale)
            self.assertEqual(nodes["SoftwareApplication"]["offers"]["price"], "0")
            self.assertEqual(len(nodes["FAQPage"]["mainEntity"]), len(self.locales[locale]["faq"]["items"]))
            self.assertNotIn("aggregateRating", json.dumps(graph))
            self.assertNotIn("Product", nodes)

    def test_hreflang_map_and_sitemap_alternates(self):
        mapping = json.loads((I18N / "hreflang.json").read_text(encoding="utf-8"))
        alts = mapping["alternates"]
        self.assertEqual(set(alts), {"en", "x-default", "de", "es", "fr", "pt-BR", "ja", "ko"})
        for locale in LOCALES:
            self.assertEqual(alts[locale], f"{BASE}i18n/landing/{SLUGS[locale]}.md")
        self.assertEqual(alts["en"], EN_DOCS)
        self.assertEqual(alts["x-default"], EN_DOCS)
        root = ET.fromstring((I18N / "sitemap-hreflang.xml").read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xh": "http://www.w3.org/1999/xhtml"}
        urls = root.findall("sm:url", ns)
        self.assertEqual(len(urls), 7)
        locs = {u.find("sm:loc", ns).text for u in urls}
        self.assertEqual(locs, {alts[k] for k in ("en", "de", "es", "fr", "pt-BR", "ja", "ko")})
        for url in urls:
            links = url.findall("xh:link", ns)
            self.assertEqual(len(links), 8)
            hreflangs = {link.attrib["hreflang"] for link in links}
            self.assertEqual(hreflangs, {"en", "x-default", "de", "es", "fr", "pt-BR", "ja", "ko"})
            loc = url.find("sm:loc", ns).text
            self.assertIn(loc, {link.attrib["href"] for link in links})

    def test_docs_are_truthful_about_localization_and_pack_contents(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        nested = (ROOT / "skills" / "google-maps-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(BASE + "i18n/README.md", text)
            self.assertNotIn("/oss/google-maps-ops-pack/de/", text)
            self.assertNotIn("/oss/google-maps-ops-pack/ja/", text)
            self.assertNotIn("benthepythondev00.github.io/google-maps-ops-pack/", text)
            self.assertNotIn("Notion workspace blueprint", text)
            self.assertNotIn("PLAYBOOK.md", text)
        self.assertIn(PRODUCT_URL, readme + skill + llms)
        self.assertIn(STARTER, readme + skill + llms)
        self.assertIn("i18n/", json.dumps(context7))
        self.assertNotIn("/{de,es,fr,ja,ko}/", json.dumps(context7))
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertIn(STARTER, json.dumps(apis))
        self.assertIn("i18n/landing/", readme)
        self.assertIn("scripts/build_i18n_docs.py", readme)
        for locale in LOCALES:
            self.assertIn(f"i18n/landing/{SLUGS[locale]}.md", readme)
            if locale == "ko":
                self.assertIn("i18n/landing/ko.md", llms)

    def test_no_em_en_dashes_or_hidden_characters(self):
        paths = sorted(I18N.rglob("*")) + [
            ROOT / "README.md", ROOT / "SKILL.md", ROOT / "llms.txt",
            ROOT / "context7.json", ROOT / "apis.json", ROOT / "scripts" / "build_i18n_docs.py",
        ]
        for path in paths:
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, str(path))
            self.assertNotIn("\u2013", text, str(path))
            for ch in text:
                self.assertNotIn(ord(ch), set(range(0x200B, 0x2010)), f"{path} hidden {hex(ord(ch))}")

    def test_manifests_still_match_the_local_api(self):
        openapi = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertEqual(
            set(openapi["paths"]),
            {"/health", "/schema", "/summary", "/businesses", "/businesses/{place_id}"},
        )
        postman = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            postman["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        for route in ("/health", "/schema", "/summary", "/businesses"):
            self.assertIn(route, json.dumps(postman))
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(context7["$schema"], "https://context7.com/schema/context7.json")
        self.assertGreaterEqual(len(context7["rules"]), 7)
        self.assertIn("i18n", json.dumps(context7))


if __name__ == "__main__":
    unittest.main()
