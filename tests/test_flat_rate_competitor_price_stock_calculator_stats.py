"""Product stats and audit verification for Flat-Rate Competitor Price, Stock Calculator & Free Sample."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "flat-rate-competitor-price-stock-calculator.json"
LIVE_URL = "https://getfeedrail.com/store/tools/flat-rate-competitor-price-stock-calculator"
CSV_URL = f"{LIVE_URL}/flat-rate-competitor-price-stock-calculator-sample.csv"
CHECKED_ON = "2026-12-25"


def calc_live_formula(records: float, hourly_rate: float, minutes_saved: float) -> tuple[float, float, float]:
    """Mirror the live client-side formula on getfeedrail.com/store/tools/flat-rate-competitor-price-stock-calculator."""
    hours_saved = (records * minutes_saved) / 60.0
    monthly_savings = hours_saved * hourly_rate
    annual_savings = monthly_savings * 12.0
    return hours_saved, monthly_savings, annual_savings


class TestFlatRateCompetitorPriceStockCalculatorStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_urls(self):
        self.assertEqual(self.stats["slug"], "flat-rate-competitor-price-stock-calculator")
        self.assertEqual(
            self.stats["name"],
            "Flat-Rate Competitor Price, Stock Calculator & Free Sample",
        )
        self.assertEqual(self.stats["storefront"], "pseo_tools")
        self.assertEqual(self.stats["engineProductId"], "prd_b1a5e7893d5f4403")
        self.assertEqual(self.stats["liveUrl"], LIVE_URL)
        self.assertEqual(self.stats["sampleCsvUrl"], CSV_URL)
        self.assertEqual(self.stats["priceUsd"], 0)
        self.assertEqual(self.stats["currency"], "USD")

    def test_keywords_and_engine_callback_evidence(self):
        keywords = self.stats["keywords"]
        self.assertEqual(len(keywords), 15)
        self.assertEqual(len(set(keywords)), len(keywords))
        self.assertEqual(self.audit["signals"], keywords)
        self.assertEqual(self.stats["keywordsCheckedOn"], CHECKED_ON)
        self.assertIn(LIVE_URL, self.stats["keywordsSource"])
        self.assertIn(CHECKED_ON, self.stats["keywordsSource"])
        ev = self.stats["keywordsEvidence"]
        self.assertTrue(ev["engineCallbackRecorded"])
        self.assertEqual(ev["engineProductId"], "prd_b1a5e7893d5f4403")
        self.assertEqual(ev["addedCount"], 15)
        self.assertIsNone(ev["ranksRecorded"])
        self.assertFalse(ev["googleSiteIndexed"])

    def test_seo_audit_findings_and_crawler_separation(self):
        audit = self.audit
        self.assertEqual(audit["checkedOn"], CHECKED_ON)
        self.assertEqual(audit["http_status"], 200)
        self.assertEqual(audit["canonical"], LIVE_URL)
        self.assertEqual(audit["canonical_status"], "self")
        self.assertEqual(audit["meta_title_chars"], 95)
        self.assertEqual(audit["meta_description_chars"], 138)
        self.assertEqual(audit["visible_words"], 196)
        self.assertEqual(audit["images_count"], 0)
        self.assertEqual(audit["hidden_text_chars"], 0)
        self.assertEqual(
            audit["page_checks_summary"]["finding_ids"],
            ["title-too-long", "missing-open-graph", "thin-content"],
        )
        # Search citability and model training crawlers must be tracked separately
        search_bots = audit["crawler_access_by_purpose"]["search_citability"]
        training_bots = audit["crawler_access_by_purpose"]["model_training"]
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot", "Claude-SearchBot", "Bingbot"):
            self.assertEqual(search_bots[ua]["http_status"], 200)
        for ua in ("GPTBot", "ClaudeBot"):
            self.assertEqual(training_bots[ua]["http_status"], 200)
        self.assertIn("Google-Extended", training_bots)
        # Verified defects and earned-link gaps
        self.assertEqual(len(audit["defects"]), 5)
        self.assertGreaterEqual(len(audit["earned_link_gaps"]), 3)
        self.assertEqual(
            audit["buyer_question"],
            "best flat-rate competitor price, stock calculator and free sample pseo tools",
        )
        self.assertTrue(audit["buyer_question_data_only"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], LIVE_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["sample_csv_status"], 200)
        self.assertEqual(readback["sample_csv_bytes"], 128)
        self.assertEqual(readback["sample_csv_rows"], 2)

    def test_live_calculator_math_and_edge_cases(self):
        # Default (500 records, $65/hr, 2 min/record)
        hrs, mo, yr = calc_live_formula(500, 65, 2)
        self.assertAlmostEqual(hrs, 16.6666667, places=4)
        self.assertAlmostEqual(mo, 1083.3333333, places=4)
        self.assertAlmostEqual(yr, 13000.0, places=4)
        # High-volume (2500 records, $85/hr, 3 min/record)
        hrs_hi, mo_hi, yr_hi = calc_live_formula(2500, 85, 3)
        self.assertEqual((hrs_hi, mo_hi, yr_hi), (125.0, 10625.0, 127500.0))
        # Zero boundary
        self.assertEqual(calc_live_formula(0, 65, 2), (0.0, 0.0, 0.0))
        # Unguarded negative input edge case
        hrs_neg, mo_neg, yr_neg = calc_live_formula(-100, 65, 2)
        self.assertAlmostEqual(hrs_neg, -3.3333333, places=4)
        self.assertAlmostEqual(mo_neg, -216.6666667, places=4)
        self.assertAlmostEqual(yr_neg, -2600.0, places=4)

    def test_editorial_sources_and_skills_applied(self):
        sources = self.audit["editorial_sources"]
        self.assertGreaterEqual(len(sources), 6)
        for src in sources:
            self.assertEqual(src["status"], 200)
            self.assertTrue(src["url"].startswith("https://"))
        self.assertGreaterEqual(len(self.audit["skills_applied"]), 6)

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
