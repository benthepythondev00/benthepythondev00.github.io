"""Checks for the /gta-6-clipping-rates page and the snapshot it is built from.

Offline and deterministic: reads the committed snapshot, the rendered HTML,
the Markdown twin and the CSV, and fails when any of them stop agreeing.
"""
import csv
import io
import json
import re
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "data" / "gta-6-clipping-rates" / "latest.json"
PAGE = ROOT / "gta-6-clipping-rates" / "index.html"
PAGE_MD = ROOT / "gta-6-clipping-rates.md"
CSV = ROOT / "gta-6-clipping-rates" / "campaigns.csv"


class TestGtaClippingRates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snap = json.loads(SNAP.read_text(encoding="utf-8"))
        cls.rows = cls.snap["campaigns"]
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.md = PAGE_MD.read_text(encoding="utf-8")

    def test_snapshot_is_dated_and_sourced(self):
        datetime.strptime(self.snap["checked_at"], "%Y-%m-%dT%H:%M:%SZ")
        self.assertEqual(self.snap["source"], "Content Rewards")
        self.assertTrue(self.snap["source_url"].startswith("https://contentrewards.com/"))
        self.assertGreaterEqual(len(self.rows), 5)

    def test_every_row_carries_the_terms_the_page_promises(self):
        for row in self.rows:
            self.assertTrue(row["name"].strip())
            self.assertTrue(row["run_by"].strip())
            self.assertTrue(row["platforms"])
            self.assertTrue(row["payouts"])
            self.assertIn("https://contentrewards.com/c/campaigns/", row["join_url"])
            self.assertIn(row["id"], row["join_url"])
            self.assertIn(row["gta_named_in"], ("title", "brief"))
            self.assertGreaterEqual(row["left_cents"], 0)
            self.assertEqual(row["left_cents"], max(row["budget_cents"] - row["spent_cents"], 0))
            self.assertGreaterEqual(row["budget_cents"], row["spent_cents"])
            if row["payout_type"] == "cpm":
                self.assertTrue(row["rate_max_cents"])
                self.assertLessEqual(row["rate_min_cents"], row["rate_max_cents"])
                self.assertLess(row["rate_max_cents"], 100_000)
            else:
                self.assertTrue(row["per_post_cents"])

    def test_stats_match_the_rows(self):
        stats = self.snap["stats"]
        self.assertEqual(stats["campaigns"], len(self.rows))
        self.assertEqual(stats["left_cents"], sum(r["left_cents"] for r in self.rows))
        self.assertEqual(
            stats["named_in_title"] + stats["named_in_brief"], len(self.rows)
        )

    def test_html_has_every_campaign_and_both_links(self):
        self.assertEqual(self.html.count("data-platforms="), len(self.rows))
        self.assertEqual(self.html.count("utm_content="), len(self.rows))
        for row in self.rows:
            self.assertIn(row["join_url"], self.html)

    def test_html_carries_the_required_markup(self):
        self.assertIn("GTM-PQG7BMFT", self.html)
        self.assertIn("gta_rates_attrib", self.html)
        self.assertIn('rel="canonical" href="https://benthepythondev00.github.io/gta-6-clipping-rates/"', self.html)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        types = {json.loads(b)["@type"] for b in blocks}
        self.assertEqual(types, {"Dataset", "FAQPage", "BreadcrumbList"})
        faq = next(json.loads(b) for b in blocks if json.loads(b)["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 5)
        for question in faq["mainEntity"]:
            self.assertTrue(question["acceptedAnswer"]["text"].strip())

    def test_no_placeholders_or_dashes_in_copy(self):
        for bad in ("TODO", "lorem ipsum", "\u2014"):
            self.assertNotIn(bad, self.html, bad)
        self.assertIsNone(re.search(r"\{[a-z_]+\}", self.html), "unfilled template placeholder")

    def test_markdown_twin_has_a_row_per_campaign(self):
        rows = [line for line in self.md.splitlines() if line.startswith("| ") and "[Join](" in line]
        self.assertEqual(len(rows), len(self.rows))
        self.assertIn("https://benthepythondev00.github.io/gta-6-clipping-rates/", self.md)

    def test_csv_matches_the_snapshot(self):
        rows = list(csv.DictReader(io.StringIO(CSV.read_text(encoding="utf-8"))))
        self.assertEqual(len(rows), len(self.rows))
        for row in rows:
            self.assertTrue(row["join_url"].startswith("https://contentrewards.com/c/campaigns/"))
            self.assertTrue(row["campaign"].strip())

    def test_llms_lists_page_and_dead_host_sitemap_excludes_it(self):
        page = "https://benthepythondev00.github.io/gta-6-clipping-rates/"
        self.assertIn('content="noindex,follow"', self.html)
        self.assertNotIn(page, (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn(page, (ROOT / "llms.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
