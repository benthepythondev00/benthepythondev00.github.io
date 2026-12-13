"""Cellwork debt snowball starter page + workbook.

The worked example on the page (and pre-filled in the sheet) is the same one
as the free calculator: Card A $2,400 at 22% min $60, Card B $5,200 at 18%
min $120, Auto $8,500 at 6.5% min $260, plus $250 extra. Hand-checked answer:
debt free in month 27 after $2,127 interest; debts clear in months 9, 21, 27.
The sheet-grid mirror below recomputes that from the sheet's own recurrence
(row order = smallest first, pool = extra + cleared minimums, APR entered as
a percent number and divided by 100 and 12), so page, sheet and calculator
cannot silently drift apart.
"""
import json
import re
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts import build_cellwork_debt_starter as builder
from scripts.update_gumroad_listing import DEBT_CENTS, DEBT_DESCRIPTION, GUARANTEE

ROOT = Path(__file__).resolve().parent.parent
PAGE_DIR = ROOT / "cellwork-debt-snowball"
HTML = (PAGE_DIR / "index.html").read_text(encoding="utf-8")
CSS = (PAGE_DIR / "style.css").read_text(encoding="utf-8")
XLSX = PAGE_DIR / "cellwork-debt-snowball-starter-5-creditor.xlsx"
GUMROAD = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"


def sheet_grid_schedule():
    bals = [2400.0, 5200.0, 8500.0, 0.0, 0.0]
    aprs = [22.0, 18.0, 6.5, 0.0, 0.0]
    mins = [60.0, 120.0, 260.0, 0.0, 0.0]
    extra = 250.0
    interest = 0.0
    cleared = {}
    for m in range(1, 121):
        pool = extra + sum(mins[i] for i in range(5) if bals[i] < 0.01)
        after = []
        for i in range(5):
            if bals[i] <= 0:
                after.append(0.0)
                continue
            ch = bals[i] * aprs[i] / 100 / 12
            interest += ch
            after.append(max(bals[i] + ch - min(mins[i], bals[i] + ch), 0.0))
        rem = pool
        bals = []
        for i in range(5):
            ex = min(rem, after[i])
            rem -= ex
            bals.append(max(after[i] - ex, 0.0))
        for i in range(3):
            if bals[i] == 0.0 and i not in cleared:
                cleared[i] = m
        if all(b == 0.0 for b in bals):
            return m, interest, cleared
    raise AssertionError("schedule did not finish in 120 months")


class TestStarterWorkbook(unittest.TestCase):
    def test_workbook_exists_and_opens(self):
        self.assertTrue(XLSX.is_file())
        with zipfile.ZipFile(XLSX) as z:
            self.assertIsNone(z.testzip())
            names = z.namelist()
            for sheet in ("xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml", "xl/worksheets/sheet3.xml"):
                self.assertIn(sheet, names)
            wb = z.read("xl/workbook.xml").decode()
            self.assertIn("Snowball_Starter", wb)
            self.assertIn("Schedule", wb)
            starter = z.read("xl/worksheets/sheet2.xml").decode()
            schedule = z.read("xl/worksheets/sheet3.xml").decode()
        # Example inputs pre-filled, APR as percent numbers, extra payment cell.
        for value in ('<v>2400</v>', '<v>5200</v>', '<v>8500</v>'):
            self.assertIn(value, starter)
        self.assertIn("Snowball_Starter!$B$11", schedule.replace("&amp;", "&"))
        # Formulas divide APR percent by 100 and 12 (no 100x error).
        self.assertIn("/100/12", schedule)

    def test_pool_pairs_each_previous_balance_with_its_own_minimum(self):
        # Inspect the download itself. A mirrored schedule cannot catch Excel
        # returning #VALUE! for a horizontal row times a vertical column.
        with zipfile.ZipFile(XLSX) as z:
            xml = z.read("xl/worksheets/sheet3.xml").decode()
        self.assertEqual(xml, builder.schedule_sheet())
        sheet = ET.fromstring(xml)
        pools = {c.attrib["r"]: c.findtext("{*}f") for c in sheet.iterfind(".//{*}c")
                 if c.attrib["r"].startswith("G")}
        for row in range(4, 124):
            with self.subTest(row=row):
                expected = ["Snowball_Starter!$B$11"]
                for balance, minimum in zip("BCDEF", range(5, 10)):
                    expected.append(f"IF({balance}{row-1}<0.01,Snowball_Starter!$E${minimum},0)")
                self.assertEqual(pools[f"G{row}"], "+".join(expected))

    def test_default_style_resolves_for_spreadsheet_importers(self):
        with zipfile.ZipFile(XLSX) as z:
            styles = ET.fromstring(z.read("xl/styles.xml"))
        normal = styles.find("{*}cellStyles/{*}cellStyle[@name='Normal']")
        self.assertIsNotNone(normal)
        self.assertLess(int(normal.attrib["xfId"]), len(styles.find("{*}cellStyleXfs")))

    def test_formulas_have_no_leading_equals_and_rows_are_column_sorted(self):
        # ECMA-376 SS18.3.1.40: <f> content never starts with '='. Excel
        # repairs (and strips) a workbook that breaks this, and also rows
        # whose cells are not emitted strictly in column order A..H.
        with zipfile.ZipFile(XLSX) as z:
            for name in ("xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml", "xl/worksheets/sheet3.xml"):
                xml = z.read(name).decode()
                formulas = re.findall(r"<f>(.*?)</f>", xml)
                self.assertTrue(all(not f.startswith("=") for f in formulas), name)
                for row in re.findall(r"<row[^>]*>(.*?)</row>", xml):
                    idx = [sum((ord(c) - 64) * 26**k for k, c in enumerate(reversed(ref)))
                           for ref in re.findall(r' r="([A-Z]+)\d+"', row)]
                    self.assertEqual(idx, sorted(idx), f"{name}: {row[:120]}")
                    self.assertEqual(len(idx), len(set(idx)), name)
            schedule = z.read("xl/worksheets/sheet3.xml").decode()
        self.assertGreater(len(re.findall(r"<f>", schedule)), 800)

    def test_header_font_is_white_on_navy(self):
        # Style 3 is the header row: white bold text on the #23425E fill.
        # Black on that navy is ~1.98:1 and unreadable (QA truth check).
        with zipfile.ZipFile(XLSX) as z:
            styles = z.read("xl/styles.xml").decode()
        fonts = re.findall(r"<font>(.*?)</font>", styles)
        header_xf = re.search(r'<xf numFmtId="0" fontId="(\d+)" fillId="2"[^>]*/>', styles)
        self.assertIsNotNone(header_xf)
        font = fonts[int(header_xf.group(1))]
        self.assertIn('<color rgb="FFFFFFFF"/>', font)
        self.assertIn('<fgColor rgb="FF23425E"/>', styles)

        def lum(hexrgb):
            ch = [int(hexrgb[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            ch = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in ch]
            return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]

        ratio = (lum("FFFFFF") + 0.05) / (lum("23425E") + 0.05)
        self.assertGreaterEqual(ratio, 4.5)

    def test_sheet_math_matches_page_example(self):
        months, interest, cleared = sheet_grid_schedule()
        self.assertEqual(months, 27)
        self.assertEqual(round(interest), 2127)
        self.assertEqual(cleared, {0: 9, 1: 21, 2: 27})


class TestPage(unittest.TestCase):
    def test_suite_terms_at_purchase_match_listing(self):
        band = HTML.split('<section class="buy-band"', 1)[1].split('</section>', 1)[0]
        for term in (GUARANTEE, "within 60 days of purchase", "no questions asked",
                     "Google Sheets", "Excel", "ZIP file", "after checkout", "English and German"):
            self.assertIn(term, DEBT_DESCRIPTION)
            self.assertIn(term, band)
        self.assertIn(f"${DEBT_CENTS // 100} once", band)
        self.assertIn("No subscription", band)
        self.assertIn("If it doesn’t work as described", band)

    def test_answer_first_and_prices(self):
        self.assertIn("$29 once", HTML)
        self.assertIn("$99 a year", HTML)
        self.assertIn("27", HTML)
        self.assertIn("$2,127", HTML)
        self.assertIn("Month 9", HTML)
        self.assertIn("Month 21", HTML)
        self.assertIn("Month 27", HTML)

    def test_ungated_download_and_gumroad_cta(self):
        self.assertIn('href="cellwork-debt-snowball-starter-5-creditor.xlsx" download', HTML)
        # Crawler harness cannot observe a download as navigation; it skips
        # data-qa-skip controls by design (the e2e spec clicks it instead).
        self.assertIn('download data-qa-skip', HTML)
        self.assertIn(GUMROAD, HTML)
        for a in re.findall(r'href="(https://benthepythondev\.gumroad\.com[^"]*)"', HTML):
            self.assertIn("utm_source=cellwork-debt-snowball", a.replace("&amp;", "&"))

    def test_attribution_capture(self):
        self.assertIn("GTM-PQG7BMFT", HTML)
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(key, HTML)

    def test_json_ld_product_and_faq(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', HTML, re.S)
        self.assertTrue(blocks)
        graph = json.loads(blocks[0])["@graph"]
        types = [n["@type"] for n in graph]
        self.assertIn("Product", types)
        self.assertIn("FAQPage", types)
        product = next(n for n in graph if n["@type"] == "Product")
        self.assertEqual(product["offers"]["price"], "29.00")
        self.assertEqual(product["offers"]["priceCurrency"], "USD")
        # No invented ratings.
        self.assertNotIn("aggregateRating", HTML)

    def test_wordmark_does_not_spill(self):
        # line-height: 1 on the inline wordmark made the text range taller
        # than the anchor box at every viewport (crawl text-spill check).
        m = re.search(r"\.wordmark\s*\{([^}]*)\}", CSS)
        self.assertIsNotNone(m)
        self.assertIn("display: inline-block", m.group(1))
        self.assertIn("/1.2", m.group(1))

    def test_visually_hidden_is_defined(self):
        m = re.search(r"\.visually-hidden\s*\{([^}]*)\}", CSS)
        self.assertIsNotNone(m, "Topic must stay screen-reader-only, not visible")
        for decl in ("position: absolute", "width: 1px", "height: 1px", "overflow: hidden", "clip:"):
            self.assertIn(decl, m.group(1))

    def test_h1_wraps_to_at_most_two_lines_on_mobile(self):
        # max-width: 16ch wrapped the h1 to 3 lines at 390px.
        m = re.search(r"(?<![\w.-])h1\s*\{([^}]*)\}", CSS)
        self.assertIsNotNone(m)
        ch = int(re.search(r"max-width:\s*(\d+)ch", m.group(1)).group(1))
        self.assertGreaterEqual(ch, 20)

    def test_data_table_has_scroll_wrapper(self):
        # Without a wrapper the example table overflowed 375px pages by 11px.
        self.assertIn('<div class="data-scroll">', HTML)
        self.assertRegex(HTML, r'data-scroll">\s*<table class="data">')
        self.assertIn(".data-scroll { overflow-x: auto; }", CSS)

    def test_primary_cta_comes_before_download_copy(self):
        # The download button must land in the first 390x844 viewport: it
        # sits directly under the download heading, before the copy that
        # used to push it ~90px below the fold.
        heading = HTML.index('id="starter-heading"')
        cta = HTML.index("Download the starter sheet (.xlsx)")
        copy = HTML.index("The workbook comes pre-filled")
        self.assertLess(heading, cta)
        self.assertLess(cta, copy)
        # Mobile hero spacing is tightened in the 560px media query.
        mobile = CSS[CSS.index("@media (max-width: 560px)"):]
        self.assertIn("main.wrap { padding-top: 22px; }", mobile)

    def test_svg_card_b_label_clears_the_polyline(self):
        label = re.search(r'<text x="(\d+)" y="(\d+)"[^>]*>Card B clears, month 21</text>', HTML)
        self.assertIsNotNone(label)
        x, y = int(label.group(1)), int(label.group(2))
        pts = [tuple(int(v) for v in p.split(","))
               for p in re.findall(r'<polyline[^>]*points="([^"]+)"', HTML)[0].split()]
        # Line's y at the label's left edge (linear interpolation).
        (x1, y1), (x2, y2) = next((p, q) for p, q in zip(pts, pts[1:]) if p[0] <= x <= q[0])
        line_y = y1 + (y2 - y1) * (x - x1) / (x2 - x1)
        self.assertLess(y, line_y - 8, "label baseline must sit clear above the line")

    def test_canonical_and_seo_meta(self):
        self.assertIn('<link rel="canonical" href="https://benthepythondev00.github.io/cellwork-debt-snowball/">', HTML)
        self.assertIn('name="description"', HTML)
        self.assertIn('og:image" content="https://benthepythondev00.github.io/covers/cellwork-debt-snowball-suite.png"', HTML)


if __name__ == "__main__":
    unittest.main()
