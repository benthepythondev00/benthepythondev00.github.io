"""Checks the Threads User Posts Ops Pack OSS funnel page, llms.txt and starter links."""

from __future__ import annotations

import json
import re
import struct
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-threads-user-posts-ops-pack"
PAGE = ASSET / "index.html"
LLMS = ASSET / "llms.txt"
OG = ASSET / "og.png"
STARTER = "https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter"
GUMROAD = "https://benthepythondev.gumroad.com/l/fcdxen"
LANDING = "https://benthepythondev00.github.io/oss-threads-user-posts-ops-pack/"
RAW = "https://raw.githubusercontent.com/benthepythondev00/threads-user-posts-ops-pack-starter/main/"
POSTMAN = "https://www.postman.com/benthepythondev0/threads-user-posts-ops-pack-starter/overview"


class ThreadsUserPostsOpsOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn("<title>threads-ops: Threads user posts CSV CLI (free, MIT)</title>", self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("Threads", desc.group(1))
        self.assertIn("engagement", desc.group(1))
        self.assertIn(f'<meta property="og:image" content="{LANDING}og.png">', self.html)
        self.assertIn('href="/favicon.ico"', self.html)
        self.assertIn(f'href="{LANDING}llms.txt"', self.html)
        self.assertIn("GTM-PQG7BMFT", self.html)

    def test_one_h1_and_question_headings_match_faq(self):
        h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", self.html, re.S)
        self.assertEqual(h1s, ["Audit a Threads post export from a CSV"])
        terms = [re.sub(r"<[^>]+>", "", s).strip() for s in re.findall(r"<dt>(.*?)</dt>", self.html, re.S)]
        block = re.search(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertIsNotNone(block)
        graph = json.loads(block.group(1))["@graph"]
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertEqual(len(faq["mainEntity"]), 6)
        for entry in faq["mainEntity"]:
            self.assertIn(entry["name"], terms)
            first_sentence = entry["acceptedAnswer"]["text"].split(".")[0]
            self.assertTrue(first_sentence and first_sentence in self.html)

    def test_jsonld_graph_is_valid_and_matches_price(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        graph = data["@graph"]
        types = [node["@type"] for node in graph]
        self.assertEqual(types, ["SoftwareSourceCode", "SoftwareApplication", "FAQPage"])
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["license"], "https://opensource.org/licenses/MIT")
        self.assertEqual(source["version"], "1.0.0")
        self.assertEqual(source["codeRepository"], STARTER)
        self.assertEqual(source["programmingLanguage"], "Python")
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "59.00")
        self.assertEqual(app["offers"]["priceCurrency"], "USD")
        self.assertEqual(app["offers"]["url"], GUMROAD)
        self.assertEqual(app["downloadUrl"], GUMROAD)
        self.assertEqual(app["url"], LANDING)
        self.assertEqual(len(app["featureList"]), 5)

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
        self.assertIn(POSTMAN, self.html)
        self.assertGreaterEqual(self.html.count(GUMROAD), 4)
        self.assertGreaterEqual(self.html.count('data-cta="'), 2)
        self.assertIn("$59", self.html)
        self.assertIn("60-day money-back guarantee", self.html)

    def test_attribution_and_dark_mode_present(self):
        self.assertIn('event:"pricing_view"', self.html)
        self.assertIn('event:"checkout_start"', self.html)
        self.assertIn('"gclid"', self.html)
        self.assertIn("ie_attr", self.html)
        self.assertIn("prefers-color-scheme:dark", self.html)
        self.assertIn("@font-face", self.html)
        self.assertIn("threads-user-posts-ops-pack", self.html)
        self.assertNotIn("overflow-wrap:anywhere", self.html.split("@media (max-width:640px)")[-1])
        self.assertIn(".num{white-space:nowrap", self.html)
        self.assertIn(".table-wrap table.wide{min-width:640px}", self.html)
        self.assertTrue((ASSET / "fonts" / "ibm-plex-sans-400.woff2").is_file())
        self.assertTrue((ASSET / "fonts" / "jetbrains-mono-400.woff2").is_file())
        self.assertEqual(list(ASSET.rglob("*.html")), [PAGE])

    def test_page_shows_verified_sample_truth(self):
        for value in (
            "16",
            "7,951",
            "1.01%",
            "786,500",
            "496.94",
            "95.00",
            "TH-1004",
            "3,985",
            "TH-1012",
            "1,687",
            "TH-1016",
            "604.00",
            "threads-demo-1",
            "-25.45%",
            "+20.00%",
            "-12.00%",
            "+10.00%",
            "2.95 days",
            "$7,141.00",
            "10.00",
            "$650.00",
            "$600.00",
            "400-row",
            "3-node",
        ):
            self.assertIn(value, self.html)
        self.assertNotIn("$119", self.html)
        self.assertNotIn("NaN", self.html)
        self.assertNotIn("undefined", self.html)

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_free_and_paid_paths(self):
        self.assertIn("# Threads User Posts Ops Pack", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn(POSTMAN, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$59", self.llms)
        self.assertIn("16 fictional posts", self.llms)
        self.assertIn("7,951", self.llms)
        self.assertIn("400-row", self.llms)

    def test_og_image_exists_and_is_1200x630_png(self):
        self.assertTrue(OG.is_file())
        raw = OG.read_bytes()
        self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (1200, 630))
        self.assertGreater(len(raw), 20000)

    def test_our_docs_page_is_retired_from_the_dead_index(self):
        result = subprocess.run(
            [sys.executable, "scripts/retire_stale_copies.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertNotIn("oss-threads-user-posts-ops-pack", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
