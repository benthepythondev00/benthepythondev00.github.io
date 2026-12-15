"""Checks the free Creator UGC Sponsorship & Rate-Card Ops Pack OSS starter, its docs page and committed outputs."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-creator-ugc-sponsorship-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/scekld"
BUYER_GUIDE = "https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/"
PAGE_URL = "https://benthepythondev00.github.io/oss-creator-ugc-sponsorship-ops-pack/"


class LinkCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(ASSET / "ugc_rate_ops.py"), *args],
        cwd=ASSET,
        capture_output=True,
        text=True,
    )


class CreatorUgcOssStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_docs_page_is_noindex_and_has_required_discovery(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertEqual(html.count("<h1"), 1)
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        description = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
        self.assertLessEqual(len(title), 60)
        self.assertLessEqual(len(description), 165)
        self.assertIn("ugc sponsorship", description.lower())
        self.assertIn('"@type": "SoftwareSourceCode"', html)
        self.assertIn('"@type": "HowTo"', html)
        self.assertIn('"@type": "FAQPage"', html)
        self.assertIn(f'<link rel="canonical" href="{PAGE_URL}">', html)
        self.assertIn(PRODUCT_URL + "?utm_source=oss_starter", html)
        self.assertIn(BUYER_GUIDE, html)
        self.assertTrue((ASSET / "og.png").is_file())
        self.assertTrue((ASSET / "llms.txt").is_file())
        self.assertTrue((ASSET / "SKILL.md").is_file())
        self.assertTrue((ASSET / "README.md").is_file())
        self.assertTrue((ASSET / "LICENSE").is_file())

    def test_json_ld_parses_and_matches_docs(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        nodes = {node["@type"]: node for node in data["@graph"]}
        self.assertEqual(set(nodes), {"SoftwareSourceCode", "HowTo", "FAQPage"})
        source = nodes["SoftwareSourceCode"]
        self.assertEqual(source["license"], "https://opensource.org/licenses/MIT")
        self.assertEqual(source["offers"]["price"], "0")
        self.assertIn("oss-creator-ugc-sponsorship-ops-pack", source["codeRepository"])
        self.assertEqual(len(nodes["HowTo"]["step"]), 3)
        self.assertEqual(len(nodes["FAQPage"]["mainEntity"]), 5)
        self.assertEqual(html.count("<details"), 5)

    def test_relative_links_resolve_to_committed_files(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        parser = LinkCollector()
        parser.feed(html)
        checked = 0
        for href in parser.hrefs:
            if href.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = href.split("#", 1)[0]
            if not target:
                continue
            path = ASSET / target
            self.assertTrue(path.exists(), href)
            checked += 1
        self.assertGreaterEqual(checked, 10)

    def test_page_states_the_verified_truths(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        for expected in (
            "python3 ugc_rate_ops.py quote",
            '{"accepted": 20, "duplicates": 2, "out": "audit-out", "rows_read": 22, "warnings_count": 11}',
            "$1,521.97",
            "$760.99",
            "$760.98",
            "$1,411.40",
            "0.18 wks",
            "$16,877.80",
            "22 campaigns, 2 duplicates",
            "10 statuses",
            "examples/pack_schema_sample.csv",
        ):
            self.assertIn(expected, html)

    def test_committed_examples_match_cli_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "q"
            r = run_cli("quote", "--deliverable", "video=2", "--deliverable", "story=3", "--usage-days", "60", "--exclusivity-days", "30", "--rush", "--discount-pct", "10", "--agency-markup-pct", "15", "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(
                json.loads((out / "quote.json").read_text(encoding="utf-8")),
                json.loads((ASSET / "examples" / "sample_quote.json").read_text(encoding="utf-8")),
            )
            self.assertEqual(
                (out / "rate-card.md").read_text(encoding="utf-8"),
                (ASSET / "examples" / "sample-rate-card.md").read_text(encoding="utf-8"),
            )
            audit_out = Path(tmp) / "a"
            r = run_cli("audit", "examples/sample_campaigns.csv", "--out", str(audit_out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout), {"accepted": 20, "duplicates": 2, "out": str(audit_out), "rows_read": 22, "warnings_count": 11})
            self.assertEqual(
                json.loads((audit_out / "report.json").read_text(encoding="utf-8")),
                json.loads((ASSET / "examples" / "sample_report.json").read_text(encoding="utf-8")),
            )

    def test_payback_and_roi_truths(self):
        payback = json.loads(run_cli("payback").stdout)
        self.assertEqual((payback["monthly_value"], payback["payback_weeks"], payback["year1_net"]), ("1411.40", "0.18", "16877.80"))
        roi = json.loads(run_cli("roi", "--spend", "1200", "--revenue", "4800", "--margin", "0.6", "--views", "250000", "--conversions", "40").stdout)
        self.assertEqual((roi["roas"], roi["roi_pct"], roi["cpm"], roi["cpa"]), ("4.00", "140.00", "4.80", "30.00"))

    def test_readme_skill_llms_and_root_discovery_link_the_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$59", text)
            self.assertIn(BUYER_GUIDE, text)
            self.assertIn(PAGE_URL, text)
        self.assertIn("utm_source=oss_starter", readme)
        self.assertTrue(skill.startswith("---\nname: creator-ugc-sponsorship-ops\n"))
        self.assertIn("## When to use", skill)
        self.assertIn("## Input schema", skill)
        self.assertIn("## Rate-card rules", skill)
        self.assertIn("oss-creator-ugc-sponsorship-ops-pack", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("oss-creator-ugc-sponsorship-ops-pack", (ROOT / "llms.txt").read_text(encoding="utf-8"))

    def test_starter_is_absent_from_the_retired_page_list(self):
        guard = (ROOT / "scripts" / "retire_stale_copies.py").read_text(encoding="utf-8")
        self.assertNotIn("/oss-creator-ugc-sponsorship-ops-pack/", guard)


if __name__ == "__main__":
    unittest.main()
