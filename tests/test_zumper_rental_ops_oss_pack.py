"""Checks for the Zumper Rental Ops Pack OSS funnel page and starter links."""

from __future__ import annotations

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "zumper-rental-ops-pack" / "index.html"
LLMS = ROOT / "zumper-rental-ops-pack" / "llms.txt"
OG = ROOT / "zumper-rental-ops-pack" / "og.png"
STARTER = "https://github.com/benthepythondev00/zumper-rental-ops-pack-starter"
GUMROAD = "https://benthepythondev.gumroad.com/l/qulzg"
LANDING = "https://benthepythondev00.github.io/zumper-rental-ops-pack/"
RAW = "https://raw.githubusercontent.com/benthepythondev00/zumper-rental-ops-pack-starter/main/"
POSTMAN = "https://www.postman.com/benthepythondev0/real-estate-wholesaler-deal-pipeline-starter/collection/90f4912e-e017-4822-a1ea-baa642337bcc"


class ZumperRentalOpsOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn("<title>Zumper Rental Ops CLI, Free Rental Listing Auditor</title>", self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("rental ops", desc.group(1))
        self.assertIn(f'<meta property="og:image" content="{LANDING}og.png">', self.html)
        self.assertIn('href="/favicon.ico"', self.html)
        self.assertIn(f'href="{LANDING}llms.txt"', self.html)
        self.assertIn("GTM-PQG7BMFT", self.html)

    def test_one_h1_and_question_headings_match_faq(self):
        h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", self.html, re.S)
        self.assertEqual(h1s, ["Zumper Rental Ops CLI"])
        summaries = [re.sub(r"<[^>]+>", "", s).strip() for s in re.findall(r"<summary>(.*?)</summary>", self.html, re.S)]
        block = re.search(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertIsNotNone(block)
        graph = json.loads(block.group(1))["@graph"]
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 4)
        for entry in faq["mainEntity"]:
            self.assertIn(entry["name"], summaries)

    def test_jsonld_graph_is_valid_and_matches_price(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        graph = data["@graph"]
        types = {node["@type"] for node in graph}
        self.assertEqual(types, {"BreadcrumbList", "SoftwareSourceCode", "SoftwareApplication", "FAQPage"})
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "99.00")
        self.assertEqual(app["offers"]["url"], GUMROAD)
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["codeRepository"], STARTER)
        self.assertEqual(source["programmingLanguage"], "Python")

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
        self.assertGreaterEqual(self.html.count('data-cta="'), 3)
        self.assertIn("$99", self.html)
        self.assertIn("60-day money-back guarantee", self.html)

    def test_calculator_and_attribution_script_present(self):
        for el_id in (
            "rent-calc",
            "calc-price",
            "calc-prev",
            "calc-concession",
            "calc-lease",
            "calc-sqft",
            "calc-median",
            "out-net",
            "out-concession",
            "out-change",
            "out-sqft",
            "out-verdict",
        ):
            self.assertIn(f'id="{el_id}"', self.html)
        self.assertIn('event:"pricing_view"', self.html)
        self.assertIn('event:"checkout_start"', self.html)
        self.assertIn('"gclid"', self.html)

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_free_and_paid_paths(self):
        self.assertIn("# Zumper Rental Ops Pack", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn(POSTMAN, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$99", self.llms)
        self.assertIn("14 fictional listings", self.llms)
        self.assertIn("zumper-rental-ops-pack_sample_600.csv", self.llms)

    def test_og_image_exists_and_is_1200x630_png(self):
        self.assertTrue(OG.is_file())
        raw = OG.read_bytes()
        self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (1200, 630))
        self.assertGreater(len(raw), 20000)


if __name__ == "__main__":
    unittest.main()
