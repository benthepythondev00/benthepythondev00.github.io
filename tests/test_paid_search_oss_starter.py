"""Truth checks for the free paid-search-neg-keyword-cro-pack OSS starter (negkw-ops)."""
from __future__ import annotations

import csv
import io
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "oss" / "paid-search-neg-keyword-cro-pack"
CLI = STARTER / "negkw_ops.py"
SAMPLE = STARTER / "examples" / "sample_search_terms.csv"
EXISTING = STARTER / "examples" / "existing_negatives.txt"
LANDING = STARTER / "examples" / "sample_landing.html"
PAGE = STARTER / "index.html"
PACK_URL = "https://benthepythondev.gumroad.com/l/bdogoth"
GUIDE_URL = "https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/"


def load_module():
    spec = importlib.util.spec_from_file_location("negkw_ops_starter", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


negkw = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=STARTER,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


class NegativesSampleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "out"
        self.run = run_cli(
            "negatives", str(SAMPLE), "--existing", str(EXISTING), "--out", str(self.out)
        )
        self.assertEqual(self.run.returncode, 0, self.run.stderr)
        self.summary = json.loads(self.run.stdout)
        self.report = json.loads((self.out / "report.json").read_text(encoding="utf-8"))
        self.recommended = list(csv.DictReader(io.StringIO(
            (self.out / "recommended_negatives.csv").read_text(encoding="utf-8")
        )))
        self.flagged = list(csv.DictReader(io.StringIO(
            (self.out / "flagged_terms.csv").read_text(encoding="utf-8")
        )))
        self.clean = list(csv.DictReader(io.StringIO(
            (self.out / "clean_terms.csv").read_text(encoding="utf-8")
        )))

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_is_the_documented_sample_run(self):
        self.assertEqual(
            self.summary,
            {
                "accepted": 21,
                "exact_candidates": 11,
                "flagged": 13,
                "out": str(self.out),
                "phrase_candidates": 3,
                "rows_read": 22,
                "warnings_count": 2,
            },
        )

    def test_report_counts_totals_and_warnings_match_the_rows(self):
        self.assertEqual(self.report["rows_read"], 22)
        self.assertEqual(self.report["rows_accepted"], 21)
        self.assertEqual(self.report["rows_skipped"], 1)
        self.assertEqual(self.report["flagged_rows"], 13)
        self.assertEqual(self.report["clean_rows"], 8)
        self.assertEqual(self.report["warnings_count"], 2)
        self.assertEqual(
            self.report["warning_counts"],
            {"invalid_cost": 1, "missing_search_term": 1},
        )
        self.assertEqual(
            self.report["totals"],
            {
                "impressions": "27350",
                "clicks": "792",
                "cost": "2751.00",
                "conversions": "31",
            },
        )
        self.assertEqual(self.report["wasted_cost"], "1494.00")
        self.assertEqual(len(self.flagged), 13)
        self.assertEqual(len(self.clean), 8)
        warnings = {(w["row"], w["code"]) for w in self.report["warnings"]}
        self.assertEqual(
            warnings, {(21, "invalid_cost"), (22, "missing_search_term")}
        )

    def test_flagged_rows_use_the_three_documented_reasons(self):
        counts: dict[str, int] = {}
        for row in self.flagged:
            for reason in row["reason"].split(";"):
                counts[reason] = counts.get(reason, 0) + 1
        self.assertEqual(
            counts,
            {"cost_no_conversions": 10, "cpa_above_target": 2, "no_clicks": 1},
        )
        by_term = {row["search_term"]: row for row in self.flagged}
        self.assertEqual(by_term["plumber"]["cpa"], "500.00")
        self.assertEqual(by_term["how to unclog a drain yourself"]["reason"], "no_clicks")
        clean_by_term = {row["search_term"]: row for row in self.clean}
        self.assertEqual(clean_by_term["plumber austin texas"]["cost"], "")

    def test_recommendations_are_exact_and_phrase_with_attribution_evidence(self):
        self.assertEqual(len(self.recommended), 14)
        exact = [r for r in self.recommended if r["match_type"] == "Exact"]
        phrase = [r for r in self.recommended if r["match_type"] == "Phrase"]
        self.assertEqual(len(exact), 11)
        self.assertEqual(len(phrase), 3)
        self.assertEqual(
            {r["negative"] for r in phrase},
            {"drain cleaning", "emergency plumber", "plumber austin"},
        )
        drain = next(r for r in phrase if r["negative"] == "drain cleaning")
        self.assertEqual(drain["wasted_cost"], "150.0")
        self.assertEqual(drain["terms_count"], "2")
        self.assertEqual(drain["evidence_terms"], "cheap drain cleaning jobs; drain cleaning price")
        terms = {r["negative"] for r in exact}
        self.assertIn("plumber", terms)
        self.assertIn("sewer line repair", terms)
        self.assertNotIn("plumber salary", terms)
        self.assertNotIn("plumbing course online", terms)
        self.assertEqual(exact[0]["negative"], "plumber")
        self.assertEqual(
            self.report["already_covered"],
            [
                {"covered_by": "plumber salary", "match_type": "Exact", "negative": "plumber salary"},
                {"covered_by": "plumbing course online", "match_type": "Exact", "negative": "plumbing course online"},
            ],
        )

    def test_outputs_are_deterministic(self):
        second = Path(self.tmp.name) / "out2"
        r = run_cli(
            "negatives", str(SAMPLE), "--existing", str(EXISTING), "--out", str(second)
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in (
            "recommended_negatives.csv",
            "flagged_terms.csv",
            "clean_terms.csv",
            "report.json",
        ):
            self.assertEqual(
                (self.out / name).read_bytes(), (second / name).read_bytes(), name
            )

    def test_strict_exits_one_when_flagged_rows_or_warnings_remain(self):
        strict_out = Path(self.tmp.name) / "strict"
        r = run_cli(
            "negatives", str(SAMPLE), "--out", str(strict_out), "--strict"
        )
        self.assertEqual(r.returncode, 1)
        self.assertTrue((strict_out / "report.json").is_file())


class AuditAndInputTest(unittest.TestCase):
    def test_audit_prints_report_and_writes_nothing(self):
        r = run_cli("audit", str(SAMPLE), "--existing", str(EXISTING))
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["flagged_rows"], 13)
        self.assertEqual(report["exact_recommendations"], 11)
        self.assertEqual(report["phrase_recommendations"], 3)

    def test_audit_reads_json_and_stdin(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "terms.json"
            path.write_text(
                json.dumps([
                    {"query": "wasted term", "cost": "30", "conversions": "0", "clicks": "1", "impressions": "10"},
                    {"query": "cheap term", "cost": "5", "conversions": "0", "clicks": "1", "impressions": "10"},
                    {"query": "converting term", "cost": "50", "conversions": "1", "clicks": "10", "impressions": "100"},
                ]),
                encoding="utf-8",
            )
            r = run_cli("audit", str(path))
            self.assertEqual(r.returncode, 0, r.stderr)
            report = json.loads(r.stdout)
            self.assertEqual(report["rows_accepted"], 3)
            self.assertEqual(report["flagged_rows"], 1)
            self.assertEqual(report["recommended_negatives"][0]["negative"], "wasted term")
        stdin = "search_term,cost,conversions\nzero spend,40,0\n"
        r = run_cli("audit", "-", stdin_text=stdin)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["flagged_rows"], 1)

    def test_thresholds_can_remove_every_flag(self):
        r = run_cli(
            "audit", str(SAMPLE),
            "--min-cost", "500", "--max-cpa", "1000", "--min-impressions", "100000",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["flagged_rows"], 0)
        self.assertEqual(report["recommended_negatives"], [])

    def test_missing_search_term_column_is_a_clean_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("campaign,cost\nBrand,12\n", encoding="utf-8")
            r = run_cli("audit", str(path))
            self.assertEqual(r.returncode, 2)
            self.assertIn("search term column", r.stderr)


class CroTest(unittest.TestCase):
    def test_sample_landing_page_scores_one_hundred(self):
        r = run_cli("cro", str(LANDING))
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["status"], "strong")
        self.assertEqual(report["findings"], [])
        self.assertEqual(len(report["checks"]), 10)

    def test_weak_page_lists_the_failed_checks_and_strict_exits_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "weak.html"
            path.write_text(
                "<html><head><title>x</title></head><body><h1>One</h1><h1>Two</h1>"
                "<form><input type='text'></form></body></html>",
                encoding="utf-8",
            )
            r = run_cli("cro", str(path), "--strict")
            self.assertEqual(r.returncode, 1)
            report = json.loads(r.stdout)
            self.assertEqual(report["score"], 20)
            self.assertEqual(report["status"], "weak")
            self.assertIn("single_h1", report["findings"])
            self.assertIn("meta_description", report["findings"])
            self.assertNotIn("short_form", report["findings"])
            self.assertNotIn("image_alts", report["findings"])

    def test_cro_can_write_json_to_a_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cro.json"
            r = run_cli("cro", str(LANDING), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["score"], 100)

    def test_primary_cta_accepts_a_style_hook_without_cta_wording(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hook.html"
            path.write_text(
                "<html><head><title>Landing page title</title>"
                "<meta name=\"description\" content=\"" + "x" * 60 + "\">"
                "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
                "</head><body><h1>One</h1><p>Privacy policy and guarantee.</p>"
                "<a class=\"btn-primary\" href=\"/next\">Continue</a>"
                "<a href=\"mailto:a@example.com\">Support</a>"
                "<script type=\"application/ld+json\">{}</script></body></html>",
                encoding="utf-8",
            )
            r = run_cli("cro", str(path))
            self.assertEqual(r.returncode, 0, r.stderr)
            report = json.loads(r.stdout)
            cta = next(c for c in report["checks"] if c["name"] == "primary_cta")
            self.assertTrue(cta["passed"], cta)
            self.assertEqual(report["score"], 100)

    def test_the_starter_page_passes_its_own_cro_audit(self):
        r = run_cli("cro", str(PAGE))
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["score"], 100)


class PaybackTest(unittest.TestCase):
    def test_default_payback_matches_the_pack_defaults(self):
        self.assertEqual(
            negkw.payback(),
            {
                "hours_saved_monthly": 14.0,
                "hourly_rate_usd": 65.0,
                "replaced_saas_monthly_usd": 0.0,
                "pack_price_usd": 69.0,
                "monthly_time_value_usd": 910.0,
                "monthly_benefit_usd": 910.0,
                "payback_days": 2.31,
                "first_year_net_usd": 10851.0,
            },
        )

    def test_cli_matches_function_and_accepts_overrides(self):
        r = run_cli("payback")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), negkw.payback())
        custom = negkw.payback(
            Decimal("10"), Decimal("50"), Decimal("100"), Decimal("200")
        )
        self.assertEqual(custom["monthly_time_value_usd"], 500.0)
        self.assertEqual(custom["monthly_benefit_usd"], 600.0)
        self.assertEqual(custom["payback_days"], 10.15)
        self.assertEqual(custom["first_year_net_usd"], 7000.0)


class DocsAndSeoTest(unittest.TestCase):
    def test_no_em_or_en_dashes_in_published_prose(self):
        for path in (
            STARTER / "README.md", STARTER / "SKILL.md", STARTER / "llms.txt", PAGE,
        ):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, path.name)
            self.assertNotIn("\u2013", text, path.name)

    def test_paid_pack_attribution_is_present_with_utm_and_price(self):
        for path in (
            STARTER / "README.md", STARTER / "SKILL.md", STARTER / "llms.txt", PAGE,
        ):
            text = path.read_text(encoding="utf-8")
            self.assertIn(PACK_URL, text, path.name)
            self.assertIn("utm_source=", text, path.name)
            self.assertIn("$69", text, path.name)
            self.assertIn(GUIDE_URL, text, path.name)

    def test_readme_states_match_the_cli(self):
        readme = (STARTER / "README.md").read_text(encoding="utf-8")
        self.assertIn('"accepted": 21, "exact_candidates": 11', readme)
        self.assertIn('"flagged": 13', readme)
        self.assertIn('"phrase_candidates": 3', readme)
        self.assertIn('"rows_read": 22', readme)
        self.assertIn('"warnings_count": 2', readme)
        self.assertIn("$1,494.00", readme)
        self.assertIn("$910.00", readme)
        self.assertIn("2.31 days", readme)
        self.assertIn("$10,851.00", readme)
        self.assertIn("MIT", readme)
        self.assertTrue((STARTER / "LICENSE").is_file())
        self.assertTrue((STARTER / "pyproject.toml").is_file())

    def test_skill_md_has_valid_frontmatter(self):
        text = (STARTER / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        front = m.group(1)
        self.assertIn("name: paid-search-neg-keyword-cro-pack", front)
        self.assertRegex(front, r"description: .{40,}")

    def test_page_has_seo_metadata_one_h1_and_structured_data(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1)
        self.assertRegex(html, r"<title>[^<]{20,80}</title>")
        self.assertRegex(html, r'<meta name="description" content="[^"]{80,200}"')
        self.assertIn(
            '<link rel="canonical" href="https://benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack/">',
            html,
        )
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertNotRegex(html, r"fonts\.googleapis|fonts\.gstatic|<script src=\"http")
        blocks = re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', html, re.S
        )
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = {node["@type"]: node for node in data["@graph"]}
        self.assertEqual(
            set(types), {"WebPage", "SoftwareApplication", "HowTo", "FAQPage"}
        )
        app = types["SoftwareApplication"]
        self.assertEqual(app["offers"]["price"], "0")
        self.assertEqual(app["offers"]["priceCurrency"], "USD")
        self.assertIn(
            "github.com/benthepythondev00/benthepythondev00.github.io", app["codeRepository"]
        )
        self.assertEqual(len(types["HowTo"]["step"]), 3)
        faqs = types["FAQPage"]["mainEntity"]
        self.assertEqual(len(faqs), 5)
        for faq in faqs:
            self.assertIn(faq["name"], html)
        self.assertNotIn('"@type": "Product"', html)

    def test_every_relative_link_on_the_page_resolves_to_a_committed_file(self):
        html = PAGE.read_text(encoding="utf-8")
        hrefs = re.findall(r'(?:href|src)="([^"#]+)"', html)
        checked = 0
        for href in hrefs:
            if href.startswith(("http://", "https://", "mailto:", "//", "data:")):
                continue
            if href.startswith("/"):
                target = (ROOT / href.lstrip("/")).resolve()
            else:
                target = (PAGE.parent / href.split("?")[0]).resolve()
            self.assertTrue(target.exists(), f"broken relative link {href}")
            self.assertTrue(str(target).startswith(str(ROOT.resolve())), href)
            checked += 1
        self.assertGreaterEqual(checked, 6)

    def test_llms_txt_and_page_facts_agree(self):
        llms = (STARTER / "llms.txt").read_text(encoding="utf-8")
        for needle in (
            "https://benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack/",
            "recommended_negatives.csv",
            "flagged_terms.csv",
            "clean_terms.csv",
            "report.json",
            "No scraping",
            "deterministic",
            "$1,494.00",
            "11 exact",
            "3 phrase",
        ):
            self.assertIn(needle, llms)
        self.assertNotIn("four conditions", llms)
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("22 rows", html)
        self.assertIn("13", html)
        self.assertIn("Exact recommendations</td><td>11", html)
        self.assertIn("Phrase recommendations</td><td>3", html)

    def test_page_has_self_hosted_fonts_and_dark_mode_tokens(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn('@font-face{font-family:"IBM Plex Sans"', html)
        self.assertIn('@font-face{font-family:"IBM Plex Mono"', html)
        self.assertIn("@media (prefers-color-scheme: dark)", html)
        self.assertIn("color-scheme:light dark", html)
        for font in (
            "ibm-plex-sans-latin-400-normal.woff2",
            "ibm-plex-sans-latin-600-normal.woff2",
            "ibm-plex-mono-latin-400-normal.woff2",
        ):
            self.assertTrue((STARTER / "fonts" / font).is_file(), font)
            self.assertIn(f"fonts/{font}", html)

    def test_page_avoids_the_qa_flagged_ai_slop_patterns(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertNotIn("linear-gradient", html)
        self.assertNotIn("radial-gradient", html)
        self.assertNotIn("text-transform:uppercase", html)
        self.assertNotIn("letter-spacing:.09em", html)
        self.assertNotRegex(html, r"FREE OSS STARTER|&middot; MIT &middot;")
        self.assertNotIn("box-shadow", html)
        h1 = re.search(r"<h1>(.*?)</h1>", html, re.S).group(1)
        self.assertLessEqual(len(h1), 36)
        self.assertIn("negkw-ops", h1)
        # Mobile tables keep horizontal scroll inside the wrapper; identifiers never break mid-word.
        self.assertIn(".table-wrap{overflow-x:auto", html)
        self.assertIn("td code,th code{white-space:nowrap}", html)
        self.assertIn("table{width:100%;min-width:680px", html)
        self.assertNotIn("overflow-wrap:anywhere", html)
        self.assertNotIn("table{min-width:0", html)
        self.assertNotIn("min-width:0;font-size:13px", html)

    def test_page_has_gtm_and_first_party_attribution_forwarding(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn('<script src="attrib.js"></script>', html)
        attrib = (STARTER / "attrib.js").read_text(encoding="utf-8")
        for needle in (
            "gclid",
            "fbclid",
            "utm_source",
            "utm_medium",
            "utm_campaign",
            "utm_term",
            "utm_content",
            "lr_touch",
            "localStorage",
            "sessionStorage",
            "document.cookie",
            "a[data-gumroad-checkout]",
            "u.searchParams.set(k, t[k])",
        ):
            self.assertIn(needle, attrib)
        self.assertRegex(attrib, r"closest\('a\[data-gumroad-checkout\]'\)")
        checkout_links = re.findall(
            r"<a\b[^>]*data-gumroad-checkout[^>]*>", html
        )
        self.assertGreaterEqual(len(checkout_links), 3)
        for link in checkout_links:
            self.assertIn('data-pack-slug="paid-search-negative-keyword-cro-pack"', link)
            self.assertIn('data-pack-price="69"', link)


if __name__ == "__main__":
    unittest.main()
