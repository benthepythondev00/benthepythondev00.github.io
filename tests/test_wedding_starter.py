"""Contract checks use stdlib so the Pages checkout needs no spreadsheet libraries."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ROUTE = "/spreadsheets/wedding-budget-spreadsheet/"
PAGE = ROOT / ROUTE.strip("/")
URL = "https://listingrail.com" + ROUTE
HTML = (PAGE / "index.html").read_text()
SUITE = json.loads((ROOT / "config/cellwork-wedding-suite.json").read_text())


class WeddingStarter(unittest.TestCase):
    def test_workbook_forecast_and_blank_or_waived_costs(self):
        with ZipFile(PAGE / "cellwork-wedding-budget.xlsx") as book:
            self.assertIsNone(book.testzip())
            self.assertFalse(any("vba" in name.lower() or "externalLinks" in name for name in book.namelist()))
            sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
            self.assertIn(SUITE["checkoutUrl"], book.read("xl/worksheets/_rels/sheet1.xml.rels").decode())
        cells = {c.get("r"): c for c in sheet.findall(".//{*}c")}
        values = {k: c.findtext("{*}v") for k, c in cells.items()}
        formulas = {k: c.findtext("{*}f") for k, c in cells.items()}
        self.assertEqual([values[c] for c in ("B3", "B4", "B5", "B9")], ["15000", "80", "85", "6800"])
        self.assertEqual(formulas["B9"], "B4*B5")
        self.assertEqual(values["C8"], "4400")
        for i in range(8, 17):
            if i != 8:
                self.assertIsNone(values[f"C{i}"])
            self.assertEqual(formulas[f"D{i}"], f"IF(ISNUMBER(C{i}),C{i},B{i})")
            self.assertEqual(formulas[f"E{i}"], f"D{i}-B{i}")
        for col, answer in zip("BCDE", [14800, 4400, 15000, 200]):
            self.assertEqual(formulas[col+"17"], f"SUM({col}8:{col}16)")
            self.assertEqual(sum(float(values[f"{col}{i}"] or 0) for i in range(8, 17)), answer)
            self.assertEqual(float(values[col+"17"]), answer)
        self.assertEqual(formulas["B18"], "B3-D17")
        self.assertEqual(values["B18"], "0")
        for guests, total in [(70, 14150), (80, 15000), (90, 15850)]:
            self.assertEqual(8200 + guests * float(values["B5"]), total)
            self.assertIn(f"${total:,}", HTML)

    def test_offer_matches_paid_suite_and_visible_terms(self):
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', HTML, re.S)[1])["@graph"]
        product, crumbs = graph
        self.assertEqual(product["@type"], "Product")
        self.assertEqual(product["name"], SUITE["shortName"])
        self.assertEqual(product["image"], SUITE["coverPublicUrl"])
        self.assertEqual(product["offers"]["price"], SUITE["priceUsd"])
        self.assertEqual(product["offers"]["url"], SUITE["checkoutUrl"])
        self.assertEqual(product["offers"]["priceCurrency"], SUITE["currency"].upper())
        self.assertNotIn("aggregateRating", HTML)
        self.assertEqual(crumbs["@type"], "BreadcrumbList")
        self.assertEqual(crumbs["itemListElement"][-1]["item"], URL)
        for term in (f"${SUITE['priceUsd']} once", f"{SUITE['tabs']} linked tabs",
                     f"{SUITE['printablePdfPages']}-page", f"{SUITE['guaranteeDays']}-day",
                     "$9.95 personal", "$97 professional", "ClickBank", "September 12, 2023"):
            self.assertIn(term, HTML)
        self.assertEqual(set(re.findall('data-buy href="([^?]+)', HTML)), {SUITE["checkoutUrl"]})

    def test_static_answer_and_discovery(self):
        self.assertIn(f'rel="canonical" href="{URL}"', HTML)
        self.assertTrue(40 <= len(re.search('<p class="lede">(.*?)</p>', HTML)[1].split()) <= 60)
        self.assertTrue(all(h.endswith("?") for h in re.findall(r"<h2[^>]*>(.*?)</h2>", HTML)))
        self.assertIn("GTM-PQG7BMFT", HTML)
        self.assertIn("download data-qa-skip", HTML)
        for path in ["books/llms.txt", "spreadsheets/sitemap.xml"]:
            self.assertIn(URL, (ROOT / path).read_text())
        for path in ["books", "cellwork/calculators/wedding-budget", "cellwork-debt-snowball"]:
            self.assertIn(ROUTE, (ROOT / path / "index.html").read_text())

    def test_listingrail_overlay_is_additive_and_self_contained(self):
        import tempfile
        from scripts.stage_wedding_starter import discovery, stage
        index = ('<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                 '<sitemap><loc>https://listingrail.com/other.xml</loc></sitemap></sitemapindex>')
        with self.assertRaises(ValueError):
            discovery("", "<urlset/>")
        with tempfile.TemporaryDirectory() as work:
            snapshot = Path(work)
            (snapshot / "llms.txt").write_text("# Existing\n")
            (snapshot / "sitemap.xml").write_text(index)
            out = snapshot / "overlay"
            stage(snapshot, out)
            llms, xml = (out / "llms.txt").read_text(), (out / "sitemap.xml").read_text()
            self.assertEqual(discovery(llms, xml), (llms, xml))
            self.assertIn("other.xml", xml)
            self.assertIn("spreadsheets/sitemap.xml", xml)
            self.assertIn("# Existing", llms)
            self.assertIn(URL, llms)
            page = out / ROUTE.strip("/")
            html = (page / "index.html").read_text()
            for item in re.findall(r'(?:href|src)="([^"]+)"', html):
                if not item.startswith(("https://", "#")):
                    self.assertTrue((page / item).is_file(), item)
            self.assertIn('href="https://benthepythondev00.github.io/books/"', html)
