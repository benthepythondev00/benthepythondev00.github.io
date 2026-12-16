"""Truth checks for the free craigslist-real-estate-ops-pack OSS starter (cl-ops).

Runs the committed CLI on the committed examples and checks the counts, warnings,
files, arithmetic, column aliases and documentation that a reader is told to expect.
"""
from __future__ import annotations

import csv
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
STARTER = ROOT / "oss" / "craigslist-real-estate-ops-pack"
CLI = STARTER / "craigslist_ops.py"
SAMPLE = STARTER / "examples" / "sample_listings.csv"
PACK_SAMPLE = STARTER / "examples" / "pack_schema_sample.csv"
PAGE = STARTER / "index.html"
README = STARTER / "README.md"
SKILL = STARTER / "SKILL.md"
LLMS = STARTER / "llms.txt"
PACK_URL = "https://benthepythondev.gumroad.com/l/vsdwj"


def load_module():
    spec = importlib.util.spec_from_file_location("craigslist_ops_starter", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


ops = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=STARTER,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


class ParsingTest(unittest.TestCase):
    def test_price_formats(self):
        self.assertEqual(ops.parse_price("$2,500/mo"), (Decimal("2500.00"), None))
        self.assertEqual(ops.parse_price("2,300/month"), (Decimal("2300.00"), None))
        self.assertEqual(ops.parse_price("1,200"), (Decimal("1200.00"), None))
        self.assertEqual(ops.parse_price("1450.50"), (Decimal("1450.50"), None))
        self.assertEqual(ops.parse_price(""), (None, None))
        self.assertEqual(ops.parse_price(None), (None, None))
        self.assertEqual(ops.parse_price("call for price"), (None, "invalid_price"))
        self.assertEqual(ops.parse_price("-100"), (None, "invalid_price"))
        self.assertEqual(ops.parse_price("$0"), (None, "invalid_price"))

    def test_bedroom_formats(self):
        self.assertEqual(ops.parse_bedrooms("studio"), (0, None))
        self.assertEqual(ops.parse_bedrooms("2 bd"), (2, None))
        self.assertEqual(ops.parse_bedrooms("1BR"), (1, None))
        self.assertEqual(ops.parse_bedrooms("2 bed"), (2, None))
        self.assertEqual(ops.parse_bedrooms(""), (None, None))
        self.assertEqual(ops.parse_bedrooms("many"), (None, "invalid_bedrooms"))

    def test_category_mapping(self):
        self.assertEqual(ops.map_category("apa"), ("rental", None))
        self.assertEqual(ops.map_category("roo"), ("rental", None))
        self.assertEqual(ops.map_category("rea"), ("sale", None))
        self.assertEqual(ops.map_category("fsbo"), ("sale", None))
        self.assertEqual(ops.map_category(None), ("other", None))
        self.assertEqual(ops.map_category(""), ("other", None))
        self.assertEqual(ops.map_category("weird"), ("other", "unknown_category"))

    def test_timestamp_and_currency(self):
        self.assertEqual(ops.parse_timestamp("2026-12-11T08:30:00-08:00"), ("2026-12-11T16:30:00Z", None))
        self.assertEqual(ops.parse_timestamp("2026-12-10"), ("2026-12-10T00:00:00Z", None))
        self.assertEqual(ops.parse_timestamp("not-a-date"), (None, "invalid_timestamp"))
        self.assertEqual(ops.parse_currency("usd"), ("USD", None))
        self.assertEqual(ops.parse_currency(""), ("USD", None))
        self.assertEqual(ops.parse_currency("US"), ("USD", "invalid_currency"))

    def test_url_key_normalizes_slash_scheme_and_fragment(self):
        self.assertEqual(ops.url_key("https://SFBay.craigslist.org/sfc/apa/1001.html/#top"), "sfbay.craigslist.org/sfc/apa/1001.html")
        self.assertEqual(ops.url_key("http://sfbay.craigslist.org/sfc/apa/1001.html/"), "sfbay.craigslist.org/sfc/apa/1001.html")

    def test_median_odd_and_even(self):
        self.assertEqual(ops.median_decimal([Decimal("1"), Decimal("3"), Decimal("2")]), Decimal("2.00"))
        self.assertEqual(ops.median_decimal([Decimal("1"), Decimal("2"), Decimal("3"), Decimal("4")]), Decimal("2.50"))

    def test_pct_and_lead_score(self):
        self.assertEqual(ops.pct_vs_median(Decimal("1650"), Decimal("2400")), -31.3)
        self.assertEqual(ops.pct_vs_median(Decimal("1100"), Decimal("2400")), -54.2)
        self.assertEqual(ops.pct_vs_median(Decimal("2500"), Decimal("2400")), 4.2)
        self.assertEqual(
            ops.lead_score(-31.3, "c", "u", 1, "n", "2026-12-10T00:00:00Z", "t", "rental"), 95
        )
        self.assertEqual(
            ops.lead_score(-60.0, "c", "u", 1, "n", "2026-12-10T00:00:00Z", "t", "rental"), 100
        )
        self.assertEqual(ops.lead_score(None, "", "", None, "", None, None, "other"), 0)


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
            for line in (self.out / "listings.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.by_id = {r["listing_id"]: r for r in self.records}
        self.webhook = json.loads((self.out / "n8n_webhook.json").read_text(encoding="utf-8"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_is_the_documented_sample_run(self):
        self.assertEqual(self.summary, {
            "accepted": 19,
            "deals": 1,
            "duplicates": 2,
            "out": str(self.out),
            "rows_read": 21,
            "scam_flags": 1,
            "warnings_count": 4,
        })

    def test_counts_match_the_rows(self):
        self.assertEqual(self.report["rows_read"], 21)
        self.assertEqual(self.report["accepted"], 19)
        self.assertEqual(self.report["duplicates"], 2)
        self.assertEqual(self.report["warning_counts"], {
            "invalid_price": 2,
            "invalid_timestamp": 1,
            "unknown_category": 1,
        })
        self.assertEqual(self.report["category_counts"], {"other": 1, "rental": 17, "sale": 1})
        self.assertEqual(self.report["currency_counts"], {"USD": 19})
        self.assertEqual(self.report["deal_count"], 1)
        self.assertEqual(self.report["scam_flag_count"], 1)
        self.assertEqual(len(self.records), 19)

    def test_median_groups_are_the_documented_values(self):
        self.assertEqual(self.report["median_groups"], {
            "Castro, sfbay | 2 bd": {"comps": 5, "median": "3200.00"},
            "Mission District, sfbay | 1 bd": {"comps": 7, "median": "2400.00"},
            "sfbay | 2 bd": {"comps": 6, "median": "3150.00"},
        })
        self.assertEqual(self.by_id["CL-1001"]["group_median"], "2400.00")
        self.assertEqual(self.by_id["CL-1001"]["price_vs_median_pct"], 4.2)
        self.assertEqual(self.by_id["CL-BAD4"]["median_group"], "sfbay | 2 bd")
        self.assertEqual(self.by_id["CL-BAD4"]["price_vs_median_pct"], -1.6)

    def test_deal_and_scam_flags(self):
        self.assertEqual(self.webhook["count"], 1)
        self.assertEqual(self.webhook["deal_threshold_pct"], -20.0)
        self.assertEqual([d["listing_id"] for d in self.webhook["deals"]], ["CL-1006"])
        self.assertEqual(self.webhook["deals"][0]["price"], "1650.00")
        self.assertEqual(self.webhook["deals"][0]["price_vs_median_pct"], -31.3)
        self.assertEqual(self.webhook["deals"][0]["lead_score"], 95)
        scam = self.by_id["CL-1007"]
        self.assertTrue(scam["possible_scam"])
        self.assertFalse(scam["is_deal"])
        self.assertEqual(scam["price_vs_median_pct"], -54.2)
        self.assertEqual(scam["lead_score"], 100)
        self.assertEqual(self.by_id["CL-1001"]["lead_score"], 70)
        self.assertFalse(self.by_id["CL-1001"]["is_deal"])

    def test_duplicates_file_lists_both_rules(self):
        rows = list(csv.DictReader(io.StringIO((self.out / "duplicates.csv").read_text(encoding="utf-8"))))
        self.assertEqual(
            [(r["Row"], r["Listing ID"], r["Duplicate Of"], r["Reason"]) for r in rows],
            [("13", "CL-1001", "CL-1001", "url"), ("14", "CL-1002", "CL-1002", "listing_id")],
        )

    def test_bad_values_are_flagged_not_crashed(self):
        self.assertIsNone(self.by_id["CL-BAD1"]["price"])
        self.assertIsNone(self.by_id["CL-BAD2"]["price"])
        self.assertEqual(self.by_id["CL-BAD3"]["category"], "other")
        self.assertEqual(self.by_id["CL-BAD3"]["bedrooms"], 0)
        self.assertIsNone(self.by_id["CL-BAD4"]["posted_at"])
        self.assertIsNone(self.by_id["CL-BAD5"]["bedrooms"])
        self.assertEqual(self.by_id["CL-1003"]["posted_at"], "2026-12-11T16:30:00Z")
        codes = {(w["row"], w["code"]) for w in self.report["warnings"]}
        self.assertEqual(codes, {
            (17, "invalid_price"), (18, "invalid_price"),
            (19, "unknown_category"), (20, "invalid_timestamp"),
        })

    def test_notion_csv_headers_and_counts(self):
        rows = list(csv.DictReader(io.StringIO((self.out / "notion.csv").read_text(encoding="utf-8"))))
        self.assertEqual(len(rows), 19)
        self.assertEqual(list(rows[0].keys()), [
            "Listing ID", "Title", "Price", "Currency", "Bedrooms", "Neighborhood",
            "Category", "Price vs Median %", "Lead Score", "Deal", "Possible Scam",
            "Posted At", "URL",
        ])
        deal = next(r for r in rows if r["Listing ID"] == "CL-1006")
        self.assertEqual(deal["Deal"], "yes")
        self.assertEqual(deal["Price vs Median %"], "-31.3")
        self.assertEqual(deal["Lead Score"], "95")

    def test_output_is_deterministic(self):
        out2 = Path(self.tmp.name) / "out2"
        r = run_cli("normalize", str(SAMPLE), "--out", str(out2))
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("listings.jsonl", "n8n_webhook.json", "notion.csv", "duplicates.csv", "report.json"):
            self.assertEqual(
                (self.out / name).read_bytes(), (out2 / name).read_bytes(), f"{name} differs"
            )

    def test_strict_exits_non_zero_on_warnings(self):
        r = run_cli("audit", str(SAMPLE), "--strict")
        self.assertEqual(r.returncode, 1)
        r = run_cli("audit", str(PACK_SAMPLE), "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_deal_threshold_override(self):
        out3 = Path(self.tmp.name) / "out3"
        r = run_cli("normalize", str(SAMPLE), "--out", str(out3), "--deal-threshold", "-35")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["deals"], 0)

    def test_audit_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            before = set(Path(tmp).iterdir())
            r = run_cli("audit", str(SAMPLE))
            self.assertEqual(r.returncode, 0, r.stderr)
            report = json.loads(r.stdout)
            self.assertEqual(report["accepted"], 19)
            self.assertEqual(set(Path(tmp).iterdir()), before)


class PackSchemaAndInputTest(unittest.TestCase):
    def test_pack_schema_sample_maps_cleanly(self):
        r = run_cli("audit", str(PACK_SAMPLE))
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["rows_read"], 6)
        self.assertEqual(report["accepted"], 6)
        self.assertEqual(report["warnings_count"], 0)
        self.assertEqual(report["deal_count"], 0)
        self.assertEqual(report["category_counts"], {"other": 6})

    def test_json_input_and_stdin(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = [{
                "id": "J-1",
                "entity_name": "JSON rental",
                "metric_value": "2000",
                "currency": "usd",
                "captured_at": "2026-12-01T00:00:00Z",
                "category": "apa",
                "bedrooms": "1 bd",
                "neighborhood": "Mission",
                "city": "sfbay",
            }]
            payload = json.dumps({"rows": rows})
            r = run_cli("audit", "-", stdin_text=payload)
            self.assertEqual(r.returncode, 0, r.stderr)
            report = json.loads(r.stdout)
            self.assertEqual(report["accepted"], 1)
            self.assertEqual(report["category_counts"], {"rental": 1})
            path = Path(tmp) / "rows.json"
            path.write_text(json.dumps(rows), encoding="utf-8")
            r = run_cli("audit", str(path))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["accepted"], 1)

    def test_invalid_bedrooms_and_currency_warn(self):
        payload = json.dumps([{
            "title": "Odd row", "price": "2000", "bedrooms": "many", "currency": "US",
            "category": "apa", "neighborhood": "Mission", "city": "sfbay",
        }])
        r = run_cli("audit", "-", stdin_text=payload)
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["warning_counts"], {"invalid_bedrooms": 1, "invalid_currency": 1})

    def test_title_price_fallback_dedupe(self):
        payload = json.dumps([
            {"title": "Same flat", "price": "2000", "neighborhood": "Mission", "category": "apa"},
            {"title": "same flat", "price": "2000", "neighborhood": "Mission", "category": "apa"},
        ])
        r = run_cli("audit", "-", stdin_text=payload)
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["accepted"], 1)
        self.assertEqual(report["duplicates"], 1)

    def test_payback_defaults(self):
        r = run_cli("payback")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["weekly_time_value_usd"], "375.00")
        self.assertEqual(result["monthly_time_value_usd"], "1625.00")
        self.assertEqual(result["payback_days"], "1.85")
        self.assertEqual(result["first_year_net_usd"], "19401.00")
        self.assertEqual(result["assumptions"]["pack_price_usd"], "99.00")

    def test_payback_overrides(self):
        r = run_cli("payback", "--hours-saved-weekly", "10", "--hourly-rate", "100", "--pack-price", "200")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["weekly_time_value_usd"], "1000.00")
        self.assertEqual(result["first_year_net_usd"], "51800.00")

    def test_version(self):
        r = run_cli("--version")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("cl-ops 1.0.0", r.stdout)


class _LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.ids = set()
        self.images = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.hrefs.append(attrs["href"])
        if tag == "img" and attrs.get("src"):
            self.images.append(attrs["src"])
        if attrs.get("id"):
            self.ids.add(attrs["id"])


class PageDocumentationTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.readme = README.read_text(encoding="utf-8")
        self.skill = SKILL.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_metadata_and_structured_data(self):
        self.assertIn("<title>Free Craigslist Real Estate Ops CLI (Python) | cl-ops Starter</title>", self.html)
        self.assertIn('rel="canonical" href="https://benthepythondev00.github.io/oss/craigslist-real-estate-ops-pack/"', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertEqual(self.html.count("<h1"), 1)
        self.assertIn("application/ld+json", self.html)
        start = self.html.index("application/ld+json")
        json_start = self.html.index("{", start)
        json_end = self.html.index("</script>", json_start)
        data = json.loads(self.html[json_start:json_end])
        by_type = {node["@type"]: node for node in data["@graph"]}
        self.assertEqual(set(by_type), {"WebPage", "SoftwareApplication", "HowTo", "FAQPage"})
        self.assertEqual(by_type["SoftwareApplication"]["offers"]["price"], "0")
        self.assertEqual(len(by_type["HowTo"]["step"]), 3)
        self.assertEqual(len(by_type["FAQPage"]["mainEntity"]), 5)
        self.assertEqual(self.html.count("<details>"), 5)

    def test_page_carries_real_sample_numbers_and_attribution(self):
        text = self.html
        for needle in (
            "python3 craigslist_ops.py normalize examples/sample_listings.csv --out out",
            '"accepted": 19, "deals": 1, "duplicates": 2',
            "19 of 21 rows",
            "$2,400.00", "$3,200.00", "$3,150.00",
            "-31.3%", "-54.2%", "1.85 days", "$19,401.00",
            "$99",
        ):
            self.assertIn(needle, text)
        self.assertIn(
            PACK_URL + "?utm_source=github_oss&amp;utm_medium=docs_page&amp;utm_campaign=factory_bundles",
            text,
        )
        self.assertNotIn("undefined", text)
        self.assertNotIn("NaN", text)

    def test_page_ships_gtm_attribution_and_self_hosted_fonts(self):
        self.assertIn("GTM-PQG7BMFT", self.html)
        self.assertNotIn("fonts.googleapis.com", self.html)
        self.assertNotIn("fonts.gstatic.com", self.html)
        self.assertIn('<script src="attrib.js"></script>', self.html)
        self.assertIn('<script src="sample.js"></script>', self.html)
        self.assertGreaterEqual(self.html.count("data-gumroad"), 3)
        font_urls = set(re.findall(r'url\((fonts/[^)]+)\)', self.html))
        self.assertGreaterEqual(len(font_urls), 3)
        for rel in font_urls:
            target = STARTER / rel
            self.assertTrue(target.is_file(), f"missing font {rel}")
            self.assertGreater(target.stat().st_size, 1000, rel)
        for script in ("attrib.js", "sample.js"):
            self.assertTrue((STARTER / script).is_file(), script)

    def test_embedded_sample_data_matches_cli_output(self):
        html = self.html
        marker = '<script type="application/json" id="cl-sample-data">'
        self.assertIn(marker, html)
        body = html[html.index(marker) + len(marker):html.index("</script>", html.index(marker))]
        embedded = json.loads(body)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            r = run_cli("normalize", str(SAMPLE), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            report = json.loads((out / "report.json").read_text(encoding="utf-8"))
            expected_rows = [
                json.loads(line)
                for line in (out / "listings.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
        for key in ("rows_read", "accepted", "duplicates", "warnings_count", "deal_count", "scam_flag_count"):
            self.assertEqual(embedded["summary"][key], report[key], key)
        self.assertEqual(embedded["median_groups"], report["median_groups"])
        self.assertEqual(embedded["rows"], expected_rows)

    def test_responsive_tables_carry_mobile_labels_and_no_min_width(self):
        html = self.html
        self.assertNotIn("min-width:520px", html)
        self.assertNotIn("min-width:540px", html)
        tables = re.findall(r'<table class="responsive">(.*?)</table>', html, re.S)
        self.assertGreaterEqual(len(tables), 6)
        for table in tables:
            for row in re.findall(r"<tr>(.*?)</tr>", table, re.S):
                if "<th" in row:
                    continue
                cells = re.findall(r"<td\b[^>]*>", row)
                self.assertTrue(cells, row)
                for cell in cells:
                    self.assertIn("data-label=", cell, cell)

    def test_attribution_script_forwards_click_params_to_gumroad(self):
        script = STARTER / "attrib.js"
        harness = r"""
const fs = require('fs');
const src = fs.readFileSync(process.argv[1], 'utf8');
const store = {};
const win = {
  location: { search: '?gclid=qa_probe_gclid_123&utm_source=google&utm_medium=cpc&utm_campaign=qa_test' },
  localStorage: {
    getItem(k) { return Object.prototype.hasOwnProperty.call(store, k) ? store[k] : null; },
    setItem(k, v) { store[k] = String(v); },
  },
};
new Function('window', src)(win);
const attrs = win.CraigslistAttrib;
const captured = attrs.captureAttribution();
const url = attrs.decorateGumroadUrl('https://benthepythondev.gumroad.com/l/vsdwj?utm_source=github_oss&utm_medium=docs_page&utm_campaign=factory_bundles');
console.log(JSON.stringify({ captured, url, second: attrs.decorateGumroadUrl('https://benthepythondev.gumroad.com/l/vsdwj?utm_source=github_oss&utm_medium=docs_page&utm_campaign=factory_bundles'), other: attrs.decorateGumroadUrl('https://example.com/x?gclid=keep') }));
"""
        r = subprocess.run(["node", "-e", harness, str(script)], capture_output=True, text=True, check=True)
        out = json.loads(r.stdout)
        self.assertEqual(out["captured"]["gclid"], "qa_probe_gclid_123")
        self.assertIn("gclid=qa_probe_gclid_123", out["url"])
        self.assertIn("utm_source=google", out["url"])
        self.assertIn("utm_campaign=qa_test", out["url"])
        self.assertEqual(out["second"], out["url"])
        self.assertEqual(out["other"], "https://example.com/x?gclid=keep")

    def test_relative_links_resolve_to_committed_files(self):
        parser = _LinkCollector()
        parser.feed(self.html)
        self.assertEqual(parser.images, [])
        for href in parser.hrefs:
            if href.startswith("#"):
                self.assertIn(href[1:], parser.ids, f"missing anchor target {href}")
            elif href.startswith("/") or href.startswith("http"):
                continue
            else:
                target = STARTER / href
                self.assertTrue(target.exists(), f"missing linked file {href}")

    def test_readme_skill_llms_carry_pack_attribution(self):
        for label, doc in (("README", self.readme), ("SKILL", self.skill), ("LLMS", self.llms)):
            self.assertIn(PACK_URL, doc, label)
            self.assertIn("$99", doc, label)
            self.assertIn("craigslist_ops.py", doc, label)
            self.assertNotIn("\u2014", doc, label)
            self.assertNotIn("\u2013", doc, label)
        self.assertIn("21 rows read, 19 accepted", self.llms)
        self.assertIn("21 rows", self.readme)
        self.assertIn("CL-1006", self.readme)

    def test_sample_csv_row_count(self):
        rows = list(csv.DictReader(io.StringIO(SAMPLE.read_text(encoding="utf-8"))))
        self.assertEqual(len(rows), 21)
        pack_rows = list(csv.DictReader(io.StringIO(PACK_SAMPLE.read_text(encoding="utf-8"))))
        self.assertEqual(len(pack_rows), 6)
        self.assertEqual(list(pack_rows[0].keys()), ["id", "entity_name", "metric_value", "currency", "captured_at"])


if __name__ == "__main__":
    unittest.main()
