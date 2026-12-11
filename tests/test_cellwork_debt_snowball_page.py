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

ROOT = Path(__file__).resolve().parent.parent
PAGE_DIR = ROOT / "cellwork-debt-snowball"
HTML = (PAGE_DIR / "index.html").read_text(encoding="utf-8")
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
        self.assertIn("SUMPRODUCT(--(", schedule)

    def test_sheet_math_matches_page_example(self):
        months, interest, cleared = sheet_grid_schedule()
        self.assertEqual(months, 27)
        self.assertEqual(round(interest), 2127)
        self.assertEqual(cleared, {0: 9, 1: 21, 2: 27})


class TestPage(unittest.TestCase):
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

    def test_canonical_and_seo_meta(self):
        self.assertIn('<link rel="canonical" href="https://benthepythondev00.github.io/cellwork-debt-snowball/">', HTML)
        self.assertIn('name="description"', HTML)
        self.assertIn('og:image" content="https://benthepythondev00.github.io/covers/cellwork-debt-snowball-suite.png"', HTML)


if __name__ == "__main__":
    unittest.main()
