import json
import unittest
from pathlib import Path

from scripts import build_netherlands_jobs as bnj


class ParseEurSalaryTest(unittest.TestCase):
    def test_monthly_range_excl_holiday(self):
        p = bnj.parse_eur_salary("€5,400 – €6,000 gross per month (excl. 8% holiday allowance)")
        self.assertIsNotNone(p)
        self.assertEqual(p["period"], "monthly")
        self.assertEqual(p["min_eur"], 5400)
        self.assertEqual(p["max_eur"], 6000)
        self.assertIs(p["holiday_included"], False)

    def test_dutch_dot_thousands_monthly(self):
        p = bnj.parse_eur_salary("€3.000 en €3.900 bruto per maand, exclusief vakantiegeld")
        self.assertIsNotNone(p)
        self.assertEqual(p["period"], "monthly")
        self.assertEqual(p["min_eur"], 3000)
        self.assertEqual(p["max_eur"], 3900)
        self.assertIs(p["holiday_included"], False)

    def test_annual_incl_holiday(self):
        p = bnj.parse_eur_salary("€85,000 – €97,000 per year (incl. 8% holiday allowance)")
        self.assertIsNotNone(p)
        self.assertEqual(p["period"], "annual")
        self.assertEqual(p["min_eur"], 85000)
        self.assertEqual(p["max_eur"], 97000)
        self.assertIs(p["holiday_included"], True)

    def test_k_suffix_annual(self):
        p = bnj.parse_eur_salary("€160K–€213K base salary")
        self.assertIsNotNone(p)
        self.assertEqual(p["period"], "annual")
        self.assertEqual(p["min_eur"], 160000)
        self.assertEqual(p["max_eur"], 213000)

    def test_capped_single_annual(self):
        p = bnj.parse_eur_salary("up to €100,000 gross per year (incl. 8% holiday allowance)")
        self.assertIsNotNone(p)
        self.assertTrue(p["is_capped"])
        self.assertEqual(p["max_eur"], 100000)

    def test_rejects_stipends_and_hourly(self):
        self.assertIsNone(bnj.parse_eur_salary("€3,000 per year training and development budget"))
        self.assertIsNone(bnj.parse_eur_salary("€1,200 annual learning budget"))
        self.assertIsNone(bnj.parse_eur_salary("€16,25 per uur exclusief vakantiegeld"))
        self.assertIsNone(bnj.parse_eur_salary("€122.4 million in charging revenue"))
        self.assertIsNone(bnj.parse_eur_salary(None))


class EvaluateThresholdTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.thresholds = json.loads(bnj.THRESHOLDS_PATH.read_text(encoding="utf-8"))

    def test_vandebron_5400_6000_across_age_bands(self):
        p = bnj.parse_eur_salary("€5,400 – €6,000 gross per month (excl. 8% holiday allowance)")
        ev_30 = bnj.evaluate_threshold(p, self.thresholds, "hsm_30_plus")
        self.assertEqual(ev_30["status"], "range")
        self.assertEqual(ev_30["monthly_min_eur"], 5400)
        self.assertEqual(ev_30["monthly_max_eur"], 6000)

        ev_u30 = bnj.evaluate_threshold(p, self.thresholds, "hsm_under_30")
        self.assertEqual(ev_u30["status"], "pass")
        self.assertEqual(ev_u30["delta_min_eur"], 5400 - 4357)

        ev_red = bnj.evaluate_threshold(p, self.thresholds, "hsm_reduced")
        self.assertEqual(ev_red["status"], "pass")

    def test_annual_holiday_allowance_divisor(self):
        # €42,000/yr incl. 8% holiday allowance -> 42000 / 12.96 = 3241/mo -> passes zoekjaar (€3,122), below <30 (€4,357)
        p = bnj.parse_eur_salary("€42,000 gross per year")
        ev_red = bnj.evaluate_threshold(p, self.thresholds, "hsm_reduced", assume_annual_incl_holiday=True)
        self.assertEqual(ev_red["monthly_min_eur"], 3241)
        self.assertEqual(ev_red["status"], "pass")

        ev_red_excl = bnj.evaluate_threshold(p, self.thresholds, "hsm_reduced", assume_annual_incl_holiday=False)
        self.assertEqual(ev_red_excl["monthly_min_eur"], 3500)

        ev_u30 = bnj.evaluate_threshold(p, self.thresholds, "hsm_under_30", assume_annual_incl_holiday=True)
        self.assertEqual(ev_u30["status"], "below")

    def test_unstated_salary(self):
        ev = bnj.evaluate_threshold(None, self.thresholds, "hsm_30_plus")
        self.assertEqual(ev["status"], "unstated")
        self.assertEqual(ev["badge_label"], "Salary not stated")


class GeneratedPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.thresholds = json.loads(bnj.THRESHOLDS_PATH.read_text(encoding="utf-8"))
        cls.sample_data = json.loads(bnj.SAMPLE_JOBS_PATH.read_text(encoding="utf-8"))
        cls.html = bnj.OUT_HTML_PATH.read_text(encoding="utf-8")

    def test_built_html_matches_generator(self):
        rebuilt = bnj.build_page(self.thresholds, self.sample_data)
        self.assertEqual(self.html, rebuilt, "Run scripts/build_netherlands_jobs.py to sync index.html")

    def test_contains_gtm_attribution_and_jsonld(self):
        self.assertIn("GTM-PQG7BMFT", self.html)
        self.assertIn("nl_hsm_attrib", self.html)
        self.assertIn("gclid", self.html)
        self.assertIn('"@type": "CollectionPage"', self.html)
        self.assertIn('"@type": "FAQPage"', self.html)
        self.assertIn("€5,942", self.html)
        self.assertIn("€4,357", self.html)
        self.assertIn("€3,122", self.html)

    def test_every_sample_job_has_kvk_and_https_apply_url(self):
        self.assertGreaterEqual(len(self.sample_data["jobs"]), 30)
        for j in self.sample_data["jobs"]:
            self.assertTrue(j["apply_url"].startswith("https://"), j["apply_url"])
            self.assertRegex(j["kvk"], r"^\d{8}$", j["kvk"])
            self.assertIn(j["kvk"], self.html)

    def test_page_is_reachable_within_two_clicks_and_out_of_the_sitemap(self):
        import subprocess
        import sys
        self.assertIn("./jobs-in-netherlands/", (bnj.ROOT / "index.html").read_text(encoding="utf-8"))
        # the host has 0 of 162 pages in the index: the board stays linked and reachable, and stops asking to rank
        self.assertIn('content="noindex,follow"', self.html)
        self.assertNotIn("https://benthepythondev00.github.io/jobs-in-netherlands/",
                         (bnj.ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        res = subprocess.run(
            [sys.executable, str(bnj.ROOT / "scripts" / "check_reachability.py"), "--max-depth", "2"],
            capture_output=True,
            text=True,
            cwd=str(bnj.ROOT),
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("unreachable: 0", res.stdout)


if __name__ == "__main__":
    unittest.main()
