"""Checks the Tech Stack Detector Ops Pack localization asset."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "i18n-tech-stack-detector-ops-pack"
PRODUCT = ROOT / "products" / "tech-stack-detector-ops-pack"
V2_ZIP = PRODUCT / "files" / "V2-tech-stack-detector-ops-pack.zip"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/ntqopa"
BASE = "https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL = ("en",) + LOCALES
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
V2_SHA = "8aed83b0d98946d2c029b2c8696498c16e614c04fa140a243d37c35e6106c844"
STALE_OLD_PACK = (
    "metric_value",
    "minimumPercent",
    "400 flags",
    "10 percent material change threshold",
    "+10%",
    "-25.45%",
    "7,538",
    "entity_name",
    "Flag material changes",
)


def normalize_digits(text: str) -> str:
    return re.sub(r"[\s.,\u00a0\u202f]", "", text)


class TechStackI18nBundleTest(unittest.TestCase):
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
            [sys.executable, str(ROOT / "scripts" / "build_tech_stack_detector_i18n.py"), "--check"],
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
            self.assertEqual(data["price_usd"], 99)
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
            self.assertIn("99", markdown)
            self.assertIn("600", normalize_digits(markdown))
            self.assertIn("0.7", markdown.replace(",", "."))
            self.assertIn("confirmed_added", markdown)
            self.assertIn("unconfirmed_change", markdown)
            self.assertIn("failed_scans_ignored", markdown)
            self.assertIn("tech-stack-detector-ops-pack_workflow_v2.json", markdown)
            self.assertIn("C6 = C2*C4/60", markdown)
            self.assertIn("C7 = C6*C3-C5", markdown)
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
            self.assertIn("600", normalize_digits(doc))
            self.assertIn("0.7", doc.replace(",", "."))
            self.assertIn("99", doc)
            self.assertIn("confirmed_added", doc)
            self.assertIn("unconfirmed_change", doc)
            self.assertIn("failed_scans_ignored", doc)
            self.assertIn("tech-stack-detector-ops-pack_workflow_v2.json", doc)
            self.assertIn("tech-stack-detector-ops-pack_sample_600.csv", doc)
            self.assertIn("tech-stack-detector-ops-pack_expected_output.json", doc)
            self.assertIn(f"{BASE}llms/{slug}.txt", doc)
            self.assertIn(f"{BASE}jsonld/{slug}.json", doc)
            for other in ALL:
                self.assertIn(f"{BASE}landing/{SLUGS[other]}.md", doc)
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
                ]
            )
            compact = normalize_digits(blob)
            for expected in ("600", "0.7", "2", "99", "65", "50"):
                if expected == "0.7":
                    self.assertIn("0.7", blob.replace(",", "."), f"{locale} missing 0.7")
                else:
                    self.assertIn(expected, compact, f"{locale} missing {expected}")
            self.assertIn("example.test", blob)
            self.assertIn("Stripe", blob)
            self.assertIn("Hotjar", blob)
            self.assertIn("confirmed_added", blob)
            self.assertIn("unconfirmed_change", blob)
            self.assertIn("failed_scans_ignored", blob)
            self.assertIn("tech-stack-detector-ops-pack_workflow_v2.json", blob)
            self.assertIn("tech-stack-detector-ops-pack_expected_output.json", blob)
            self.assertIn("C6 = C2*C4/60", blob)
            self.assertIn("C7 = C6*C3-C5", blob)
            self.assertNotIn("\u2014", blob)
            self.assertNotIn("\u2013", blob)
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
            self.assertEqual(len(locales[locale]["faqs"]), 6, locale)
            self.assertEqual(len(locales[locale]["example"]["rows"]), 3, locale)
            self.assertLessEqual(len(locales[locale]["meta_description"]), 170, locale)

    def test_research_and_launch_docs_exist(self):
        research = (ROOT / "docs/packs/tech-stack-detector-ops-pack/listing-research.md").read_text(encoding="utf-8")
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline", "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, research)
        for url in (
            PRODUCT_URL,
            "https://digitalvelocityco.gumroad.com/l/rzyiek",
            "https://hoxy.gumroad.com/l/workflow-blueprints-25",
            "https://midnightlab.gumroad.com/l/labmembers",
            "https://salesmagic.gumroad.com/l/gtme-bootcamp",
            "https://youraicompass.gumroad.com/l/automation-goldmine",
            "https://n8n.io/workflows/23357-monitor-weekly-website-tech-stack-changes-with-apify-and-data-tables/",
        ):
            self.assertIn(url, research)
        launch = (ROOT / "docs/packs/tech-stack-detector-ops-pack/launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)
        self.assertIn(PRODUCT_URL, launch)
        self.assertIn("prd_d1c4c23078ca493f", launch)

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
                    self.assertEqual(len(node["mainEntity"]), 6)
                if node["@type"] == "SoftwareApplication":
                    self.assertEqual(node["offers"]["price"], "99")
                    self.assertEqual(node["offers"]["priceCurrency"], "USD")
                    self.assertEqual(node["operatingSystem"], "n8n")
                    self.assertEqual(len(node["featureList"]), 6)
                    self.assertEqual(node["sameAs"], [PRODUCT_URL])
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
            self.assertIn("$99" if locale == "en" else "99", text)
            self.assertIn("600", normalize_digits(text))
            self.assertIn("confirmed_added", text)
            self.assertIn("unconfirmed_change", text)
            self.assertIn("tech-stack-detector-ops-pack_workflow_v2.json", text)
            for stale in STALE_OLD_PACK:
                self.assertNotIn(stale, text)


def run_code_node(workflow_path: Path, node_name: str, rows, settings):
    with tempfile.TemporaryDirectory() as tmp:
        rows_path = Path(tmp) / "rows.json"
        settings_path = Path(tmp) / "settings.json"
        rows_path.write_text(json.dumps(rows), encoding="utf-8")
        settings_path.write_text(json.dumps(settings), encoding="utf-8")
        return subprocess.run(
            ["node", str(HARNESS), str(workflow_path), node_name, str(rows_path), str(settings_path)],
            capture_output=True,
            text=True,
        )


def run_code_ok(workflow_path: Path, node_name: str, rows, settings):
    result = run_code_node(workflow_path, node_name, rows, settings)
    if result.returncode != 0:
        raise AssertionError(result.stderr or result.stdout)
    return json.loads(result.stdout)


def raw_sheet_grid(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    grid = {}
    for row_index, row in enumerate(rows, start=1):
        for col_index, value in enumerate(row):
            grid[f"{chr(ord('A') + col_index)}{row_index}"] = value
    return rows, grid


def eval_cell(grid: dict, cell: str, overrides: dict) -> float:
    value = overrides.get(cell, grid[cell])
    if isinstance(value, str) and value.startswith("="):
        formula = value[1:]

        def replace(match):
            ref = match.group(0)
            return repr(float(eval_cell(grid, ref, overrides)))

        formula = re.sub(r"\b[A-Z]+\d+\b", replace, formula)
        if not re.fullmatch(r"[0-9eE.+\-*/() ]+", formula):
            raise AssertionError(f"Unsupported formula syntax after resolving {cell}: {formula}")
        return float(eval(formula, {"__builtins__": {}}, {}))
    return float(value)


class V2PackTruthTest(unittest.TestCase):
    def test_exact_v2_zip_and_workflow_expected_output(self):
        raw = V2_ZIP.read_bytes()
        self.assertEqual(len(raw), 5515)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), V2_SHA)
        with zipfile.ZipFile(V2_ZIP) as archive:
            names = set(archive.namelist())
            self.assertEqual(len(names), 6)
            expected_name = "tech-stack-detector-ops-pack_expected_output.json"
            self.assertIn(expected_name, names)
            with tempfile.TemporaryDirectory() as tmp:
                archive.extractall(tmp)
                workflow_path = Path(tmp) / "tech-stack-detector-ops-pack_workflow_v2.json"
                expected = json.loads(archive.read(expected_name))
                sample_rows = run_code_ok(workflow_path, "Sample domain tech scans", [], {})
                result = run_code_ok(
                    workflow_path, "Confirm added dependencies across 2 scans",
                    [item["json"] for item in sample_rows], {},
                )
                self.assertEqual([item["json"] for item in result], expected)
                self.assertEqual(
                    {row["event_type"] for row in expected},
                    {"confirmed_added", "unconfirmed_change"},
                )
                self.assertIn("failed_scans_ignored", expected[0])
                self.assertEqual(expected[0]["failed_scans_ignored"], 1)

                sample_csv = archive.read("tech-stack-detector-ops-pack_sample_600.csv").decode("utf-8")
                rows = list(csv.DictReader(sample_csv.splitlines()))
                self.assertEqual(len(rows), 600)
                self.assertEqual(list(rows[0]), ["domain", "technology", "timestamp", "confidence", "scan_status"])
                fixture_result = run_code_ok(
                    workflow_path, "Confirm added dependencies across 2 scans", rows, {},
                )
                self.assertEqual(len(fixture_result), 150)
                counts = {}
                for item in fixture_result:
                    row = item["json"]
                    key = (row["event_type"], row["confirming_scans"], row["failed_scans_ignored"])
                    counts[key] = counts.get(key, 0) + 1
                self.assertEqual(counts.get(("confirmed_added", 2, 1)), 149)
                self.assertEqual(counts.get(("unconfirmed_change", 1, 1)), 1)

    def test_calculator_raw_grid_formulas_resolve_expected_columns(self):
        with zipfile.ZipFile(V2_ZIP) as archive:
            calc_bytes = archive.read("tech-stack-detector-ops-pack_calculator.csv")
        with tempfile.TemporaryDirectory() as tmp:
            calc_path = Path(tmp) / "calc.csv"
            calc_path.write_bytes(calc_bytes)
            rows, grid = raw_sheet_grid(calc_path)
        self.assertEqual(len(rows), 7)
        self.assertTrue(all(len(row) == 4 for row in rows))
        self.assertEqual(grid["C2"], "600")
        self.assertEqual(grid["C3"], "65.00")
        self.assertEqual(grid["C4"], "0")
        self.assertEqual(grid["C5"], "0")
        self.assertEqual(grid["C6"], "=C2*C4/60")
        self.assertEqual(grid["C7"], "=C6*C3-C5")
        defaults = {"C2": "600", "C3": "65", "C4": "0", "C5": "0"}
        self.assertEqual(eval_cell(grid, "C6", defaults), 0.0)
        self.assertEqual(eval_cell(grid, "C7", defaults), 0.0)
        playbook = {"C2": "600", "C3": "65", "C4": "1", "C5": "50"}
        self.assertAlmostEqual(eval_cell(grid, "C6", playbook), 10.0)
        self.assertAlmostEqual(eval_cell(grid, "C7", playbook), 600.0)

    def test_copy_matches_live_gumroad_v2_listing_facts(self):
        locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        en = locales["en"]
        blob = json.dumps(en, ensure_ascii=False)
        for fact in (
            "V2",
            "0.7 confidence",
            "two consecutive complete scans",
            "confirmed_added",
            "unconfirmed_change",
            "failed_scans_ignored",
            "600 synthetic rows",
            "tech-stack-detector-ops-pack_workflow_v2.json",
            "tech-stack-detector-ops-pack_sample_600.csv",
            "tech-stack-detector-ops-pack_expected_output.json",
            "Confirmed Additions",
            "Unconfirmed Changes",
            "Failed Scans",
            "$99",
            "$600 net monthly savings",
            "No live web scanner",
            "original archive remains attached for reference",
            "Created with AI assistance",
        ):
            self.assertIn(fact, blob)
        for stale in STALE_OLD_PACK:
            self.assertNotIn(stale, blob)


if __name__ == "__main__":
    unittest.main()
