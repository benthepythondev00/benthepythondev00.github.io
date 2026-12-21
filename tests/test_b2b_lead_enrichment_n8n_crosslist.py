"""Truth checks for the staged n8n cross-list package for B2B Lead Enrichment Ops Pack."""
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
PRODUCT = ROOT / "products" / "b2b-lead-enrichment-ops-pack"
N8N = PRODUCT / "n8n"
DOCS = ROOT / "docs" / "b2b-lead-enrichment-ops-pack"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
ZIP_PATH = PRODUCT / "files" / "START-HERE-b2b-lead-enrichment-ops-pack.zip"
STAGED_WORKFLOW = N8N / "workflow.json"
SAMPLE_CSV = N8N / "sample" / "sample_coverage_snapshots.csv"
EXPECTED_CHANGES = N8N / "sample" / "expected_changes.json"
PACK_OBSERVATIONS = PRODUCT / "observations.csv"
PACK_EXPECTED = PRODUCT / "expected.csv"
CALCULATOR = PRODUCT / "time_budget.csv"
PACK_WORKFLOW = PRODUCT / "review_workflow.json"
SOURCE_GUMROAD = "https://benthepythondev.gumroad.com/l/rdpjif"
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
EXACT_ZIP_SHA = "be2c1c9603137a94fd28f1ba799eca0b032e34f9ad6636dc1e0a136d1cd52b3a"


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
    node = next(n for n in workflow["nodes"] if n.get("name") == "Coverage settings")
    return {a["name"]: a["value"] for a in node["parameters"]["assignments"]["assignments"]}


def staged_flags(workflow: dict, settings: dict, csv_text: str | None = None):
    current = dict(settings)
    if csv_text is not None:
        current["csvText"] = csv_text
    parsed = run_code_ok(STAGED_WORKFLOW, "Parse and validate snapshots", [current], current)
    rows = [item["json"] for item in parsed]
    flagged = run_code_ok(STAGED_WORKFLOW, "Flag coverage changes", rows, current)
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
        self.assertEqual(len(raw), 8655)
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
        self.assertEqual(PRODUCT.joinpath("review_queue.csv").stat().st_size, 516)

    def test_exact_zip_workflow_nodes_run_on_synthetic_fixture(self):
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
            self.assertEqual([r["json"]["complete_accounts"] for r in sample_rows], [400, 480, 480, 360])
            sample_flags = run_code_ok(
                workflow, "Flag material changes", [r["json"] for r in sample_rows], {}
            )
            self.assertEqual([f["json"]["change_percent"] for f in sample_flags], [20, -25])
            self.assertEqual([f["json"]["previous"] for f in sample_flags], [400, 480])

            with PACK_EXPECTED.open(newline="", encoding="utf-8") as handle:
                exp_rows = list(csv.DictReader(handle))
            self.assertEqual(len(exp_rows), 2)
            for got, exp in zip(sample_flags, exp_rows):
                self.assertEqual(got["json"]["id"], exp["id"])
                self.assertEqual(float(got["json"]["complete_accounts"]), float(exp["complete_accounts"]))
                self.assertEqual(float(got["json"]["previous"]), float(exp["previous"]))
                self.assertEqual(float(got["json"]["change_percent"]), float(exp["change_percent"]))

            with PACK_OBSERVATIONS.open(newline="", encoding="utf-8") as handle:
                fixture = list(csv.DictReader(handle))
            self.assertEqual(len(fixture), 1000)
            self.assertEqual(len({row["id"] for row in fixture}), 250)
            self.assertEqual({row["unit"] for row in fixture}, {"accounts"})
            flags = run_code_ok(workflow, "Flag material changes", fixture, {})
            self.assertEqual(len(flags), 500)
            self.assertEqual({f["json"]["change_percent"] for f in flags}, {20, -25})
            self.assertEqual(sum(1 for f in flags if f["json"]["change_percent"] < 0), 250)
            self.assertEqual(sum(1 for f in flags if f["json"]["change_percent"] > 0), 250)

            conflict = [
                {"id": "a", "entity_name": "A", "unit": "accounts", "complete_accounts": 100,
                 "captured_at": "2026-01-01T09:00:00Z"},
                {"id": "a", "entity_name": "A", "unit": "accounts", "complete_accounts": 120,
                 "captured_at": "2026-01-01T09:00:00Z"},
            ]
            failed = run_code_node(workflow, "Flag material changes", conflict, {})
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Conflicting observations at one time", failed.stderr)

            invalid = [{"id": "a", "entity_name": "A", "unit": "accounts", "complete_accounts": 0,
                        "captured_at": "2026-01-01T09:00:00Z"}]
            failed = run_code_node(workflow, "Flag material changes", invalid, {})
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Check id, unit, captured_at and positive complete_accounts", failed.stderr)

    def test_calculator_raw_grid_formulas_resolve_correct_columns(self):
        rows, grid = raw_sheet_grid(CALCULATOR)
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(len(row) == 2 for row in rows))
        self.assertEqual(grid["A1"], "input")
        self.assertEqual(grid["B2"], "120")
        self.assertEqual(grid["B3"], "0")
        self.assertEqual(grid["B4"], "30")
        self.assertEqual(grid["B5"], "0")
        self.assertEqual(grid["B6"], "=B2*B3/60*B4-B5")
        self.assertEqual(set(re.findall(r"\b[A-Z]+\d+\b", grid["B6"])), {"B2", "B3", "B4", "B5"})

        self.assertEqual(eval_cell(grid, "B6", {}), 0.0)
        example_overrides = {"B2": "120", "B3": "5", "B4": "30", "B5": "50"}
        self.assertAlmostEqual(eval_cell(grid, "B6", example_overrides), 250.0)
        self.assertIn("B6 is $250", (PRODUCT / "START_HERE.md").read_text(encoding="utf-8"))


class StagedWorkflowStructureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = json.loads(STAGED_WORKFLOW.read_text(encoding="utf-8"))
        cls.raw = STAGED_WORKFLOW.read_text(encoding="utf-8")
        cls.settings = workflow_settings(cls.workflow)

    def test_nodes_connections_and_no_secrets_or_promotion(self):
        names = [n["name"] for n in self.workflow["nodes"] if n["type"] != "n8n-nodes-base.stickyNote"]
        self.assertEqual(names, [
            "Run example", "Coverage settings", "Parse and validate snapshots", "Flag coverage changes"
        ])
        ids = [n["id"] for n in self.workflow["nodes"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse(self.workflow["active"])
        self.assertEqual(self.workflow["settings"].get("executionOrder"), "v1")
        connections = self.workflow["connections"]
        self.assertEqual(connections["Run example"]["main"][0][0]["node"], "Coverage settings")
        self.assertEqual(connections["Coverage settings"]["main"][0][0]["node"], "Parse and validate snapshots")
        self.assertEqual(
            connections["Parse and validate snapshots"]["main"][0][0]["node"], "Flag coverage changes"
        )
        for node in self.workflow["nodes"]:
            self.assertNotIn("credentials", node)
        self.assertNotIn("pinData", self.workflow)
        secret_patterns = [
            r"apify_api_[A-Za-z0-9]{10,}",
            r"xox[baprs]-[A-Za-z0-9-]{10,}",
            r"hooks\.slack\.com/services/[A-Za-z0-9/]{10,}",
            r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b",
            r"Bearer\s+[A-Za-z0-9._-]{24,}",
        ]
        for pattern in secret_patterns:
            self.assertIsNone(re.search(pattern, self.raw))
        lowered = self.raw.lower()
        for forbidden in (*FORBIDDEN_STEERING_DOMAINS, "http://", "https://"):
            self.assertNotIn(forbidden, lowered)

    def test_sticky_notes_follow_n8n_guidelines(self):
        nodes = self.workflow["nodes"]
        stickies = [n for n in nodes if n["type"] == "n8n-nodes-base.stickyNote"]
        functional = [n for n in nodes if n["type"] != "n8n-nodes-base.stickyNote"]
        overviews = [
            n for n in stickies if "### How it works" in (n.get("parameters") or {}).get("content", "")
        ]
        self.assertEqual(len(overviews), 1)
        overview = overviews[0]
        content = overview["parameters"]["content"]
        self.assertEqual(overview["parameters"].get("color"), 7)
        for heading in ("### How it works", "### Setup", "### Customization"):
            self.assertIn(heading, content)
        words = re.findall(r"\b\w+\b", content)
        self.assertGreaterEqual(len(words), 100)
        self.assertLessEqual(len(words), 300)
        self.assertLess(overview["position"][0], min(n["position"][0] for n in functional))
        self.assertLess(overview["position"][1], min(n["position"][1] for n in functional))

        sections = [
            n for n in stickies
            if n is not overview
            and (n.get("parameters") or {}).get("content", "").startswith("## ")
            and "### " not in n["parameters"]["content"]
        ]
        self.assertGreaterEqual(len(sections), 2)
        for note in sections:
            self.assertNotEqual(note["parameters"].get("color"), 7)
            self.assertLess(len(re.findall(r"\b\w+\b", note["parameters"]["content"])), 50)

        def sticky_box(note):
            x, y = note["position"]
            return x, y, x + note["parameters"]["width"], y + note["parameters"]["height"]

        def node_box(node):
            x, y = node["position"]
            return x, y, x + 240, y + 120

        boxes = [(n["name"], sticky_box(n)) for n in stickies]
        for i, (name_a, a) in enumerate(boxes):
            for name_b, b in boxes[i + 1:]:
                overlap = not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
                self.assertFalse(overlap, f"{name_a} overlaps {name_b}")
            for node in functional:
                b = node_box(node)
                overlap = not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
                self.assertFalse(overlap, f"{name_a} overlaps {node['name']}")

    def test_settings_node_groups_inputs_and_threshold(self):
        assignments = {
            a["name"]: a for a in next(
                n for n in self.workflow["nodes"] if n["name"] == "Coverage settings"
            )["parameters"]["assignments"]["assignments"]
        }
        self.assertEqual(assignments["minimumPercent"]["type"], "number")
        self.assertEqual(assignments["minimumPercent"]["value"], 10)
        self.assertEqual(assignments["maxAbsChangePercent"]["type"], "number")
        self.assertEqual(assignments["maxAbsChangePercent"]["value"], 0)
        self.assertEqual(assignments["minCompleteAccounts"]["type"], "number")
        self.assertEqual(assignments["minCompleteAccounts"]["value"], 0)
        self.assertEqual(assignments["changeFilter"]["type"], "string")
        self.assertEqual(assignments["changeFilter"]["value"], "any")
        self.assertEqual(assignments["cohortKeyword"]["type"], "string")
        self.assertEqual(assignments["cohortKeyword"]["value"], "")
        self.assertEqual(assignments["csvText"]["type"], "string")
        self.assertEqual(assignments["csvText"]["value"].strip(), SAMPLE_CSV.read_text(encoding="utf-8").strip())
        self.assertTrue(assignments["csvText"]["value"].startswith(
            "id,entity_name,complete_accounts,unit,captured_at"
        ))


class StagedWorkflowExecutionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = json.loads(STAGED_WORKFLOW.read_text(encoding="utf-8"))
        cls.settings = workflow_settings(cls.workflow)
        cls.expected_sample = json.loads(EXPECTED_CHANGES.read_text(encoding="utf-8"))

    def test_default_sample_matches_expected_output(self):
        flags = staged_flags(self.workflow, self.settings)
        self.assertEqual(flags, self.expected_sample)
        self.assertEqual([f["change_percent"] for f in flags], [20, -25, 150])
        self.assertEqual([f["direction"] for f in flags], ["up", "down", "up"])

    def test_full_pack_fixture_parity_with_exact_zip_workflow(self):
        csv_text = PACK_OBSERVATIONS.read_text(encoding="utf-8")
        flags = staged_flags(self.workflow, self.settings, csv_text)
        self.assertEqual(len(flags), 500)
        with PACK_OBSERVATIONS.open(newline="", encoding="utf-8") as handle:
            fixture = list(csv.DictReader(handle))
        pack_flags = run_code_ok(PACK_WORKFLOW, "Flag material changes", fixture, {})
        pack_set = {
            (
                f["json"]["id"],
                f["json"]["unit"],
                f["json"]["captured_at"],
                f["json"]["previous"],
                float(f["json"]["complete_accounts"]),
                f["json"]["change_percent"],
            )
            for f in pack_flags
        }
        staged_set = {
            (
                f["id"],
                f["unit"],
                f["captured_at"].replace(".000Z", "Z"),
                f["previous"],
                float(f["current"]),
                f["change_percent"],
            )
            for f in flags
        }
        self.assertEqual(staged_set, pack_set)

    def test_cohort_keyword_direction_spike_and_floor_filters(self):
        sample_csv = SAMPLE_CSV.read_text(encoding="utf-8")
        agency = staged_flags(self.workflow, dict(self.settings, cohortKeyword="agency"), sample_csv)
        self.assertEqual([f["change_percent"] for f in agency], [150])
        self.assertEqual({f["id"] for f in agency}, {"partner-list-3"})

        drops_only = staged_flags(self.workflow, dict(self.settings, changeFilter="decrease"), sample_csv)
        self.assertEqual([f["change_percent"] for f in drops_only], [-25])
        rises_only = staged_flags(self.workflow, dict(self.settings, changeFilter="increase"), sample_csv)
        self.assertEqual([f["change_percent"] for f in rises_only], [20, 150])

        capped = staged_flags(self.workflow, dict(self.settings, maxAbsChangePercent=50), sample_csv)
        self.assertEqual([f["change_percent"] for f in capped], [20, -25])

        floor = staged_flags(self.workflow, dict(self.settings, minCompleteAccounts=300), sample_csv)
        self.assertEqual([(f["id"], f["current"], f["change_percent"]) for f in floor],
                         [("partner-list-1", 480, 20), ("partner-list-1", 360, -25)])

    def test_optional_entity_column_quotes_and_case_normalization(self):
        csv_text = "\n".join([
            "ID,Complete_Accounts,unit,captured_at",
            "COH-9,100,accounts,2026-01-01T09:00:00Z",
            "COH-9,125,accounts,2026-01-02T09:00:00Z",
        ])
        flags = staged_flags(self.workflow, self.settings, csv_text)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["entity_name"], "COH-9")
        self.assertEqual(flags[0]["change_percent"], 25)

        quoted = "\n".join([
            "id,entity_name,complete_accounts,unit,captured_at",
            'coh-8,"North, East Agency",100,accounts,2026-01-01T09:00:00Z',
            'coh-8,"North, East Agency",80,accounts,2026-01-02T09:00:00Z',
        ])
        quoted_flags = staged_flags(
            self.workflow, dict(self.settings, cohortKeyword="agency"), quoted
        )
        self.assertEqual(len(quoted_flags), 1)
        self.assertEqual(quoted_flags[0]["entity_name"], "North, East Agency")
        self.assertEqual(quoted_flags[0]["change_percent"], -20)

    def test_validation_errors_are_explicit(self):
        base = dict(self.settings)
        cases = [
            ("", "csvText is empty"),
            ("id,entity_name,complete_accounts,unit,captured_at\n", "needs a header row and at least one data row"),
            ("id,entity_name,complete_accounts,unit\nA,A,10,accounts\n", "missing required column: captured_at"),
            ("id,entity_name,complete_accounts,unit,captured_at\n,A,10,accounts,2026-01-01T09:00:00Z\n", "id is required"),
            ("id,entity_name,complete_accounts,unit,captured_at\nA,A,0,accounts,2026-01-01T09:00:00Z\n", "complete_accounts must be a positive number"),
            ("id,entity_name,complete_accounts,unit,captured_at\nA,A,10,,2026-01-01T09:00:00Z\n", "unit is required"),
            ("id,entity_name,complete_accounts,unit,captured_at\nA,A,10,accounts,2026-01-01\n", "captured_at must be an ISO 8601 timestamp"),
            ('id,entity_name,complete_accounts,unit,captured_at\nA,"unclosed,10,accounts,2026-01-01T09:00:00Z\n', "unclosed quote"),
        ]
        for csv_text, message in cases:
            settings = dict(base, csvText=csv_text)
            failed = run_code_node(STAGED_WORKFLOW, "Parse and validate snapshots", [settings], settings)
            self.assertNotEqual(failed.returncode, 0, csv_text)
            self.assertIn(message, failed.stderr, csv_text)

        parsed = run_code_ok(STAGED_WORKFLOW, "Parse and validate snapshots", [base], base)
        rows = [item["json"] for item in parsed]
        for override, msg in (
            ({"minimumPercent": -1}, "minimumPercent must be a number of 0 or more"),
            ({"maxAbsChangePercent": -5}, "maxAbsChangePercent must be a number of 0 or more"),
            ({"minCompleteAccounts": -5}, "minCompleteAccounts must be a number of 0 or more"),
            ({"changeFilter": "sideways"}, "changeFilter must be any, increase or decrease"),
            ({"cohortKeyword": 5}, "cohortKeyword must be a string"),
        ):
            failed = run_code_node(STAGED_WORKFLOW, "Flag coverage changes", rows, dict(base, **override))
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn(msg, failed.stderr)

        conflict = [{**rows[0]}, {**rows[0], "complete_accounts": 999}]
        failed = run_code_node(STAGED_WORKFLOW, "Flag coverage changes", conflict, base)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("Conflicting observations at one time", failed.stderr)


class ListingPackageTest(unittest.TestCase):
    def test_listing_description_and_sample_are_consistent(self):
        listing = json.loads((N8N / "listing.json").read_text(encoding="utf-8"))
        workflow = json.loads(STAGED_WORKFLOW.read_text(encoding="utf-8"))
        status = json.loads((N8N / "status.json").read_text(encoding="utf-8"))
        description = (N8N / "description.md").read_text(encoding="utf-8")
        sample_readme = (N8N / "sample" / "README.md").read_text(encoding="utf-8")

        self.assertEqual(listing["submission"]["title"], workflow["name"])
        self.assertEqual(listing["submission"]["type"], "free")
        self.assertEqual(listing["submission"]["priceUsd"], 0)
        self.assertIsNone(listing["submission"]["purchaseUrl"])
        self.assertGreaterEqual(len(listing["submission"]["tags"]), 5)
        self.assertTrue(listing["compliance"]["originalWork"])
        self.assertTrue(listing["compliance"]["reviewedAndTested"])
        self.assertTrue(listing["compliance"]["noExternalPromotionInTemplate"])
        self.assertEqual(listing["tested"]["exactZip"]["sha256"], EXACT_ZIP_SHA)
        self.assertEqual(listing["tested"]["exactZip"]["bytes"], 8655)
        self.assertEqual(listing["tested"]["exactZip"]["workflowFixtureRows"], 1000)
        self.assertEqual(listing["tested"]["exactZip"]["workflowFixtureFlags"], 500)
        self.assertEqual(listing["tested"]["exactZip"]["calculatorExampleNetUsd"], 250.0)
        self.assertEqual(listing["tested"]["stagedWorkflow"]["sampleFlags"], 3)
        self.assertEqual(listing["tested"]["stagedWorkflow"]["fullFixtureFlags"], 500)
        self.assertFalse(listing["tested"]["liveN8nImport"])

        for heading in ("## Who it is for", "## How it works", "## Setup", "## Requirements and limits"):
            self.assertIn(heading, description)
        self.assertIsNone(re.search(r"https?://", description))
        self.assertGreaterEqual(len(re.findall(r"\b\w+\b", description)), 120)
        self.assertLessEqual(len(re.findall(r"\b\w+\b", description)), 320)

        for name, text in (
            ("workflow.json", STAGED_WORKFLOW.read_text(encoding="utf-8")),
            ("description.md", description),
            ("listing.json", (N8N / "listing.json").read_text(encoding="utf-8")),
        ):
            lowered = text.lower()
            for domain in FORBIDDEN_STEERING_DOMAINS:
                self.assertNotIn(domain, lowered, f"{domain} found in {name}")

        self.assertIn(
            SOURCE_GUMROAD + "?utm_source=n8n_template&utm_medium=sample_readme&utm_campaign=factory_bundles",
            sample_readme,
        )

        lifecycle = status["lifecycle"]
        self.assertTrue(lifecycle["staged"]["status"])
        self.assertFalse(lifecycle["submitted"]["status"])
        self.assertFalse(lifecycle["verified_public"]["status"])
        self.assertIsNone(lifecycle["verified_public"]["publicBuyerUrl"])
        for key in ("referral", "first_use", "paid"):
            self.assertEqual(status["outcomes"][key]["count"], 0)
        rejected = {item["destination"]: item["reason"] for item in status["eligibility"]["rejectedDestinations"]}
        self.assertIn("Notion template gallery", rejected)
        self.assertIn("Etsy digital marketplace", rejected)
        self.assertTrue(status["eligibility"]["indexedDiscovery"])
        self.assertTrue(status["eligibility"]["checkoutOnlyLinks"])


class DocsTest(unittest.TestCase):
    def test_listing_research_launch_plan_and_eligibility(self):
        research = (DOCS / "n8n-listing-research.md").read_text(encoding="utf-8")
        for heading in (
            "## Search terms",
            "## Rivals",
            "## Applied",
            "## Feature baseline",
            "## AI search (GEO/AEO)",
            "## Rank after live",
        ):
            self.assertIn(heading, research)
        rivals = re.findall(r"^- \[.+?\]\(https://.+?\)", research, flags=re.MULTILINE)
        self.assertGreaterEqual(len(rivals), 3)

        launch = (DOCS / "n8n-launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)

        eligibility = (DOCS / "n8n-marketplace-eligibility.md").read_text(encoding="utf-8")
        for needle in (
            "be2c1c9603137a94fd28f1ba799eca0b032e34f9ad6636dc1e0a136d1cd52b3a",
            "8,655",
            "500 flags",
            "$250.00",
            "creators.n8n.io/dashboard",
            "Notion template gallery",
            "Etsy",
            "Indexed discovery",
            "Checkout-only links",
            "Beat the leader",
            "https://n8n.io/legal/self-serve-terms/",
        ):
            self.assertIn(needle, eligibility)


if __name__ == "__main__":
    unittest.main()
