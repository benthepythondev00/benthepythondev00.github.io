"""Checks the public OSS B2B Lead Enrichment Ops Pack starter bundle under oss-b2b-lead-enrichment-ops-pack/."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-b2b-lead-enrichment-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/rdpjif"
STARTER = "https://github.com/benthepythondev00/b2b-lead-enrichment-ops-pack-starter"
POSTMAN = "https://www.postman.com/benthepythondev0/b2b-lead-enrichment-ops-pack-starter/overview"
SKILLS = "https://www.skills.sh/benthepythondev00/b2b-lead-enrichment-ops-pack-starter/b2b-lead-enrichment-ops"
RAW = "https://raw.githubusercontent.com/benthepythondev00/b2b-lead-enrichment-ops-pack-starter/main/"


class B2BLeadEnrichmentOpsStarterTest(unittest.TestCase):
    def test_starter_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_bundle_contains_cli_docs_schemas_and_examples_without_web_ui(self):
        for rel in (
            "README.md",
            "SKILL.md",
            "skills/b2b-lead-enrichment-ops/SKILL.md",
            "llms.txt",
            "LICENSE",
            ".gitignore",
            "context7.json",
            "apis.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "lead_ops.py",
            "examples/accounts.csv",
            "examples/enrichment-results.csv",
            "templates/waterfall.json",
            "tests/test_lead_ops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/audit.yml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])
        self.assertEqual(list(ASSET.rglob("*.png")), [])

    def test_docs_link_live_product_starter_postman_and_skills_sh(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "b2b-lead-enrichment-ops" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        self.assertTrue(skill.startswith("---\nname: b2b-lead-enrichment-ops\n"))
        dead_docs = "benthepythondev00.github.io/oss-b2b-lead-enrichment-ops-pack"
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$129", text)
            self.assertIn(STARTER, text)
            self.assertIn(POSTMAN, text)
            self.assertNotIn(dead_docs, text)
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)
        self.assertIn(SKILLS, readme)
        self.assertIn(SKILLS, llms)
        self.assertIn("npx skills add benthepythondev00/b2b-lead-enrichment-ops-pack-starter", readme)
        self.assertIn("npx skills add benthepythondev00/b2b-lead-enrichment-ops-pack-starter", llms)
        self.assertIn("python3 lead_ops.py audit examples/accounts.csv", readme)
        self.assertIn("python3 lead_ops.py serve examples/accounts.csv --port 8765", llms)
        for name in (
            "openapi-3.1.json",
            "postman_collection.json",
            "SKILL.md",
            "context7.json",
            "apis.json",
        ):
            self.assertIn(RAW + name, llms)

    def test_schemas_and_manifests_parse_and_match_routes(self):
        openapi = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertEqual(
            set(openapi["paths"]),
            {"/accounts", "/accounts/{account_id}", "/summary", "/waterfall", "/schema", "/health"},
        )
        postman = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            postman["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        self.assertEqual(
            {item["name"] for item in postman["item"]},
            {
                "health",
                "schema",
                "accounts",
                "accounts_filtered",
                "account_detail",
                "summary",
                "waterfall",
                "waterfall_budget",
            },
        )
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        self.assertEqual(api["humanURL"], PRODUCT_URL)
        self.assertEqual(api["baseURL"], "http://127.0.0.1:8765")
        prop_urls = {prop["url"] for prop in api["properties"]}
        self.assertIn(RAW + "openapi-3.1.json", prop_urls)
        self.assertIn(RAW + "postman_collection.json", prop_urls)
        self.assertIn(POSTMAN, prop_urls)
        self.assertIn("https://github.com/benthepythondev00/b2b-lead-enrichment-ops-pack-starter#readme", prop_urls)
        self.assertNotIn("benthepythondev00.github.io/oss-b2b-lead-enrichment-ops-pack", json.dumps(apis))
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("lead_ops.py", " ".join(context7["rules"]))
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))

    def test_no_em_or_en_dashes_in_asset_prose_and_metadata(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_sample_csv_and_verified_cli_summary(self):
        sample = (ASSET / "examples" / "accounts.csv").read_text(encoding="utf-8")
        self.assertEqual(len(sample.strip().splitlines()), 25)
        self.assertTrue(sample.startswith("account_id,company_name,company_domain,contact_email"))
        result = subprocess.run(
            [sys.executable, str(ASSET / "lead_ops.py"), "audit", str(ASSET / "examples" / "accounts.csv")],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for line in (
            "- Input rows: 24",
            "- Unique accounts: 20",
            "- Duplicates merged: 4",
            "- Average completeness: 71.0 / 100",
            "- Status counts: VERIFIED 7, NEEDS_REVIEW 10, INCOMPLETE 3",
            "- Ready for CRM sync: 7",
        ):
            self.assertIn(line, result.stdout)

    def test_retired_host_guard_passes(self):
        result = subprocess.run(
            [sys.executable, "scripts/retire_stale_copies.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
