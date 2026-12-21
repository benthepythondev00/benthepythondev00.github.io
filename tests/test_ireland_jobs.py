import json
import unittest
from datetime import date

from scripts import ireland_jobs_lib as ijl


class PostedDateAndCutoffTest(unittest.TestCase):
    def test_parse_posted_date_formats(self):
        self.assertEqual(ijl.parse_posted_date("2026-12-01T14:30:00Z"), date(2026, 12, 1))
        self.assertEqual(ijl.parse_posted_date("2026-11-15T08:00:00+00:00"), date(2026, 11, 15))
        self.assertEqual(ijl.parse_posted_date("2026-10-05"), date(2026, 10, 5))
        # Epoch ms for 2026-12-01T00:00:00Z = 1796083200000
        self.assertEqual(ijl.parse_posted_date(1796083200000), date(2026, 12, 1))
        # Epoch seconds
        self.assertEqual(ijl.parse_posted_date(1796083200), date(2026, 12, 1))
        self.assertIsNone(ijl.parse_posted_date(""))
        self.assertIsNone(ijl.parse_posted_date(None))

    def test_120_day_expiry_cutoff(self):
        ref = date(2026, 12, 21)
        self.assertTrue(ijl.is_within_cutoff(date(2026, 12, 21), ref))
        self.assertTrue(ijl.is_within_cutoff(date(2026, 8, 24), ref))  # 119 days
        self.assertTrue(ijl.is_within_cutoff(date(2026, 8, 23), ref))  # 120 days
        self.assertFalse(ijl.is_within_cutoff(date(2026, 8, 22), ref))  # 121 days -> dropped
        self.assertFalse(ijl.is_within_cutoff(None, ref))

    def test_direct_ats_url_validation(self):
        self.assertTrue(ijl.is_valid_direct_ats_url("https://boards.greenhouse.io/stripe/jobs/123"))
        self.assertFalse(ijl.is_valid_direct_ats_url("http://boards.greenhouse.io/stripe/jobs/123"))
        self.assertFalse(ijl.is_valid_direct_ats_url("/jobs/123"))
        self.assertFalse(ijl.is_valid_direct_ats_url(""))
        self.assertFalse(ijl.is_valid_direct_ats_url(None))


class LocationNormalizationAndFilterTest(unittest.TestCase):
    def test_exact_ireland_counties(self):
        self.assertEqual(ijl.normalize_ireland_location("Dublin, Ireland")["county"], "Dublin")
        self.assertEqual(ijl.normalize_ireland_location("Sandyford, Dublin 18")["county"], "Dublin")
        self.assertEqual(ijl.normalize_ireland_location("Cork, Ireland")["county"], "Cork")
        self.assertEqual(ijl.normalize_ireland_location("Kinsale, Co. Cork")["county"], "Cork")
        self.assertEqual(ijl.normalize_ireland_location("Galway, IE")["county"], "Galway")
        self.assertEqual(ijl.normalize_ireland_location("Limerick, Ireland")["county"], "Limerick")
        rem = ijl.normalize_ireland_location("Remote - Ireland")
        self.assertEqual(rem["county"], "Remote Ireland")
        self.assertTrue(rem["is_remote"])

    def test_rejects_us_dublin_and_northern_ireland(self):
        self.assertIsNone(ijl.normalize_ireland_location("Dublin, OH, USA"))
        self.assertIsNone(ijl.normalize_ireland_location("Dublin, California"))
        self.assertIsNone(ijl.normalize_ireland_location("Belfast, Northern Ireland"))
        self.assertIsNone(ijl.normalize_ireland_location("London, United Kingdom"))

    def test_exact_county_filter_never_leaks_other_counties(self):
        jobs = [
            {"title": "Role A", "employer": "Stripe", "county": "Dublin", "is_remote": False, "csol_match": True, "annual_min_eur": 80000, "mar_2026": {"by_band": {"csep_degree": "pass"}}},
            {"title": "Role B", "employer": "Toast", "county": "Cork", "is_remote": False, "csol_match": True, "annual_min_eur": 55000, "mar_2026": {"by_band": {"csep_degree": "pass"}}},
            {"title": "Role C", "employer": "Intercom", "county": "Galway", "is_remote": False, "csol_match": False, "annual_min_eur": None, "mar_2026": {"by_band": {"csep_degree": "unstated"}}},
            {"title": "Role D", "employer": "Remote", "county": "Remote Ireland", "is_remote": True, "csol_match": True, "annual_min_eur": 72000, "mar_2026": {"by_band": {"csep_non_list": "pass", "csep_degree": "pass"}}},
        ]
        self.assertEqual(len(ijl.filter_jobs(jobs, county="All Ireland")), 4)
        dub = ijl.filter_jobs(jobs, county="Dublin")
        self.assertEqual([j["title"] for j in dub], ["Role A"])
        cork = ijl.filter_jobs(jobs, county="Cork")
        self.assertEqual([j["title"] for j in cork], ["Role B"])
        rem = ijl.filter_jobs(jobs, county="Remote Ireland")
        self.assertEqual([j["title"] for j in rem], ["Role D"])
        lim = ijl.filter_jobs(jobs, county="Limerick")
        self.assertEqual(lim, [])


class EnglishFilterTest(unittest.TestCase):
    def test_english_vs_non_english(self):
        self.assertTrue(ijl.is_english_posting("Senior Backend Engineer", "Build distributed systems in Dublin."))
        self.assertFalse(ijl.is_english_posting("Softwareentwickler (m/w/d)", ""))
        self.assertFalse(ijl.is_english_posting("Ingénieur Backend CDI (H/F)", ""))
        self.assertFalse(ijl.is_english_posting("Data Engineer", "Vacature voor medewerker gezocht in Dublin"))


class SalaryAndMar2026Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.thresholds = json.loads(ijl.THRESHOLDS_PATH.read_text(encoding="utf-8"))

    def test_parse_eur_salary_formats(self):
        s1 = ijl.parse_eur_salary("Base salary: €55,000 - €72,000 per year plus equity.")
        self.assertIsNotNone(s1)
        self.assertEqual(s1["annual_min_eur"], 55000)
        self.assertEqual(s1["annual_max_eur"], 72000)
        self.assertFalse(s1["is_ote"])

        s2 = ijl.parse_eur_salary("Compensation: EUR 45k to EUR 52k annual")
        self.assertIsNotNone(s2)
        self.assertEqual(s2["annual_min_eur"], 45000)
        self.assertEqual(s2["annual_max_eur"], 52000)

        s3 = ijl.parse_eur_salary("€3,500 per month gross")
        self.assertIsNotNone(s3)
        self.assertEqual(s3["annual_min_eur"], 42000)

        s4 = ijl.parse_eur_salary("€95,000 - €120,000 OTE (Base + Variable)")
        self.assertIsNotNone(s4)
        self.assertTrue(s4["is_ote"])

    def test_rejects_stipends_hourly_and_revenue(self):
        self.assertIsNone(ijl.parse_eur_salary("€1,500 annual learning and wellness budget."))
        self.assertIsNone(ijl.parse_eur_salary("€25 per hour for student interns."))
        self.assertIsNone(ijl.parse_eur_salary("We raised €45,000,000 in Series B funding."))
        self.assertIsNone(ijl.parse_eur_salary(None))

    def test_mar_2026_thresholds_exact(self):
        # 36,700 passes General (36,605) only, below CSEP Grad (36,848), CSEP Degree (40,904), CSEP Non-List (68,911)
        ev1 = ijl.evaluate_mar_2026({"annual_min_eur": 36700, "annual_max_eur": 36700}, self.thresholds)
        self.assertEqual(ev1["by_band"]["gep_standard"], "pass")
        self.assertEqual(ev1["by_band"]["csep_grad"], "below")
        self.assertEqual(ev1["by_band"]["csep_degree"], "below")
        self.assertEqual(ev1["by_band"]["csep_non_list"], "below")

        # 41,000 passes General (36,605), CSEP Grad (36,848), CSEP Degree (40,904); below 68,911
        ev2 = ijl.evaluate_mar_2026({"annual_min_eur": 41000, "annual_max_eur": 41000}, self.thresholds)
        self.assertEqual(ev2["by_band"]["csep_degree"], "pass")
        self.assertEqual(ev2["by_band"]["csep_grad"], "pass")
        self.assertEqual(ev2["by_band"]["gep_standard"], "pass")
        self.assertEqual(ev2["by_band"]["csep_non_list"], "below")
        self.assertEqual(ev2["highest_band"], "csep_degree")

        # 70,000 passes all four bands including 68,911
        ev3 = ijl.evaluate_mar_2026({"annual_min_eur": 70000, "annual_max_eur": 85000}, self.thresholds)
        self.assertEqual(ev3["by_band"]["csep_non_list"], "pass")
        self.assertEqual(ev3["highest_band"], "csep_non_list")

        # Range spanning 40,904 -> "range"
        ev4 = ijl.evaluate_mar_2026({"annual_min_eur": 38000, "annual_max_eur": 44000}, self.thresholds)
        self.assertEqual(ev4["by_band"]["csep_degree"], "range")
        self.assertEqual(ev4["by_band"]["csep_grad"], "pass")

        # Unstated
        ev5 = ijl.evaluate_mar_2026(None, self.thresholds)
        self.assertEqual(ev5["status"], "unstated")


class CsolAndAtsParsersTest(unittest.TestCase):
    def test_csol_tagging(self):
        hit = ijl.tag_csol_occupation("Senior Software Engineer", "Engineering")
        self.assertTrue(hit["csol_match"])
        self.assertIn("not legal advice", hit["csol_note"].lower())

        miss = ijl.tag_csol_occupation("Office Receptionist", "Workplace")
        self.assertFalse(miss["csol_match"])

    def test_all_seven_ats_parsers(self):
        gh = ijl.parse_greenhouse_jobs({
            "jobs": [{
                "id": 101,
                "title": "Staff Backend Engineer",
                "location": {"name": "Dublin, Ireland"},
                "departments": [{"name": "Engineering"}],
                "first_published": "2026-12-10T10:00:00Z",
                "absolute_url": "https://boards.greenhouse.io/stripe/jobs/101",
                "content": "<p>Salary: €85,000 - €105,000 per year</p>",
            }]
        })
        self.assertEqual(len(gh), 1)
        self.assertEqual(gh[0]["ats"], "greenhouse")
        self.assertEqual(gh[0]["posted_date"], date(2026, 12, 10))

        lv = ijl.parse_lever_jobs([{
            "id": "lv-1",
            "text": "Data Scientist",
            "categories": {"location": "Dublin, Ireland", "department": "Data"},
            "createdAt": 1796083200000,
            "hostedUrl": "https://jobs.lever.co/spotify/lv-1",
            "descriptionPlain": "€70,000 per year",
        }])
        self.assertEqual(lv[0]["ats"], "lever")
        self.assertEqual(lv[0]["posted_date"], date(2026, 12, 1))

        ab = ijl.parse_ashby_jobs({
            "jobs": [{
                "id": "ab-1",
                "title": "Security Engineer",
                "location": "Dublin, Ireland",
                "isRemote": True,
                "publishedAt": "2026-12-15T12:00:00Z",
                "jobUrl": "https://jobs.ashbyhq.com/tines/ab-1",
                "descriptionPlain": "€80,000 - €95,000 annual",
            }]
        })
        self.assertEqual(ab[0]["ats"], "ashby")
        self.assertIn("Remote", ab[0]["location_raw"])

        sr = ijl.parse_smartrecruiters_jobs({
            "content": [{
                "id": "sr-1",
                "name": "Cloud Architect",
                "location": {"city": "Cork", "country": "IE", "remote": False},
                "releasedDate": "2026-12-12T09:00:00.000Z",
                "company": {"identifier": "Mastercard"},
                "department": {"label": "Tech"},
            }]
        })
        self.assertEqual(sr[0]["ats"], "smartrecruiters")
        self.assertEqual(sr[0]["apply_url"], "https://jobs.smartrecruiters.com/Mastercard/sr-1")

        tt = ijl.parse_teamtailor_jobs({
            "data": [{
                "id": "tt-1",
                "attributes": {
                    "title": "Product Engineer",
                    "location": "Galway, Ireland",
                    "created-at": "2026-12-01T00:00:00Z",
                    "body": "<p>€65,000 per year</p>",
                },
                "links": {"careersite-job-url": "https://example.teamtailor.com/jobs/tt-1"},
            }]
        })
        self.assertEqual(tt[0]["ats"], "teamtailor")
        self.assertEqual(tt[0]["posted_date"], date(2026, 12, 1))

        wk = ijl.parse_workable_jobs({
            "results": [{
                "shortcode": "WK1",
                "title": "DevOps Engineer",
                "location": {"city": "Limerick", "country": "Ireland"},
                "published": "2026-12-05T00:00:00Z",
                "url": "https://apply.workable.com/acme/j/WK1/",
                "description": "€60,000 per year",
            }]
        })
        self.assertEqual(wk[0]["ats"], "workable")
        self.assertEqual(wk[0]["location_raw"], "Limerick, Ireland")

        rc = ijl.parse_recruitee_jobs({
            "offers": [{
                "id": 99,
                "title": "QA Automation Engineer",
                "city": "Dublin",
                "country": "Ireland",
                "published_at": "2026-12-08T00:00:00Z",
                "careers_url": "https://acme.recruitee.com/o/qa-automation",
                "min_salary": 50000,
                "max_salary": 62000,
                "salary_currency": "EUR",
                "salary_period": "year",
            }]
        })
        self.assertEqual(rc[0]["ats"], "recruitee")
        self.assertIn("EUR 50000 - 62000", rc[0]["description"])


class CommittedDataIntegrityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.thresholds = json.loads(ijl.THRESHOLDS_PATH.read_text(encoding="utf-8"))
        cls.dete = json.loads(ijl.DETE_EMPLOYERS_PATH.read_text(encoding="utf-8"))
        cls.sample = json.loads(ijl.SAMPLE_JOBS_PATH.read_text(encoding="utf-8"))

    def test_thresholds_2026_mar_values(self):
        by_id = {b["id"]: b["annual_eur"] for b in self.thresholds["bands"]}
        self.assertEqual(by_id["csep_degree"], 40904)
        self.assertEqual(by_id["csep_non_list"], 68911)
        self.assertEqual(by_id["csep_grad"], 36848)
        self.assertEqual(by_id["gep_standard"], 36605)
        self.assertIn("enterprise.gov.ie", self.thresholds["sources"]["csep_url"])
        self.assertIn("citizensinformation.ie", self.thresholds["sources"]["citizens_information_url"])
        self.assertIn("not legal", self.thresholds["disclaimer"].lower())

    def test_sample_jobs_live_integrity(self):
        jobs = self.sample["jobs"]
        self.assertGreaterEqual(len(jobs), 20)
        for j in jobs:
            self.assertTrue(j["apply_url"].startswith("https://"), j["apply_url"])
            self.assertLessEqual(j["age_days"], ijl.MAX_POSTING_AGE_DAYS)
            self.assertGreater(j["dete_permits_2025_2026"], 0)
            self.assertIn("enterprise.gov.ie", j["dete_source_url"])
            self.assertIn("not legal advice", j["disclaimer"].lower())
            self.assertRegex(j["posted_date"], r"^\d{4}-\d{2}-\d{2}$")


if __name__ == "__main__":
    unittest.main()
