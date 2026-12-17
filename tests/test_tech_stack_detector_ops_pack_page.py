"""Checks for the Tech Stack Detector Ops Pack web landing page, sample and exact ZIP."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import struct
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCT = ROOT / "products" / "tech-stack-detector-ops-pack"
WEB = PRODUCT / "web"
PAGE_DIR = ROOT / "tech-stack-detector-ops-pack"
PAGE = PAGE_DIR / "index.html"
LLMS = PAGE_DIR / "llms.txt"
OG = PAGE_DIR / "og.png"
SAMPLE = PAGE_DIR / "sample_observations.csv"
DOCS = ROOT / "docs" / "tech-stack-detector-ops-pack"
ZIP_PATH = PRODUCT / "files" / "tech-stack-detector-ops-pack.zip"
WORKFLOW = PRODUCT / "tech-stack-detector-ops-pack_workflow.json"
PACK_SAMPLE_CSV = PRODUCT / "tech-stack-detector-ops-pack_sample_600.csv"
CALCULATOR = PRODUCT / "tech-stack-detector-ops-pack_calculator.csv"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
GUMROAD = "https://benthepythondev.gumroad.com/l/ntqopa"
LANDING = "https://benthepythondev00.github.io/tech-stack-detector-ops-pack/"
APIFY = "https://apify.com/benthepythondev/tech-stack-detector"
EXACT_ZIP_SHA = "ab071cb3bcc0db1d0f711dfb2ae35f1bb4932500949ee76421076c514829111d"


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


class ExactZipTest(unittest.TestCase):
    def test_exact_zip_identity_and_contents(self):
        raw = ZIP_PATH.read_bytes()
        self.assertEqual(len(raw), 7538)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), EXACT_ZIP_SHA)
        expected_files = {
            "PLAYBOOK.md",
            "NOTION_TEMPLATE.md",
            "tech-stack-detector-ops-pack_calculator.csv",
            "tech-stack-detector-ops-pack_sample_600.csv",
            "tech-stack-detector-ops-pack_workflow.json",
        }
        with zipfile.ZipFile(ZIP_PATH) as archive:
            self.assertEqual(set(archive.namelist()), expected_files)
            for name in expected_files:
                self.assertEqual(archive.read(name), (PRODUCT / name).read_bytes(), name)
        self.assertEqual((PRODUCT / "NOTION_TEMPLATE.md").stat().st_size, 162)

    def test_workflow_runs_on_exact_sample_and_zip_sample(self):
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(ZIP_PATH) as archive:
                archive.extractall(tmp)
            workflow = Path(tmp) / "tech-stack-detector-ops-pack_workflow.json"
            data = json.loads(workflow.read_text(encoding="utf-8"))
            self.assertEqual([n["name"] for n in data["nodes"]],
                             ["Run example", "Sample observations", "Flag material changes"])

            demo_rows = run_code_ok(workflow, "Sample observations", [], {})
            self.assertEqual([r["json"]["metric_value"] for r in demo_rows], [100, 110, 82])
            demo_flags = run_code_ok(workflow, "Flag material changes", [r["json"] for r in demo_rows], {})
            self.assertEqual([f["json"]["change_percent"] for f in demo_flags], [10, -25.45])
            self.assertEqual([f["json"]["previous"] for f in demo_flags], [100, 110])

            with PACK_SAMPLE_CSV.open(newline="", encoding="utf-8") as handle:
                fixture = list(csv.DictReader(handle))
            self.assertEqual(len(fixture), 600)
            self.assertEqual(len({row["id"] for row in fixture}), 200)
            markers = run_code_ok(workflow, "Flag material changes", fixture, {})
            self.assertEqual(len(markers), 400)
            self.assertEqual({f["json"]["change_percent"] for f in markers}, {10, -25.45})

            with SAMPLE.open(newline="", encoding="utf-8") as handle:
                small = list(csv.DictReader(handle))
            self.assertEqual(len(small), 12)
            self.assertEqual(small, fixture[:12])
            small_flags = run_code_ok(workflow, "Flag material changes", small, {})
            self.assertEqual(len(small_flags), 8)
            expected = json.loads((WEB / "sample" / "expected_changes.json").read_text(encoding="utf-8"))
            self.assertEqual([item["json"] for item in small_flags], expected)

            conflict = [
                {"id": "a", "entity_name": "A", "currency": "USD", "metric_value": 1,
                 "captured_at": "2026-12-01T00:00:00Z"},
                {"id": "a", "entity_name": "A", "currency": "USD", "metric_value": 2,
                 "captured_at": "2026-12-01T00:00:00Z"},
            ]
            failed = run_code_node(workflow, "Flag material changes", conflict, {})
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Conflicting observations at one time", failed.stderr)

            invalid = [{"id": "a", "entity_name": "A", "currency": "USD", "metric_value": 0,
                        "captured_at": "2026-12-01T00:00:00Z"}]
            failed = run_code_node(workflow, "Flag material changes", invalid, {})
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Check id, currency, captured_at and positive metric_value", failed.stderr)

    def test_calculator_raw_grid_formulas_resolve_correct_columns(self):
        rows, grid = raw_sheet_grid(CALCULATOR)
        self.assertEqual(len(rows), 7)
        self.assertTrue(all(len(row) == 4 for row in rows))
        self.assertEqual(grid["C2"], "600")
        self.assertEqual(grid["C3"], "65.00")
        self.assertEqual(grid["C4"], "0")
        self.assertEqual(grid["C5"], "0")
        self.assertEqual(grid["C6"], "=C2*C4/60")
        self.assertEqual(grid["C7"], "=C6*C3-C5")
        self.assertEqual(set(re.findall(r"\b[A-Z]+\d+\b", grid["C6"])), {"C2", "C4"})
        self.assertEqual(set(re.findall(r"\b[A-Z]+\d+\b", grid["C7"])), {"C6", "C3", "C5"})

        default_overrides = {"C2": "600", "C3": "65", "C4": "0", "C5": "0"}
        self.assertEqual(eval_cell(grid, "C6", default_overrides), 0.0)
        self.assertEqual(eval_cell(grid, "C7", default_overrides), 0.0)

        playbook_overrides = {"C2": "600", "C3": "65", "C4": "1", "C5": "50"}
        self.assertAlmostEqual(eval_cell(grid, "C6", playbook_overrides), 10.0)
        self.assertAlmostEqual(eval_cell(grid, "C7", playbook_overrides), 600.0)
        self.assertIn("$600 net savings", (PRODUCT / "PLAYBOOK.md").read_text(encoding="utf-8"))


class LandingPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn('<meta name="color-scheme" content="light dark">', self.html)
        self.assertIn("<title>Tech Stack Detector Ops Pack, n8n Change Review Kit, $99</title>", self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("Tech Stack Detector Ops Pack".lower(), desc.group(1).lower())
        self.assertIn(f'<meta property="og:image" content="{LANDING}og.png">', self.html)
        self.assertIn('href="/favicon.ico"', self.html)
        self.assertIn(f'href="{LANDING}llms.txt"', self.html)
        self.assertEqual(self.html.count("<h1"), 1)

    def test_jsonld_graph_matches_price_and_faq(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        graph = data["@graph"]
        types = {node["@type"] for node in graph}
        self.assertEqual(types, {"BreadcrumbList", "SoftwareApplication", "FAQPage"})
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "99.00")
        self.assertEqual(app["offers"]["url"], GUMROAD)
        self.assertEqual(app["downloadUrl"], GUMROAD)
        self.assertEqual(app["url"], LANDING)
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 6)
        visible = re.findall(r"<details[^>]*>\s*<summary>(.*?)</summary>", self.html, re.S)
        self.assertEqual(len(visible), len(faq["mainEntity"]))
        for entry in faq["mainEntity"]:
            self.assertIn(entry["name"], visible)

    def test_page_links_checkout_sample_and_free_paths(self):
        self.assertGreaterEqual(self.html.count(GUMROAD), 4)
        self.assertGreaterEqual(self.html.count('data-cta="'), 4)
        self.assertIn("$99", self.html)
        self.assertIn("sample_observations.csv", self.html)
        self.assertIn(APIFY, self.html)
        self.assertIn("how-to-get-website-tech-stack-data.html", self.html)
        for fact in ("600", "7,538", "400 flags", "+10%", "-25.45%", "minimumPercent"):
            self.assertIn(fact, self.html)

    def test_calculators_and_attribution_script_present(self):
        for el_id in (
            "detect-calc", "demo-csv", "demo-threshold", "demo-run",
            "out-detect-summary", "out-detect-rows", "out-detect-error",
            "roi-calc", "roi-records", "roi-rate", "roi-minutes", "roi-cost",
            "out-hours", "out-net", "out-roi-verdict",
        ):
            self.assertIn(f'id="{el_id}"', self.html)
        for token in ("pricing_view", "checkout_start", "gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "GTM-PQG7BMFT"):
            self.assertIn(token, self.html)

    def test_no_slop_patterns_dark_mode_and_line_breaks(self):
        lower = self.html.lower()
        for banned in (
            'class="eyebrow"', "text-transform:uppercase", "backdrop-filter",
            "linear-gradient", "box-shadow", "position:sticky", "step-num",
            "pack-box", 'class="card"', "01 / ",
        ):
            self.assertNotIn(banned, lower)
        for present in (
            "@media (prefers-color-scheme: dark)",
            "--ground:#08171F",
            '<pre class="code-block"><code>',
            "white-space:pre-wrap",
            "font-variant-numeric:tabular-nums",
        ):
            self.assertIn(present, self.html)

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_paid_free_sample_and_limits(self):
        self.assertIn("# Tech Stack Detector Ops Pack", self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn(APIFY, self.llms)
        self.assertIn("$99", self.llms)
        self.assertIn("600 synthetic rows", self.llms)
        self.assertIn("400 flags", self.llms)
        self.assertIn("C6 = C2*C4/60", self.llms)
        self.assertIn("not a prebuilt database template", self.llms)

    def test_og_image_is_1200x630_png(self):
        self.assertTrue(OG.is_file())
        raw = OG.read_bytes()
        self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (1200, 630))
        self.assertGreater(len(raw), 20000)


class StagedPackageTest(unittest.TestCase):
    def test_web_status_and_listing_are_consistent(self):
        listing = json.loads((WEB / "listing.json").read_text(encoding="utf-8"))
        status = json.loads((WEB / "status.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["product"]["slug"], "tech-stack-detector-ops-pack")
        self.assertEqual(listing["product"]["priceUsd"], 99)
        self.assertEqual(listing["landing"]["url"], LANDING)
        self.assertEqual(listing["tested"]["exactZip"]["sha256"], EXACT_ZIP_SHA)
        self.assertEqual(listing["tested"]["exactZip"]["bytes"], 7538)
        self.assertFalse(listing["tested"]["livePage"])
        self.assertTrue(status["lifecycle"]["staged"]["status"])
        self.assertFalse(status["lifecycle"]["submitted"]["status"])
        self.assertFalse(status["lifecycle"]["verified_public"]["status"])
        for key in ("referral", "first_use", "paid"):
            self.assertEqual(status["outcomes"][key]["count"], 0)
        rejected = [item["destination"] for item in listing["compliance"]["rejectedDestinations"]]
        self.assertIn("Notion template gallery", rejected)
        sample = (WEB / "sample" / "sample_observations.csv").read_text(encoding="utf-8")
        self.assertEqual(sample, SAMPLE.read_text(encoding="utf-8"))
        with SAMPLE.open(newline="", encoding="utf-8") as handle:
            sample_rows = list(csv.DictReader(handle))
        expected = [item["json"] for item in run_code_ok(WORKFLOW, "Flag material changes", sample_rows, {})]
        self.assertEqual(json.loads((WEB / "sample" / "expected_changes.json").read_text(encoding="utf-8")), expected)

    def test_docs_and_repo_links_exist(self):
        research = (DOCS / "listing-research.md").read_text(encoding="utf-8")
        launch = (DOCS / "launch-plan.md").read_text(encoding="utf-8")
        for heading in ("# Listing research:", "## Search terms", "## Rivals", "## Applied",
                        "## Feature baseline", "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, research)
        for heading in ("# Launch week:", "## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)
        for url in (
            "https://www.wappalyzer.com/pricing/",
            "https://builtwith.com/plans",
            "https://www.whatruns.com/",
            "https://n8n.io/workflows/23357-monitor-weekly-website-tech-stack-changes-with-apify-and-data-tables/",
            "https://apify.com/oneth_dias_05/tech-stack-detector",
        ):
            self.assertIn(url, research)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(LANDING, readme)
        retire = (ROOT / "scripts" / "retire_stale_copies.py").read_text(encoding="utf-8")
        self.assertIn('"/tech-stack-detector-ops-pack/"', retire)


if __name__ == "__main__":
    unittest.main()
