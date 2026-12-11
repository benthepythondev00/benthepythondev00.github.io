"""Verifies the bilingual Casa.it API alternative tutorial page (SSR, TechArticle JSON-LD, GTM, links)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "casa-it-api-alternative-python-mcp.html"


class CasaItGuideTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PAGE.read_text(encoding="utf-8")

    def test_indexable_with_canonical_and_gtm_attribution(self):
        self.assertIn('<link rel="canonical" href="https://benthepythondev00.github.io/casa-it-api-alternative-python-mcp.html"', self.html)
        self.assertIn('content="index,follow', self.html)
        self.assertNotIn("noindex", self.html)
        self.assertEqual(self.html.count("GTM-PQG7BMFT"), 2)
        self.assertIn("gclid", self.html)
        self.assertIn("utm_campaign", self.html)

    def test_techarticle_json_ld_and_bilingual_content(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        parsed = [json.loads(b) for b in blocks]
        tech = [d for d in parsed if d.get("@type") == "TechArticle"]
        self.assertEqual(len(tech), 1)
        self.assertIn("Casa.it API Alternative", tech[0]["headline"])
        self.assertEqual(tech[0]["inLanguage"], ["en", "it"])
        self.assertIn("Guida in Italiano", self.html)
        self.assertIn("annunci immobiliari", self.html)
        self.assertIn("€/m²", self.html)

    def test_mcp_python_and_internal_links(self):
        self.assertIn("https://mcp.apify.com/?tools=benthepythondev/casa-it-scraper", self.html)
        self.assertIn("apify_client", self.html)
        self.assertIn("https://apify.com/benthepythondev/casa-it-scraper", self.html)
        self.assertIn("https://listingrail.com/", self.html)
        self.assertIn("./casa-it-api-alternative-python-mcp.html", (ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertIn("https://benthepythondev00.github.io/casa-it-api-alternative-python-mcp.html", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
