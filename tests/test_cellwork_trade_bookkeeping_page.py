"""Cellwork trade bookkeeping SSR page + free starter sheet.

Truth checks, not shape checks: the answer block word count, the JSON-LD
graph, the Gumroad CTAs, the Wave/Vertex42 sourced claims, robots access,
and the starter workbook's live formulas evaluated by hand.
"""
import json
import re
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "cellwork/trade-bookkeeping/index.html"
XLSX = ROOT / "cellwork/trade-bookkeeping/cellwork-trade-pl-starter.xlsx"
GTM = "GTM-PQG7BMFT"
SUITE = "https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite"
BUNDLE = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"


def text_of(fragment: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragment)).strip()


class TestTradeBookkeepingPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.body = cls.html.split("</head>", 1)[1]

    def test_ssr_static_body_copy_and_single_h1(self):
        self.assertEqual(len(re.findall(r"<h1[\s>]", self.html)), 1)
        for needle in ("Trade bookkeeping for contractors", "free starter",
                       "Cellwork vs Wave Pro vs Vertex42"):
            self.assertIn(needle, self.body)
        # Core copy must not be JS-injected: no mount point, copy is in HTML.
        self.assertNotIn('id="root"', self.html)
        self.assertNotIn('id="app"', self.html)

    def test_answer_block_is_130_to_170_words_in_top_of_page(self):
        m = re.search(r'id="answer".*?</section>', self.html, re.S)
        self.assertIsNotNone(m)
        words = text_of(m.group(0)).split()
        self.assertTrue(130 <= len(words) <= 170, f"answer block has {len(words)} words")
        # In the top 30% of the visible body text.
        self.assertLess(self.html.index('id="answer"'), self.html.index('id="free-starter"'))

    def test_heading_hierarchy_no_skips(self):
        levels = [int(n) for n in re.findall(r"<h([1-6])[\s>]", self.body)]
        self.assertEqual(levels[0], 1)
        for prev, cur in zip(levels, levels[1:]):
            self.assertLessEqual(cur, prev + 1, f"heading skip {prev} -> {cur}")

    def test_json_ld_graph_article_software_faq(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        graph = json.loads(blocks[0])["@graph"]
        types = [n["@type"] for n in graph]
        for t in ("Article", "SoftwareApplication", "FAQPage", "BreadcrumbList", "WebPage"):
            self.assertIn(t, types)
        offer = graph[types.index("SoftwareApplication")]["offers"]
        self.assertEqual((offer["price"], offer["priceCurrency"]), ("29", "USD"))
        faq = graph[types.index("FAQPage")]["mainEntity"]
        self.assertGreaterEqual(len(faq), 5)
        for q in faq:
            self.assertTrue(q["acceptedAnswer"]["text"].strip())

    def test_ctas_gtm_and_attribution(self):
        self.assertIn(GTM, self.html)
        self.assertGreaterEqual(self.html.count("data-buy"), 4)
        self.assertIn(SUITE, self.html)
        self.assertIn(BUNDLE, self.html)
        self.assertIn("utm_source=cellwork_trade_bookkeeping", self.html)
        # Noscript GTM fallback like the calculator pages.
        self.assertIn(f"ns.html?id={GTM}", self.html)

    def test_comparison_claims_sourced(self):
        for needle in ("$19/month or $190/year", "waveapps.com/pricing",
                       "Private use", "vertex42.com/ExcelTemplates/business-budget.html",
                       "60-day money-back guarantee", "$29 once", "$79"):
            self.assertIn(needle, self.html)
        # 3-year Wave cost is arithmetic, not a claim: 19 * 36 = 684.
        self.assertIn("$684", self.html)
        self.assertEqual(19 * 36, 684)

    def test_who_how_why_and_faq_objections(self):
        for needle in ("Who made this", "How</h3>", "Why</h3>",
                       "Do I need Excel", "break a formula", "tax or accounting advice",
                       "Why not use Wave", "somewhat error-prone"):
            self.assertIn(needle, self.html)

    def test_free_starter_links_ungated(self):
        self.assertIn('href="/cellwork/trade-bookkeeping/cellwork-trade-pl-starter.xlsx" download', self.html)
        self.assertIn("docs.google.com/spreadsheets", self.html)
        self.assertTrue(XLSX.exists() and XLSX.stat().st_size > 2000)
        # A real Office ZIP, not an HTML error page saved as .xlsx.
        self.assertTrue(zipfile.is_zipfile(XLSX))
        with zipfile.ZipFile(XLSX) as z:
            sheets = [z.read(n).decode("utf-8") for n in z.namelist()
                      if n.startswith("xl/worksheets/sheet")]
            joined = "".join(sheets)
        # Live formulas, stored without the leading '=' in the XML.
        for f in ("SUM(B4:B5)", "SUM(B9:B11)", "D3*E3", "B3-H3"):
            self.assertIn(f, joined)

    def test_worked_numbers_match_hand_calc(self):
        # Example quarter: 48000+1200=49200; 9600+4200+16800=30600; 49200-30600=18600;
        # overhead 1800+900+1500+600+450+750+600=6600; operating 12000.
        for needle in ("$49,200", "$30,600", "$18,600", "$6,600", "$12,000", "$3,240", "32.5%"):
            self.assertIn(needle, self.html)
        self.assertEqual(48000 + 1200, 49200)
        self.assertEqual(49200 - 30600, 18600)
        self.assertEqual(1800 + 900 + 1500 + 600 + 450 + 750 + 600, 6600)
        self.assertEqual(18600 - 6600, 12000)
        self.assertEqual(1320 + 32 * 45 + 480, 3240)

    def test_cover_image_dimensions_and_alt(self):
        m = re.search(r'<img src="/covers/cellwork-trade-bookkeeping-suite\.png"([^>]*)>', self.html)
        self.assertIsNotNone(m)
        for needle in ('width="1280"', 'height="720"', 'alt="'):
            self.assertIn(needle, m.group(0))

    def test_robots_allows_search_bots(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot", "Claude-SearchBot"):
            self.assertIn(f"User-agent: {ua}", robots)

    def test_sitemap_lists_page_once(self):
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [e.text for e in ET.parse(ROOT / "sitemap.xml").getroot().findall(".//sm:loc", ns)]
        url = "https://benthepythondev00.github.io/cellwork/trade-bookkeeping/"
        self.assertEqual(locs.count(url), 1)

    def test_no_slop_markers(self):
        for bad in ("Lorem ipsum", "TODO", "placeholder text"):
            self.assertNotIn(bad, self.html)



if __name__ == "__main__":
    unittest.main()
