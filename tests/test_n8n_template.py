import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "n8n-templates" / "craigslist-undervalued-deal-alert" / "workflow.json"
ROWS = ROOT / "tests" / "fixtures" / "n8n_craigslist_rows.json"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
PAGE = ROOT / "n8n-craigslist-price-alert-template.html"
NODE_NAME = "Keep deals below threshold"


class TemplateValidationTest(unittest.TestCase):
    def test_validator_passes(self):
        result = subprocess.run(
            [sys.executable, "scripts/validate_n8n_template.py", "--json"],
            cwd=ROOT, capture_output=True, text=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0, report)
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["errors"], [])

    def test_workflow_starts_inactive_and_has_no_pinned_data(self):
        workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        self.assertFalse(workflow["active"])
        self.assertEqual(workflow["pinData"], {})

    def test_workflow_has_one_overview_note_and_section_notes(self):
        workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        notes = [n for n in workflow["nodes"] if n["type"] == "n8n-nodes-base.stickyNote"]
        overview = [n for n in notes if "### How it works" in n["parameters"]["content"]]
        self.assertEqual(len(overview), 1)
        self.assertIn("### Setup", overview[0]["parameters"]["content"])
        sections = [n for n in notes if n["parameters"]["content"].startswith("## ")]
        self.assertGreaterEqual(len(sections), 2)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class FilterCodeTest(unittest.TestCase):
    def run_filter(self, threshold):
        settings = {"dealThresholdPct": threshold}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump(settings, handle)
            settings_path = handle.name
        try:
            result = subprocess.run(
                ["node", str(HARNESS), str(WORKFLOW), NODE_NAME, str(ROWS), settings_path],
                cwd=ROOT, capture_output=True, text=True,
            )
        finally:
            Path(settings_path).unlink(missing_ok=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return [item["json"] for item in json.loads(result.stdout)]

    def test_default_threshold_keeps_two_real_deals(self):
        kept = self.run_filter(-25)
        self.assertEqual([round(row["priceVsMedianPct"], 1) for row in kept], [-42.2, -30.0])
        self.assertEqual(kept[0]["price"], 1400)
        self.assertEqual(kept[0]["median"], 2422.5)

    def test_threshold_changes_the_kept_set(self):
        self.assertEqual(len(self.run_filter(-35)), 1)
        self.assertEqual(len(self.run_filter(-50)), 0)
        self.assertEqual(len(self.run_filter(0)), 4)

    def test_scam_and_missing_medians_are_dropped(self):
        kept = self.run_filter(-50)
        self.assertFalse(any(row.get("post_id") == "sample-scam-1" for row in kept))
        self.assertFalse(any(row.get("post_id") == "sample-no-comps" for row in kept))

    def test_alert_text_names_the_price_and_median(self):
        kept = self.run_filter(-25)
        self.assertIn("$1,400", kept[0]["text"])
        self.assertIn("$2,422", kept[0]["text"])
        self.assertIn("-42.2%", kept[0]["text"])


class PageTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue(PAGE.exists(), f"missing {PAGE.name}")
        self.html = PAGE.read_text(encoding="utf-8")

    def test_page_has_one_h1_and_retired_dead_host_metadata(self):
        self.assertEqual(len(re.findall(r"<h1\b", self.html)), 1)
        self.assertIn('<meta name="robots" content="noindex,follow"', self.html)
        self.assertIn('<link rel="canonical" href="https://benthepythondev00.github.io/n8n-craigslist-price-alert-template.html"', self.html)

    def test_jsonld_parses_and_is_typed(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertGreaterEqual(len(blocks), 1)
        types = set()
        for block in blocks:
            data = json.loads(block)
            self.assertEqual(data.get("@context"), "https://schema.org")
            types.add(data.get("@type"))
        self.assertTrue({"Article", "SoftwareSourceCode", "BreadcrumbList"} <= types, types)

    def test_page_links_the_template_and_the_actor(self):
        self.assertIn("n8n-templates/craigslist-undervalued-deal-alert/workflow.json", self.html)
        self.assertIn("https://apify.com/benthepythondev/craigslist-real-estate-scraper", self.html)
        self.assertIn(
            'href="https://benthepythondev.gumroad.com/l/scekld" target="_blank" rel="noopener" data-qa-skip',
            self.html,
        )
        self.assertIn(
            'href="https://benthepythondev.gumroad.com/l/ncfbzg" target="_blank" rel="noopener" data-qa-skip',
            self.html,
        )
        self.assertIn(
            'href="https://benthepythondev.gumroad.com/l/rdpjif" target="_blank" rel="noopener" data-qa-skip',
            self.html,
        )

    def test_no_placeholder_text(self):
        self.assertNotIn("lorem ipsum", self.html.lower())
        self.assertNotIn("TODO", self.html)


if __name__ == "__main__":
    unittest.main()
