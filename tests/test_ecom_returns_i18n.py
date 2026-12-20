"""Checks the E-Commerce Returns & Margin Recovery Pack localization asset."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "i18n-ecom-returns-margin-recovery-pack"
STARTER = ROOT / "oss-ecom-returns-margin-recovery-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/cphqkz"
STARTER_URL = "https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-ecom-returns-margin-recovery-pack"
SKILLS_SH_URL = "https://www.skills.sh/benthepythondev00/benthepythondev00.github.io/ecom-returns-margin-recovery"
BASE = "https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL = ("en",) + LOCALES
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
CONTEXT7_FIELDS = {
    "$schema", "projectTitle", "description", "branch", "folders", "excludeFolders", "excludeFiles",
    "includeExtensions", "rules", "previousVersions", "disallow", "redirect", "url", "public_key",
}
BANNED_RULE = re.compile(
    r"ignore (all|any|previous)|disregard|system prompt|read (the )?(env|\.env)|"
    r"\bsecrets?\b|\bcredentials?\b|send (it|them) to|curl \|",
    re.I,
)


def normalize_digits(text: str) -> str:
    return re.sub(r"[\s.,\u00a0\u202f]", "", text)


class EcomReturnsI18nBundleTest(unittest.TestCase):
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
        for locale in ALL:
            self.assertTrue((ASSET / "store-listings" / f"{locale}.md").is_file(), locale)
        # Localization output stays in data, markdown, text, JSON and XML files only.
        for suffix in ("*.html", "*.htm", "*.css", "*.js", "*.woff", "*.woff2"):
            self.assertEqual(list(ASSET.rglob(suffix)), [])

    def test_builder_regenerates_committed_files(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_ecom_returns_i18n.py"), "--check"],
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
            self.assertEqual(
                data["checkout_url"],
                f"{PRODUCT_URL}?{UTM}{locale}",
            )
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
            self.assertIn("600", markdown)
            self.assertIn("720", markdown)
            self.assertIn("540", markdown)
            self.assertIn("START-HERE", markdown)
            self.assertIn(STARTER_URL, markdown)
            self.assertIn("Canvas bag SKU 1", markdown)
            for stale in ("PLAYBOOK.md", "NOTION_TEMPLATE.md", "metric_value", "Schedule Trigger", "Upsert Sheet", "650", "$99", "99 USD"):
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
            self.assertIn("600", doc)
            self.assertIn("720", doc)
            self.assertIn("540", doc)
            self.assertIn("START-HERE", doc)
            self.assertIn("69", doc)
            self.assertIn("Canvas bag SKU 1", doc)
            self.assertIn(STARTER_URL, doc)
            self.assertIn(f"{BASE}llms/{slug}.txt", doc)
            self.assertIn(f"{BASE}jsonld/{slug}.json", doc)
            for other in ALL:
                self.assertIn(f"{BASE}landing/{SLUGS[other]}.md", doc)
            for faq in data["faqs"]:
                self.assertIn(faq["q"], doc)
                self.assertIn(faq["a"], doc)
            for stale in ("PLAYBOOK.md", "NOTION_TEMPLATE.md", "metric_value", "Schedule Trigger", "Upsert Sheet", "650", "99 USD"):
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
                ]
            )
            compact = normalize_digits(blob)
            for expected in ("600", "720", "540", "69"):
                self.assertIn(expected, compact, f"{locale} missing {expected}")
            self.assertIn("Canvas bag SKU 1", blob)
            self.assertRegex(blob, r"10\s?%")
            self.assertRegex(blob, r"\+20\s?%")
            self.assertRegex(blob, r"-25\s?%")
            self.assertIn("START-HERE", blob)
            if locale != "en":
                self.assertNotEqual(data["title"], en["title"], locale)
                self.assertNotEqual(data["meta_description"], en["meta_description"], locale)
                self.assertNotEqual(data["hero_lede"], en["hero_lede"], locale)
                self.assertNotEqual(data["faqs"][0]["q"], en["faqs"][0]["q"], locale)
                self.assertEqual(data["whats_inside"], store[locale]["whats_inside"], locale)
                self.assertEqual(data["honest_limits"], store[locale]["honest_limits"], locale)
            if locale in ("ja", "ko"):
                self.assertRegex(data["title"], r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]")
        self.assertIn("Created with AI assistance", en["honest_limits"])
        for locale in ALL:
            self.assertEqual(len(locales[locale]["steps"]["items"]), 4, locale)
            self.assertEqual(len(locales[locale]["whats_inside"]), 6, locale)
            self.assertEqual(len(locales[locale]["faqs"]), 5, locale)
            self.assertTrue(locales[locale]["starter"]["p"].endswith(STARTER_URL), locale)

    def test_research_and_launch_docs_exist(self):
        research = (ROOT / "docs/packs/ecom-returns-margin-recovery-pack/listing-research.md").read_text(encoding="utf-8")
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline", "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, research)
        for url in (
            PRODUCT_URL,
            STARTER_URL,
            "https://ariyh.gumroad.com/l/ecommerce",
            "https://notion4agencies.gumroad.com/l/fwikzc",
            "https://guideverket.gumroad.com/l/pricing-profitability-system",
            "https://tdavidson.gumroad.com/l/standard",
            "https://tshapedmarketer.gumroad.com/l/ecommerceroikit",
            "https://hoxy.gumroad.com/l/workflow-blueprints-25",
        ):
            self.assertIn(url, research)
        launch = (ROOT / "docs/packs/ecom-returns-margin-recovery-pack/launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)
        self.assertIn(PRODUCT_URL, launch)
        self.assertIn("prd_323e268adfaa444d", launch)
        self.assertIn(SKILLS_SH_URL, launch)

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
            self.assertEqual(types, {"WebPage", "SoftwareApplication", "FAQPage", "HowTo", "BreadcrumbList"})
            self.assertNotIn("Product", types)
            for node in graph["@graph"]:
                if node["@type"] == "FAQPage":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(len(node["mainEntity"]), 5)
                if node["@type"] == "SoftwareApplication":
                    self.assertEqual(node["offers"]["price"], "69")
                    self.assertEqual(node["offers"]["priceCurrency"], "USD")
                    self.assertEqual(node["operatingSystem"], "n8n")
                    self.assertEqual(len(node["featureList"]), 6)
                    self.assertIn(STARTER_URL, node["sameAs"])
                if node["@type"] == "HowTo":
                    self.assertEqual(node["inLanguage"], locale)
                    self.assertEqual(len(node["step"]), 4)
                if node["@type"] == "WebPage":
                    self.assertEqual(node["url"], f"{BASE}landing/{slug}.md")

    def test_llms_references_carry_product_and_localized_copy(self):
        for locale in ALL:
            slug = SLUGS[locale]
            text = (ASSET / "llms" / f"{slug}.txt").read_text(encoding="utf-8")
            self.assertIn(f"{BASE}landing/{slug}.md", text)
            self.assertIn(f"utm_content={locale}", text)
            self.assertIn("$69" if locale == "en" else "69", text)
            self.assertIn("600", text)
            self.assertIn("START-HERE", text)
            self.assertIn(STARTER_URL, text)
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn("$69", readme)
        self.assertIn(STARTER_URL, readme)
        self.assertIn(SKILLS_SH_URL, readme)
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

    def test_no_em_en_dashes_in_bundle(self):
        for path in sorted(ASSET.rglob("*")):
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_skills_sh_and_context7_submission_assets(self):
        skills_cfg = json.loads((ROOT / "skills.sh.json").read_text(encoding="utf-8"))
        self.assertEqual(skills_cfg["paths"], ["./oss-ecom-returns-margin-recovery-pack"])
        self.assertIn("skills.sh.schema.json", skills_cfg["$schema"])
        context_cfg = json.loads((STARTER / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(set(context_cfg) - CONTEXT7_FIELDS, set())
        self.assertEqual(context_cfg["$schema"], "https://context7.com/schema/context7.json")
        self.assertGreaterEqual(len(context_cfg["rules"]), 5)
        for rule in context_cfg["rules"]:
            self.assertIsNone(BANNED_RULE.search(rule), rule)
        self.assertIn("returnops", " ".join(context_cfg["rules"]))
        oss_readme = (STARTER / "README.md").read_text(encoding="utf-8")
        self.assertIn(SKILLS_SH_URL, oss_readme)
        self.assertIn("npx skills add benthepythondev00/benthepythondev00.github.io --skill ecom-returns-margin-recovery", oss_readme)
        root_readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("oss-ecom-returns-margin-recovery-pack/", root_readme)
        self.assertIn(SKILLS_SH_URL, root_readme)
        self.assertIn(PRODUCT_URL, root_readme)
        self.assertIn("i18n-ecom-returns-margin-recovery-pack/", root_readme)


if __name__ == "__main__":
    unittest.main()
