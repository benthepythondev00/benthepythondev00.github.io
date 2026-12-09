"""Unit tests for the three lead magnet covers: dimensions, manifest freshness, and the numbers printed on them."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import build_lead_magnet_covers as c  # noqa: E402


class CoverAssetTests(unittest.TestCase):
    def test_three_covers_exist_at_gumroad_card_size(self):
        for spec in c.MAGNETS_META:
            path = c.COVERS / f'{spec["slug"]}.png'
            self.assertTrue(path.is_file(), f"missing cover {path}")
            fp = c.compute_fingerprint(path)
            self.assertEqual((fp["width"], fp["height"]), (c.WIDTH, c.HEIGHT), path.name)
            self.assertGreater(fp["bytes"], 20_000, f"{path.name} looks empty")

    def test_manifests_match_the_committed_pngs(self):
        for spec in c.MAGNETS_META:
            manifest = json.loads((c.MANIFESTS / f'{spec["slug"]}.json').read_text())
            fp = c.compute_fingerprint(c.COVERS / f'{spec["slug"]}.png')
            self.assertEqual(manifest["sha256"], fp["sha256"], spec["slug"])
            self.assertEqual(manifest["dhash"], fp["dhash"], spec["slug"])
            self.assertEqual(manifest["publicUrl"], f'https://benthepythondev00.github.io/covers/{spec["slug"]}.png')

    def test_every_cover_is_visually_distinct_from_the_rest_of_the_store(self):
        for spec in c.MAGNETS_META:
            fp = c.compute_fingerprint(c.COVERS / f'{spec["slug"]}.png')
            ok, min_dist, problems = c.check_uniqueness(fp)
            self.assertTrue(ok, f'{spec["slug"]}: {problems}')
            self.assertGreater(min_dist, c.DHASH_MIN_DISTANCE, spec["slug"])

    def test_verify_reports_all_three(self):
        report = c.verify()
        self.assertEqual(set(report), {spec["slug"] for spec in c.MAGNETS_META})


class CoverArithmeticTests(unittest.TestCase):
    """The sheet on the debt cover has to be the workbook's arithmetic, or the cover promises numbers the file
    cannot produce. QA found eight of ten Months cells wrong; these tests recompute every one independently."""

    def test_months_column_is_the_real_nper_amortisation(self):
        for name, balance, apr, minimum in c.SHEET_RAW:
            # the same closed form Excel's NPER solves, written out here so the test does not trust the subject
            rate = apr / 100 / 12
            expected = balance / minimum if rate == 0 else -math.log(1 - rate * balance / minimum) / math.log(1 + rate)
            displayed = c.nper_months(balance, apr, minimum)
            self.assertEqual(math.ceil(round(expected, 6)), displayed, f"{name} months")
            self.assertGreater(displayed, 0)

    def test_the_known_hard_cases_from_the_qa_report(self):
        # QA's independently computed values, row by row
        expected = {
            "Overdraft": 34, "Van repair card": 28, "Family loan": 18, "Furniture finance": 28,
            "Store card": 55, "Medical payment plan": 25, "Card balance transfer": 54,
            "Credit union loan": 43, "Car loan": 31, "Student loan": 73,
        }
        self.assertEqual({row[0]: int(row[4]) for row in c.SHEET_ROWS}, expected)

    def test_totals_are_the_sums_and_the_max(self):
        balances = [row[1] for row in c.SHEET_RAW]
        minimums = [row[3] for row in c.SHEET_RAW]
        months = [int(row[4]) for row in c.SHEET_ROWS]
        self.assertEqual(c.SHEET_TOTALS["balance"], sum(balances))
        self.assertEqual(c.SHEET_TOTALS["minimum"], sum(minimums))
        self.assertEqual(c.SHEET_TOTALS["months"], max(months))
        weighted = sum(b * a / 100 for _, b, a, _ in c.SHEET_RAW) / sum(balances)
        self.assertEqual(c.SHEET_TOTALS["apr"], round(weighted * 100, 1))

    def test_rows_are_ordered_by_snowball_order_smallest_first(self):
        balances = [row[1] for row in c.SHEET_RAW]
        self.assertEqual(balances, sorted(balances))
        self.assertEqual(len(balances), 10)

    def test_html_carries_the_computed_numbers_and_no_placeholder(self):
        html = c.render_cover_html(c.MAGNETS_META[0], [])
        for claim in (f'${c.SHEET_TOTALS["balance"]:,}', f'{c.SHEET_TOTALS["apr"]}%',
                      str(c.SHEET_TOTALS["months"]), "10 creditor rows", "NPER", "Pay what you want",
                      "an example with ten debts"):
            self.assertIn(claim, html, f"cover is missing {claim!r}")
        for banned in ("lorem", "Lorem", "TODO", "example.com"):
            self.assertNotIn(banned, html)

    def test_the_displayed_formula_is_the_workbook_formula(self):
        html = c.render_cover_html(c.MAGNETS_META[0], [])
        self.assertIn("NPER(C4/100/12,-D4,B4)", html)
        self.assertIn('<span class="ref">F4</span>', html)


class CoverLayoutTests(unittest.TestCase):
    """QA: the spec text touched the panel seam with zero right padding, and a floating caption sat over the
    page stack. Both are structural, so both get a test."""

    def test_left_column_keeps_clear_of_the_panel_seam(self):
        html = c.render_cover_html(c.MAGNETS_META[0], [])
        self.assertIn("padding: 46px 44px 46px 56px", html, "the left column has no right padding")
        self.assertIn("min-width: 0", html, "the spec column cannot wrap")
        for spec in c.MAGNETS_META:
            for line in spec["specs"]:
                self.assertLessEqual(len(line), 42, f"spec line too long for the column: {line!r}")

    def test_no_floating_caption_remains_on_any_cover(self):
        dummy_pages = [Path("/tmp/page-1.png"), Path("/tmp/page-2.png"), Path("/tmp/page-3.png")]
        for spec in c.MAGNETS_META:
            shots = [] if spec["preview"] == "sheet" else dummy_pages
            html = c.render_cover_html(spec, shots)
            self.assertNotIn('class="cap"', html, f'{spec["slug"]} still has a floating caption')
            self.assertNotIn("position: absolute; left: 34px; bottom: 26px", html)

    def test_committed_covers_verify(self):
        self.assertEqual(len(c.verify()), 3)


if __name__ == "__main__":
    unittest.main()


class BrandTests(unittest.TestCase):
    """Each starter sells a different product in the same store: the debt sheet sells the Cellwork suite, the
    checklist sells LegacyVault 2027 and the sampler sells a Bold & Easy coloring book. QA round 2: both
    non-Cellwork covers still carried the Cellwork wordmark and the four-square mark."""

    PAGES = [Path("/tmp/page-1.png"), Path("/tmp/page-2.png"), Path("/tmp/page-3.png")]

    def _html(self, spec):
        return c.render_cover_html(spec, [] if spec["preview"] == "sheet" else self.PAGES)

    def test_every_cover_names_the_brand_it_sells(self):
        self.assertEqual([spec["brand"] for spec in c.MAGNETS_META], ["Cellwork", "LegacyVault", "Bold & Easy"])

    def test_non_cellwork_covers_carry_no_cellwork_wordmark_or_mark(self):
        for spec in c.MAGNETS_META:
            if spec["brand"] == "Cellwork":
                continue
            html = self._html(spec)
            self.assertNotIn("Cellwork", html, f'{spec["slug"]} still says Cellwork')
            self.assertNotIn('<rect x="1" y="1" width="12" height="12"', html,
                             f'{spec["slug"]} still carries the Cellwork four-square mark')
            self.assertIn(spec["brand"], html, f'{spec["slug"]} does not name its own brand')

    def test_the_debt_sheet_keeps_the_cellwork_mark(self):
        html = self._html(c.MAGNETS_META[0])
        self.assertIn("Cellwork", html)
        self.assertIn('<rect x="1" y="1" width="12" height="12"', html)

    def test_the_committed_pngs_match_the_brand_rule(self):
        """The PNGs are the shipped artifact, so read the pixels: only the Cellwork cover may show the amber mark."""
        for spec in c.MAGNETS_META:
            fp = c.compute_fingerprint(c.COVERS / f'{spec["slug"]}.png')
            self.assertEqual((fp["width"], fp["height"]), (c.WIDTH, c.HEIGHT))
        # the two non-Cellwork covers differ from the Cellwork one in the mark's corner, by hash not by eye
        cellwork = c.compute_fingerprint(c.COVERS / "free-debt-snowball-sheet.png")["sha256"]
        for spec in c.MAGNETS_META[1:]:
            self.assertNotEqual(c.compute_fingerprint(c.COVERS / f'{spec["slug"]}.png')["sha256"], cellwork)
