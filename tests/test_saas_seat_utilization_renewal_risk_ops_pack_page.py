"""Tests for the SaaS Seat Utilization & Renewal Risk Ops Pack buyer-answer
page, sourced facts, discovery links and honesty limits."""
from __future__ import annotations

import html
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_saas_seat_utilization_renewal_risk_ops_pack_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
HUB_HTML = ROOT / "packs" / "index.html"
HUB_MD = ROOT / "packs" / "index.md"


class SaaSSeatUtilizationRenewalRiskOpsPackPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])
        self.assertEqual(B.discovery_issues(), [])

    def test_required_facts_sources_and_prompt(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            B.PROMPT,
            B.PRODUCT_NAME,
            B.CANONICAL,
            B.GUMROAD_URL,
            B.N8N_11469_URL,
            B.N8N_18937_URL,
            "The n8n 11469 template identifies accounts renewing in J-30 and "
            "enriches them with CRM, support and product usage data.",
            "The n8n 18937 template audits unused SaaS seats using Google Workspace, "
            "Slack, Zoom or a generic usage API and OpenAI, then cancels directly "
            "or after Slack approval.",
            "raw fetch returned only its title",
            "description was not readable",
            "separate from the Gumroad listing",
            "no reviews, ratings, sales counts, benchmark numbers or performance results",
            "HTTP 200 on both GET and HEAD",
            "Direct buyer answer",
            "Frequently asked questions",
            "Limits and honesty notes",
        ):
            self.assertIn(needle, plain, f"missing: {needle}")
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertIn(f'href="{html.escape(B.N8N_11469_URL, quote=True)}"', text)
        self.assertIn(f'href="{html.escape(B.N8N_18937_URL, quote=True)}"', text)
        self.assertIn("data-gumroad-checkout", text)
        self.assertIn(f'data-pack-slug="{B.PACK_SLUG}"', text)
        self.assertNotIn("data-pack-price", text)
        self.assertNotIn("$", text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn('"offers"', text)
        self.assertNotIn("benthepythondev00.github.io", text)

    def test_direct_answer_and_metadata_lengths(self):
        self.assertTrue(130 <= len(B.DIRECT_ANSWER.split()) <= 170)
        self.assertLessEqual(len(B.TITLE), 60)
        self.assertTrue(120 <= len(B.META_DESC) <= 160)
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(f"<title>{html.escape(B.TITLE)}</title>", text)
        self.assertIn(f'<meta name="description" content="{html.escape(B.META_DESC)}">', text)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', text)

    def test_gtm_attribution_layout_and_jsonld(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(B.GTM_ID, text)
        self.assertIn('href="../packs.css"', text)
        self.assertIn('src="../packs.js"', text)
        self.assertIn('name="robots" content="index,follow"', text)
        self.assertIn(f"<h1>{html.escape(B.PRODUCT_NAME)}</h1>", text)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        self.assertTrue(blocks)
        nodes = []
        for raw in blocks:
            obj = json.loads(raw)
            nodes.extend(obj.get("@graph", [obj]))
        types = {n.get("@type") for n in nodes}
        for expected in ("BreadcrumbList", "WebPage", "SoftwareApplication", "ItemList", "FAQPage"):
            self.assertIn(expected, types)
        self.assertNotIn("Product", types)
        self.assertNotIn("Offer", types)
        item_list = next(n for n in nodes if n.get("@type") == "ItemList")
        self.assertEqual(
            [item["url"] for item in item_list["itemListElement"]],
            [B.N8N_11469_URL, B.N8N_18937_URL],
        )
        web = next(n for n in nodes if n.get("@type") == "WebPage")
        self.assertEqual(web["about"], {"@id": B.SOFTWARE_ID})
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        self.assertEqual(software["name"], B.PRODUCT_NAME)
        self.assertEqual(software["downloadUrl"], B.GUMROAD_URL)
        self.assertEqual(software["keywords"], ", ".join(B.KEYWORDS))
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(
            [item["name"] for item in faq["mainEntity"]],
            [q for q, _ in B.FAQS],
        )

    def test_discovery_links_and_live_url_registration(self):
        llms = LLMS.read_text(encoding="utf-8")
        self.assertIn(B.CANONICAL, llms)
        self.assertIn(B.GUMROAD_URL, llms)
        for keyword in B.KEYWORDS:
            self.assertIn(keyword, llms)
        root = ET.fromstring(SITEMAP.read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = {el.text for el in root.findall("sm:url/sm:loc", ns)}
        self.assertIn(B.CANONICAL, locs)
        self.assertIn(B.CANONICAL, HUB_HTML.read_text(encoding="utf-8"))
        self.assertIn(B.CANONICAL, HUB_MD.read_text(encoding="utf-8"))
        self.assertIn(B.SLUG, D.PACK_SLUGS)
        self.assertIn(B.CANONICAL, D.LLMS_BLOCK)
        self.assertIn(B.GUMROAD_URL, D.LLMS_BLOCK)
        self.assertIn(B.CANONICAL, D.expected_live_urls())
        merged = D.merge_llms_txt("# Listingrail\n\n## Optional\n- [Other](https://listingrail.com/other/)\n")
        self.assertIn(B.CANONICAL, merged)
        self.assertIn(B.GUMROAD_URL, merged)
        self.assertIn("https://listingrail.com/sitemap-packs.xml", D.merge_sitemap_index(
            '<?xml version="1.0"?><sitemapindex></sitemapindex>'
        ))

    def test_no_em_or_en_dashes(self):
        for path in (PAGE, Path(B.__file__), Path(__file__)):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, str(path))
            self.assertNotIn("\u2013", text, str(path))
        for path in (LLMS, SITEMAP, HUB_HTML, HUB_MD, ROOT / "scripts" / "deploy_packs_to_listingrail.py"):
            added = [
                line
                for line in path.read_text(encoding="utf-8").splitlines()
                if B.CANONICAL in line or B.GUMROAD_URL in line
            ]
            self.assertTrue(added, str(path))
            for line in added:
                self.assertNotIn("\u2014", line, str(path))
                self.assertNotIn("\u2013", line, str(path))


if __name__ == "__main__":
    unittest.main()
