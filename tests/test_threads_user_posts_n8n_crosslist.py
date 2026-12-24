"""Truth checks for the staged n8n cross-list package for Threads User Posts Ops Pack."""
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
PRODUCT = ROOT / "products" / "threads-user-posts-ops-pack"
N8N = PRODUCT / "n8n"
DOCS = ROOT / "docs" / "threads-user-posts-ops-pack"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
V2_ZIP_PATH = PRODUCT / "files" / "V2-threads-user-posts-ops-pack.zip"
V1_ZIP_PATH = PRODUCT / "files" / "threads-user-posts-ops-pack.zip"
STAGED_WORKFLOW = N8N / "workflow.json"
SAMPLE_CSV = N8N / "sample" / "sample_post_snapshots.csv"
EXPECTED_CHANGES = N8N / "sample" / "expected_changes.json"
PACK_SAMPLE_CSV = PRODUCT / "threads-user-posts-ops-pack_sample_400.csv"
CALCULATOR = PRODUCT / "threads-user-posts-ops-pack_calculator.csv"
PACK_EXPECTED_OUTPUT = PRODUCT / "threads-user-posts-ops-pack_expected_output.json"
SOURCE_GUMROAD = "https://benthepythondev.gumroad.com/l/fcdxen"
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
V2_ZIP_SHA = "783d6dd831b103500d7ce19eefc5cba45a134273690d978b08bc06deade9ecb0"
V1_ZIP_SHA = "03af405dc4c77ef383e4da612a552e04288d0202ed4d1822150ab62bc209e3ac"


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
    node = next(n for n in workflow["nodes"] if n.get("name") == "Report settings")
    return {a["name"]: a["value"] for a in node["parameters"]["assignments"]["assignments"]}


def staged_changes(settings: dict, csv_text: str | None = None):
    current = dict(settings)
    if csv_text is not None:
        current["csvText"] = csv_text
    parsed = run_code_ok(STAGED_WORKFLOW, "Parse and validate post snapshots", [current], current)
    rows = [item["json"] for item in parsed]
    diffed = run_code_ok(STAGED_WORKFLOW, "Diff posts, suppress duplicates & redact authors", rows, current)
    return [item["json"] for item in diffed]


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
        self.assertTrue(V2_ZIP_PATH.is_file())
        self.assertTrue(V1_ZIP_PATH.is_file())
        raw_v2 = V2_ZIP_PATH.read_bytes()
        raw_v1 = V1_ZIP_PATH.read_bytes()
        self.assertEqual(len(raw_v2), 5195)
        self.assertEqual(hashlib.sha256(raw_v2).hexdigest(), V2_ZIP_SHA)
        self.assertEqual(len(raw_v1), 6053)
        self.assertEqual(hashlib.sha256(raw_v1).hexdigest(), V1_ZIP_SHA)
        expected_v2_files = {
            "PLAYBOOK.md",
            "NOTION_TEMPLATE.md",
            "threads-user-posts-ops-pack_calculator.csv",
            "threads-user-posts-ops-pack_sample_400.csv",
            "threads-user-posts-ops-pack_workflow_v2.json",
            "threads-user-posts-ops-pack_expected_output.json",
        }
        with zipfile.ZipFile(V2_ZIP_PATH) as archive:
            self.assertEqual(set(archive.namelist()), expected_v2_files)
            for name in expected_v2_files:
                self.assertEqual(archive.read(name), (PRODUCT / name).read_bytes(), name)
        self.assertEqual(PRODUCT.joinpath("NOTION_TEMPLATE.md").stat().st_size, 183)
        self.assertEqual(len(PRODUCT.joinpath("NOTION_TEMPLATE.md").read_text(encoding="utf-8").splitlines()), 6)

    def test_exact_v2_zip_workflow_runs_on_sample_and_400_row_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(V2_ZIP_PATH) as archive:
                archive.extractall(tmp)
            workflow = Path(tmp) / "threads-user-posts-ops-pack_workflow_v2.json"
            data = json.loads(workflow.read_text(encoding="utf-8"))
            self.assertEqual(
                [n["name"] for n in data["nodes"]],
                ["Run example", "Sample post snapshots", "Diff posts, suppress duplicates & redact authors"],
            )

            sample_rows = run_code_ok(workflow, "Sample post snapshots", [], {})
            self.assertEqual(len(sample_rows), 4)
            sample_out = [
                item["json"]
                for item in run_code_ok(
                    workflow,
                    "Diff posts, suppress duplicates & redact authors",
                    [r["json"] for r in sample_rows],
                    {},
                )
            ]
            expected_sample = json.loads(PACK_EXPECTED_OUTPUT.read_text(encoding="utf-8"))
            self.assertEqual(sample_out, expected_sample)

            with PACK_SAMPLE_CSV.open(newline="", encoding="utf-8") as handle:
                fixture = list(csv.DictReader(handle))
            self.assertEqual(len(fixture), 400)
            self.assertEqual(len({row["post_id"] for row in fixture}), 299)
            self.assertEqual(sorted({row["snapshot_date"] for row in fixture}), ["2026-12-18", "2026-12-19"])
            out_400 = [
                item["json"]
                for item in run_code_ok(
                    workflow,
                    "Diff posts, suppress duplicates & redact authors",
                    fixture,
                    {},
                )
            ]
            self.assertEqual(len(out_400), 299)
            self.assertEqual(sum(1 for x in out_400 if x["event_type"] == "new_post"), 199)
            self.assertEqual(sum(1 for x in out_400 if x["event_type"] == "edited_post"), 100)
            self.assertEqual(sum(x["duplicates_suppressed"] for x in out_400), 1)
            self.assertTrue(all(x["author_redacted"] is True and "author_handle" not in x for x in out_400))

            conflict = [
                {"post_id": "POST-1", "author_handle": "@a", "edit_timestamp": "2026-12-18T08:00:00Z", "text_version": "v1", "snapshot_date": "2026-12-18"},
                {"post_id": "POST-1", "author_handle": "@a", "edit_timestamp": "2026-12-18T09:00:00Z", "text_version": "v2", "snapshot_date": "2026-12-18"},
            ]
            failed = run_code_node(workflow, "Diff posts, suppress duplicates & redact authors", conflict, {})
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Conflicting post versions", failed.stderr)

    def test_calculator_raw_grid_formulas_resolve_correct_columns(self):
        rows, grid = raw_sheet_grid(CALCULATOR)
        self.assertEqual(len(rows), 7)
        self.assertTrue(all(len(row) == 4 for row in rows))
        self.assertEqual(grid["A1"], "section")
        self.assertEqual(grid["C2"], "400")
        self.assertEqual(grid["C3"], "65.00")
        self.assertEqual(grid["C4"], "0")
        self.assertEqual(grid["C5"], "0")
        self.assertEqual(grid["C6"], "=C2*C4/60")
        self.assertEqual(grid["C7"], "=C6*C3-C5")
        self.assertEqual(set(re.findall(r"\b[A-Z]+\d+\b", grid["C6"])), {"C2", "C4"})
        self.assertEqual(set(re.findall(r"\b[A-Z]+\d+\b", grid["C7"])), {"C6", "C3", "C5"})
        self.assertEqual(eval_cell(grid, "C6", {}), 0.0)
        self.assertEqual(eval_cell(grid, "C7", {}), 0.0)
        self.assertAlmostEqual(eval_cell(grid, "C6", {"C4": "1"}), 400 / 60, places=4)
        self.assertAlmostEqual(eval_cell(grid, "C7", {"C4": "1", "C5": "50"}), 383.3333, places=3)


class StagedN8nWorkflowTest(unittest.TestCase):
    def setUp(self):
        self.workflow = json.loads(STAGED_WORKFLOW.read_text(encoding="utf-8"))
        self.settings = workflow_settings(self.workflow)

    def test_structure_sticky_notes_and_no_credentials_or_promotion(self):
        self.assertFalse(self.workflow["active"])
        self.assertEqual(self.workflow["settings"]["executionOrder"], "v1")
        nodes = self.workflow["nodes"]
        ids = [n["id"] for n in nodes]
        names = [n["name"] for n in nodes]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(names), len(set(names)))
        for node in nodes:
            self.assertNotIn("credentials", node)
            self.assertTrue(node["type"].startswith("n8n-nodes-base."))

        sticky_notes = [n for n in nodes if n["type"] == "n8n-nodes-base.stickyNote"]
        self.assertEqual(len(sticky_notes), 3)
        overview = next(n for n in sticky_notes if n["name"] == "Setup overview")
        self.assertEqual(overview["parameters"].get("color"), 7)
        content = overview["parameters"]["content"]
        self.assertIn("### How it works", content)
        self.assertIn("### Setup", content)
        self.assertIn("### Customization", content)
        words = len(re.findall(r"\b\w+\b", content))
        self.assertGreaterEqual(words, 100)
        self.assertLessEqual(words, 300)

        section_notes = [n for n in sticky_notes if n["name"] != "Setup overview"]
        self.assertEqual(len(section_notes), 2)
        for sn in section_notes:
            swords = len(re.findall(r"\b\w+\b", sn["parameters"]["content"]))
            self.assertLessEqual(swords, 50)

        raw_workflow = STAGED_WORKFLOW.read_text(encoding="utf-8").lower()
        raw_desc = (N8N / "description.md").read_text(encoding="utf-8").lower()
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, raw_workflow)
            self.assertNotIn(domain, raw_desc)
        self.assertNotIn("http://", raw_workflow)
        self.assertNotIn("https://", raw_workflow)
        self.assertNotIn("http://", raw_desc)
        self.assertNotIn("https://", raw_desc)

    def test_default_sample_matches_expected_and_redacts_authors(self):
        self.assertEqual(self.settings["csvText"].strip(), SAMPLE_CSV.read_text(encoding="utf-8").strip())
        out = staged_changes(self.settings)
        expected = json.loads(EXPECTED_CHANGES.read_text(encoding="utf-8"))
        self.assertEqual(out, expected)
        self.assertTrue(all(item["author_redacted"] is True and "author_handle" not in item for item in out))
        self.assertNotIn("@alice_demo", json.dumps(out))
        self.assertNotIn("@bob_demo", json.dumps(out))
        self.assertNotIn("@dave_demo", json.dumps(out))

    def test_full_400_row_fixture_parity_with_exact_v2_zip(self):
        csv_text = PACK_SAMPLE_CSV.read_text(encoding="utf-8")
        staged_out = staged_changes(self.settings, csv_text=csv_text)
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(V2_ZIP_PATH) as archive:
                archive.extractall(tmp)
            v2_wf = Path(tmp) / "threads-user-posts-ops-pack_workflow_v2.json"
            with PACK_SAMPLE_CSV.open(newline="", encoding="utf-8") as handle:
                fixture = list(csv.DictReader(handle))
            v2_out = [
                item["json"]
                for item in run_code_ok(v2_wf, "Diff posts, suppress duplicates & redact authors", fixture, {})
            ]
        self.assertEqual(staged_out, v2_out)
        self.assertEqual(len(staged_out), 299)

    def test_filters_work_deterministically(self):
        new_only = staged_changes({**self.settings, "eventFilter": "new_post"})
        self.assertEqual([x["post_id"] for x in new_only], ["POST-102"])

        edited_only = staged_changes({**self.settings, "eventFilter": "edited_post"})
        self.assertEqual([x["post_id"] for x in edited_only], ["POST-101", "POST-104"])

        dup_only = staged_changes({**self.settings, "minDuplicatesSuppressed": 1})
        self.assertEqual([x["post_id"] for x in dup_only], ["POST-101"])

        prefix_only = staged_changes({**self.settings, "postIdPrefix": "post-104"})
        self.assertEqual([x["post_id"] for x in prefix_only], ["POST-104"])

        with_unchanged = staged_changes({**self.settings, "includeUnchanged": True})
        self.assertEqual([x["post_id"] for x in with_unchanged], ["POST-101", "POST-102", "POST-103", "POST-104"])
        self.assertEqual(with_unchanged[2]["event_type"], "unchanged_post")

    def test_validation_and_conflict_error_paths(self):
        bad_header = run_code_node(
            STAGED_WORKFLOW,
            "Parse and validate post snapshots",
            [{"csvText": "post_id,text_version\nPOST-1,v1"}],
            self.settings,
        )
        self.assertNotEqual(bad_header.returncode, 0)
        self.assertIn("missing required column", bad_header.stderr)

        bad_date = run_code_node(
            STAGED_WORKFLOW,
            "Parse and validate post snapshots",
            [{"csvText": "post_id,edit_timestamp,text_version,snapshot_date\nPOST-1,2026-12-18T08:00:00Z,v1,12/18/2026"}],
            self.settings,
        )
        self.assertNotEqual(bad_date.returncode, 0)
        self.assertIn("YYYY-MM-DD", bad_date.stderr)

        unclosed = run_code_node(
            STAGED_WORKFLOW,
            "Parse and validate post snapshots",
            [{"csvText": 'post_id,edit_timestamp,text_version,snapshot_date\n"POST-1,2026-12-18T08:00:00Z,v1,2026-12-18'}],
            self.settings,
        )
        self.assertNotEqual(unclosed.returncode, 0)
        self.assertIn("unclosed quote", unclosed.stderr)

        single_date_rows = [
            {"post_id": "POST-1", "edit_timestamp": "2026-12-18T08:00:00Z", "text_version": "v1", "snapshot_date": "2026-12-18"}
        ]
        single_date = run_code_node(
            STAGED_WORKFLOW,
            "Diff posts, suppress duplicates & redact authors",
            single_date_rows,
            self.settings,
        )
        self.assertNotEqual(single_date.returncode, 0)
        self.assertIn("Need at least two dated post snapshots", single_date.stderr)

        conflict_rows = [
            {"post_id": "POST-1", "edit_timestamp": "2026-12-18T08:00:00Z", "text_version": "v1", "snapshot_date": "2026-12-18"},
            {"post_id": "POST-1", "edit_timestamp": "2026-12-18T09:00:00Z", "text_version": "v2", "snapshot_date": "2026-12-18"},
        ]
        conflict = run_code_node(
            STAGED_WORKFLOW,
            "Diff posts, suppress duplicates & redact authors",
            conflict_rows,
            self.settings,
        )
        self.assertNotEqual(conflict.returncode, 0)
        self.assertIn("Conflicting post versions", conflict.stderr)


class MetadataAndDocsTest(unittest.TestCase):
    def test_status_listing_sample_readme_and_docs(self):
        status = json.loads((N8N / "status.json").read_text(encoding="utf-8"))
        listing = json.loads((N8N / "listing.json").read_text(encoding="utf-8"))
        self.assertTrue(status["lifecycle"]["staged"]["status"])
        self.assertFalse(status["lifecycle"]["submitted"]["status"])
        self.assertFalse(status["lifecycle"]["verified_public"]["status"])
        self.assertIsNone(status["lifecycle"]["verified_public"]["publicBuyerUrl"])
        self.assertEqual(status["outcomes"]["referral"]["count"], 0)
        self.assertEqual(status["outcomes"]["first_use"]["count"], 0)
        self.assertEqual(status["outcomes"]["paid"]["count"], 0)
        self.assertEqual(listing["submission"]["priceUsd"], 0)
        self.assertEqual(listing["product"]["priceUsd"], 59)
        self.assertTrue(listing["compliance"]["aiAssisted"])
        self.assertTrue(listing["compliance"]["noExternalPromotionInTemplate"])

        sample_readme = (N8N / "sample" / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"{SOURCE_GUMROAD}?utm_source=n8n_template", sample_readme)

        for doc_name in ("n8n-listing-research.md", "n8n-marketplace-eligibility.md", "n8n-launch-plan.md"):
            path = DOCS / doc_name
            self.assertTrue(path.is_file(), doc_name)
            self.assertGreater(path.stat().st_size, 500, doc_name)


if __name__ == "__main__":
    unittest.main()
