"""Checks the public OSS takeoffops starter, its docs and its committed outputs."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-construction-takeoff-bid-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/noheb"
SOURCE_URL = "https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack"


class OssTakeoffStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_starter_is_cli_docs_only_without_landing_page_assets(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "LICENSE", "pyproject.toml"):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])
        self.assertFalse((ASSET / "og.png").exists())

    def test_docs_point_to_the_github_source_and_live_product(self):
        for rel in ("README.md", "SKILL.md", "llms.txt"):
            text = (ASSET / rel).read_text(encoding="utf-8")
            self.assertIn(SOURCE_URL, text, rel)
            self.assertNotIn("https://benthepythondev00.github.io/oss-construction-takeoff-bid-ops-pack/", text)

    def test_generated_python_artifacts_are_not_tracked(self):
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("build/", ignore)
        self.assertIn("*.egg-info/", ignore)
        tracked = subprocess.run(
            ["git", "ls-files", "oss-construction-takeoff-bid-ops-pack"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
        self.assertFalse([p for p in tracked if "/build/" in p or ".egg-info/" in p])
        self.assertFalse((ASSET / "build").exists())
        self.assertFalse(list(ASSET.glob("*.egg-info")))

    def test_readme_and_skill_link_the_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        scaffold = (ASSET / "templates" / "README.md").read_text(encoding="utf-8")
        for text in (readme, skill, llms, scaffold):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("utm_source=oss_starter", text)
        self.assertIn("$139", readme)
        self.assertIn("$139", skill)
        self.assertTrue(skill.startswith("---\nname: construction-takeoff-bid-ops\n"))
        self.assertIn("## When to use", skill)
        self.assertIn("## Input schema", skill)
        self.assertIn("## Rules", skill)
        self.assertIn("550-row", readme)
        self.assertIn("$2,316,025.00", readme)
        self.assertIn("$2,316,025.00", llms)

    def test_committed_sample_matches_templates(self):
        pipeline = json.loads((ASSET / "examples" / "sample-pipeline.json").read_text(encoding="utf-8"))
        self.assertEqual(pipeline["weighted_pipeline"], 2316025.0)
        self.assertEqual(pipeline["active_bids"], 16)
        self.assertEqual(pipeline["overdue_count"], 4)
        takeoff = json.loads((ASSET / "examples" / "sample-takeoff.json").read_text(encoding="utf-8"))
        self.assertEqual(takeoff["negative_margin_count"], 1)
        self.assertEqual(takeoff["margin_pct"], 12.96)
        deadlines = json.loads((ASSET / "examples" / "sample-deadlines.json").read_text(encoding="utf-8"))
        self.assertEqual(deadlines["count"], 16)
        rows = (ASSET / "templates" / "bid-log.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(rows), 21)
        self.assertTrue(rows[0].startswith("id,entity_name,metric_value,currency,captured_at"))
        self.assertFalse((ASSET / "templates" / "README.md").read_text(encoding="utf-8").startswith("---"))


if __name__ == "__main__":
    unittest.main()
