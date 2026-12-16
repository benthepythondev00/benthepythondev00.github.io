"""Checks the public OSS Snapchat Stories Ops Pack starter bundle under oss-snapchat-stories-ops-pack/."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-snapchat-stories-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/plwkgl"
STARTER = "https://github.com/benthepythondev00/snapchat-stories-ops-pack-starter"
POSTMAN = "https://www.postman.com/benthepythondev0/snapchat-stories-ops-pack-starter/overview"
RAW = "https://raw.githubusercontent.com/benthepythondev00/snapchat-stories-ops-pack-starter/main/"


class SnapchatStoriesOpsStarterTest(unittest.TestCase):
    def test_starter_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_bundle_contains_cli_docs_schemas_and_examples_without_web_ui(self):
        for rel in (
            "README.md",
            "SKILL.md",
            "skills/snapchat-stories-ops-pack/SKILL.md",
            "llms.txt",
            "LICENSE",
            ".gitignore",
            "context7.json",
            "apis.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "story_ops.py",
            "examples/story_metrics.csv",
            "tests/test_story_ops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/story-review.yml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])

    def test_docs_link_live_product_starter_and_public_postman_workspace(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "snapchat-stories-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$59", text)
            self.assertNotIn("benthepythondev00.github.io/snapchat-stories-ops-pack", text)
        self.assertIn(STARTER, readme)
        self.assertIn(STARTER, skill)
        self.assertIn(STARTER, llms)
        self.assertIn(POSTMAN, readme)
        self.assertIn(POSTMAN, skill)
        self.assertIn(POSTMAN, llms)
        self.assertIn("python3 story_ops.py review examples/story_metrics.csv", readme)
        self.assertIn("python3 story_ops.py serve examples/story_metrics.csv --port 8765", llms)
        self.assertTrue(skill.startswith("---\nname: snapchat-stories-ops-pack\n"))

    def test_schemas_and_manifests_parse_and_match_routes(self):
        openapi = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertEqual(
            set(openapi["paths"]),
            {"/health", "/schema", "/summary", "/series", "/changes", "/observations", "/observations/{id}"},
        )
        postman = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            postman["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw = json.dumps(postman)
        for route in ("/observations", "/observations/{{observationId}}", "/changes", "/series", "/summary", "/schema", "/health"):
            self.assertIn(route, raw)
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        self.assertEqual(api["humanURL"], PRODUCT_URL)
        prop_urls = {prop["url"] for prop in api["properties"]}
        self.assertIn(RAW + "openapi-3.1.json", prop_urls)
        self.assertIn(RAW + "postman_collection.json", prop_urls)
        self.assertIn(POSTMAN, prop_urls)
        self.assertNotIn("benthepythondev00.github.io/snapchat-stories-ops-pack", json.dumps(apis))
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("story_ops.py", " ".join(context7["rules"]))
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))

    def test_no_em_or_en_dashes_in_asset_prose_and_metadata(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_sample_csv_and_verified_cli_summary(self):
        sample = (ASSET / "examples" / "story_metrics.csv").read_text(encoding="utf-8")
        self.assertEqual(len(sample.strip().splitlines()), 13)
        self.assertTrue(sample.startswith("id,entity_name,metric_value,currency,captured_at,story_status\n"))
        result = subprocess.run(
            [sys.executable, str(ASSET / "story_ops.py"), "review", str(ASSET / "examples" / "story_metrics.csv")],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for line in (
            "- Observations: 12",
            "- Series: 5",
            "- Changes reviewed: 7",
            "- Material changes (abs >= 10%): 5",
            "- Largest increase: story-001 USD +10.00%",
            "- Largest decrease: story-001 USD -25.45%",
        ):
            self.assertIn(line, result.stdout)

    def test_retired_host_guard_passes(self):
        result = subprocess.run(
            [sys.executable, "scripts/retire_stale_copies.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
