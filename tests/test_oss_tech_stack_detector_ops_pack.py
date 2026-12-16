"""Checks for the Tech Stack Detector Ops Pack OSS funnel page and starter links."""

from __future__ import annotations

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "oss" / "tech-stack-detector-ops-pack" / "index.html"
LLMS = ROOT / "oss" / "tech-stack-detector-ops-pack" / "llms.txt"
OG = ROOT / "oss" / "tech-stack-detector-ops-pack" / "og.png"
SCAN = ROOT / "oss" / "tech-stack-detector-ops-pack" / "sample_scan.json"
REVIEW = ROOT / "oss" / "tech-stack-detector-ops-pack" / "sample_review.json"
ATTR = ROOT / "oss" / "tech-stack-detector-ops-pack" / "attrib.js"
SAMPLE_JS = ROOT / "oss" / "tech-stack-detector-ops-pack" / "review.js"
STARTER = "https://github.com/benthepythondev00/oss-tech-stack-detector-ops-pack"
GUMROAD = "https://benthepythondev.gumroad.com/l/ntqopa"
LANDING = "https://benthepythondev00.github.io/oss/tech-stack-detector-ops-pack/"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-tech-stack-detector-ops-pack/main/"


class TechStackDetectorOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")
        self.scan = json.loads(SCAN.read_text(encoding="utf-8"))
        self.review = json.loads(REVIEW.read_text(encoding="utf-8"))

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn("<title>Free Website Tech Stack Detector CLI | stack-ops</title>", self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("tech stack", desc.group(1))
        self.assertIn("Python", desc.group(1))
        self.assertIn(f'<meta property="og:image" content="{LANDING}og.png">', self.html)
        self.assertIn('href="/favicon.ico"', self.html)
        self.assertIn(f'href="{LANDING}llms.txt"', self.html)
        self.assertIn('<meta name="color-scheme" content="light dark">', self.html)

    def test_jsonld_graph_is_valid_and_matches_free_cli(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        graph = data["@graph"]
        types = {node["@type"] for node in graph}
        self.assertEqual(types, {"WebPage", "SoftwareSourceCode", "SoftwareApplication", "HowTo", "FAQPage"})
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "0")
        self.assertEqual(app["license"], "https://opensource.org/license/mit")
        self.assertEqual(app["codeRepository"], STARTER)
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["codeRepository"], STARTER)
        self.assertEqual(source["programmingLanguage"], "Python")
        howto = next(node for node in graph if node["@type"] == "HowTo")
        self.assertEqual(len(howto["step"]), 3)
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertEqual(len(faq["mainEntity"]), 7)
        page = next(node for node in graph if node["@type"] == "WebPage")
        self.assertEqual(page["url"], LANDING)

    def test_page_links_starter_developer_files_and_checkout(self):
        self.assertGreaterEqual(self.html.count(STARTER), 5)
        for name in (
            "openapi-3.1.json",
            "postman_collection.json",
            "SKILL.md",
            "context7.json",
            "apis.json",
            "README.md",
            "examples/sample_sites.json",
            "examples/pack_schema_sample.csv",
        ):
            self.assertIn(RAW + name, self.html)
        self.assertGreaterEqual(self.html.count(GUMROAD), 5)
        self.assertGreaterEqual(self.html.count('data-cta="'), 4)
        self.assertIn("$99", self.html)
        self.assertIn("60-day money-back guarantee", self.html)
        self.assertNotIn("/sites/{domain}", self.html)
        self.assertIn("GET /sites/:domain", self.html)

    def test_sample_data_matches_the_cli_documentation(self):
        report = self.scan["report"]
        self.assertEqual(report["tool"], "stack-ops")
        self.assertEqual(len(self.scan["detections"]), 61)
        self.assertEqual(report["sites_read"], 9)
        self.assertEqual(report["sites_scanned"], 8)
        self.assertEqual(report["detections_count"], 61)
        self.assertEqual(report["unique_technologies"], 53)
        self.assertEqual(report["warning_counts"], {"missing_url": 1})
        self.assertEqual(sum(report["category_counts"].values()), 61)
        review = self.review["review"]
        self.assertEqual(len(self.review["changes"]), 5)
        self.assertEqual(review["changes_count"], 5)
        self.assertEqual(review["added"], 2)
        self.assertEqual(review["removed"], 1)
        self.assertEqual(review["version_changed"], 2)
        self.assertEqual(review["unchanged"], 22)
        self.assertEqual(len(review["domains_changed"]), 3)
        for text in ("61", "53", "22", "5.98", "$455.00", "$504.00", "$5,949.00"):
            self.assertIn(text, self.html)

    def test_inspector_and_attribution_script_present(self):
        for el_id in ("sample-list", "sample-search", "inspector-detail", "sample-count"):
            self.assertIn(f'id="{el_id}"', self.html)
        self.assertIn("pricing_view", ATTR.read_text(encoding="utf-8"))
        self.assertIn("checkout_start", ATTR.read_text(encoding="utf-8"))
        self.assertIn("gclid", ATTR.read_text(encoding="utf-8"))
        self.assertIn("session_id", ATTR.read_text(encoding="utf-8"))
        self.assertIn("tech-stack-detector-ops-pack", ATTR.read_text(encoding="utf-8"))
        self.assertIn("sample_scan.json", SAMPLE_JS.read_text(encoding="utf-8"))
        self.assertIn("GTM-PQG7BMFT", self.html)
        self.assertIn("StackOpsAttrib", ATTR.read_text(encoding="utf-8"))

    def test_design_removes_slop_patterns_and_supports_dark_mode(self):
        for banned in (
            'class="eyebrow"',
            "01 / SCAN",
            "02 / REVIEW",
            "03 / SERVE",
            "step-num",
            "backdrop-filter",
            "position:sticky",
            "pack-box",
            "text-transform:uppercase",
            "linear-gradient",
        ):
            self.assertNotIn(banned, self.html)
        for present in (
            '@media (prefers-color-scheme: dark)',
            "--bg:#0b1016",
            "Space Grotesk",
            "IBM Plex Sans",
            "JetBrains Mono",
            '<pre class="code-block"><code>',
        ):
            self.assertIn(present, self.html)
        code_block = self.html.split('<pre class="code-block"><code>', 1)[1].split("</code></pre>", 1)[0]
        self.assertEqual(code_block.count("$</span>"), 3)
        self.assertEqual(len([line for line in code_block.splitlines() if line.strip()]), 3)
        for font in ("space-grotesk-var.woff2", "ibm-plex-sans-var.woff2", "jetbrains-mono-var.woff2"):
            self.assertIn(font, self.html)
            self.assertTrue((PAGE.parent / "fonts" / font).is_file())

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_free_and_paid_paths(self):
        self.assertIn("# Tech Stack Detector Ops Pack free starter (stack-ops)", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$99", self.llms)
        self.assertIn("60-day money-back guarantee", self.llms)
        self.assertIn("61 detections", self.llms)
        self.assertIn("73 signatures", self.llms)

    def test_og_image_exists_and_is_1200x630_png(self):
        self.assertTrue(OG.is_file())
        raw = OG.read_bytes()
        self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (1200, 630))
        self.assertGreater(len(raw), 20000)


if __name__ == "__main__":
    unittest.main()
