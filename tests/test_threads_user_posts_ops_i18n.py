"""Checks the Threads User Posts Ops Pack localization asset."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "i18n-threads-user-posts-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/fcdxen"
BASE = "https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/"
LOCALES = ("de", "es", "fr", "pt-BR", "ja", "ko")
ALL = ("en",) + LOCALES
SLUGS = {"en": "en", "de": "de", "es": "es", "fr": "fr", "pt-BR": "pt-br", "ja": "ja", "ko": "ko"}
UTM = "utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content="
DOCS = ROOT / "docs" / "packs" / "threads-user-posts-ops-pack"
PRODUCT = ROOT / "products" / "threads-user-posts-ops-pack"
CONFIG = ROOT / "config" / "threads-user-posts-ops-pack.json"
CALCULATOR = PRODUCT / "threads-user-posts-ops-pack_calculator.csv"
V2_ZIP = PRODUCT / "files" / "V2-threads-user-posts-ops-pack.zip"
ORIGINAL_ZIP = PRODUCT / "files" / "threads-user-posts-ops-pack.zip"
STALE = (
    "price change",
    "price-change",
    "Flag material",
    "+10%",
    "-25.45%",
    "266",
    "metric_value",
    "captured_at",
    "minimumPercent",
    "onlyPriceDrops",
    "maxMetricValue",
    "START-HERE",
    "ready-to-deploy",
    "scheduled cron trigger",
    "live http data pull",
    "auto-synced table rows",
    "verified csv rows",
    "60-day guarantee",
    "daily sync pipeline",
)


def normalize_digits(text: str) -> str:
    return re.sub(r"[\s.,\u00a0\u202f]", "", text)


def raw_sheet_grid(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    grid = {}
    for row_index, row in enumerate(rows, start=1):
        for col_index, value in enumerate(row):
            grid[f"{chr(65 + col_index)}{row_index}"] = value
    return grid


class ThreadsUserPostsOpsI18nBundleTest(unittest.TestCase):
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
        for suffix in ("*.html", "*.htm", "*.css", "*.js", "*.woff", "*.woff2"):
            self.assertEqual(list(ASSET.rglob(suffix)), [])

    def test_builder_regenerates_committed_files(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_threads_user_posts_ops_i18n.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_live_listing_facts_in_readme_and_bundle(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        for needle in (
            PRODUCT_URL,
            "$59 one-time",
            "V2-threads-user-posts-ops-pack.zip",
            "5,195 bytes",
            "783d6dd831b103500d7ce19eefc5cba45a134273690d978b08bc06deade9ecb0",
            "6,053-byte",
            "03af405dc4c77ef383e4da612a552e04288d0202ed4d1822150ab62bc209e3ac",
            "11,248 bytes",
            "400 rows across 299 posts and 22 handles",
            "100 edited_post and 199 new_post",
            "threads-user-posts-ops-pack_workflow_v2.json",
            "threads-user-posts-ops-pack_sample_400.csv",
            "threads-user-posts-ops-pack_expected_output.json",
            "NOTION_TEMPLATE.md",
            "threads-user-posts-ops-pack_calculator.csv",
            "=C2*C4/60",
            "=C6*C3-C5",
            "author_redacted",
            "Threads API",
            "Created with AI assistance",
        ):
            self.assertIn(needle, readme)
        locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        self.assertEqual(tuple(locales), ALL)
        for stale in STALE:
            self.assertNotIn(stale.lower(), readme.lower())

    def test_workflow_facts_and_expected_results(self):
        for locale in ALL:
            slug = SLUGS[locale]
            blob = "\n".join(
                [
                    (ASSET / "landing" / f"{slug}.md").read_text(encoding="utf-8"),
                    (ASSET / "store-listings" / f"{locale}.md").read_text(encoding="utf-8"),
                    (ASSET / "llms" / f"{slug}.txt").read_text(encoding="utf-8"),
                ]
            )
            for needle in (
                "V2",
                "new_post",
                "edited_post",
                "author_redacted",
                "author_handle",
                "true",
                "POST-101",
                "POST-102",
                "2026-12-19T07:30:00Z",
                "2026-12-19T09:00:00Z",
                "duplicates_suppressed",
                "Sample post snapshots",
                "Diff posts, suppress duplicates & redact authors",
                "Redacted Post Change Report",
                "NOTION_TEMPLATE.md",
                "threads-user-posts-ops-pack_workflow_v2.json",
                "threads-user-posts-ops-pack_sample_400.csv",
                "threads-user-posts-ops-pack_expected_output.json",
                "V2-threads-user-posts-ops-pack.zip",
                "400",
                "299",
                "22",
                "100",
                "199",
                "2",
                "59",
            ):
                self.assertIn(needle, blob, f"{locale} missing {needle}")

    def test_dataset_facts_in_zip_and_copy(self):
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        self.assertEqual(len(V2_ZIP.read_bytes()), 5195)
        self.assertEqual(len(ORIGINAL_ZIP.read_bytes()), 6053)
        self.assertEqual(
            hashlib.sha256(V2_ZIP.read_bytes()).hexdigest(),
            "783d6dd831b103500d7ce19eefc5cba45a134273690d978b08bc06deade9ecb0",
        )
        self.assertEqual(
            hashlib.sha256(ORIGINAL_ZIP.read_bytes()).hexdigest(),
            "03af405dc4c77ef383e4da612a552e04288d0202ed4d1822150ab62bc209e3ac",
        )
        with zipfile.ZipFile(V2_ZIP) as archive:
            names = set(archive.namelist())
            self.assertEqual(
                names,
                {
                    "PLAYBOOK.md",
                    "threads-user-posts-ops-pack_workflow_v2.json",
                    "threads-user-posts-ops-pack_sample_400.csv",
                    "threads-user-posts-ops-pack_expected_output.json",
                    "NOTION_TEMPLATE.md",
                    "threads-user-posts-ops-pack_calculator.csv",
                },
            )
            workflow = json.loads(archive.read("threads-user-posts-ops-pack_workflow_v2.json"))
            self.assertFalse(workflow["active"])
            self.assertEqual(
                [node["name"] for node in workflow["nodes"]],
                ["Run example", "Sample post snapshots", "Diff posts, suppress duplicates & redact authors"],
            )
            rows = list(
                csv.DictReader(
                    io.StringIO(archive.read("threads-user-posts-ops-pack_sample_400.csv").decode("utf-8"))
                )
            )
            self.assertEqual(len(rows), 400)
            self.assertEqual(
                list(rows[0]),
                ["post_id", "author_handle", "edit_timestamp", "text_version", "snapshot_date"],
            )
            self.assertEqual(len({row["post_id"] for row in rows}), 299)
            self.assertEqual(len({row["author_handle"] for row in rows}), 22)
            self.assertEqual({row["snapshot_date"] for row in rows}, {"2026-12-18", "2026-12-19"})
            expected = json.loads(archive.read("threads-user-posts-ops-pack_expected_output.json"))
            self.assertEqual(expected, cfg["sampleExpectedOutput"])
            self.assertEqual(len(expected), 2)
            self.assertEqual(expected[0]["post_id"], "POST-101")
            self.assertEqual(expected[0]["event_type"], "edited_post")
            self.assertEqual(expected[0]["duplicates_suppressed"], 1)
            self.assertEqual(expected[1]["post_id"], "POST-102")
            self.assertEqual(expected[1]["event_type"], "new_post")
            self.assertIsNone(expected[1]["previous_version"])
            for item in expected:
                self.assertIs(item["author_redacted"], True)
                self.assertNotIn("author_handle", item)
            notion = archive.read("NOTION_TEMPLATE.md").decode("utf-8")
            for view in cfg["notionViews"]:
                self.assertIn(f"- View: {view}", notion)

    def test_store_listings_match_live_facts_price_and_utm(self):
        locales = json.loads((ASSET / "locales.json").read_text(encoding="utf-8"))
        store = json.loads((ASSET / "store-listings.json").read_text(encoding="utf-8"))
        self.assertEqual(tuple(locales), ALL)
        self.assertEqual(tuple(store), LOCALES)
        for locale in LOCALES:
            data = store[locale]
            self.assertEqual(data["price_usd"], 59)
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
            self.assertIn("59", markdown)
            self.assertIn("400", markdown)
            self.assertIn("V2", markdown)
            self.assertIn("author_redacted", markdown)
            for stale in STALE:
                self.assertNotIn(stale.lower(), markdown.lower())

    def test_calculator_formulas(self):
        grid = raw_sheet_grid(CALCULATOR)
        self.assertEqual(grid["C2"], "400")
        self.assertEqual(grid["C3"], "65.00")
        self.assertEqual(grid["C4"], "0")
        self.assertEqual(grid["C5"], "0")
        self.assertEqual(grid["C6"], "=C2*C4/60")
        self.assertEqual(grid["C7"], "=C6*C3-C5")

        def resolve(c2, c3, c4, c5):
            c6 = c2 * c4 / 60
            c7 = c6 * c3 - c5
            return c6, c7

        self.assertEqual(resolve(400, 65.0, 0, 0), (0.0, 0.0))
        self.assertEqual(resolve(600, 65.0, 1, 50), (10.0, 600.0))
        hours, net = resolve(400, 65.0, 1, 50)
        self.assertAlmostEqual(hours, 6.6666666667, places=6)
        self.assertAlmostEqual(net, 383.3333333333, places=6)
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        self.assertIn("spreadsheet calculator threads-user-posts-ops-pack_calculator.csv with =C2*C4/60 and =C6*C3-C5", readme)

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
            self.assertIn("59", doc)
            self.assertIn("400", doc)
            self.assertIn("V2", doc)
            self.assertIn(f"{BASE}llms/{slug}.txt", doc)
            self.assertIn(f"{BASE}jsonld/{slug}.json", doc)
            for other in ALL:
                self.assertIn(f"{BASE}landing/{SLUGS[other]}.md", doc)
            for faq in data["faqs"]:
                self.assertIn(faq["q"], doc)
                self.assertIn(faq["a"], doc)
            for stale in STALE:
                self.assertNotIn(stale.lower(), doc.lower())

    def test_localized_copy_keeps_v2_facts_and_limits(self):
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
            for expected in ("400", "299", "22", "100", "199", "59", "2", "1"):
                self.assertIn(expected, compact, f"{locale} missing {expected}")
            self.assertIn("author_redacted", blob)
            self.assertIn("true", blob)
            self.assertIn("API", blob)
            self.assertIn("Threads", blob)
            self.assertIn("V2", blob)
            if locale != "en":
                self.assertNotEqual(data["title"], en["title"], locale)
                self.assertNotEqual(data["meta_description"], en["meta_description"], locale)
                self.assertNotEqual(data["hero_lede"], en["hero_lede"], locale)
                self.assertNotEqual(data["faqs"][0]["q"], en["faqs"][0]["q"], locale)
                self.assertNotEqual(data["whats_inside"][0], en["whats_inside"][0], locale)
                self.assertEqual(data["whats_inside"], store[locale]["whats_inside"], locale)
                self.assertEqual(data["honest_limits"], store[locale]["honest_limits"], locale)
            if locale in ("ja", "ko"):
                self.assertRegex(data["title"], r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]")
        self.assertIn("Created with AI assistance", en["honest_limits"])
        for locale in ALL:
            self.assertEqual(len(locales[locale]["steps"]["items"]), 4, locale)
            self.assertEqual(len(locales[locale]["whats_inside"]), 6, locale)
            self.assertEqual(len(locales[locale]["faqs"]), 5, locale)
            self.assertNotIn("starter", locales[locale])

    def test_research_and_launch_docs_exist(self):
        research = (DOCS / "listing-research.md").read_text(encoding="utf-8")
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline", "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, research)
        for url in (
            PRODUCT_URL,
            "https://poorav.gumroad.com/l/threadsgrowth",
            "https://hoxy.gumroad.com/l/workflow-blueprints-25",
            "https://tesseractcreator.gumroad.com/l/tesseract-vault",
            "https://sarveshthakur.gumroad.com/l/clauden8n",
            "https://nuovanceai.gumroad.com/l/etaaac",
            "https://justgonzo.gumroad.com/l/iryrmx",
        ):
            self.assertIn(url, research)
        self.assertIn("6 of 6 rivals", research)
        self.assertIn("test_live_listing_facts_in_readme_and_bundle", research)
        self.assertIn("test_workflow_facts_and_expected_results", research)
        self.assertIn("test_dataset_facts_in_zip_and_copy", research)
        self.assertIn("test_calculator_formulas", research)
        self.assertIn("test_localized_copy_keeps_v2_facts_and_limits", research)
        launch = (DOCS / "launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)
        self.assertIn(PRODUCT_URL, launch)
        self.assertIn("prd_c68a9547b9f44642", launch)

    def test_feature_baseline_items_are_well_formed(self):
        research = (DOCS / "listing-research.md").read_text(encoding="utf-8")
        section = research.split("## Feature baseline", 1)[1].split("## AI search", 1)[0]
        lines = [line for line in section.splitlines() if line.startswith("- ")]
        self.assertGreaterEqual(len(lines), 8)
        test_source = Path(__file__).read_text(encoding="utf-8")
        for line in lines:
            self.assertRegex(line, r"^- .+: (baseline|differentiator) \(\d+ of 6")
            self.assertIn("; ours: ", line)
            if "ours: yes" in line:
                match = re.search(r"tested by `(test_[a-z0-9_]+)`", line)
                self.assertIsNotNone(match, line)
                self.assertIn(f"def {match.group(1)}(", test_source)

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
                    self.assertEqual(node["offers"]["price"], "59")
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
            self.assertIn("59", text)
            self.assertIn("400", text)
            self.assertIn("V2", text)
            self.assertIn("threads-user-posts-ops-pack_expected_output.json", text)
            self.assertIn(PRODUCT_URL, text)
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn("$59", readme)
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


if __name__ == "__main__":
    unittest.main()
