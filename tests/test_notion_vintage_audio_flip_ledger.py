"""Verification tests for the free Notion vintage audio flip ledger template kit."""
from __future__ import annotations

import csv
import io
import json
import re
import struct
import sys
import unittest
import zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_notion_vintage_audio_flip_ledger as B  # noqa: E402

PRODUCT = ROOT / "products" / B.SLUG
NOTION = PRODUCT / "notion"
PUBLIC = ROOT / "notion-templates" / B.SLUG
PAGE = PUBLIC / "index.html"
TEMPLATE_ZIP = NOTION / "notion-template.zip"


class BuilderSyncTest(unittest.TestCase):
    def test_committed_files_match_builder(self):
        self.assertEqual(B.main(["--check"]), 0)
        self.assertEqual(B.check(B.build_outputs()), [])

    def test_delivered_identity_constants_are_recorded(self):
        self.assertEqual(B.XLSX_BYTES, 20832)
        self.assertEqual(len(B.XLSX_SHA256), 64)
        self.assertEqual(B.GUMROAD_URL, "https://benthepythondev.gumroad.com/l/hhxapg")
        self.assertEqual(B.ENGINE_PRODUCT_ID, "prd_f94af6e4bf774a09")


class FormulaParityTest(unittest.TestCase):
    def test_worked_example(self):
        rows = B.sample_rows()
        work = rows[0]
        self.assertEqual(B.fmt_money(work["fees"]), "53.32")
        self.assertEqual(B.fmt_money(work["bench_cost"]), "525.00")
        self.assertEqual(B.fmt_money(work["expected"]), "-394.57")
        self.assertEqual(B.fmt_money(work["worst"]), "-1034.57")
        self.assertEqual(B.fmt_money(work["net"]), "0.00")
        self.assertEqual(B.fmt_money(work["hourly"]), "0.00")
        self.assertEqual(work["verdict"], "WALK AWAY")

    def test_sample_counts_and_sold_rows(self):
        rows = B.sample_rows()
        self.assertEqual(len(rows), B.SAMPLE_ROWS)
        counts = Counter(r["verdict"] for r in rows)
        self.assertEqual(counts, {"BUY": 6, "NEGOTIATE": 6, "WALK AWAY": 9, "DEAL-BREAKER": 4})
        sold = [r for r in rows if r["sale"] > 0]
        self.assertEqual(len(sold), 6)
        r2 = rows[1]
        self.assertEqual(B.fmt_money(r2["fees"]), "44.72")
        self.assertEqual(B.fmt_money(r2["expected"]), "120.88")
        self.assertEqual(B.fmt_money(r2["worst"]), "30.88")
        self.assertEqual(B.fmt_money(r2["net"]), "355.88")
        self.assertEqual(B.fmt_money(r2["hourly"]), "177.94")
        self.assertEqual(r2["verdict"], "BUY")
        self.assertEqual(rows[7]["verdict"], "DEAL-BREAKER")

    def test_channel_fees(self):
        self.assertEqual(B.channel_fee("Reverb", 550, 95), Decimal("53.32"))
        self.assertEqual(B.channel_fee("Local cash", 550, 95), Decimal("0.00"))
        self.assertEqual(B.channel_fee("eBay", 100, 0), Decimal("14.00"))
        self.assertEqual(B.channel_fee("eBay Guitars & Basses", 100, 0), Decimal("7.10"))
        self.assertEqual(B.channel_fee("Reverb", 20000, 0), Decimal("1138.49"))
        with self.assertRaises(ValueError):
            B.channel_fee("Unknown", 100, 0)

    def test_boundaries_and_validation(self):
        base = {
            "unit": "Boundary unit", "channel": "Local cash", "resale": 300, "shipping": 60,
            "shipping_packing": 90, "parts": 20, "hours": 2, "rate": 50, "reserve": 50,
            "target": 80, "paid": 10,
        }
        # expected = 300 + 60 - 0 - 90 - 20 - 100 - 80 = 70; worst = 20
        self.assertEqual(B.evaluate({**base, "asking": 20})["verdict"], "BUY")
        self.assertEqual(B.evaluate({**base, "asking": 70})["verdict"], "NEGOTIATE")
        self.assertEqual(B.evaluate({**base, "asking": 70.01})["verdict"], "WALK AWAY")
        self.assertEqual(B.evaluate({**base, "asking": 5, "breaker": True})["verdict"], "DEAL-BREAKER")
        zero_reserve = B.evaluate({**base, "asking": 70, "reserve": 0})
        self.assertEqual(zero_reserve["verdict"], "BUY")
        self.assertEqual(zero_reserve["worst"], zero_reserve["expected"])
        sold = B.evaluate({**base, "asking": 20, "sale": 250})
        self.assertEqual(sold["net"], Decimal("190.00"))
        self.assertEqual(sold["hourly"], Decimal("95.00"))
        zero_hours = B.evaluate({**base, "asking": 20, "sale": 250, "hours": 0})
        self.assertEqual(zero_hours["hourly"], Decimal("0.00"))
        rounding = B.evaluate({
            "unit": "Rounding", "channel": "Local cash", "resale": 100, "shipping": 0,
            "shipping_packing": 0, "parts": 0, "hours": 0.5, "rate": 33.33, "reserve": 0,
            "target": 10, "asking": 0,
        })
        self.assertEqual(rounding["bench_cost"], Decimal("16.67"))
        self.assertEqual(rounding["expected"], Decimal("73.33"))
        for bad in (
            {**base, "unit": "", "asking": 10},
            {**base, "asking": 10, "parts": -1},
            {**base, "asking": 10, "resale": 0},
            {**base, "asking": 10, "hours": "abc"},
        ):
            with self.assertRaises(ValueError):
                B.evaluate(bad)

    def test_explicit_fees_override(self):
        row = B.evaluate({
            "unit": "Fee override", "channel": "Reverb", "fees": 12.34, "resale": 200,
            "shipping": 40, "shipping_packing": 50, "parts": 10, "hours": 1, "rate": 50,
            "reserve": 10, "target": 30, "asking": 20,
        })
        self.assertEqual(row["fees"], Decimal("12.34"))
        self.assertEqual(row["expected"], Decimal("87.66"))


class TemplateFilesTest(unittest.TestCase):
    def test_template_zip_is_deterministic_and_complete(self):
        raw = TEMPLATE_ZIP.read_bytes()
        self.assertEqual(raw, (PUBLIC / "vintage-audio-flip-ledger-notion-template.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            names = archive.namelist()
            self.assertEqual(names, sorted(B.DOWNLOADS))
            for info in archive.infolist():
                self.assertGreater(info.file_size, 100, info.filename)
            for zip_name, public_name in B.DOWNLOADS.items():
                self.assertEqual(archive.read(zip_name), (PUBLIC / public_name).read_bytes())
        self.assertEqual(raw, B.deterministic_zip({
            name: (NOTION / "template" / name).read_bytes() for name in B.DOWNLOADS
        }))

    def test_flip_ledger_csv_25_rows_25_columns(self):
        with (PUBLIC / "flip-ledger-sample.csv").open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            self.assertEqual(len(reader.fieldnames), 25)
        self.assertEqual(len(rows), B.SAMPLE_ROWS)
        self.assertEqual(list(rows[0].keys()), [
            "Date", "Unit / model", "Serial", "Source", "Condition", "Asking price", "Resale target",
            "Shipping collected", "Channel", "Marketplace fees", "Shipping + packing", "Parts cost",
            "Bench hours", "Bench rate", "Hidden-fault reserve", "Target profit", "Expected max buy",
            "Worst-case max buy", "Actual paid", "Actual sale price", "Net profit", "Effective $/hr",
            "Verdict", "Deal-breaker?", "Notes",
        ])
        counts = Counter(r["Verdict"] for r in rows)
        self.assertEqual(counts, {"BUY": 6, "NEGOTIATE": 6, "WALK AWAY": 9, "DEAL-BREAKER": 4})
        sold = [r for r in rows if r["Actual sale price"]]
        self.assertEqual(len(sold), 6)
        self.assertEqual(rows[0]["Expected max buy"], "-394.57")
        self.assertEqual(rows[0]["Worst-case max buy"], "-1034.57")
        self.assertEqual(rows[0]["Verdict"], "WALK AWAY")
        self.assertEqual(rows[1]["Marketplace fees"], "44.72")
        self.assertEqual(rows[1]["Net profit"], "355.88")
        self.assertEqual(rows[1]["Effective $/hr"], "177.94")
        self.assertTrue(all(r["Notes"] for r in rows))

    def test_parts_inspection_reserves_and_usps_csv(self):
        with (PUBLIC / "parts-bin-cost-presets.csv").open(encoding="utf-8", newline="") as handle:
            parts = list(csv.DictReader(handle))
        self.assertEqual(len(parts), 9)
        self.assertEqual(sum(Decimal(p["Stock value"]) for p in parts), Decimal("394.98"))
        with (PUBLIC / "inspection-log-checklist.csv").open(encoding="utf-8", newline="") as handle:
            checks = list(csv.DictReader(handle))
        self.assertEqual(len(checks), 12)
        self.assertEqual(sum(1 for c in checks if c["Severity"] == "DEAL-BREAKER"), 5)
        with (PUBLIC / "hidden-fault-reserves.csv").open(encoding="utf-8", newline="") as handle:
            reserves = list(csv.DictReader(handle))
        self.assertEqual(len(reserves), 5)
        self.assertEqual(sum(Decimal(r["Default $"]) for r in reserves), Decimal("640.00"))
        self.assertEqual(sum(Decimal(r["Applied reserve $"]) for r in reserves), Decimal("640.00"))
        with (PUBLIC / "channel-fees.csv").open(encoding="utf-8", newline="") as handle:
            fees = list(csv.DictReader(handle))
        self.assertEqual(len(fees), 4)
        self.assertEqual(fees[0]["Channel"], "Reverb")
        with (PUBLIC / "usps-2026-retail-rates.csv").open(encoding="utf-8", newline="") as handle:
            rates = list(csv.DictReader(handle))
        self.assertEqual(len(rates), 140)
        self.assertEqual(sum(1 for r in rates if r["Service"] == "Priority Mail"), 70)
        self.assertEqual(sum(1 for r in rates if r["Service"] == "Ground Advantage"), 70)
        prio = {int(r["Weight lb"]): r for r in rates if r["Service"] == "Priority Mail"}
        ground = {int(r["Weight lb"]): r for r in rates if r["Service"] == "Ground Advantage"}
        self.assertEqual(prio[1]["Zone 1"], "11.50")
        self.assertEqual(prio[70]["Zone 9"], "493.50")
        self.assertEqual(ground[1]["Zone 1"], "10.05")
        self.assertEqual(ground[70]["Zone 9"], "204.30")
        fee_ref = (PUBLIC / "fee-shipping-reference.md").read_text(encoding="utf-8")
        for needle in ("$53.32", "$24.20", "$18.85", "$493.50", "$204.30", "Length > 30\"", "$35.00"):
            self.assertIn(needle, fee_ref)

    def test_notion_formulas_setup_and_agent_truth(self):
        start = (PUBLIC / "start-here.md").read_text(encoding="utf-8")
        for needle in (
            B.EXPECTED_FORMULA, B.WORST_FORMULA, B.NET_FORMULA, B.HOURLY_FORMULA,
            B.VERDICT_FORMULA, B.STOCK_VALUE_FORMULA, B.APPLIED_RESERVE_FORMULA,
            B.GUMROAD_URL, "Flip Ledger properties", "Import and setup", "Hidden-Fault Reserves",
            "-$394.57", "-$1034.57", "WALK AWAY",
        ):
            self.assertIn(needle, start)
        agent = (PUBLIC / "custom-agent-bench-watch.md").read_text(encoding="utf-8")
        rows = B.sample_rows()
        for needle in (
            "read-only", "never edit", "never send", "browse the web", "under 120 words",
            rows[1]["unit"], B.fmt_money(rows[1]["asking"]), B.fmt_money(rows[1]["worst"]),
            rows[0]["unit"], B.fmt_dollars(rows[0]["expected"]), rows[7]["unit"], "DEAL-BREAKER",
        ):
            self.assertIn(needle, agent)
        for formulas in (B.EXPECTED_FORMULA, B.WORST_FORMULA):
            self.assertNotIn("prop(\"Expected max buy\")", B.EXPECTED_FORMULA)
        self.assertNotIn("prop(\"Worst-case max buy\")", B.EXPECTED_FORMULA)
        self.assertNotIn("prop(\"Worst-case max buy\")", B.WORST_FORMULA)

    def test_listing_and_status_lifecycle(self):
        listing = json.loads((NOTION / "listing.json").read_text(encoding="utf-8"))
        status = json.loads((NOTION / "status.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["submission"]["status"], "staged")
        self.assertEqual(listing["submission"]["type"], "free")
        self.assertEqual(listing["submission"]["priceUsd"], 0)
        self.assertEqual(listing["product"]["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(listing["product"]["engineProductId"], B.ENGINE_PRODUCT_ID)
        self.assertEqual(listing["product"]["priceUsd"], 9)
        self.assertEqual(listing["evidence"]["liveGumroad"]["fileSha256"], B.XLSX_SHA256)
        self.assertEqual(len(listing["template"]["databases"]), 6)
        self.assertEqual(listing["template"]["sampleVerdictCounts"],
                         {"BUY": 6, "NEGOTIATE": 6, "WALK AWAY": 9, "DEAL-BREAKER": 4})
        self.assertIn("circular", listing["evidence"]["deliveredWorkbook"]["note"])
        self.assertTrue(status["lifecycle"]["staged"]["status"])
        self.assertFalse(status["lifecycle"]["submitted"]["status"])
        self.assertFalse(status["lifecycle"]["verified_public"]["status"])
        self.assertEqual(status["verified"]["sampleLedger"]["rows"], 25)
        self.assertEqual(status["verified"]["partsBin"]["stockValueTotal"], "394.98")
        self.assertEqual(status["verified"]["reserves"]["defaultTotal"], "640.00")
        self.assertEqual(status["blocker"]["owner"], "Ben")

    def test_public_page_seo_aeo_and_assets(self):
        page = PAGE.read_text(encoding="utf-8")
        self.assertLessEqual(len(B.TITLE), 60)
        self.assertTrue(120 <= len(B.META_DESC) <= 160)
        self.assertTrue(130 <= len(B.DIRECT_ANSWER.split()) <= 170)
        self.assertEqual(page.count("<h1"), 1)
        for needle in (
            '<meta name="robots" content="index,follow">',
            f'<link rel="canonical" href="{B.CANONICAL}">',
            f"dataLayer','{B.GTM_ID}'",
            B.GUMROAD_URL,
            "data-gumroad-checkout",
            "vintage-audio-flip-ledger-notion-template.zip",
            "llms.txt",
        ):
            self.assertIn(needle, page)
        self.assertNotIn("maxbuy.heldandtold.com", page)
        self.assertNotIn("aggregateRating", page)
        self.assertNotIn('"@type": "Product"', page)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = {node["@type"] for node in data["@graph"]}
        self.assertEqual(types, {"BreadcrumbList", "WebPage", "SoftwareApplication", "FAQPage"})
        self.assertEqual(sum(1 for node in data["@graph"] if node["@type"] == "SoftwareApplication"), 2)
        faq = next(node for node in data["@graph"] if node["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 7)
        self.assertEqual(page.count('class="status-tag'), 40)
        ledger = re.search(r'<table class="ledger-table" id="sample-ledger">.*?<tbody>(.*?)</tbody>', page, re.S)
        self.assertIsNotNone(ledger)
        self.assertEqual(ledger.group(1).count("<tr>"), 25)
        parts = re.search(r'<table class="parts-table" id="parts-table">.*?<tbody>(.*?)</tbody>', page, re.S)
        self.assertIsNotNone(parts)
        self.assertEqual(parts.group(1).count("<tr>"), 9)
        inspection = re.search(r'<table class="inspection-table" id="inspection-table">.*?<tbody>(.*?)</tbody>', page, re.S)
        self.assertIsNotNone(inspection)
        self.assertEqual(inspection.group(1).count("<tr>"), 12)
        for rel in B.DOWNLOADS.values():
            self.assertIn(rel, page)
        for rel in ("style.css", "rule.js", "app.js", "attrib.js", "og.png"):
            self.assertIn(rel, page)
            self.assertTrue((PUBLIC / rel).is_file(), rel)
        raw = (PUBLIC / "og.png").read_bytes()
        self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (1200, 630))
        attrib = (PUBLIC / "attrib.js").read_text(encoding="utf-8")
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "checkout_start", "price: 9"):
            self.assertIn(key, attrib)
        for label, text in B.build_outputs().items():
            decoded = text.decode("utf-8", errors="ignore")
            self.assertNotIn("\u2014", decoded, label)
            self.assertNotIn("\u2013", decoded, label)


if __name__ == "__main__":
    unittest.main()
