"""Checks the public OSS sentimentops starter, its docs page and its committed outputs."""

import json
import re
import struct
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-stock-sentiment-intelligence-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/wacqv"
PAGE_URL = "https://benthepythondev00.github.io/oss-stock-sentiment-intelligence-ops-pack/"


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
        self.assertIn("Stock sentiment review from a CSV", html)
        self.assertIn(f'<link rel="canonical" href="{PAGE_URL}">', html)
        self.assertIn('"@type": "SoftwareSourceCode"', html)
        self.assertIn('"@type": "SoftwareApplication"', html)
        self.assertIn('"@type": "FAQPage"', html)
        self.assertIn(PAGE_URL, html)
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
        self.assertIn('data-cta="buy-gumroad-footer"', html)
        self.assertIn("ie_attr", html)
        self.assertIn("prefers-color-scheme:dark", html)
        self.assertIn("@font-face", html)
        self.assertIn("stock-sentiment-intelligence-ops-pack", html)
        self.assertNotIn("min-width:620px", html)
        self.assertNotIn("bearerish", html)
        self.assertNotIn("overflow-wrap:anywhere", html.split("@media (max-width:640px)")[-1])
        self.assertIn(".num{white-space:nowrap", html)
        self.assertIn(".table-wrap table.wide{min-width:660px}", html)
        self.assertIn(".table-wrap table.wide{min-width:640px}", html)
        self.assertNotIn("No analytics or tracking on this page", html)

    def test_generated_python_artifacts_are_not_tracked(self):
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("build/", ignore)
        self.assertIn("*.egg-info/", ignore)
        tracked = subprocess.run(
            ["git", "ls-files", "oss-stock-sentiment-intelligence-ops-pack"],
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
        graph = data["@graph"]
        types = [node["@type"] for node in graph]
        self.assertEqual(types, ["SoftwareSourceCode", "SoftwareApplication", "FAQPage"])
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["license"], "https://opensource.org/licenses/MIT")
        self.assertEqual(source["version"], "1.0.0")
        self.assertIn("oss-stock-sentiment-intelligence-ops-pack", source["codeRepository"])
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "59.00")
        self.assertEqual(app["offers"]["url"], PRODUCT_URL)
        self.assertEqual(app["downloadUrl"], PRODUCT_URL)
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertEqual(len(faq["mainEntity"]), 6)
        for question in faq["mainEntity"]:
            self.assertIn(f"<dt>{question['name']}</dt>", html)
            self.assertIn(question["acceptedAnswer"]["text"].split(".")[0], html)

    def test_readme_and_skill_link_the_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("utm_source=oss_starter", text)
        self.assertIn("$59", readme)
        self.assertIn("$59", skill)
        self.assertIn("$59", llms)
        self.assertTrue(skill.startswith("---\nname: stock-sentiment-intelligence-ops\n"))
        self.assertIn("## When to use", skill)
        self.assertIn("## Input schema", skill)
        self.assertIn("## Alert rules", skill)
        for value in ("+41.64", "+40.45", "+1.19", "167.50", "1,005"):
            self.assertIn(value, readme)
            self.assertIn(value, llms)

    def test_page_shows_verified_sample_truth(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        for value in ("+41.64", "+40.45", "+1.19", "AURG", "BRVQ", "CDRA", "HLIO", "KRVA", "MREX", "167.50"):
            self.assertIn(value, html)
        self.assertIn("$59", html)
        self.assertIn("Buy on Gumroad, $59", html)
        self.assertNotIn("$119", html)

    def test_no_em_or_en_dashes_in_asset_docs(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".html", ".py", ".json", ".csv", ".toml"):
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_og_image_is_1200x630_png(self):
        data = (ASSET / "og.png").read_bytes()
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertGreater(len(data), 20000)
        width, height = struct.unpack(">II", data[16:24])
        self.assertEqual((width, height), (1200, 630))

    def test_our_docs_page_is_retired_from_the_dead_index(self):
        result = subprocess.run(
            [sys.executable, "scripts/retire_stale_copies.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertNotIn("oss-stock-sentiment-intelligence-ops-pack", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
