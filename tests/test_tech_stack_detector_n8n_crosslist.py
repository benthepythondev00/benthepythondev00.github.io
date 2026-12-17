"""Truth checks for the staged n8n cross-list package for Tech Stack Detector Ops Pack."""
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
PRODUCT = ROOT / "products" / "tech-stack-detector-ops-pack"
N8N = PRODUCT / "n8n"
DOCS = ROOT / "docs" / "tech-stack-detector-ops-pack"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
ZIP_PATH = PRODUCT / "files" / "tech-stack-detector-ops-pack.zip"
STAGED_WORKFLOW = N8N / "workflow.json"
SAMPLE_CSV = N8N / "sample" / "sample_metric_snapshots.csv"
EXPECTED_CHANGES = N8N / "sample" / "expected_changes.json"
PACK_SAMPLE_CSV = PRODUCT / "tech-stack-detector-ops-pack_sample_600.csv"
CALCULATOR = PRODUCT / "tech-stack-detector-ops-pack_calculator.csv"
PACK_WORKFLOW = PRODUCT / "tech-stack-detector-ops-pack_workflow.json"
SOURCE_GUMROAD = "https://benthepythondev.gumroad.com/l/ntqopa"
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


def workflow_settings(workflow: dict) -> dict:
    node = next(n for n in workflow["nodes"] if n.get("name") == "Change settings")
    return {a["name"]: a["value"] for a in node["parameters"]["assignments"]["assignments"]}


def staged_flags(workflow: dict, settings: dict, csv_text: str | None = None):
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
        self.assertEqual(PRODUCT.joinpath("NOTION_TEMPLATE.md").stat().st_size, 162)
        self.assertEqual(len(PRODUCT.joinpath("NOTION_TEMPLATE.md").read_text(encoding="utf-8").splitlines()), 6)

    def test_exact_zip_workflow_nodes_run_on_synthetic_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(ZIP_PATH) as archive:
                archive.extractall(tmp)
            workflow = Path(tmp) / "tech-stack-detector-ops-pack_workflow.json"
            data = json.loads(workflow.read_text(encoding="utf-8"))
            self.assertEqual([n["name"] for n in data["nodes"]],
                             ["Run example", "Sample observations", "Flag material changes"])

            sample_rows = run_code_ok(workflow, "Sample observations", [], {})
            self.assertEqual(len(sample_rows), 3)
            self.assertEqual([r["json"]["metric_value"] for r in sample_rows], [100, 110, 82])
            sample_flags = run_code_ok(
                workflow, "Flag material changes", [r["json"] for r in sample_rows], {}
            )
            self.assertEqual([f["json"]["change_percent"] for f in sample_flags], [10, -25.45])
            self.assertEqual([f["json"]["previous"] for f in sample_flags], [100, 110])

            with PACK_SAMPLE_CSV.open(newline="", encoding="utf-8") as handle:
                fixture = list(csv.DictReader(handle))
            self.assertEqual(len(fixture), 600)
            self.assertEqual(len({row["id"] for row in fixture}), 200)
            self.assertEqual({row["currency"] for row in fixture}, {"USD"})
            flags = run_code_ok(workflow, "Flag material changes", fixture, {})
            self.assertEqual(len(flags), 400)
            self.assertEqual({f["json"]["change_percent"] for f in flags}, {10, -25.45})
            self.assertEqual(sum(1 for f in flags if f["json"]["change_percent"] < 0), 200)
            self.assertEqual(sum(1 for f in flags if f["json"]["change_percent"] > 0), 200)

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
        self.assertEqual(grid["A1"], "section")
        self.assertEqual(grid["C2"], "600")
        self.assertEqual(grid["C3"], "65.00")
        self.assertEqual(grid["C4"], "0")
        self.assertEqual(grid["C5"], "0")
        self.assertEqual(grid["C6"], "=C2*C4/60")
        self.assertEqual(grid["C7"], "=C6*C3-C5")
        self.assertEqual(set(re.findall(r"\b[A-Z]+\d+\b", grid["C7"])), {"C6", "C3", "C5"})
        self.assertEqual(set(re.findall(r"\b[A-Z]+\d+\b", grid["C6"])), {"C2", "C4"})

        default_overrides = {"C2": "600", "C3": "65", "C4": "0", "C5": "0"}
        self.assertEqual(eval_cell(grid, "C6", default_overrides), 0.0)
        self.assertEqual(eval_cell(grid, "C7", default_overrides), 0.0)

        playbook_overrides = {"C2": "600", "C3": "65", "C4": "1", "C5": "50"}
        self.assertAlmostEqual(eval_cell(grid, "C6", playbook_overrides), 10.0)
        self.assertAlmostEqual(eval_cell(grid, "C7", playbook_overrides), 600.0)
        self.assertIn("$600 net savings", (PRODUCT / "PLAYBOOK.md").read_text(encoding="utf-8"))


class StagedWorkflowStructureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = json.loads(STAGED_WORKFLOW.read_text(encoding="utf-8"))
        cls.raw = STAGED_WORKFLOW.read_text(encoding="utf-8")
        cls.settings = workflow_settings(cls.workflow)

    def test_nodes_connections_and_no_secrets_or_promotion(self):
        names = [n["name"] for n in self.workflow["nodes"] if n["type"] != "n8n-nodes-base.stickyNote"]
        self.assertEqual(names, [
            "Run example", "Change settings", "Parse and validate observations", "Flag material changes"
        ])
        ids = [n["id"] for n in self.workflow["nodes"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse(self.workflow["active"])
        self.assertEqual(self.workflow["settings"].get("executionOrder"), "v1")
        connections = self.workflow["connections"]
        self.assertEqual(connections["Run example"]["main"][0][0]["node"], "Change settings")
        self.assertEqual(connections["Change settings"]["main"][0][0]["node"], "Parse and validate observations")
        self.assertEqual(
            connections["Parse and validate observations"]["main"][0][0]["node"], "Flag material changes"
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
            r"\bre_[A-Za-z0-9]{24,}\b",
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
                n for n in self.workflow["nodes"] if n["name"] == "Change settings"
            )["parameters"]["assignments"]["assignments"]
        }
        self.assertEqual(assignments["minimumPercent"]["type"], "number")
        self.assertEqual(assignments["minimumPercent"]["value"], 10)
        self.assertEqual(assignments["maxAbsChangePercent"]["type"], "number")
        self.assertEqual(assignments["maxAbsChangePercent"]["value"], 0)
        self.assertEqual(assignments["minMetricValue"]["type"], "number")
        self.assertEqual(assignments["minMetricValue"]["value"], 0)
        self.assertEqual(assignments["changeFilter"]["type"], "string")
        self.assertEqual(assignments["changeFilter"]["value"], "any")
        self.assertEqual(assignments["technologyKeyword"]["type"], "string")
        self.assertEqual(assignments["technologyKeyword"]["value"], "")
        self.assertEqual(assignments["csvText"]["type"], "string")
        self.assertEqual(assignments["csvText"]["value"].strip(), SAMPLE_CSV.read_text(encoding="utf-8").strip())
        self.assertTrue(assignments["csvText"]["value"].startswith(
            "id,entity_name,metric_value,currency,captured_at"
        ))
        code_nodes = [n for n in self.workflow["nodes"] if n["type"] == "n8n-nodes-base.code"]
        self.assertEqual(len(code_nodes), 2)
        for node in code_nodes:
            self.assertEqual(node["typeVersion"], 2)
            self.assertEqual(node["parameters"]["mode"], "runOnceForAllItems")


class StagedWorkflowExecutionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = json.loads(STAGED_WORKFLOW.read_text(encoding="utf-8"))
        cls.settings = workflow_settings(cls.workflow)
        cls.expected_sample = json.loads(EXPECTED_CHANGES.read_text(encoding="utf-8"))

    def test_default_sample_matches_expected_output(self):
        flags = staged_flags(self.workflow, self.settings)
        self.assertEqual(flags, self.expected_sample)
        self.assertEqual([f["change_percent"] for f in flags], [10, -25.45, 200])
        self.assertEqual([f["direction"] for f in flags], ["up", "down", "up"])

    def test_full_pack_fixture_parity_with_exact_zip_workflow(self):
        csv_text = PACK_SAMPLE_CSV.read_text(encoding="utf-8")
        flags = staged_flags(self.workflow, self.settings, csv_text)
        self.assertEqual(len(flags), 400)
        with PACK_SAMPLE_CSV.open(newline="", encoding="utf-8") as handle:
            fixture = list(csv.DictReader(handle))
        pack_flags = run_code_ok(PACK_WORKFLOW, "Flag material changes", fixture, {})
        pack_set = {
            (
                f["json"]["id"],
                f["json"]["currency"],
                f["json"]["captured_at"],
                f["json"]["previous"],
                float(f["json"]["metric_value"]),
                f["json"]["change_percent"],
            )
            for f in pack_flags
        }
        staged_set = {
            (
                f["id"],
                f["currency"],
                f["captured_at"].replace(".000Z", "Z"),
                f["previous"],
                float(f["current"]),
                f["change_percent"],
            )
            for f in flags
        }
        self.assertEqual(staged_set, pack_set)

    def test_threshold_orders_series_and_handles_duplicates(self):
        csv_text = "\n".join([
            "id,entity_name,metric_value,currency,captured_at",
            "A,Alpha,120,USD,2026-12-03T00:00:00Z",
            "A,Alpha,100,USD,2026-12-01T00:00:00Z",
            "A,Alpha,100,USD,2026-12-01T00:00:00Z",
            "A,Alpha,105,EUR,2026-12-02T00:00:00Z",
            "B,Beta,50,USD,2026-12-01T00:00:00Z",
        ])
        flags = staged_flags(self.workflow, self.settings, csv_text)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["id"], "A")
        self.assertEqual(flags[0]["currency"], "USD")
        self.assertEqual(flags[0]["previous"], 100)
        self.assertEqual(flags[0]["current"], 120)
        self.assertEqual(flags[0]["change_percent"], 20)
        self.assertEqual(flags[0]["direction"], "up")
        self.assertEqual(flags[0]["captured_at"], "2026-12-03T00:00:00.000Z")

        stricter = dict(self.settings, minimumPercent=250)
        self.assertEqual(staged_flags(self.workflow, stricter, SAMPLE_CSV.read_text(encoding="utf-8")), [])
        looser = dict(self.settings, minimumPercent=150)
        looser_flags = staged_flags(self.workflow, looser, SAMPLE_CSV.read_text(encoding="utf-8"))
        self.assertEqual([f["change_percent"] for f in looser_flags], [200])

    def test_technology_keyword_direction_spike_and_floor_filters(self):
        sample_csv = SAMPLE_CSV.read_text(encoding="utf-8")
        shopify = staged_flags(self.workflow, dict(self.settings, technologyKeyword="shopify"), sample_csv)
        self.assertEqual([f["change_percent"] for f in shopify], [10, -25.45])
        self.assertEqual({f["id"] for f in shopify}, {"site-001"})
        self.assertEqual(
            staged_flags(self.workflow, dict(self.settings, technologyKeyword="ANALYTICS"), sample_csv), []
        )
        wordpress = staged_flags(self.workflow, dict(self.settings, technologyKeyword="wordpress"), sample_csv)
        self.assertEqual([f["change_percent"] for f in wordpress], [200])

        drops_only = staged_flags(self.workflow, dict(self.settings, changeFilter="decrease"), sample_csv)
        self.assertEqual([f["change_percent"] for f in drops_only], [-25.45])
        self.assertEqual(drops_only[0]["direction"], "down")
        rises_only = staged_flags(self.workflow, dict(self.settings, changeFilter="increase"), sample_csv)
        self.assertEqual([f["change_percent"] for f in rises_only], [10, 200])

        capped = staged_flags(self.workflow, dict(self.settings, maxAbsChangePercent=50), sample_csv)
        self.assertEqual([f["change_percent"] for f in capped], [10, -25.45])
        capped_low = staged_flags(self.workflow, dict(self.settings, maxAbsChangePercent=5), sample_csv)
        self.assertEqual(capped_low, [])

        floor = staged_flags(self.workflow, dict(self.settings, minMetricValue=100), sample_csv)
        self.assertEqual([(f["id"], f["current"], f["change_percent"]) for f in floor],
                         [("site-001", 110, 10), ("site-003", 300, 200)])
        higher_floor = staged_flags(self.workflow, dict(self.settings, minMetricValue=150), sample_csv)
        self.assertEqual([f["change_percent"] for f in higher_floor], [200])

        combined = staged_flags(
            self.workflow,
            dict(self.settings, technologyKeyword="shopify", changeFilter="decrease"),
            sample_csv,
        )
        self.assertEqual([f["change_percent"] for f in combined], [-25.45])

        fixture_csv = PACK_SAMPLE_CSV.read_text(encoding="utf-8")
        self.assertEqual(len(staged_flags(self.workflow, dict(self.settings, changeFilter="decrease"), fixture_csv)), 200)
        self.assertEqual(len(staged_flags(self.workflow, dict(self.settings, changeFilter="increase"), fixture_csv)), 200)
        self.assertEqual(len(staged_flags(self.workflow, dict(self.settings, maxAbsChangePercent=15), fixture_csv)), 200)

    def test_optional_entity_column_quotes_and_case_normalization(self):
        csv_text = "\n".join([
            "ID,Metric_Value,currency,captured_at",
            "DOM-9,100,usd,2026-12-01T09:00:00Z",
            "DOM-9,110,usd,2026-12-02T09:00:00Z",
        ])
        flags = staged_flags(self.workflow, self.settings, csv_text)
        self.assertEqual(len(flags), 1)
        self.assertEqual(flags[0]["entity_name"], "DOM-9")
        self.assertEqual(flags[0]["currency"], "USD")
        self.assertEqual(flags[0]["change_percent"], 10)

        quoted = "\n".join([
            "id,entity_name,metric_value,currency,captured_at",
            'site-8,"Example, Inc Shopify",100,USD,2026-12-01T09:00:00Z',
            'site-8,"Example, Inc Shopify",90,USD,2026-12-02T09:00:00Z',
        ])
        quoted_flags = staged_flags(
            self.workflow, dict(self.settings, technologyKeyword="shopify"), quoted
        )
        self.assertEqual(len(quoted_flags), 1)
        self.assertEqual(quoted_flags[0]["entity_name"], "Example, Inc Shopify")
        self.assertEqual(quoted_flags[0]["change_percent"], -10)

    def test_validation_errors_are_explicit(self):
        base = dict(self.settings)
        cases = [
            ("", "csvText is empty"),
            ("id,entity_name,metric_value,currency,captured_at\n", "needs a header row and at least one data row"),
            ("id,entity_name,metric_value,currency\nA,A,1,USD\n", "missing required column: captured_at"),
            (
                "id,entity_name,metric_value,currency,captured_at\nA,A,1,USD\n",
                "has 4 values; expected 5",
            ),
            (
                "id,entity_name,metric_value,currency,captured_at\n,A,1,USD,2026-12-01T00:00:00Z\n",
                "id is required",
            ),
            (
                "id,entity_name,metric_value,currency,captured_at\nA,A,1,US,2026-12-01T00:00:00Z\n",
                "currency must be a 3-letter code",
            ),
            (
                "id,entity_name,metric_value,currency,captured_at\nA,A,0,USD,2026-12-01T00:00:00Z\n",
                "metric_value must be a positive number",
            ),
            (
                "id,entity_name,metric_value,currency,captured_at\nA,A,abc,USD,2026-12-01T00:00:00Z\n",
                "metric_value must be a positive number",
            ),
            (
                "id,entity_name,metric_value,currency,captured_at\nA,A,1,USD,not-a-date\n",
                "captured_at must be an ISO 8601 timestamp",
            ),
            (
                'id,entity_name,metric_value,currency,captured_at\nA,"unclosed,1,USD,2026-12-01T00:00:00Z\n',
                "unclosed quote",
            ),
        ]
        for csv_text, message in cases:
            settings = dict(base, csvText=csv_text)
            failed = run_code_node(STAGED_WORKFLOW, "Parse and validate observations", [settings], settings)
            self.assertNotEqual(failed.returncode, 0, csv_text)
            self.assertIn(message, failed.stderr, csv_text)

        parsed = run_code_ok(
            STAGED_WORKFLOW,
            "Parse and validate observations",
            [base],
            base,
        )
        rows = [item["json"] for item in parsed]
        failed = run_code_node(STAGED_WORKFLOW, "Flag material changes", rows, dict(base, minimumPercent=-1))
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("minimumPercent must be a number of 0 or more", failed.stderr)

        failed = run_code_node(STAGED_WORKFLOW, "Flag material changes", rows, dict(base, maxAbsChangePercent=-5))
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("maxAbsChangePercent must be a number of 0 or more", failed.stderr)

        failed = run_code_node(STAGED_WORKFLOW, "Flag material changes", rows, dict(base, minMetricValue=-5))
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("minMetricValue must be a number of 0 or more", failed.stderr)

        failed = run_code_node(STAGED_WORKFLOW, "Flag material changes", rows, dict(base, changeFilter="sideways"))
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("changeFilter must be any, increase or decrease", failed.stderr)

        failed = run_code_node(STAGED_WORKFLOW, "Flag material changes", rows, dict(base, technologyKeyword=5))
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("technologyKeyword must be a string", failed.stderr)

        conflict = [
            {**rows[0]},
            {**rows[0], "metric_value": 99.0, "captured_at": rows[0]["captured_at"]},
        ]
        failed = run_code_node(STAGED_WORKFLOW, "Flag material changes", conflict, base)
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
        self.assertEqual(listing["submission"]["category"], "IT Ops")
        self.assertGreaterEqual(len(listing["submission"]["tags"]), 5)
        self.assertTrue(listing["compliance"]["originalWork"])
        self.assertTrue(listing["compliance"]["reviewedAndTested"])
        self.assertTrue(listing["compliance"]["noExternalPromotionInTemplate"])
        self.assertEqual(listing["tested"]["exactZip"]["sha256"], EXACT_ZIP_SHA)
        self.assertEqual(listing["tested"]["exactZip"]["bytes"], 7538)
        self.assertEqual(listing["tested"]["exactZip"]["workflowFixtureRows"], 600)
        self.assertEqual(listing["tested"]["exactZip"]["workflowFixtureFlags"], 400)
        self.assertEqual(listing["tested"]["exactZip"]["calculatorPlaybookExampleNetUsd"], 600.0)
        self.assertEqual(listing["tested"]["stagedWorkflow"]["sampleFlags"], 3)
        self.assertEqual(listing["tested"]["stagedWorkflow"]["fullFixtureFlags"], 400)
        self.assertEqual(listing["tested"]["stagedWorkflow"]["technologyKeywordShopifyFlags"], 2)
        self.assertEqual(listing["tested"]["stagedWorkflow"]["decreaseOnlyFlags"], 1)
        self.assertEqual(listing["tested"]["stagedWorkflow"]["maxAbsChangePercent50Flags"], 2)
        self.assertEqual(listing["tested"]["stagedWorkflow"]["minMetricValue100Flags"], 2)
        self.assertFalse(listing["tested"]["liveN8nImport"])

        self.assertIn("## Who it is for", description)
        self.assertIn("## How it works", description)
        self.assertIn("## Setup", description)
        self.assertIn("## Requirements and limits", description)
        self.assertIn("No credentials or external services are required", description)
        self.assertIn("minimumPercent", description)
        self.assertIn("maxAbsChangePercent", description)
        self.assertIn("minMetricValue", description)
        self.assertIn("changeFilter", description)
        self.assertIn("technologyKeyword", description)
        self.assertIn("+10%", description)
        self.assertIn("-25.45%", description)
        self.assertIn("+200%", description)
        self.assertIn("entity_name", description)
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
        self.assertIn("utm_source=n8n_template", sample_readme)

        lifecycle = status["lifecycle"]
        self.assertTrue(lifecycle["staged"]["status"])
        self.assertFalse(lifecycle["submitted"]["status"])
        self.assertFalse(lifecycle["verified_public"]["status"])
        self.assertIsNone(lifecycle["verified_public"]["publicBuyerUrl"])
        self.assertIsNone(lifecycle["submitted"]["destinationTemplateId"])
        for key in ("referral", "first_use", "paid"):
            self.assertEqual(status["outcomes"][key]["count"], 0)
        self.assertEqual(status["outcomes"]["referral"]["sourceParam"], "utm_source=n8n_template")
        rejected = {item["destination"]: item["reason"] for item in status["eligibility"]["rejectedDestinations"]}
        self.assertIn("Notion template gallery", rejected)
        self.assertIn("162 bytes", rejected["Notion template gallery"])
        self.assertIn("6 lines", rejected["Notion template gallery"])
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
        for competitor in (
            "https://n8n.io/workflows/7991-detect-e-commerce-platforms-and-technology-stacks-with-google-sheets/",
            "https://n8n.io/workflows/4784-track-technology-stacks-and-find-decision-makers-with-builtwith-to-google-sheets/",
            "https://n8n.io/workflows/4788-automated-weekly-tech-stack-reports-with-builtwith-gpt-4o-and-gmail/",
            "https://n8n.io/workflows/4785-export-and-organize-technology-stack-data-from-builtwith-to-google-sheets/",
            "https://n8n.io/workflows/23357-monitor-weekly-website-tech-stack-changes-with-apify-and-data-tables/",
            "https://n8n.io/workflows/20909-detect-website-tech-stacks-with-apify-and-qualify-sales-prospects-using-openai/",
        ):
            self.assertIn(competitor, research)
        self.assertIn("Flag material tech-stack metric changes in CSV snapshots", research)
        self.assertIn("technologyKeyword", research)
        self.assertIn("changeFilter", research)

        launch = (DOCS / "n8n-launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)

        eligibility = (DOCS / "n8n-marketplace-eligibility.md").read_text(encoding="utf-8")
        for needle in (
            "SHA-256",
            "7,538",
            "400",
            "$600",
            "creators.n8n.io/dashboard",
            "one template at a time",
            "3 approved",
            "verified creator",
            "paid templates",
            "commission",
            "Exclusivity",
            "Prohibited content",
            "Originality and AI disclosure",
            "Duplicate limits",
            "Indexed discovery",
            "Checkout-only links",
            "Notion template gallery",
            "162 bytes",
            "Submitted: false",
            "Verified public: false",
            "Referral:",
            "First use:",
            "Paid:",
            "Beat the leader",
            "https://n8n.io/legal/self-serve-terms/",
            "https://docs.n8n.io/contribute/create-templates/submission-guidelines",
            "https://docs.n8n.io/contribute/create-templates/sticky-note-guidelines",
        ):
            self.assertIn(needle, eligibility)


if __name__ == "__main__":
    unittest.main()
