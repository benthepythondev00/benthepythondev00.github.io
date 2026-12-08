"""Unit tests for the three lead magnet covers: dimensions, manifest freshness, and the numbers printed on them."""

from __future__ import annotations

import json
import os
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
    cannot produce."""

    def test_totals_row_is_the_sum_of_the_ten_rows(self):
        balances = [int(row[1].replace(",", "")) for row in c.SHEET_ROWS]
        minimums = [int(row[3]) for row in c.SHEET_ROWS]
        months = [int(row[4]) for row in c.SHEET_ROWS]
        self.assertEqual(len(c.SHEET_ROWS), 10)
        self.assertEqual(sum(balances), 35_100)
        self.assertEqual(sum(minimums), 998)
        self.assertEqual(max(months), 63)

    def test_weighted_apr_matches_the_totals_row(self):
        weighted = sum(int(row[1].replace(",", "")) * float(row[2].rstrip("%")) for row in c.SHEET_ROWS)
        total = sum(int(row[1].replace(",", "")) for row in c.SHEET_ROWS)
        self.assertEqual(round(weighted / total, 1), 9.5)

    def test_rows_are_ordered_by_snowball_order_smallest_first(self):
        balances = [int(row[1].replace(",", "")) for row in c.SHEET_ROWS]
        self.assertEqual(balances, sorted(balances))

    def test_html_carries_the_real_numbers_and_no_placeholder(self):
        html = c.render_cover_html(c.MAGNETS_META[0], [])
        for claim in ("$35,100", "$998", "9.5%", "10 creditor rows", "NPER", "Pay what you want"):
            self.assertIn(claim, html, f"cover is missing {claim!r}")
        for banned in ("lorem", "Lorem", "TODO", "example.com"):
            self.assertNotIn(banned, html)


if __name__ == "__main__":
    unittest.main()
