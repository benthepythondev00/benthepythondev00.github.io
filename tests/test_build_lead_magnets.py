"""Unit tests for the three $0+ lead magnet files: structure a real reader needs, and byte determinism."""

from __future__ import annotations

import os
import re
import sys
import unittest
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import build_lead_magnets as m  # noqa: E402

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class DebtWorkbookTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(m.DEBT_SHEET.is_file(), f"missing {m.DEBT_SHEET}")
        self.zip = zipfile.ZipFile(m.DEBT_SHEET)

    def test_every_part_is_well_formed_xml_and_relationships_resolve(self):
        for name in self.zip.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                ET.fromstring(self.zip.read(name))  # raises on malformed XML, which is the usual xlsx corruption
        rels = ET.fromstring(self.zip.read("xl/_rels/workbook.xml.rels"))
        for rel in rels:
            target = rel.get("Target")
            self.assertIn(f"xl/{target}", self.zip.namelist(), f"relationship target {target} is missing")

    def test_content_types_cover_every_part(self):
        types = ET.fromstring(self.zip.read("[Content_Types].xml"))
        overrides = {node.get("PartName") for node in types if node.get("PartName")}
        for name in self.zip.namelist():
            if name.startswith("xl/worksheets/") and name.endswith(".xml"):
                self.assertIn(f"/{name}", overrides, f"{name} has no content type")

    def test_the_formulas_that_make_it_useful_are_present(self):
        sheet = self.zip.read("xl/worksheets/sheet1.xml").decode()
        for formula in ("NPER(", "RANK(", "SUMPRODUCT(", "EDATE(", "SUM(B4:B13)", "SUM(D4:D13)"):
            self.assertIn(formula, sheet, f"formula {formula} is missing")

    def test_ten_creditor_rows_and_a_totals_row(self):
        root = ET.fromstring(self.zip.read("xl/worksheets/sheet1.xml"))
        rows = {int(r.get("r")): r for r in root.findall(".//m:row", NS)}
        for number in range(4, 14):
            self.assertIn(number, rows, f"creditor row {number} is missing")
        first = rows[4].find("m:c", NS)
        self.assertEqual(first.get("r"), "A4")
        # the total row must sum exactly the ten creditor rows
        total = rows[14].findall("m:c", NS)
        formulas = [c.find("m:f", NS).text for c in total if c.find("m:f", NS) is not None]
        self.assertIn("SUM(B4:B13)", formulas)
        self.assertIn("SUM(D4:D13)", formulas)

    def test_the_free_file_names_its_own_paid_upgrade(self):
        sheet = self.zip.read("xl/worksheets/sheet1.xml").decode()
        self.assertIn(m.CELLWORK_DEBT_URL, sheet)
        self.assertNotIn("http://", sheet.replace("http://schemas", ""))  # only the https listing link

    def test_negative_amortisation_guard_is_a_formula_not_a_promise(self):
        sheet = self.zip.read("xl/worksheets/sheet1.xml").decode()
        self.assertIn("Increase payment", sheet)
        self.assertIn("D{r}&lt;=B{r}*C{r}/100/12".format(r=4), sheet)


class PdfTests(unittest.TestCase):
    def _pages(self, path) -> int:
        raw = path.read_bytes()
        self.assertTrue(raw.startswith(b"%PDF-1.4"), f"{path.name} is not a PDF 1.4")
        self.assertTrue(raw.rstrip().endswith(b"%%EOF"), f"{path.name} has no EOF marker")
        self.assertIn(b"startxref", raw)
        self.assertIn(b"/MediaBox [0 0 595.28 841.89]", raw, f"{path.name} page is not A4")
        return raw.count(b"/Type /Page ") + raw.count(b"/Type /Page/")

    def test_estate_checklist_has_three_a4_pages(self):
        self.assertEqual(self._pages(m.ESTATE_CHECKLIST), 3)

    def test_mandala_sampler_has_three_a4_pages(self):
        self.assertEqual(self._pages(m.MANDALA_SAMPLER), 3)

    def test_checklist_carries_the_three_parts_and_its_scope_line(self):
        raw = m.ESTATE_CHECKLIST.read_bytes()
        for phrase in (b"Part 1 of 3", b"first twelve calls", b"Write it down once", b"not legal advice"):
            self.assertIn(phrase, raw, f"checklist is missing {phrase!r}")
        self.assertIn(m.LEGACYVAULT_URL.encode(), raw)

    def test_mandala_pages_are_thick_line_art_with_the_book_link(self):
        raw = m.MANDALA_SAMPLER.read_bytes()
        self.assertIn(m.MANDALA_BOOK_URL.encode(), raw)
        self.assertIn(b"Mandala 1: twelve petals", raw)
        # large print means real stroke weights: every drawn path is 2.6 pt or heavier
        widths = {float(m) for m in re.findall(rb"([0-9.]+) w\b", raw)}
        self.assertTrue(widths, "no stroked paths in the sampler")
        self.assertGreaterEqual(min(widths), 2.6, f"thinnest stroke is {min(widths)} pt, not large print")
        self.assertLessEqual(max(widths), 3.4, f"thickest stroke is {max(widths)} pt, heavier than the printed spec")


class DeterminismTests(unittest.TestCase):
    """The committed bytes must be what the code produces today, or the cover manifests and sha256s drift."""

    def test_rebuilding_reproduces_the_committed_bytes(self):
        for path, builder in (
            (m.DEBT_SHEET, m.build_debt_workbook),
            (m.ESTATE_CHECKLIST, m.build_estate_checklist),
            (m.MANDALA_SAMPLER, m.build_mandala_sampler),
        ):
            self.assertEqual(builder(), path.read_bytes(), f"{path.name} does not match its builder")

    def test_verify_reads_each_file_back(self):
        for path in (m.DEBT_SHEET, m.ESTATE_CHECKLIST, m.MANDALA_SAMPLER):
            self.assertTrue(m.verify(path))


if __name__ == "__main__":
    unittest.main()
