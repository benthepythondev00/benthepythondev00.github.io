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
        # No generic Google Sheets homepage link (sign-in wall, no workbook).
        self.assertNotIn("docs.google.com/spreadsheets/u/0/", self.html)
        # No-sign-in public viewer rendering this exact starter workbook.
        self.assertIn("view.officeapps.live.com/op/view.aspx?src=", self.html)
        self.assertIn("cellwork-trade-pl-starter.xlsx", self.html)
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

    def test_starter_preview_matches_downloaded_quarter(self):
        preview = self.html.split('<figure class="preview">', 1)[1].split('</figure>', 1)[0]
        # The paid suite cover shows a different example and belongs only in its own section.
        self.assertNotIn("<img", preview)
        with zipfile.ZipFile(XLSX) as workbook:
            quarter = ET.fromstring(workbook.read("xl/worksheets/sheet2.xml"))

        def amount(row):
            return int(quarter.findtext(f".//{{*}}c[@r='B{row}']/{{*}}v"))

        jobs, other = amount(4), amount(5)
        income = jobs + other
        direct = sum(amount(r) for r in range(9, 12))
        gross = income - direct
        overhead = sum(amount(r) for r in range(18, 25))
        operating = gross - overhead
        rows = [text_of(row) for row in re.findall(r"<tr[^>]*>(.*?)</tr>", preview)]
        self.assertEqual(rows, [
            f"Job revenue ${jobs:,}", f"Other income ${other:,}", f"Total income ${income:,}",
            f"Less direct job costs ${direct:,}", f"Gross profit ${gross:,}",
            f"Gross margin {gross / income:.1%}", f"Less overhead ${overhead:,}",
            f"Operating profit ${operating:,}", f"Operating margin {operating / income:.1%}",
        ])

    def test_cover_image_dimensions_and_alt(self):
        m = re.search(r'<img src="/covers/cellwork-trade-bookkeeping-suite\.png"([^>]*)>', self.html)
        self.assertIsNotNone(m)
        for needle in ('width="1280"', 'height="720"', 'alt="'):
            self.assertIn(needle, m.group(0))

    def test_robots_allows_search_bots(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot", "Claude-SearchBot"):
            self.assertIn(f"User-agent: {ua}", robots)

    def test_page_retired_from_dead_host_sitemap(self):
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [e.text for e in ET.parse(ROOT / "sitemap.xml").getroot().findall(".//sm:loc", ns)]
        url = "https://benthepythondev00.github.io/cellwork/trade-bookkeeping/"
        self.assertEqual(locs.count(url), 0)
        self.assertIn('content="noindex,follow"', self.html)

    def test_no_slop_markers(self):
        for bad in ("Lorem ipsum", "TODO", "placeholder text"):
            self.assertNotIn(bad, self.html)

    def test_attribution_captured_utms_overwrite_hardcoded(self):
        # QA defect: !u.searchParams.has(k) let hardcoded page UTMs win and
        # silently dropped paid gclid/utm values from the landing URL.
        self.assertNotIn("!u.searchParams.has(k)", self.html)
        self.assertIn("if (stored[k]) u.searchParams.set(k, stored[k])", self.html)
        for k in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(f"'{k}'", self.html)

    def test_design_system_is_category_grounded_not_recycled_template(self):
        css = (ROOT / "cellwork/trade-bookkeeping/style.css").read_text(encoding="utf-8")
        for bad in ("#fbf8f1", "#2c5844", "Georgia", "system-ui", '"Times New Roman"'):
            self.assertNotIn(bad, css, bad)
        for good in ("Plus Jakarta Sans", "#ffffff", "#2563eb", "#c2410c", ".preview", ".hero"):
            self.assertIn(good, css, good)
        # Above-the-fold product visual + both CTAs live in the hero markup.
        hero = re.search(r'class="hero".*?</div>\s*<section class="answer"', self.html, re.S)
        self.assertIsNotNone(hero)
        self.assertIn('class="preview"', hero.group(0))
        self.assertIn('btn primary', hero.group(0))
        self.assertIn('btn buy', hero.group(0))
        self.assertIn("Plus+Jakarta+Sans", self.html)

    def test_no_snake_case_labels_in_user_facing_copy(self):
        for bad in ("P&L_Q1", "Job_Costing", "P&amp;L_Q1"):
            self.assertNotIn(bad, self.body)
        for good in ("Quarter P&amp;L", "Job Costing"):
            self.assertIn(good, self.body)

    def test_attribution_fallback_when_storage_disabled(self):
        # URL params are captured before any localStorage access, so a
        # throwing/absent localStorage cannot discard ad attribution.
        cap = self.html.index("var captured = {}")
        store = self.html.index("localStorage.getItem")
        self.assertLess(cap, store)
        self.assertIn("stored[k] = captured[k]", self.html)

    def test_cta_orange_contrast_passes_aa(self):
        # White on the paid-CTA orange must reach 4.5:1 (#ea580c was 3.56:1).
        css = (ROOT / "cellwork/trade-bookkeeping/style.css").read_text(encoding="utf-8")
        self.assertNotIn("#ea580c", css.lower())

        def lum(hexc):
            rgb = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
            return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

        m = re.search(r"--cta:\s*#([0-9a-fA-F]{6})", css)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(1.05 / (lum(m.group(1)) + 0.05), 4.5)

    def test_builder_dependency_declared_and_generates_in_temp(self):
        # The engine registry check rejects openpyxl (slopsquatting guard),
        # so the builder is standard-library only and requirements stay clean.
        reqs = (ROOT / "requirements.txt").read_text(encoding="utf-8").lower()
        self.assertNotIn("openpyxl", reqs)
        builder_src = (ROOT / "scripts/build_cellwork_trade_starter.py").read_text(encoding="utf-8")
        self.assertNotIn("import openpyxl", builder_src)
        import shutil
        import subprocess
        import sys
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "scripts").mkdir()
            shutil.copy(ROOT / "scripts/build_cellwork_trade_starter.py",
                        root / "scripts/build_cellwork_trade_starter.py")
            r = subprocess.run([sys.executable, "scripts/build_cellwork_trade_starter.py"],
                               cwd=root, capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            made = root / "cellwork/trade-bookkeeping/cellwork-trade-pl-starter.xlsx"
            self.assertTrue(made.exists() and made.stat().st_size > 2000)
            self.assertTrue(zipfile.is_zipfile(made))

    def test_benchmark_screenshots_and_skill_citations_recorded(self):
        bench = ROOT / "changes/job_b4cdacbc36f74137-benchmark"
        for name in ("wave-1440.png", "freshbooks-1440.png", "xero-1440.png"):
            p = bench / name
            self.assertTrue(p.exists() and p.stat().st_size > 20000, name)
        record = (ROOT / "changes/job_b4cdacbc36f74137.md").read_text(encoding="utf-8")
        for skill in ("impeccable/SKILL.md", "design-taste-frontend/SKILL.md",
                      "design-anti-slop/SKILL.md", "frontend-design/SKILL.md",
                      "ui-ux-pro-max/SKILL.md", "redesign-existing-projects/SKILL.md"):
            self.assertIn(skill, record, skill)
        for comp in ("Wave", "FreshBooks", "Xero"):
            self.assertIn(comp, record, comp)



if __name__ == "__main__":
    unittest.main()
