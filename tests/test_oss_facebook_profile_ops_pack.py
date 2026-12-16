"""Checks for the Facebook Profile Ops Pack OSS funnel page and starter links."""

from __future__ import annotations

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "facebook-profile-ops-pack" / "index.html"
LLMS = ROOT / "facebook-profile-ops-pack" / "llms.txt"
OG = ROOT / "facebook-profile-ops-pack" / "og.png"
STARTER = "https://github.com/benthepythondev00/oss-facebook-profile-ops-pack"
GUMROAD = "https://benthepythondev.gumroad.com/l/kltowm"
LANDING = "https://benthepythondev00.github.io/facebook-profile-ops-pack/"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-facebook-profile-ops-pack/main/"


class FacebookProfileOpsOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn("<title>Facebook Profile Audit CLI, Free Profile Ops Scorer</title>", self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("Facebook", desc.group(1))
        self.assertIn(f'<meta property="og:image" content="{LANDING}og.png">', self.html)
        self.assertIn('href="/favicon.ico"', self.html)
        self.assertIn(f'href="{LANDING}llms.txt"', self.html)
        self.assertIn('<meta name="color-scheme" content="light dark">', self.html)

    def test_jsonld_graph_is_valid_and_matches_price_and_faq(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        graph = data["@graph"]
        types = {node["@type"] for node in graph}
        self.assertEqual(types, {"BreadcrumbList", "SoftwareSourceCode", "SoftwareApplication", "FAQPage"})
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "59.00")
        self.assertEqual(app["offers"]["url"], GUMROAD)
        self.assertEqual(app["offers"]["priceCurrency"], "USD")
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["codeRepository"], STARTER)
        self.assertEqual(source["programmingLanguage"], "Python")
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 4)
        visible = re.findall(r"<summary>(.*?)</summary>", self.html)
        self.assertEqual([q["name"] for q in faq["mainEntity"]], visible)

    def test_page_links_starter_developer_files_and_checkout(self):
        self.assertGreaterEqual(self.html.count(STARTER), 4)
        for name in (
            "openapi-3.1.json",
            "postman_collection.json",
            "SKILL.md",
            "context7.json",
            "apis.json",
        ):
            self.assertIn(RAW + name, self.html)
        self.assertGreaterEqual(self.html.count(GUMROAD), 4)
        self.assertGreaterEqual(self.html.count('data-cta="'), 3)
        self.assertIn("$59", self.html)
        self.assertIn("60-day money-back guarantee", self.html)
        self.assertIn("400-row sample dataset", self.html)

    def test_example_worklist_matches_the_cli_sample_report(self):
        for row in (
            "<code>FB-1001</code><br>Harborlight Coffee Co</td><td>100 / A, none",
            "<code>FB-1003</code><br>Tidewater Swim School</td><td>50 / D, missing_username, low_engagement, missing_contact, stale_profile, unverified_profile",
            "<code>FB-1007</code><br>Larkspur Pet Grooming</td><td>85 / B, missing_contact, invalid_email",
            "<code>FB-1012</code><br>Willow Creek Studio</td><td>75 / B, low_engagement, inactive_profile, unverified_profile",
        ):
            self.assertIn(row, self.html)
        self.assertIn("Rows read: 12", self.html)
        self.assertIn("Profiles accepted: 10", self.html)
        self.assertIn("Duplicates dropped: 2", self.html)
        self.assertIn("Average completeness: 75.0 / 100", self.html)
        self.assertIn("Average engagement rate: 3.16%", self.html)

    def test_calculator_and_attribution_script_present(self):
        for el_id in (
            "completeness-calc",
            "calc-url",
            "calc-username",
            "calc-category",
            "calc-posts",
            "calc-contact",
            "calc-verified",
            "calc-fans",
            "calc-interactions",
            "calc-days",
            "out-score",
            "out-grade",
            "out-engagement",
            "out-verdict",
        ):
            self.assertIn(f'id="{el_id}"', self.html)
        self.assertNotIn('id="calc-recent"', self.html)
        self.assertIn("dayVal <= 30", self.html)
        self.assertIn("missing_profile_url", self.html)
        self.assertIn("pricing_view", self.html)
        self.assertIn("checkout_start", self.html)
        self.assertIn("gclid", self.html)
        self.assertIn("GTM-PQG7BMFT", self.html)

    def test_design_avoids_slop_patterns_and_supports_dark_mode(self):
        for banned in (
            'class="eyebrow"',
            "step-num",
            "backdrop-filter",
            "position:sticky",
            "pack-box",
            "text-transform:uppercase",
            "{profile_id}",
        ):
            self.assertNotIn(banned, self.html)
        for present in (
            "@media (prefers-color-scheme: dark)",
            "--bg:#0C1118",
            '<pre class="code-block"><code>',
            "white-space:nowrap",
            ".table-scroll td:not(:first-child) code",
            '<meta name="color-scheme" content="light dark">',
        ):
            self.assertIn(present, self.html)
        code_block = self.html.split('<pre class="code-block"><code>', 1)[1].split("</code></pre>", 1)[0]
        self.assertEqual(code_block.count('class="prompt"'), 3)
        self.assertEqual(len([line for line in code_block.splitlines() if line.strip()]), 3)

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_free_and_paid_paths(self):
        self.assertIn("# Facebook Profile Ops Pack", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$59", self.llms)
        self.assertIn("12 fictional profiles", self.llms)
        self.assertIn("does not log in to Facebook", self.llms)

    def test_og_image_and_local_assets_exist(self):
        self.assertTrue(OG.is_file())
        raw = OG.read_bytes()
        self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (1200, 630))
        self.assertGreater(len(raw), 20000)
        for font in ("space-grotesk.woff2", "ibm-plex-sans.woff2", "jetbrains-mono.woff2"):
            self.assertTrue((ROOT / "facebook-profile-ops-pack" / "fonts" / font).is_file(), font)

    def test_design_review_and_competitor_screenshots_exist(self):
        review = ROOT / "docs" / "packs" / "facebook-profile-ops-pack" / "design-review.md"
        self.assertTrue(review.is_file())
        shots = sorted((review.parent / "competitor-screenshots").glob("*.png"))
        self.assertGreaterEqual(len(shots), 4)
        for shot in shots:
            self.assertGreater(shot.stat().st_size, 20000)


if __name__ == "__main__":
    unittest.main()
