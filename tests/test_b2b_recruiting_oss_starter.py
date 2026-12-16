"""Truth checks for the free b2b-recruiting-sourcing-ops-pack OSS starter (ats-ops).

Rebuilds nothing: runs the committed CLI on the committed examples and checks the counts,
warnings, files, arithmetic and documentation that a reader is told to expect.
"""
from __future__ import annotations

import csv
import html as html_lib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "oss" / "b2b-recruiting-sourcing-ops-pack"
CLI = STARTER / "ats_ops.py"
SAMPLE = STARTER / "examples" / "sample_candidates.csv"
PACK_SAMPLE = STARTER / "examples" / "pack_schema_sample.csv"
JSON_SAMPLE = STARTER / "examples" / "sample_candidates.json"
PAGE = STARTER / "index.html"
HUB = ROOT / "oss" / "index.html"
PACK_URL = "https://benthepythondev.gumroad.com/l/ncfbzg"


def load_module():
    spec = importlib.util.spec_from_file_location("ats_ops_starter", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


ats_ops = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=STARTER,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


class NormalizeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "out"
        r = run_cli("normalize", str(SAMPLE), "--out", str(self.out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.summary = json.loads(r.stdout)
        self.report = json.loads((self.out / "report.json").read_text(encoding="utf-8"))
        self.records = [
            json.loads(line)
            for line in (self.out / "candidates.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.handoff = json.loads((self.out / "ats_handoff.json").read_text(encoding="utf-8"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_is_the_documented_sample_run(self):
        self.assertEqual(self.summary, {
            "accepted": 18,
            "duplicates": 2,
            "out": str(self.out),
            "rows_read": 20,
            "warnings_count": 8,
        })

    def test_stage_and_currency_counts_match_the_rows(self):
        self.assertEqual(self.report["stage_counts"], {
            "sourced": 5, "screened": 4, "submitted": 2, "interview": 2,
            "offer": 2, "hired": 1, "rejected": 1, "unknown": 1,
        })
        self.assertEqual(self.report["currency_counts"], {"EUR": 3, "GBP": 3, "US": 1, "USD": 11})
        self.assertEqual(self.report["warning_counts"], {
            "invalid_comp": 1, "invalid_currency": 1, "invalid_email": 1,
            "invalid_timestamp": 1, "missing_email": 2, "negative_comp": 1,
            "unknown_stage": 1,
        })
        self.assertEqual(sum(self.report["stage_counts"].values()), 18)

    def test_duplicates_are_the_case_variant_email_and_the_no_email_name_role_row(self):
        rows = list(csv.DictReader(io.StringIO((self.out / "duplicates.csv").read_text(encoding="utf-8"))))
        self.assertEqual([(r["candidate_id"], r["duplicate_of"], r["reason"]) for r in rows], [
            ("C-1016", "C-1001", "email"),
            ("C-1017", "C-1002", "name_role"),
        ])
        ids = {r["candidate_id"] for r in self.records}
        self.assertNotIn("C-1016", ids)
        self.assertNotIn("C-1017", ids)

    def test_bad_values_are_flagged_not_crashed(self):
        by_id = {r["candidate_id"]: r for r in self.records}
        self.assertEqual(by_id["C-1001"]["stage"], "screened")
        self.assertEqual(by_id["C-1003"]["stage"], "submitted")
        self.assertEqual(by_id["C-1006"]["stage"], "hired")
        self.assertEqual(by_id["C-1007"]["stage"], "rejected")
        self.assertEqual(by_id["C-1009"]["stage"], "unknown")
        self.assertEqual(by_id["C-1009"]["stage_raw"], "on hold")
        self.assertIsNone(by_id["C-1010"]["email"])
        self.assertIsNone(by_id["C-1012"]["comp_amount"])
        self.assertEqual(by_id["C-1013"]["comp_amount"], "-5.00")
        self.assertEqual(by_id["C-1014"]["currency"], "US")
        self.assertIsNone(by_id["C-1015"]["captured_at"])
        codes = {(w["row"], w["code"]) for w in self.report["warnings"]}
        self.assertIn((10, "invalid_email"), codes)
        self.assertIn((12, "invalid_comp"), codes)
        self.assertIn((13, "negative_comp"), codes)
        self.assertIn((14, "invalid_currency"), codes)
        self.assertIn((15, "invalid_timestamp"), codes)
        self.assertIn((9, "unknown_stage"), codes)

    def test_handoff_and_notion_csv_have_the_expected_shape(self):
        self.assertEqual(self.handoff["count"], 18)
        self.assertEqual(len(self.handoff["candidates"]), 18)
        self.assertNotIn("stage_raw", self.handoff["candidates"][0])
        for key in ("candidate_id", "candidate_name", "role", "requisition_id", "stage",
                    "email", "source", "comp_amount", "currency", "captured_at"):
            self.assertIn(key, self.handoff["candidates"][0])
        notion = list(csv.reader(io.StringIO((self.out / "notion.csv").read_text(encoding="utf-8"))))
        self.assertEqual(notion[0], [
            "Requisition ID", "Role / Entity", "Comp Metric", "Currency",
            "Captured Timestamp", "Pipeline Stage",
        ])
        self.assertEqual(len(notion), 19)

    def test_the_output_is_deterministic_for_the_same_input(self):
        out2 = Path(self.tmp.name) / "out2"
        r = run_cli("normalize", str(SAMPLE), "--out", str(out2))
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("candidates.jsonl", "ats_handoff.json", "notion.csv", "duplicates.csv", "report.json"):
            self.assertEqual((self.out / name).read_bytes(), (out2 / name).read_bytes(), name)

    def test_strict_exits_one_when_warnings_exist(self):
        r = run_cli("normalize", str(SAMPLE), "--out", str(Path(self.tmp.name) / "strict"), "--strict")
        self.assertEqual(r.returncode, 1)
        r = run_cli("normalize", str(JSON_SAMPLE), "--out", str(Path(self.tmp.name) / "clean"), "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_audit_prints_the_same_report_and_writes_nothing(self):
        before = sorted(p.name for p in STARTER.iterdir())
        r = run_cli("audit", str(SAMPLE))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["accepted"], 18)
        self.assertEqual(sorted(p.name for p in STARTER.iterdir()), before)


class InputFormatsTest(unittest.TestCase):
    def test_pack_five_column_schema_maps_through_aliases(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            r = run_cli("normalize", str(PACK_SAMPLE), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            summary = json.loads(r.stdout)
            self.assertEqual(summary["rows_read"], 4)
            self.assertEqual(summary["accepted"], 4)
            records = [json.loads(line) for line in (out / "candidates.jsonl").read_text(encoding="utf-8").splitlines()]
            first = records[0]
            self.assertEqual(first["candidate_id"], "REC-001")
            self.assertEqual(first["candidate_name"], "Senior Backend Engineer - Berlin")
            self.assertEqual(first["comp_amount"], "95000.00")
            self.assertEqual(first["currency"], "EUR")
            self.assertEqual(first["captured_at"], "2026-12-01T08:00:00Z")
            self.assertTrue(first["requisition_id"].startswith("REQ-"))

    def test_json_aliases_and_timezone_conversion(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            r = run_cli("normalize", str(JSON_SAMPLE), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            record = json.loads((out / "candidates.jsonl").read_text(encoding="utf-8").strip())
            self.assertEqual(record["candidate_id"], "C-2001")
            self.assertEqual(record["candidate_name"], "Amara Osei")
            self.assertEqual(record["role"], "Data Platform Lead")
            self.assertEqual(record["requisition_id"], "REQ-DPL-2026")
            self.assertEqual(record["stage"], "interview")
            self.assertEqual(record["source"], "Greenhouse")
            self.assertEqual(record["comp_amount"], "142000.00")
            self.assertEqual(record["currency"], "USD")
            self.assertEqual(record["captured_at"], "2026-12-02T09:00:00Z")
            self.assertEqual(json.loads(r.stdout)["warnings_count"], 0)

    def test_stdin_csv_and_json_object_with_rows_key(self):
        csv_text = SAMPLE.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            r = run_cli("normalize", "-", "--out", str(Path(tmp) / "a"), stdin_text=csv_text)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["accepted"], 18)
            wrapped = json.dumps({"rows": json.loads(JSON_SAMPLE.read_text(encoding="utf-8"))})
            r = run_cli("normalize", "-", "--out", str(Path(tmp) / "b"), stdin_text=wrapped)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["rows_read"], 1)

    def test_bad_input_exits_two_with_a_message(self):
        r = run_cli("normalize", "/no/such/file.csv")
        self.assertEqual(r.returncode, 2)
        self.assertIn("not found", r.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            r = run_cli("normalize", str(bad))
            self.assertEqual(r.returncode, 2)


class NormalizeRulesTest(unittest.TestCase):
    def test_two_valid_emails_for_the_same_name_and_role_stay_separate(self):
        rows = [
            {"name": "Alex Kim", "role": "Recruiter", "email": "alex.kim@example.com"},
            {"name": "Alex Kim", "role": "Recruiter", "email": "alex.kim2@example.com"},
        ]
        result = ats_ops.normalize(rows)
        self.assertEqual(len(result["records"]), 2)
        self.assertEqual(result["duplicates"], [])

    def test_name_role_matches_when_one_row_has_no_email(self):
        rows = [
            {"name": "Sam Lee", "role": "Sourcer", "email": "sam.lee@example.com"},
            {"name": "Sam Lee", "role": "Sourcer"},
        ]
        result = ats_ops.normalize(rows)
        self.assertEqual(len(result["records"]), 1)
        self.assertEqual(result["duplicates"][0]["reason"], "name_role")

    def test_missing_id_gets_a_deterministic_row_id_and_blank_stage_defaults_to_sourced(self):
        result = ats_ops.normalize([{"name": "Jo Park", "role": "Recruiter"}])
        record = result["records"][0]
        self.assertEqual(record["candidate_id"], "ROW-0001")
        self.assertEqual(record["stage"], "sourced")
        self.assertEqual(record["source"], "import")
        self.assertEqual(record["currency"], "USD")

    def test_unknown_stage_is_not_guessed(self):
        result = ats_ops.normalize([{"name": "Jo Park", "role": "Recruiter", "stage": "Needs Review"}])
        self.assertEqual(result["records"][0]["stage"], "unknown")
        self.assertEqual(result["records"][0]["stage_raw"], "Needs Review")


class PaybackTest(unittest.TestCase):
    def test_defaults_match_the_readme_and_page(self):
        result = ats_ops.payback()
        self.assertEqual(result, {
            "hours_saved_weekly": 4.5,
            "hourly_rate_usd": 75.0,
            "replaced_saas_monthly_usd": 129.0,
            "pack_price_usd": 79.0,
            "monthly_time_value_usd": 1462.5,
            "monthly_benefit_usd": 1591.5,
            "payback_days": 1.51,
            "first_year_net_usd": 19019.0,
        })

    def test_cli_matches_the_function_and_accepts_overrides(self):
        r = run_cli("payback")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), ats_ops.payback())
        custom = ats_ops.payback(
            Decimal("10"), Decimal("50"), Decimal("100"), Decimal("200")
        )
        self.assertEqual(custom["monthly_time_value_usd"], 2166.67)
        self.assertEqual(custom["monthly_benefit_usd"], 2266.67)
        self.assertEqual(custom["payback_days"], 2.69)


class DocsAndSeoTest(unittest.TestCase):
    def test_no_em_or_en_dashes_in_published_prose(self):
        for path in (STARTER / "README.md", STARTER / "SKILL.md", STARTER / "llms.txt", PAGE, HUB):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, path.name)
            self.assertNotIn("\u2013", text, path.name)

    def test_paid_pack_attribution_is_present_with_utm_and_price(self):
        for path in (STARTER / "README.md", STARTER / "SKILL.md", STARTER / "llms.txt", PAGE):
            text = path.read_text(encoding="utf-8")
            self.assertIn(PACK_URL, text, path.name)
            self.assertIn("utm_source=", text, path.name)
            self.assertIn("$79", text, path.name)

    def test_readme_states_match_the_cli(self):
        readme = (STARTER / "README.md").read_text(encoding="utf-8")
        self.assertIn('"accepted": 18, "duplicates": 2', readme)
        self.assertIn("rows_read\": 20", readme)
        self.assertIn("warnings_count\": 8", readme)
        self.assertIn("$1,462.50", readme)
        self.assertIn("$1,591.50", readme)
        self.assertIn("1.51 days", readme)
        self.assertIn("$19,019.00", readme)
        self.assertIn("MIT", readme)
        self.assertTrue((STARTER / "LICENSE").is_file())

    def test_skill_md_has_valid_frontmatter(self):
        text = (STARTER / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        front = m.group(1)
        self.assertIn("name: b2b-recruiting-sourcing-ops-pack", front)
        self.assertRegex(front, r"description: .{40,}")

    def test_page_has_seo_metadata_one_h1_and_structured_data(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1)
        self.assertRegex(html, r"<title>[^<]{20,80}</title>")
        self.assertRegex(html, r'<meta name="description" content="[^"]{80,200}"')
        self.assertIn('<link rel="canonical" href="https://benthepythondev00.github.io/oss/b2b-recruiting-sourcing-ops-pack/">', html)
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertNotRegex(html, r"fonts\.googleapis|fonts\.gstatic|<script src=\"https?://")
        self.assertIn('<script src="../attrib.js" defer></script>', html)

        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = {node["@type"]: node for node in data["@graph"]}
        self.assertEqual(set(types), {"WebPage", "SoftwareApplication", "HowTo", "FAQPage"})
        app = types["SoftwareApplication"]
        self.assertEqual(app["offers"]["price"], "0")
        self.assertEqual(app["offers"]["priceCurrency"], "USD")
        self.assertIn("github.com/benthepythondev00/benthepythondev00.github.io", app["codeRepository"])
        self.assertEqual(len(types["HowTo"]["step"]), 3)
        faqs = types["FAQPage"]["mainEntity"]
        self.assertEqual(len(faqs), 5)
        plain = html_lib.unescape(re.sub(r"<[^>]+>", " ", html))
        for faq in faqs:
            self.assertIn(faq["name"], html)
            self.assertIn(faq["acceptedAnswer"]["text"], plain)

    def test_every_relative_link_on_the_pages_resolves_to_a_committed_file(self):
        for page in (PAGE, HUB):
            html = page.read_text(encoding="utf-8")
            hrefs = re.findall(r'(?:href|src)="([^"#]+)"', html)
            for href in hrefs:
                if href.startswith(("http://", "https://", "mailto:", "//")):
                    continue
                if href.startswith("/"):
                    target = (ROOT / href.lstrip("/")).resolve()
                else:
                    target = (page.parent / href.split("?")[0]).resolve()
                self.assertTrue(target.exists(), f"{page.name}: broken relative link {href}")
                self.assertTrue(str(target).startswith(str(ROOT.resolve())), href)

    def test_hub_links_the_starter_and_has_valid_json_ld(self):
        html = HUB.read_text(encoding="utf-8")
        self.assertIn('href="b2b-recruiting-sourcing-ops-pack/"', html)
        block = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(block)
        data = json.loads(block.group(1))
        self.assertEqual(data["@type"], "CollectionPage")
        self.assertEqual(data["hasPart"][0]["name"], "ats-ops")

    def test_pages_avoid_ai_slop_tells_and_support_dark_mode(self):
        css = (ROOT / "oss" / "oss.css").read_text(encoding="utf-8")
        self.assertIn("@media (prefers-color-scheme: dark)", css)
        self.assertIn("@font-face", css)
        self.assertIn('font-family: "Newsreader"', css)
        self.assertIn('font-family: "IBM Plex Sans"', css)
        self.assertNotIn("linear-gradient", css)
        self.assertNotIn("text-transform: uppercase", css)
        self.assertRegex(css, r"\.nav a[^{]*\{[^}]*min-height:\s*44px")
        self.assertRegex(css, r"\.foot-links a[^{]*\{[^}]*min-height:\s*44px")
        for page in (PAGE, HUB):
            html = page.read_text(encoding="utf-8")
            self.assertNotIn("<details", html, page.name)
            self.assertNotIn("&middot;", html, page.name)
            self.assertNotIn("fonts.googleapis.com", html, page.name)
            self.assertIn("GTM-PQG7BMFT", html, page.name)
            self.assertIn("attrib.js", html, page.name)
            self.assertIn('data-cta=', html, page.name)

    def test_first_party_attribution_script_captures_and_propagates(self):
        js = (ROOT / "oss" / "attrib.js").read_text(encoding="utf-8")
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(f'"{key}"', js)
        self.assertIn("sessionStorage", js)
        self.assertIn("document.cookie", js)
        self.assertIn("searchParams.set", js)
        self.assertIn('event: "pricing_view"', js)
        self.assertIn('event: "checkout_start"', js)
        self.assertIn("benthepythondev.gumroad.com", js)

    def test_both_new_routes_are_in_the_committed_crawler_list(self):
        routes = json.loads((ROOT / "e2e" / "routes.json").read_text(encoding="utf-8"))
        self.assertIn("/oss/", routes)
        self.assertIn("/oss/b2b-recruiting-sourcing-ops-pack/", routes)

    def test_skill_md_matches_cli_negative_comp_behavior(self):
        skill = (STARTER / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("non-numeric comp values are written as empty while negative values are kept and flagged", skill)
        self.assertNotIn("non-numeric or negative comp values are flagged and written as empty", skill)

    def test_llms_txt_and_page_facts_agree(self):
        llms = (STARTER / "llms.txt").read_text(encoding="utf-8")
        for needle in (
            "https://benthepythondev00.github.io/oss/b2b-recruiting-sourcing-ops-pack/",
            "candidates.jsonl", "ats_handoff.json", "notion.csv", "duplicates.csv", "report.json",
            "No scraping", "deterministic",
        ):
            self.assertIn(needle, llms)
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("20 rows", html)
        self.assertIn("18", html)
        self.assertIn("2 duplicates", html)
        self.assertIn("8 warnings", html)


if __name__ == "__main__":
    unittest.main()
