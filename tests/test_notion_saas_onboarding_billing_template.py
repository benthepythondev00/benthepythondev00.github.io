"""Verification tests for the free Notion SaaS onboarding & billing review template kit."""
from __future__ import annotations

import csv
import html
import io
import json
import re
import sys
import tempfile
import unittest
import zipfile
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "oss-saas-onboarding-billing-ops-pack"))

import build_notion_saas_onboarding_billing_template as B  # noqa: E402
import billingops  # noqa: E402

NOTION = ROOT / "products" / B.SLUG / "notion"
PUBLIC = ROOT / "notion-templates" / B.SLUG
PAGE = PUBLIC / "index.html"
TEMPLATE_ZIP = NOTION / "notion-template.zip"
PUBLIC_ZIP = PUBLIC / B.ZIP_FILENAME


class BuilderSyncTest(unittest.TestCase):
    def test_committed_files_match_builder(self):
        self.assertEqual(B.main(["--check"]), 0)
        self.assertEqual(B.check(B.build_outputs()), [])

    def test_deterministic_zip_contains_all_four_template_files(self):
        self.assertEqual(TEMPLATE_ZIP.read_bytes(), PUBLIC_ZIP.read_bytes())
        with zipfile.ZipFile(TEMPLATE_ZIP) as archive:
            names = set(archive.namelist())
            expected = {
                "Start Here.md",
                B.AGENT_PAGE,
                f"{B.REVIEW_DB_NAME}.csv",
                f"{B.QUEUE_DB_NAME}.csv",
            }
            self.assertEqual(names, expected)
            for name in expected:
                self.assertEqual(archive.read(name), (NOTION / "template" / name).read_bytes())
                self.assertGreater(len(archive.read(name)), 200)


class BillingOpsParityTest(unittest.TestCase):
    def test_change_review_csv_matches_billingops_review(self):
        review_csv = NOTION / "template" / f"{B.REVIEW_DB_NAME}.csv"
        with review_csv.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 18)

        # Feed the exact 18 observations into billingops.py and verify 100% parity
        with tempfile.TemporaryDirectory() as tmp:
            obs_file = Path(tmp) / "combined.csv"
            with obs_file.open("w", encoding="utf-8", newline="") as out:
                writer = csv.DictWriter(
                    out,
                    fieldnames=["id", "entity_name", "metric_value", "unit", "captured_at"],
                    lineterminator="\n",
                )
                writer.writeheader()
                for r in rows:
                    writer.writerow(
                        {
                            "id": r["Series ID"],
                            "entity_name": r["Entity Name"],
                            "metric_value": r["Metric Value"],
                            "unit": r["Unit"],
                            "captured_at": r["Captured At"],
                        }
                    )
            obs, dupes = billingops.load_observations(str(obs_file))
            report = billingops.review_observations(obs, threshold=Decimal("10"), duplicates_skipped=dupes)

        self.assertEqual(report["summary"]["observations"], 18)
        self.assertEqual(report["summary"]["series"], 5)
        self.assertEqual(report["summary"]["comparisons"], 13)
        self.assertEqual(report["summary"]["material_changes"], 8)
        self.assertEqual(report["summary"]["within_threshold"], 5)
        self.assertEqual(report["summary"]["increases"], 4)
        self.assertEqual(report["summary"]["decreases"], 4)

        by_key = {(c["id"], c["unit"], c["captured_at"]): c for c in report["comparisons"]}
        for r in rows:
            key = (r["Series ID"], r["Unit"], r["Captured At"])
            if r["Review Status"] == "baseline":
                self.assertEqual(r["Previous Value"], "")
                self.assertEqual(r["Change (%)"], "")
                self.assertNotIn(key, by_key)
                continue
            comp = by_key[key]
            self.assertEqual(r["Previous Value"], comp["previous"])
            self.assertEqual(r["Metric Value"], comp["metric_value"])
            self.assertEqual(r["Change (%)"], comp["change_percent"])
            self.assertEqual(r["Direction"], comp["direction"])
            expected_status = "material_change" if comp["material"] else "within_threshold"
            self.assertEqual(r["Review Status"], expected_status)

    def test_inclusive_threshold_and_boundary_cases(self):
        # Exact 10% inclusive boundary flags as material_change
        r_inc = B.evaluate_change(Decimal("50"), Decimal("55"), Decimal("10"))
        self.assertEqual(r_inc, {"change_pct": "10", "review_status": "material_change", "direction": "increase"})
        # Below 10% stays within_threshold
        r_below = B.evaluate_change(Decimal("100"), Decimal("109.99"), Decimal("10"))
        self.assertEqual(r_below["review_status"], "within_threshold")
        # Exact -10% inclusive boundary flags as decrease
        r_dec = B.evaluate_change(Decimal("100"), Decimal("90"), Decimal("10"))
        self.assertEqual(r_dec, {"change_pct": "-10", "review_status": "material_change", "direction": "decrease"})
        # Flat stays within_threshold
        r_flat = B.evaluate_change(Decimal("120"), Decimal("120"), Decimal("10"))
        self.assertEqual(r_flat, {"change_pct": "0", "review_status": "within_threshold", "direction": "flat"})
        # Non-positive inputs route to needs_data_check
        r_bad = B.evaluate_change(Decimal("0"), Decimal("100"), Decimal("10"))
        self.assertEqual(r_bad["review_status"], "needs_data_check")

    def test_onboarding_queue_csv_matches_billingops_reconcile(self):
        queue_csv = NOTION / "template" / f"{B.QUEUE_DB_NAME}.csv"
        with queue_csv.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 5)

        rec_rows = billingops.load_reconcile_rows(str(B.ONBOARDING_WORKSHEET_CSV))
        report = billingops.reconcile_invoices(rec_rows)
        self.assertEqual(report["summary"]["records"], 5)
        self.assertEqual(report["summary"]["review_totals_by_currency"], {"EUR": "1180", "USD": "4200"})
        self.assertEqual(report["summary"]["provisioning_totals_by_currency"], {"USD": "2850"})
        self.assertEqual(report["summary"]["expected_mismatches"], 0)

        by_id = {rec["id"]: rec for rec in report["records"]}
        for r in rows:
            rec = by_id[r["Invoice ID"]]
            self.assertEqual(r["Account"], rec["account"])
            self.assertEqual(r["Amount"], rec["amount"])
            self.assertEqual(r["Currency"], rec["currency"])
            self.assertEqual(r["Stage"], rec["stage"])
            self.assertEqual(r["Review Amount"], rec["review_amount"])
            expected_flag = rec["flags"] or "reconciled"
            self.assertEqual(r["Queue Flag"], expected_flag)


class PublicPageAndSeoTest(unittest.TestCase):
    def test_seo_metadata_and_jsonld(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="index,follow">', text)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', text)
        self.assertIn(B.GTM_ID, text)
        self.assertEqual(len(re.findall(r"<h1\b", text)), 1)
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"@type": "HowTo"', text)

        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = {node["@type"] for node in data["@graph"]}
        self.assertTrue({"BreadcrumbList", "WebPage", "SoftwareApplication", "FAQPage"}.issubset(types))

    def test_exact_checkout_attribution_and_no_invented_claims(self):
        text = PAGE.read_text(encoding="utf-8")
        checkout_links = re.findall(r'href="([^"]+)"[^>]*data-gumroad-checkout', text)
        self.assertGreaterEqual(len(checkout_links), 4)
        for href in checkout_links:
            self.assertEqual(href, B.GUMROAD_URL)

        start_here = (NOTION / "template" / "Start Here.md").read_text(encoding="utf-8")
        self.assertEqual(start_here.count(B.GUMROAD_URL), 1)
        self.assertIn("No live billing feed", start_here)

        agent = (NOTION / "template" / B.AGENT_PAGE).read_text(encoding="utf-8")
        self.assertIn("Read-only by default", agent)
        self.assertIn("Never sum amounts across different currencies", agent)

    def test_staged_lifecycle_honest(self):
        status = json.loads((NOTION / "status.json").read_text(encoding="utf-8"))
        self.assertTrue(status["lifecycle"]["staged"]["status"])
        self.assertFalse(status["lifecycle"]["submitted"]["status"])
        self.assertFalse(status["lifecycle"]["verified_public"]["status"])
        self.assertIsNone(status["lifecycle"]["verified_public"]["publicBuyerUrl"])
        self.assertEqual(status["outcomes"]["paid"]["count"], 0)
        self.assertEqual(status["blocker"]["owner"], "Ben")

        listing = json.loads((NOTION / "listing.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["submission"]["status"], "staged")
        self.assertEqual(listing["submission"]["priceUsd"], 0)
        self.assertEqual(listing["submission"]["attributionUrl"], B.GUMROAD_URL)
        self.assertEqual(listing["premise"]["duplicateCheck"]["queries"]["benthepythondev"]["templates"], 0)

    def test_og_image_is_1200x630_png(self):
        raw = (PUBLIC / "og.png").read_bytes()
        self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
        w = int.from_bytes(raw[16:20], "big")
        h = int.from_bytes(raw[20:24], "big")
        self.assertEqual((w, h), (1200, 630))


if __name__ == "__main__":
    unittest.main()
