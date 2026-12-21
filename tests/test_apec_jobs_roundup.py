"""Tests for the APEC Jobs Ops n8n comparison roundup guide and live verifier."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "roundups" / "best-apec-jobs-ops-n8n-workflow-template"
README = DIR / "README.md"
FACTS = DIR / "facts.json"
VERIFY = DIR / "verify_live.py"
EXAMPLE = DIR / "example_change_rule.py"
LLMS = DIR / "llms.txt"


class ApecJobsRoundupTest(unittest.TestCase):
    def test_required_files_exist(self):
        for path in (README, FACTS, VERIFY, EXAMPLE, LLMS, DIR / "LICENSE"):
            self.assertTrue(path.is_file(), path)

    def test_disclosure_is_up_front_and_honest(self):
        text = README.read_text(encoding="utf-8")
        pos = text.find("Disclosure: I built and run")
        self.assertGreaterEqual(pos, 0)
        self.assertLess(pos, 500)
        self.assertIn("I earn money when you buy my kits", text)
        self.assertIn("No live data or vendor integration is included.", text)
        self.assertIn("does not mention APEC.fr", text)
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
        urls.append(facts["n8n_pricing"]["url"])
        urls.extend(item["url"] for item in facts["gumroad_products"])
        self.assertEqual(len(urls), 12)
        for url in urls:
            self.assertIn(url, text, url)
        for item in facts["n8n_templates"]:
            self.assertIn(item["creator"], text)
            self.assertIn(item["title"], text.replace(" (n8n", "\n(n8n"))
        self.assertIn(facts["guide"]["disclosure"], text)

    def test_dry_run_and_example_run_clean(self):
        for script, marker in ((VERIFY, "PASS dry-run"), (EXAMPLE, "PASS: example matches")):
            proc = subprocess.run(
                [sys.executable, str(script)] + (["--dry-run"] if script == VERIFY else []),
                cwd=DIR, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn(marker, proc.stdout)

    def test_facts_prices_and_disclosure_match_repo_claims(self):
        facts = json.loads(FACTS.read_text(encoding="utf-8"))
        by_code = {item["code"]: item for item in facts["gumroad_products"]}
        self.assertEqual(by_code["schtlh"]["price_cents"], 7900)
        self.assertEqual(by_code["schtlh"]["file_bytes"], 6651)
        self.assertEqual(by_code["vqblwh"]["price_cents"], 4900)
        self.assertEqual(by_code["zepsx"]["price_cents"], 9900)
        self.assertEqual(by_code["rdpjif"]["price_cents"], 12900)
        self.assertEqual(by_code["ncfbzg"]["price_cents"], 7900)
        self.assertEqual({item["updated"] for item in facts["n8n_templates"]}, {
            "2026-11-10", "2026-11-02", "2026-03-13", "2026-02-26", "2026-08-25", "2026-04-14",
        })
        self.assertTrue(re.search(r"Last verified: 2026-12-21", README.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
