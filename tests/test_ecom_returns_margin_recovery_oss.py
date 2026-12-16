"""Checks the public returnops OSS starter, its docs page and its committed outputs."""

import json
import re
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

    def test_docs_page_is_noindex_and_has_required_discovery(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertEqual(html.count("<h1"), 1)
        self.assertIn("Returns and margin leak from two CSVs", html)
        self.assertIn('"@type": "SoftwareSourceCode"', html)
        self.assertIn('"@type": "FAQPage"', html)
        self.assertIn("https://benthepythondev00.github.io/oss-ecom-returns-margin-recovery-pack/", html)
        self.assertIn(PRODUCT_URL + "?utm_source=oss_starter", html)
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
        self.assertNotIn("min-width:620px", html)
        self.assertNotIn("term-head", html)
        self.assertNotIn("overflow-wrap:anywhere", html.split("@media (max-width:640px)")[-1])
        self.assertIn(".num{white-space:nowrap", html)
        self.assertIn(".table-wrap table.wide{min-width:660px}", html)
        self.assertIn(".table-wrap table.wide{min-width:640px}", html)
        self.assertNotIn("No analytics or tracking on this page", html)
        self.assertNotIn("\u2014", html)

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

    def test_json_ld_parses_and_matches_docs(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = {node["@type"] for node in data["@graph"]}
        self.assertEqual(types, {"SoftwareSourceCode", "FAQPage"})
        source = next(node for node in data["@graph"] if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["license"], "https://opensource.org/licenses/MIT")
        self.assertIn("oss-ecom-returns-margin-recovery-pack", source["codeRepository"])

    def test_readme_and_skill_link_the_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$69", text)
        self.assertIn("utm_source=oss_starter", readme)
        self.assertTrue(skill.startswith("---\nname: ecom-returns-margin-recovery\n"))
        for section in ("## When to use", "## Input schema", "## Formulas", "## Output", "## Boundaries"):
            self.assertIn(section, skill)

    def test_docs_and_docs_copy_have_no_stale_product_links(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "index.html"):
            text = (ASSET / name).read_text(encoding="utf-8")
            self.assertNotIn("/l/pclgsc", text)
            self.assertNotIn("saas-churn", text)
        self.assertTrue((ASSET / "examples" / "sample-analysis.json").is_file())
        self.assertTrue((ASSET / "examples" / "sample-skus.json").is_file())
        self.assertTrue((ASSET / "examples" / "sample-queue.json").is_file())
        self.assertTrue((ASSET / "examples" / "sample-report.md").is_file())

    def test_visual_benchmark_and_ui_skills_documented(self):
        note = (ROOT / "changes" / "job_e5637fee31c644c2.md").read_text(encoding="utf-8")
        for url in (
            "https://www.loopreturns.com/pricing/",
            "https://www.aftership.com/returns",
            "https://returngo.ai/pricing/",
        ):
            self.assertIn(url, note)
        for skill in (
            "/home/paseo/.claude/skills/impeccable/SKILL.md",
            "/home/paseo/.claude/skills/design-taste-frontend/SKILL.md",
            "/home/paseo/.claude/skills/design-anti-slop/SKILL.md",
            "/home/paseo/.claude/skills/frontend-design/SKILL.md",
            "/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md",
        ):
            self.assertIn(skill, note)
        bench_dir = ROOT / "changes" / "job_e5637fee31c644c2-benchmark"
        for name in (
            "loopreturns-1440.png",
            "loopreturns-390.png",
            "aftership-returns-1440.png",
            "aftership-returns-390.png",
            "returngo-1440.png",
            "returngo-390.png",
        ):
            path = bench_dir / name
            self.assertTrue(path.is_file(), f"missing benchmark screenshot {name}")
            raw = path.read_bytes()
            self.assertGreater(len(raw), 2000, f"benchmark screenshot {name} too small")
            self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"), f"{name} is not a valid PNG")

    def test_dedicated_e2e_spec_covers_all_crawler_viewports_and_controls(self):
        spec = (ROOT / "e2e" / "oss-ecom-returns-margin-recovery-pack.spec.ts").read_text(encoding="utf-8")
        for suffix in ("1440", "1024", "768", "430", "390", "375", "1440-dark", "390-dark"):
            self.assertIn(f"suffix: '{suffix}'", spec)
        self.assertIn("crawl ${route} interactive controls", spec)
        self.assertIn("SCREENSHOT_DIR", spec)


if __name__ == "__main__":
    unittest.main()
