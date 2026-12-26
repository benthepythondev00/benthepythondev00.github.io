"""Verification tests for the free Notion MAP violation & stockout template kit."""
from __future__ import annotations

import csv
import html
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_notion_map_violation_template as B  # noqa: E402

PRODUCT = ROOT / "products" / B.SLUG
NOTION = PRODUCT / "notion"
PUBLIC = ROOT / "notion-templates" / B.SLUG
PAGE = PUBLIC / "index.html"
ZIP = PRODUCT / "files" / f"{B.SLUG}.zip"
TEMPLATE_ZIP = NOTION / "notion-template.zip"
SOURCE_CSV = PRODUCT / f"{B.SLUG}_sample_600.csv"
EXPECTED = PRODUCT / f"{B.SLUG}_expected_output.json"
WORKFLOW = PRODUCT / f"{B.SLUG}_workflow.json"


def run_node(workflow: Path, node: str, rows: list[dict], settings: dict | None = None) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as tmp:
        rows_path = Path(tmp) / "rows.json"
        settings_path = Path(tmp) / "settings.json"
        rows_path.write_text(json.dumps(rows), encoding="utf-8")
        settings_path.write_text(json.dumps(settings or {}), encoding="utf-8")
        return subprocess.run(
            ["node", str(ROOT / "scripts" / "run_n8n_code_node.mjs"), str(workflow), node,
             str(rows_path), str(settings_path)],
            capture_output=True, text=True,
        )


class BuilderSyncTest(unittest.TestCase):
    def test_committed_files_match_builder(self):
        self.assertEqual(B.main(["--check"]), 0)
        self.assertEqual(B.check(B.build_outputs()), [])

    def test_exact_delivered_zip_identity(self):
        raw = ZIP.read_bytes()
        self.assertEqual(len(raw), B.ZIP_BYTES)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), B.ZIP_SHA256)
        with zipfile.ZipFile(ZIP) as archive:
            names = set(archive.namelist())
            self.assertEqual(len(names), 6)
            expected = {
                "PLAYBOOK.md", "NOTION_TEMPLATE.md",
                f"{B.SLUG}_calculator.csv", f"{B.SLUG}_expected_output.json",
                f"{B.SLUG}_sample_600.csv", f"{B.SLUG}_workflow.json",
            }
            self.assertEqual(names, expected)
            for name in expected:
                self.assertEqual(archive.read(name), (PRODUCT / name).read_bytes(), name)


class RuleParityTest(unittest.TestCase):
    def test_builtin_fixture_matches_expected_output(self):
        sample = run_node(WORKFLOW, "Sample SKU rival pricing rows", [])
        self.assertEqual(sample.returncode, 0, sample.stderr)
        rows = [item["json"] for item in json.loads(sample.stdout)]
        out = run_node(WORKFLOW, "Detect MAP breaches & stockout openings", rows)
        self.assertEqual(out.returncode, 0, out.stderr)
        actual = [item["json"] for item in json.loads(out.stdout)]
        expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
        self.assertEqual(actual, expected)
        mirror = [B.classify(r) for r in B.FIXTURE_ROWS]
        self.assertEqual(
            [(r["sku"], r["competitor"], r["map_gap_usd"], r["signal"], r["currency"]) for r in mirror],
            [(r["sku"], r["competitor"], r["map_gap_usd"], r["signal"], r["currency"]) for r in expected],
        )

    def test_full_600_rows_match_delivered_workflow(self):
        with SOURCE_CSV.open(encoding="utf-8", newline="") as handle:
            raw = list(csv.DictReader(handle))
        self.assertEqual(len(raw), 600)
        out = run_node(WORKFLOW, "Detect MAP breaches & stockout openings", raw)
        self.assertEqual(out.returncode, 0, out.stderr)
        workflow_rows = [item["json"] for item in json.loads(out.stdout)]
        counts = Counter(item["signal"] for item in workflow_rows)
        self.assertEqual(counts, {"map_violation": 300, "rival_out_of_stock_opportunity": 150, "compliant_in_stock": 150})
        mirror = [B.classify(r) for r in raw]
        self.assertEqual(
            [(r["sku"], r["competitor"], r["map_gap_usd"], r["signal"], r["currency"]) for r in workflow_rows],
            [(r["sku"], r["competitor"], r["map_gap_usd"], r["signal"], r["currency"]) for r in mirror],
        )
        self.assertEqual(min(r["map_gap_usd"] for r in mirror), -9.5)
        self.assertEqual(max(r["map_gap_usd"] for r in mirror), 2.0)

    def test_boundaries_and_validation(self):
        cases = [
            ({"sku": "T-EQ", "competitor": "A", "map_floor_usd": 50, "rival_price_usd": 50, "rival_in_stock": True, "currency": "usd"}, 0, "compliant_in_stock", "USD"),
            ({"sku": "T-OS", "competitor": "A", "map_floor_usd": 50, "rival_price_usd": 42.5, "rival_in_stock": "false", "currency": "eur"}, -7.5, "rival_out_of_stock_opportunity", "EUR"),
            ({"sku": "T-SUB", "competitor": "A", "map_floor_usd": 50, "rival_price_usd": 49.999, "rival_in_stock": True, "currency": "GBP"}, 0, "compliant_in_stock", "GBP"),
            ({"sku": "T-OS2", "competitor": "A", "map_floor_usd": 68, "rival_price_usd": 68, "rival_in_stock": "False", "currency": "USD"}, 0, "rival_out_of_stock_opportunity", "USD"),
        ]
        out = run_node(WORKFLOW, "Detect MAP breaches & stockout openings", [c[0] for c in cases])
        self.assertEqual(out.returncode, 0, out.stderr)
        actual = [item["json"] for item in json.loads(out.stdout)]
        for idx, (row, (raw_case, gap, signal, currency)) in enumerate(zip(actual, cases)):
            self.assertEqual(row["map_gap_usd"], gap)
            self.assertEqual(row["signal"], signal)
            self.assertEqual(row["currency"], currency)
            mirror = B.classify(cases[idx][0])
            self.assertEqual((mirror["map_gap_usd"], mirror["signal"], mirror["currency"]), (gap, signal, currency))
        bad = run_node(WORKFLOW, "Detect MAP breaches & stockout openings", [{"sku": "X", "competitor": "A", "map_floor_usd": 50, "rival_price_usd": 0, "rival_in_stock": True, "currency": "USD"}])
        self.assertNotEqual(bad.returncode, 0)
        with self.assertRaises(ValueError):
            B.classify({"sku": "X", "competitor": "A", "map_floor_usd": 50, "rival_price_usd": 0, "rival_in_stock": True, "currency": "USD"})


class TemplateFilesTest(unittest.TestCase):
    def test_template_zip_is_deterministic_and_complete(self):
        raw = TEMPLATE_ZIP.read_bytes()
        self.assertEqual(raw, (PUBLIC / "competitor-map-violation-notion-template.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            names = archive.namelist()
            self.assertEqual(names, ["Custom Agent - MAP Watch.md", "Rival Price Watch.csv", "Start Here.md"])
            for info in archive.infolist():
                self.assertGreater(info.file_size, 100, info.filename)
            csv_text = archive.read("Rival Price Watch.csv").decode("utf-8")
            self.assertEqual(csv_text, (PUBLIC / "rival-price-watch-sample.csv").read_text(encoding="utf-8"))
            self.assertEqual(archive.read("Start Here.md").decode("utf-8"), (PUBLIC / "start-here.md").read_text(encoding="utf-8"))
            self.assertEqual(archive.read("Custom Agent - MAP Watch.md").decode("utf-8"), (PUBLIC / "custom-agent-map-watch.md").read_text(encoding="utf-8"))

    def test_sample_csv_has_24_rows_11_columns_and_exact_counts(self):
        with (PUBLIC / "rival-price-watch-sample.csv").open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), B.SAMPLE_ROWS)
        self.assertEqual(list(rows[0].keys()), [
            "SKU", "Competitor", "MAP Floor (USD)", "Rival Price (USD)", "Rival In Stock", "Currency",
            "MAP Gap (USD)", "Signal", "Review Status", "Owner", "Notes",
        ])
        counts = Counter(r["Signal"] for r in rows)
        self.assertEqual(counts, {"map_violation": 12, "rival_out_of_stock_opportunity": 6, "compliant_in_stock": 6})
        with SOURCE_CSV.open(encoding="utf-8", newline="") as handle:
            first = list(csv.DictReader(handle))[:B.SAMPLE_ROWS]
        for out_row, src_row in zip(rows, first):
            self.assertEqual(out_row["SKU"], src_row["sku"])
            self.assertEqual(out_row["Competitor"], src_row["competitor"])
            self.assertEqual(float(out_row["MAP Gap (USD)"]), B.classify(src_row)["map_gap_usd"])
            self.assertEqual(out_row["Signal"], B.classify(src_row)["signal"])
        self.assertEqual(sum(1 for r in rows if r["Review Status"] == "To review"), 18)

    def test_notion_formulas_and_setup_truth(self):
        start = (PUBLIC / "start-here.md").read_text(encoding="utf-8")
        for needle in (
            B.MAP_GAP_FORMULA,
            B.SIGNAL_FORMULA,
            B.GUMROAD_URL,
            "MAP Violations Queue",
            "Rival Stockout Openings",
            "Compliant SKU Matrix",
            "Custom Agent - MAP Watch.md",
            "Rival Price Watch.csv",
            "Settings -> Import",
            "Publish as a Notion Site" if "Publish as a Notion Site" in start else "Companion to the",
            "synthetic and fictional",
            "Rival In Stock | Checkbox",
            "24 synthetic sample rows",
        ):
            self.assertIn(needle, start)
        self.assertEqual(start.count("https://benthepythondev.gumroad.com/l/kiqny"), 1)
        listing = json.loads((NOTION / "listing.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["template"]["formulas"]["MAP Gap (USD)"], B.MAP_GAP_FORMULA)
        self.assertEqual(listing["template"]["formulas"]["Signal"], B.SIGNAL_FORMULA)
        self.assertNotIn("—", start)
        self.assertNotIn("–", start)

    def test_agent_page_is_read_only_and_has_test_evidence(self):
        page = (PUBLIC / "custom-agent-map-watch.md").read_text(encoding="utf-8")
        for needle in (
            "read-only",
            "Do not browse the web",
            "SKU-8841",
            "-9.5",
            "rival_out_of_stock_opportunity",
            "Do not give legal advice",
            "Never invent",
            "MAP Watch",
        ):
            self.assertIn(needle, page)
        self.assertNotIn("—", page)
        self.assertNotIn("–", page)

    def test_listing_and_status_are_staged_not_live(self):
        listing = json.loads((NOTION / "listing.json").read_text(encoding="utf-8"))
        status = json.loads((NOTION / "status.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["product"]["engineProductId"], B.ENGINE_PRODUCT_ID)
        self.assertEqual(listing["product"]["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(listing["submission"]["status"], "staged")
        self.assertEqual(listing["submission"]["type"], "free")
        self.assertEqual(listing["submission"]["priceUsd"], 0)
        self.assertIsNone(listing["submission"]["marketplaceUrl"])
        self.assertEqual(listing["product"]["priceUsd"], 99)
        self.assertEqual(listing["template"]["database"]["sampleRows"], 24)
        self.assertEqual(listing["template"]["formulas"]["MAP Gap (USD)"], B.MAP_GAP_FORMULA)
        self.assertTrue(status["lifecycle"]["staged"]["status"])
        self.assertFalse(status["lifecycle"]["submitted"]["status"])
        self.assertFalse(status["lifecycle"]["verified_public"]["status"])
        self.assertIsNone(status["lifecycle"]["verified_public"]["publicBuyerUrl"])
        self.assertEqual(status["outcomes"]["paid"]["count"], 0)
        self.assertEqual(status["verified"]["templateSample"]["rows"], 24)


class PublicPageTest(unittest.TestCase):
    def test_page_matches_builder_checks_and_never_mentions_competitors_brands(self):
        page = PAGE.read_text(encoding="utf-8")
        self.assertEqual(page, B.render_page(B.load_sample_rows()))
        self.assertEqual(B.check(B.build_outputs()), [])
        for banned in ("Prisync", "Price2Spy", "Competera", "Repricer.com", "aggregateRating", "ratingValue"):
            self.assertNotIn(banned, page)

    def test_metadata_schema_attribution_and_llms(self):
        page = PAGE.read_text(encoding="utf-8")
        plain = re.sub(r"<[^>]+>", " ", page)
        self.assertIn(f"<title>{html.escape(B.TITLE)}</title>", page)
        self.assertIn(f'<meta name="description" content="{B.META_DESC}">', page)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', page)
        self.assertIn('<meta name="robots" content="index,follow">', page)
        self.assertIn("googletagmanager.com/gtm.js?id=", page)
        self.assertIn(B.GTM_ID, page)
        self.assertGreaterEqual(page.count(f'href="{B.GUMROAD_URL}"'), 4)
        self.assertIn("data-gumroad-checkout", page)
        self.assertIn("gclid", (PUBLIC / "attrib.js").read_text(encoding="utf-8"))
        for key in ("utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(key, (PUBLIC / "attrib.js").read_text(encoding="utf-8"))
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        self.assertEqual(len(blocks), 1)
        graph = json.loads(blocks[0])["@graph"]
        by_type = {n["@type"]: n for n in graph}
        self.assertEqual(by_type["WebPage"]["datePublished"], B.TODAY)
        template_app = next(n for n in graph if n.get("@id") == B.CANONICAL + "#template")
        self.assertEqual(template_app["operatingSystem"], "Notion")
        self.assertEqual(template_app["offers"]["price"], "0")
        self.assertEqual(template_app["mentions"]["@id"], B.GUMROAD_URL)
        companion = next(n for n in graph if n.get("@id") == B.CANONICAL + "#companion-pack")
        self.assertEqual(companion["offers"]["price"], "99.00")
        self.assertEqual(companion["url"], B.GUMROAD_URL)
        self.assertGreaterEqual(len(by_type["FAQPage"]["mainEntity"]), 5)
        llms = (PUBLIC / "llms.txt").read_text(encoding="utf-8")
        for needle in (B.CANONICAL, B.GUMROAD_URL, "rival_out_of_stock_opportunity", "24-row sample counts", "300 map_violation"):
            self.assertIn(needle, llms)
        self.assertIn("index,follow", page)
        self.assertGreaterEqual(plain.count("What is this free Notion template?"), 3)
        self.assertTrue((PUBLIC / "og.png").is_file())
        self.assertTrue((PUBLIC / "style.css").is_file())
        self.assertTrue((PUBLIC / "rule.js").is_file())
        self.assertTrue((PUBLIC / "app.js").is_file())

    def test_no_em_or_en_dashes_in_generated_text(self):
        for path in (PAGE, PUBLIC / "llms.txt", PUBLIC / "start-here.md", PUBLIC / "custom-agent-map-watch.md",
                     NOTION / "README.md", NOTION / "listing.json", NOTION / "status.json"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, str(path))
            self.assertNotIn("\u2013", text, str(path))


if __name__ == "__main__":
    unittest.main()
