"""Checks the public OSS outboundops starter, its docs page and its committed outputs."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-cold-outbound-deliverability-icp-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/pnyxfw"
DOCS_URL = "https://benthepythondev00.github.io/oss-cold-outbound-deliverability-icp-pack/"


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
        self.assertIn("Cold outbound deliverability and ICP fit from two CSVs", html)
        self.assertIn('"@type": "SoftwareSourceCode"', html)
        self.assertIn('"@type": "FAQPage"', html)
        self.assertIn(DOCS_URL, html)
        self.assertIn(PRODUCT_URL + "?utm_source=oss_starter", html)
        self.assertIn('<meta name="description"', html)
        self.assertIn('<meta property="og:image" content="' + DOCS_URL + 'og.png">', html)
        self.assertIn('<link rel="canonical" href="' + DOCS_URL + '">', html)
        self.assertTrue((ASSET / "og.png").is_file())
        self.assertTrue((ASSET / "llms.txt").is_file())
        self.assertTrue((ASSET / "SKILL.md").is_file())
        self.assertTrue((ASSET / "fonts" / "ibm-plex-sans-400.woff2").is_file())
        self.assertTrue((ASSET / "fonts" / "jetbrains-mono-400.woff2").is_file())
        self.assertEqual(list(ASSET.rglob("*.html")), [ASSET / "index.html"])

    def test_docs_page_has_attribution_dark_mode_and_no_clip_regressions(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn('data-cta="buy-gumroad"', html)
        self.assertIn("ie_attr", html)
        self.assertIn("prefers-color-scheme:dark", html)
        self.assertIn("@font-face", html)
        self.assertIn('product:"cold-outbound-deliverability-icp-pack", price:99', html)
        self.assertNotIn("min-width:620px", html)
        self.assertNotIn("term-head", html)
        self.assertNotIn("overflow-wrap:anywhere", html.split("@media (max-width:640px)")[-1])
        self.assertIn(".num{white-space:nowrap", html)
        self.assertIn(".table-wrap table.wide{min-width:660px}", html)
        self.assertIn(".table-wrap table.wide{min-width:640px}", html)
        self.assertNotIn("No analytics or tracking on this page", html)

    def test_docs_page_matches_verified_sample_outputs(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        plan = json.loads((ASSET / "examples" / "sample-plan.json").read_text(encoding="utf-8"))
        deliverability = json.loads((ASSET / "examples" / "sample-deliverability.json").read_text(encoding="utf-8"))
        icp = json.loads((ASSET / "examples" / "sample-icp.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["summary"]["clean_leads"], 17)
        self.assertEqual(plan["summary"]["total_leads"], 24)
        self.assertEqual(plan["summary"]["queued_leads"], 16)
        self.assertEqual(plan["summary"]["below_icp_floor"], 1)
        self.assertEqual(plan["summary"]["daily_capacity"], 70)
        self.assertEqual(deliverability["summary"]["domains"], 5)
        self.assertEqual(deliverability["summary"]["blocked_domains"], 2)
        self.assertEqual(icp["leads"][0]["icp_score"], 95)
        self.assertEqual(icp["leads"][0]["icp_tier"], "A")
        for expected in (
            "17 of 24",
            "95, tier A",
            "70 sends",
            "5 / 7 / 4 / 1",
            "16 queued day 1, 1 below floor",
            "17 clean, 7 suppressed",
            "24 leads, 5 domains OK",
        ):
            self.assertIn(expected, html)

    def test_generated_python_artifacts_are_not_tracked(self):
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("build/", ignore)
        self.assertIn("*.egg-info/", ignore)
        tracked = subprocess.run(
            ["git", "ls-files", "oss-cold-outbound-deliverability-icp-pack"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
        self.assertFalse([p for p in tracked if "/build/" in p or ".egg-info/" in p])
        self.assertFalse((ASSET / "build").exists())
        self.assertFalse(list(ASSET.glob("*.egg-info")))

    def test_json_ld_parses_and_matches_docs(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = {node["@type"] for node in data["@graph"]}
        self.assertEqual(types, {"SoftwareSourceCode", "FAQPage"})
        source = next(node for node in data["@graph"] if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["license"], "https://opensource.org/licenses/MIT")
        self.assertEqual(source["version"], "1.0.0")
        self.assertEqual(source["dateModified"], "2026-12-16")
        self.assertIn("oss-cold-outbound-deliverability-icp-pack", source["codeRepository"])
        faq = next(node for node in data["@graph"] if node["@type"] == "FAQPage")
        self.assertEqual(len(faq["mainEntity"]), 5)
        self.assertIn("Does outboundops send my lead or domain data anywhere?", html)

    def test_readme_and_skill_link_the_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn(PRODUCT_URL, skill)
        self.assertIn(PRODUCT_URL, llms)
        self.assertIn("$99", readme)
        self.assertIn("$99", skill)
        self.assertIn("$99", llms)
        self.assertIn("utm_source=oss_starter", readme)
        self.assertIn("utm_source=oss_starter", skill)
        self.assertIn("utm_source=oss_starter", llms)
        self.assertTrue(skill.startswith("---\nname: cold-outbound-deliverability-icp-ops\n"))
        self.assertIn("## When to use", skill)
        self.assertIn("## Input schema", skill)
        self.assertIn("## Scoring rules", skill)
        self.assertIn("## Quick start", readme)
        self.assertIn("## FAQ", readme)
        self.assertIn("650-row", readme)
        self.assertIn("3-node n8n workflow", readme)

    def test_committed_sample_outputs_match_cli(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "outboundops",
                "plan",
                "templates/leads.csv",
                "templates/domains.csv",
                "--config",
                "templates/icp-config.json",
                "--suppressions",
                "templates/suppressions.txt",
                "--as-of",
                "2026-12-16",
                "--format",
                "json",
            ],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), json.loads((ASSET / "examples" / "sample-plan.json").read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
