"""Checks the public OSS SaaS Onboarding & Billing Ops Pack starter folder and its committed outputs."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-saas-onboarding-billing-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/iaftw"
REPO_URL = "https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack"
POSTMAN = "https://www.postman.com/benthepythondev0/saas-onboarding-billing-ops-pack-starter/overview"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack/main/"
SKILLS = "https://www.skills.sh/benthepythondev00/oss-saas-onboarding-billing-ops-pack/saas-onboarding-billing-ops"


class OssSaasOnboardingBillingStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_folder_contains_cli_docs_schemas_and_examples_without_web_ui(self):
        for name in (
            "billingops.py",
            "README.md",
            "SKILL.md",
            "LICENSE",
            ".gitignore",
            "llms.txt",
            "apis.json",
            "context7.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "examples/self_serve_signups_sample.csv",
            "examples/expected_flags.csv",
            "examples/sample_observations.csv",
            "examples/pack_schema_sample.csv",
            "examples/onboarding_worksheet.csv",
            "examples/expected_reconciled.csv",
            "examples/time_budget_template.csv",
            "examples/sample_flags.csv",
            "examples/sample_review.json",
            "examples/sample_review_summary.md",
            "examples/sample_reconcile_report.json",
            "examples/sample_reconcile_summary.md",
            "tests/test_billingops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/saas-billing-review.yml",
        ):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertTrue((ASSET / "skills" / "saas-onboarding-billing-ops" / "SKILL.md").is_file())
        for pattern in (
            "*.html",
            "*.htm",
            "*.css",
            "*.scss",
            "*.jsx",
            "*.tsx",
            "*.vue",
            "*.svelte",
            "*.astro",
            "*.woff",
            "*.woff2",
            "*.png",
        ):
            self.assertEqual(list(ASSET.rglob(pattern)), [], pattern)

    def test_json_artifacts_parse_and_match_price_and_routes(self):
        spec = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(
            set(spec["paths"]),
            {
                "/health",
                "/schema",
                "/summary",
                "/observations",
                "/observations/{id}",
                "/series",
                "/changes",
            },
        )
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")

        collection = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in (
            "/health",
            "/schema",
            "/summary",
            "/observations",
            "/observations/{{id}}",
            "/series",
            "/changes",
        ):
            self.assertIn(route, raw_urls)

        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertIn(RAW + "openapi-3.1.json", json.dumps(apis))
        self.assertIn(POSTMAN, json.dumps(apis))

        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("billingops.py", json.dumps(context7))

    def test_docs_link_live_product_repo_postman_and_skills(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "saas-onboarding-billing-ops" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn("$89", text)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=agent_skill", skill)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertIn(POSTMAN, readme)
        self.assertIn(POSTMAN, llms)
        self.assertIn(SKILLS, readme)
        self.assertIn(SKILLS, llms)
        self.assertTrue(skill.startswith("---\nname: saas-onboarding-billing-ops\n"))
        for value in ("+20.00%", "-25.00%", "EUR 1,180", "USD 4,200", "10.68"):
            self.assertIn(value, readme)
            self.assertIn(value, llms)

    def test_no_em_or_en_dashes_in_asset_docs(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_examples_are_consistent_with_cli(self):
        review = json.loads((ASSET / "examples" / "sample_review.json").read_text(encoding="utf-8"))
        self.assertEqual(review["summary"]["observations"], 4)
        self.assertEqual(review["summary"]["material_changes"], 2)
        self.assertEqual(review["attribution"]["price_usd"], "89.00")
        self.assertEqual(review["attribution"]["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", review["attribution"]["paid_pack_url"])

        reconcile = json.loads((ASSET / "examples" / "sample_reconcile_report.json").read_text(encoding="utf-8"))
        self.assertEqual(reconcile["summary"]["records"], 5)
        self.assertEqual(reconcile["summary"]["invoice_check_count"], 2)
        self.assertEqual(reconcile["summary"]["review_totals_by_currency"], {"EUR": "1180", "USD": "4200"})

    def test_pinterest_catalog_e2e_pairs_1440_and_390_screenshots(self):
        spec = (ROOT / "e2e" / "saas-onboarding-pinterest-catalog.spec.ts").read_text(encoding="utf-8")
        for base in ("pw-product", "pw-guide"):
            self.assertIn(f"{base}-1440.png", spec)
            self.assertIn(f"{base}-390.png", spec)
        self.assertNotIn("pw-product-desktop-1440.png", spec)
        self.assertNotIn("pw-product-mobile-390.png", spec)
        self.assertNotIn("pw-guide-desktop-1440.png", spec)
        self.assertNotIn("pw-guide-mobile-390.png", spec)


if __name__ == "__main__":
    unittest.main()
