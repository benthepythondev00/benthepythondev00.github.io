"""Checks the public OSS marginop starter and committed outputs."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-shopify-plus-margin-sku-audit-kit"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/rshzfi"


class OssStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_starter_is_markdown_and_cli_only(self):
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])
        self.assertTrue((ASSET / "llms.txt").is_file())
        self.assertTrue((ASSET / "SKILL.md").is_file())
        self.assertTrue((ASSET / "LICENSE").is_file())
        self.assertTrue((ASSET / "pyproject.toml").is_file())

    def test_readme_skill_and_llms_link_the_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn(PRODUCT_URL, skill)
        self.assertIn(PRODUCT_URL, llms)
        self.assertIn("$79", readme)
        self.assertIn("$79", skill)
        self.assertIn("$79", llms)
        self.assertIn("utm_source=oss_starter", readme)
        self.assertTrue(skill.startswith("---\nname: shopify-plus-margin-sku-audit\n"))
        self.assertIn("## When to use", skill)
        self.assertIn("## Input schema", skill)
        self.assertIn("## Margin rules", skill)

    def test_copy_has_no_em_or_en_dashes(self):
        for name in ("README.md", "SKILL.md", "llms.txt"):
            text = (ASSET / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, name)
            self.assertNotIn("\u2013", text, name)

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
