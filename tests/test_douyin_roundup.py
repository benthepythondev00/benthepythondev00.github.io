"""Tests for the Douyin video downloader ops n8n comparison roundup guide and live verifier."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "roundups" / "best-douyin-video-downloader-ops-n8n-workflow-template"
README = DIR / "README.md"
FACTS = DIR / "facts.json"
VERIFY = DIR / "verify_live.py"
EXAMPLE = DIR / "example_export_rule.py"
LLMS = DIR / "llms.txt"
SAMPLE = DIR / "sample_400.csv"


class DouyinRoundupTest(unittest.TestCase):
    def test_required_files_exist(self):
        for path in (README, FACTS, VERIFY, EXAMPLE, LLMS, SAMPLE, DIR / "LICENSE"):
            self.assertTrue(path.is_file(), path)

    def test_disclosure_is_up_front_and_honest(self):
        text = README.read_text(encoding="utf-8")
        pos = text.find("Disclosure: I built and run")
        self.assertGreaterEqual(pos, 0)
        self.assertLess(pos, 500)
        self.assertIn("I earn money when you buy my kits", text)
        self.assertIn("No live data or vendor integration is included.", text)
        self.assertIn("no video downloader, bypass, or scraper is included.", text)
        self.assertIn("does not mention Douyin cookies", text)
        self.assertIn("Gumroad reports 0 ratings", text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn("5/5", text)
        self.assertNotIn("10/10", text)

    def test_no_slop_punctuation_or_hype_words(self):
        for path in (README, LLMS):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, path)
            self.assertNotIn("\u2013", text, path)
            lowered = text.lower()
            for word in ("delve", "seamless", "leverage", "game-changer", "game changer", "unlock"):
                self.assertNotIn(word, lowered, f"{word} in {path}")

    def test_all_facts_urls_are_in_readme_and_sources(self):
        facts = json.loads(FACTS.read_text(encoding="utf-8"))
        text = README.read_text(encoding="utf-8")
        urls = [item["url"] for item in facts["n8n_templates"]]
        urls += [facts["n8n_pricing"]["url"], facts["justoneapi"]["url"]]
        for repo in facts["github_repos"]:
            urls += [repo["url"], repo["raw_readme_url"]]
        urls.append(facts["openagentskill"]["blog_url"])
        urls += [item["url"] for item in facts["openagentskill"]["articles"]]
        urls += [item["url"] for item in facts["apify_actors"]]
        urls += [item["url"] for item in facts["gumroad_products"]]
        urls += [item["url"] for item in facts["owned_pages"]]
        urls += [item["url"] for item in facts["unavailable_sources"]]
        self.assertEqual(len(set(urls)), 25)
        for url in urls:
            self.assertIn(url, text, url)
        for item in facts["n8n_templates"]:
            self.assertIn(item["creator"], text)
            self.assertIn(item["title"], text)
        self.assertIn(facts["guide"]["disclosure"], text)

    def test_dry_run_and_examples_run_clean(self):
        runs = (
            (VERIFY, ["--dry-run"], "PASS dry-run"),
            (EXAMPLE, [], "PASS: example matches"),
            (EXAMPLE, ["--csv", str(SAMPLE), "--expect-sample"], "PASS: sample counts match"),
        )
        for script, extra, marker in runs:
            proc = subprocess.run(
                [sys.executable, str(script)] + extra,
                cwd=DIR, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn(marker, proc.stdout)

    def test_facts_prices_and_disclosure_match_repo_claims(self):
        facts = json.loads(FACTS.read_text(encoding="utf-8"))
        by_code = {item["code"]: item for item in facts["gumroad_products"]}
        self.assertEqual(by_code["uandnc"]["price_cents"], 5900)
        self.assertEqual(by_code["uandnc"]["file_bytes"], 11001)
        self.assertEqual(by_code["uandnc"]["file_count"], 2)
        self.assertEqual(by_code["vqblwh"]["price_cents"], 4900)
        self.assertEqual(by_code["vqblwh"]["file_bytes"], 9549)
        self.assertEqual(by_code["schtlh"]["price_cents"], 7900)
        self.assertEqual(by_code["schtlh"]["file_bytes"], 12223)
        self.assertEqual(by_code["zepsx"]["price_cents"], 9900)
        self.assertEqual(by_code["zepsx"]["file_bytes"], 12598)
        self.assertEqual(by_code["rdpjif"]["price_cents"], 12900)
        self.assertEqual(by_code["rdpjif"]["file_bytes"], 19730)
        self.assertEqual(by_code["ncfbzg"]["price_cents"], 7900)
        self.assertEqual(by_code["ncfbzg"]["file_bytes"], 14086)
        self.assertEqual({item["file_count"] for item in facts["gumroad_products"]}, {2})
        self.assertEqual({item["creator"] for item in facts["n8n_templates"]}, {"apisub001"})
        self.assertEqual(facts["guide"]["verified_on"], "2026-12-24")
        self.assertTrue(re.search(r"Last verified: 2026-12-24", README.read_text(encoding="utf-8")))
        self.assertEqual(len(facts["apify_actors"]), 5)
        self.assertEqual(facts["unavailable_sources"][0]["checked_http"], 403)


if __name__ == "__main__":
    unittest.main()
