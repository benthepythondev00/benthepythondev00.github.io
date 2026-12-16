"""Checks the public returnops OSS starter and its committed outputs."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-ecom-returns-margin-recovery-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/cphqkz"


class OssStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_starter_is_cli_and_markdown_only(self):
        for pattern in ("*.html", "*.css", "*.woff2", "*.png", "*.js"):
            self.assertEqual(list(ASSET.rglob(pattern)), [], f"unexpected UI asset matching {pattern}")
        for name in ("README.md", "SKILL.md", "llms.txt", "LICENSE", "pyproject.toml"):
            self.assertTrue((ASSET / name).is_file(), name)
        for name in ("sample-analysis.json", "sample-skus.json", "sample-queue.json", "sample-report.md"):
            self.assertTrue((ASSET / "examples" / name).is_file(), name)

    def test_generated_python_artifacts_are_not_tracked(self):
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("build/", ignore)
        self.assertIn("*.egg-info/", ignore)
        tracked = subprocess.run(
            ["git", "ls-files", "oss-ecom-returns-margin-recovery-pack"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
        self.assertFalse([p for p in tracked if "/build/" in p or ".egg-info/" in p])
        self.assertFalse((ASSET / "build").exists())
        self.assertFalse(list(ASSET.glob("*.egg-info")))

    def test_readme_skill_and_llms_link_the_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$69", text)
            self.assertNotIn("/l/pclgsc", text)
            self.assertNotIn("saas-churn", text)
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)
        self.assertIn("utm_source=oss_starter", readme)
        self.assertTrue(skill.startswith("---\nname: ecom-returns-margin-recovery\n"))
        for section in ("## When to use", "## Input schema", "## Formulas", "## Output", "## Boundaries"):
            self.assertIn(section, skill)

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
