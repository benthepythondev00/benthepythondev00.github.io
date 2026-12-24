"""Truth checks for the staged n8n cross-list package for SEC Form D Outbound Deal-Flow Kit."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCT = ROOT / "products" / "sec-form-d-deal-flow-kit"
N8N = PRODUCT / "n8n"
DOCS = ROOT / "docs" / "sec-form-d-deal-flow-kit"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
ZIP_PATH = PRODUCT / "files" / "START-HERE-sec-form-d-deal-flow-kit.zip"
STAGED_WORKFLOW = N8N / "workflow.json"
SAMPLE_CSV = N8N / "sample" / "sample_observations.csv"
EXPECTED_CHANGES = N8N / "sample" / "expected_changes.json"
PACK_OBSERVATIONS = PRODUCT / "observations.csv"
PACK_EXPECTED = PRODUCT / "expected.csv"
CALCULATOR = PRODUCT / "time_budget.csv"
PACK_WORKFLOW = PRODUCT / "review_workflow.json"
SOURCE_GUMROAD = "https://benthepythondev.gumroad.com/l/nzumh"
FORBIDDEN_STEERING_DOMAINS = (
    "gumroad.com",
    "lemonsqueezy.com",
    "polar.sh",
    "payhip.com",
    "buy.stripe.com",
    "checkout.stripe.com",
    "paypal.me",
    "paddle.com",
)
EXACT_ZIP_SHA = "34fb1239afc94d628ff7f77fb8132d231be1f31033d5182ced7ab0ec40253b37"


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


def workflow_settings(workflow: dict) -> dict:
    node = next(n for n in workflow["nodes"] if n.get("name") == "Amendment settings")
    return {a["name"]: a["value"] for a in node["parameters"]["assignments"]["assignments"]}


def staged_flags(settings: dict, csv_text: str | None = None):
    current = dict(settings)
    if csv_text is not None:
        current["csvText"] = csv_text
    parsed = run_code_ok(STAGED_WORKFLOW, "Parse and validate observations", [current], current)
    rows = [item["json"] for item in parsed]
    flagged = run_code_ok(STAGED_WORKFLOW, "Flag material changes", rows, current)
    return [item["json"] for item in flagged]


def raw_sheet_grid(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    grid = {}
    for row_index, row in enumerate(rows, start=1):
        for col_index, value in enumerate(row):
            letter = chr(ord("A") + col_index)
            grid[f"{letter}{row_index}"] = value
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
        self.assertTrue(ZIP_PATH.is_file())
        raw = ZIP_PATH.read_bytes()
        self.assertEqual(len(raw), 8052)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), EXACT_ZIP_SHA)
        expected_files = {
            "START_HERE.md",
            "review_workflow.json",
            "observations.csv",
            "expected.csv",
            "review_queue.csv",
            "time_budget.csv",
        }
        with zipfile.ZipFile(ZIP_PATH) as archive:
            self.assertEqual(set(archive.namelist()), expected_files)
            for name in expected_files:
                self.assertEqual(archive.read(name), (PRODUCT / name).read_bytes(), name)

    def test_exact_zip_workflow_runs_on_sample_and_800_row_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(ZIP_PATH) as archive:
                archive.extractall(tmp)
            workflow = Path(tmp) / "review_workflow.json"
            data = json.loads(workflow.read_text(encoding="utf-8"))
            self.assertEqual(
                [n["name"] for n in data["nodes"]],
                ["Run example", "Sample observations", "Flag material changes"],
            )

            sample_rows = run_code_ok(workflow, "Sample observations", [], {})
            self.assertEqual(len(sample_rows), 4)
            self.assertEqual([r["json"]["amount_sold"] for r in sample_rows], [750000, 900000, 900000, 675000])
            sample_flags = run_code_ok(
                workflow, "Flag material changes", [r["json"] for r in sample_rows], {}
            )
            self.assertEqual([f["json"]["change_percent"] for f in sample_flags], [20, -25])
            self.assertEqual([f["json"]["previous"] for f in sample_flags], [750000, 900000])

            with PACK_EXPECTED.open(newline="", encoding="utf-8") as handle:
                expected_csv_rows = list(csv.DictReader(handle))
            self.assertEqual(len(expected_csv_rows), len(sample_flags))
            for exp_row, got_item in zip(expected_csv_rows, sample_flags):
                got = got_item["json"]
                self.assertEqual(got["id"], exp_row["id"])
                self.assertEqual(float(got["amount_sold"]), float(exp_row["amount_sold"]))
                self.assertEqual(float(got["previous"]), float(exp_row["previous"]))
                self.assertEqual(float(got["change_percent"]), float(exp_row["change_percent"]))

            with PACK_OBSERVATIONS.open(newline="", encoding="utf-8") as handle:
                fixture = list(csv.DictReader(handle))
            self.assertEqual(len(fixture), 800)
            self.assertEqual(len({row["id"] for row in fixture}), 200)
            self.assertEqual({row["unit"] for row in fixture}, {"USD"})
            flags = run_code_ok(workflow, "Flag material changes", fixture, {})
            self.assertEqual(len(flags), 400)
            self.assertEqual({f["json"]["change_percent"] for f in flags}, {-25, 20})
            self.assertEqual(sum(1 for f in flags if f["json"]["change_percent"] > 0), 200)
            self.assertEqual(sum(1 for f in flags if f["json"]["change_percent"] < 0), 200)

            conflict = [
                {"id": "a", "entity_name": "A", "unit": "USD", "amount_sold": 1000,
                 "captured_at": "2026-01-01T09:00:00Z"},
                {"id": "a", "entity_name": "A", "unit": "USD", "amount_sold": 2000,
                 "captured_at": "2026-01-01T09:00:00Z"},
            ]
            failed = run_code_node(workflow, "Flag material changes", conflict, {})
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Conflicting observations at one time", failed.stderr)

            invalid = [{"id": "a", "entity_name": "A", "unit": "USD", "amount_sold": 0,
                        "captured_at": "2026-01-01T09:00:00Z"}]
            failed_zero = run_code_node(workflow, "Flag material changes", invalid, {})
            self.assertNotEqual(failed_zero.returncode, 0)

    def test_calculator_raw_grid_formulas(self):
        rows, grid = raw_sheet_grid(CALCULATOR)
        self.assertEqual(len(rows), 6)
        self.assertEqual(grid["B6"], "=B2*B3/60*B4-B5")
        self.assertAlmostEqual(eval_cell(grid, "B6", {}), 0.0, places=4)
        self.assertAlmostEqual(
            eval_cell(grid, "B6", {"B2": 120, "B3": 5, "B4": 30, "B5": 50}),
            250.0,
            places=4,
        )


class StagedN8nWorkflowTest(unittest.TestCase):
    def setUp(self):
        self.workflow = json.loads(STAGED_WORKFLOW.read_text(encoding="utf-8"))
        self.settings = workflow_settings(self.workflow)

    def test_structure_sticky_notes_and_no_forbidden_links(self):
        self.assertFalse(self.workflow["active"])
        notes = [n for n in self.workflow["nodes"] if n["type"] == "n8n-nodes-base.stickyNote"]
        self.assertEqual(len(notes), 3)
        overview = next(n for n in notes if n["name"] == "Setup overview")
        self.assertEqual(overview["parameters"].get("color"), 7)
        overview_text = overview["parameters"]["content"]
        self.assertIn("### How it works", overview_text)
        self.assertIn("### Setup", overview_text)
        self.assertIn("### Customization", overview_text)
        word_count = len(overview_text.split())
        self.assertGreaterEqual(word_count, 100)
        self.assertLessEqual(word_count, 300)

        for section in [n for n in notes if n["name"] != "Setup overview"]:
            self.assertLessEqual(len(section["parameters"]["content"].split()), 50)

        for node in self.workflow["nodes"]:
            self.assertNotIn("credentials", node)

        raw_wf = STAGED_WORKFLOW.read_text(encoding="utf-8").lower()
        raw_desc = (N8N / "description.md").read_text(encoding="utf-8").lower()
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, raw_wf)
            self.assertNotIn(domain, raw_desc)
        self.assertNotIn("http://", raw_wf)
        self.assertNotIn("https://", raw_wf)
        self.assertNotIn("http://", raw_desc)
        self.assertNotIn("https://", raw_desc)

    def test_default_sample_matches_expected_json(self):
        self.assertEqual(self.settings["csvText"].strip(), SAMPLE_CSV.read_text(encoding="utf-8").strip())
        flags = staged_flags(self.settings)
        expected = json.loads(EXPECTED_CHANGES.read_text(encoding="utf-8"))
        self.assertEqual(flags, expected)

    def test_full_800_row_fixture_parity(self):
        flags = staged_flags(self.settings, PACK_OBSERVATIONS.read_text(encoding="utf-8"))
        self.assertEqual(len(flags), 400)
        self.assertEqual({f["change_percent"] for f in flags}, {-25, 20})
        self.assertEqual(sum(1 for f in flags if f["direction"] == "up"), 200)
        self.assertEqual(sum(1 for f in flags if f["direction"] == "down"), 200)

    def test_direction_and_min_amount_filters(self):
        inc = staged_flags({**self.settings, "directionFilter": "increases"})
        self.assertEqual([f["change_percent"] for f in inc], [20])

        dec = staged_flags({**self.settings, "directionFilter": "decreases"})
        self.assertEqual([f["change_percent"] for f in dec], [-25])

        floor = staged_flags({**self.settings, "minAmountSold": 800000})
        self.assertEqual([f["amount_sold"] for f in floor], [900000])

    def test_validation_and_error_paths(self):
        bad_cases = [
            ("id,entity_name,unit,captured_at\na,A,USD,2026-01-01T09:00:00Z", "missing required column"),
            ('id,amount_sold,unit,captured_at\na,100,"USD,2026-01-01T09:00:00Z', "unclosed quote"),
            ("id,amount_sold,unit,captured_at\na,0,USD,2026-01-01T09:00:00Z", "positive number"),
            ("id,amount_sold,unit,captured_at\na,100,US,2026-01-01T09:00:00Z", "3-letter code"),
            ("id,amount_sold,unit,captured_at\na,100,USD,not-a-date", "ISO 8601"),
        ]
        for bad_csv, expected_msg in bad_cases:
            res = run_code_node(STAGED_WORKFLOW, "Parse and validate observations", [{**self.settings, "csvText": bad_csv}], self.settings)
            self.assertNotEqual(res.returncode, 0, bad_csv)
            self.assertIn(expected_msg, res.stderr)

        conflict_csv = (
            "id,entity_name,amount_sold,unit,captured_at\n"
            "s-1,Offering,100000,USD,2026-01-01T09:00:00Z\n"
            "s-1,Offering,200000,USD,2026-01-01T09:00:00Z\n"
        )
        parsed = run_code_ok(STAGED_WORKFLOW, "Parse and validate observations", [{**self.settings, "csvText": conflict_csv}], self.settings)
        res = run_code_node(STAGED_WORKFLOW, "Flag material changes", [p["json"] for p in parsed], self.settings)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Conflicting observations at one time", res.stderr)


class MetadataAndDocsTest(unittest.TestCase):
    def test_status_and_listing_lifecycle_and_docs(self):
        status = json.loads((N8N / "status.json").read_text(encoding="utf-8"))
        self.assertTrue(status["lifecycle"]["staged"]["status"])
        self.assertFalse(status["lifecycle"]["submitted"]["status"])
        self.assertFalse(status["lifecycle"]["verified_public"]["status"])
        self.assertIsNone(status["lifecycle"]["verified_public"]["publicBuyerUrl"])
        self.assertEqual(status["outcomes"]["referral"]["count"], 0)
        self.assertEqual(status["outcomes"]["first_use"]["count"], 0)
        self.assertEqual(status["outcomes"]["paid"]["count"], 0)
        rejected = {r["destination"] for r in status["eligibility"]["rejectedDestinations"]}
        self.assertIn("Notion template gallery", rejected)
        self.assertIn("Paid n8n.io template now", rejected)

        listing = json.loads((N8N / "listing.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["submission"]["priceUsd"], 0)
        self.assertTrue(listing["compliance"]["aiAssisted"])
        self.assertTrue(listing["compliance"]["noExternalPromotionInTemplate"])
        self.assertEqual(listing["tested"]["exactZip"]["sha256"], EXACT_ZIP_SHA)

        sample_readme = (N8N / "sample" / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"{SOURCE_GUMROAD}?utm_source=n8n_template", sample_readme)

        for doc in ("marketplace-eligibility.md", "listing-research.md", "launch-plan.md"):
            self.assertTrue((DOCS / doc).is_file(), doc)


if __name__ == "__main__":
    unittest.main()
