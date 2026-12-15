"""Checks the public OSS churnops starter, its docs page and its committed outputs."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-saas-churn-renewal-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/pclgsc"


class OssStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_docs_page_is_noindex_and_has_required_discovery(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertEqual(html.count("<h1"), 1)
        self.assertIn("SaaS churn and renewal risk from a subscription CSV", html)
        self.assertIn('"@type": "SoftwareSourceCode"', html)
        self.assertIn('"@type": "FAQPage"', html)
        self.assertIn("https://benthepythondev00.github.io/oss-saas-churn-renewal-ops-pack/", html)
        self.assertIn(PRODUCT_URL + "?utm_source=oss_starter", html)
        self.assertTrue((ASSET / "og.png").is_file())
        self.assertTrue((ASSET / "llms.txt").is_file())
        self.assertTrue((ASSET / "SKILL.md").is_file())
        self.assertEqual(list(ASSET.rglob("*.html")), [ASSET / "index.html"])

    def test_json_ld_parses_and_matches_docs(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = {node["@type"] for node in data["@graph"]}
        self.assertEqual(types, {"SoftwareSourceCode", "FAQPage"})
        source = next(node for node in data["@graph"] if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["license"], "https://opensource.org/licenses/MIT")
        self.assertIn("oss-saas-churn-renewal-ops-pack", source["codeRepository"])

    def test_readme_and_skill_link_the_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn(PRODUCT_URL, skill)
        self.assertIn(PRODUCT_URL, llms)
        self.assertIn("$119", readme)
        self.assertIn("$119", skill)
        self.assertIn("utm_source=oss_starter", readme)
        self.assertTrue(skill.startswith("---\nname: saas-churn-renewal-ops\n"))
        self.assertIn("## When to use", skill)
        self.assertIn("## Input schema", skill)
        self.assertIn("## Risk rules", skill)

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
