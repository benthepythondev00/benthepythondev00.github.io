"""Unit, CLI, HTTP API and repository asset tests for the Marketplace Seller Fee & Margin Audit starter."""

from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import feeaudit as fa  # noqa: E402

GUMROAD = "https://benthepythondev.gumroad.com/l/zsrqge"
REPO = "https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter"
DOCS = "https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter#readme"
SAMPLE = ROOT / "examples" / "settlements.csv"


def raw_row(**over):
    base = {
        "sku_id": "T-1",
        "marketplace": "Amazon",
        "product_name": "Test Mug",
        "units": "100",
        "gross_revenue": "2000",
        "marketplace_fees": "300",
        "fulfillment_fees": "200",
        "other_fees": "0",
        "cogs": "600",
        "ad_spend": "100",
        "shipping_cost": "0",
        "returns_refunds": "50",
        "captured_at": "2026-11-30",
    }
    base.update(over)
    return base


def parse_text(text):
    return fa.parse_rows(csv.DictReader(io.StringIO(text)))


def scored_one(**over):
    row = raw_row(**over)
    text = ",".join(row.keys()) + "\n" + ",".join(row.values()) + "\n"
    return fa.score_rows(parse_text(text))


class FormulaTest(unittest.TestCase):
    def test_fee_rate_and_net_revenue(self):
        scored, summary = scored_one()
        out = scored[0]["json"]
        self.assertEqual(out["total_fees"], 500.0)
        self.assertEqual(out["fee_rate_pct"], 25.0)
        self.assertEqual(out["net_revenue"], 1450.0)
        self.assertEqual(out["take_rate_pct"], 27.5)
        self.assertEqual(out["net_profit"], 750.0)
        self.assertEqual(out["net_margin_pct"], 37.5)
        self.assertEqual(out["profit_per_unit"], 7.5)
        self.assertEqual(out["verdict"], "healthy")
        self.assertEqual(out["flags"], ["high_fee_rate", "high_take_rate"])
        self.assertEqual(summary["blended_fee_rate_pct"], 25.0)
        self.assertEqual(summary["blended_net_margin_pct"], 37.5)

    def test_negative_margin_and_flags(self):
        scored, _ = scored_one(units="50", gross_revenue="1000", marketplace_fees="250", fulfillment_fees="200", cogs="500", ad_spend="200", returns_refunds="100")
        out = scored[0]["json"]
        self.assertEqual(out["total_fees"], 450.0)
        self.assertEqual(out["fee_rate_pct"], 45.0)
        self.assertEqual(out["take_rate_pct"], 55.0)
        self.assertEqual(out["ad_rate_pct"], 20.0)
        self.assertEqual(out["return_rate_pct"], 10.0)
        self.assertEqual(out["net_profit"], -250.0)
        self.assertEqual(out["net_margin_pct"], -25.0)
        self.assertEqual(out["verdict"], "loss")
        self.assertEqual(
            out["flags"],
            ["negative_margin", "high_fee_rate", "high_take_rate", "high_ad_rate", "high_return_rate"],
        )

    def test_thin_margin_boundary_and_custom_thresholds(self):
        scored, _ = scored_one(gross_revenue="1000", marketplace_fees="100", fulfillment_fees="0", cogs="700", ad_spend="100", returns_refunds="0")
        out = scored[0]["json"]
        self.assertEqual(out["net_margin_pct"], 10.0)
        self.assertEqual(out["verdict"], "healthy")
        self.assertNotIn("thin_margin", out["flags"])
        rows = parse_text(",".join(raw_row().keys()) + "\n" + ",".join(raw_row().values()) + "\n")
        scored2, _ = fa.score_rows(rows, thin_margin=Decimal("40.0"), fee_rate=Decimal("20.0"), take_rate=Decimal("30.0"), ad_rate=Decimal("5.0"), return_rate=Decimal("2.0"))
        self.assertEqual(scored2[0]["json"]["verdict"], "thin")
        self.assertIn("thin_margin", scored2[0]["json"]["flags"])
        self.assertIn("high_ad_rate", scored2[0]["json"]["flags"])
        self.assertIn("high_return_rate", scored2[0]["json"]["flags"])

    def test_missing_cogs_stays_blank_and_is_flagged(self):
        row = raw_row(cogs="")
        text = ",".join(row.keys()) + "\n" + ",".join(row.values()) + "\n"
        scored, summary = fa.score_rows(parse_text(text))
        out = scored[0]["json"]
        self.assertIsNone(out["cogs"])
        self.assertIsNone(out["total_cost"])
        self.assertIsNone(out["net_profit"])
        self.assertIsNone(out["net_margin_pct"])
        self.assertIsNone(out["profit_per_unit"])
        self.assertEqual(out["verdict"], "missing_cogs")
        self.assertEqual(out["flags"], ["high_fee_rate", "high_take_rate", "missing_cogs"])
        self.assertEqual(scored[0]["csv"]["net_profit"], "")
        self.assertEqual(summary["rows_missing_cogs"], 1)
        self.assertEqual(summary["profit_rows_scored"], 0)
        self.assertIsNone(summary["blended_net_margin_pct"])

    def test_money_formats_and_defaults_are_accepted(self):
        text = (
            "sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees,cogs\n"
            "A,Amazon,One,10,\"$1,000.00\",\"$150.00\",50,300\n"
        )
        scored, _ = fa.score_rows(parse_text(text))
        out = scored[0]["json"]
        self.assertEqual(out["gross_revenue"], 1000.0)
        self.assertEqual(out["ad_spend"], 0)
        self.assertEqual(out["shipping_cost"], 0)
        self.assertEqual(out["returns_refunds"], 0)
        self.assertEqual(out["other_fees"], 0)
        self.assertEqual(out["net_profit"], 500.0)

    def test_marketplace_summary(self):
        text = (
            "sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees,cogs\n"
            "A,Amazon,One,10,1000,200,100,400\n"
            "B,Amazon,Two,10,2000,300,100,900\n"
            "C,Etsy,Three,10,500,30,0,200\n"
        )
        _, summary = fa.score_rows(parse_text(text))
        self.assertEqual(summary["skus_scored"], 3)
        self.assertEqual(summary["marketplaces_covered"], 2)
        by_market = {m["marketplace"]: m for m in summary["marketplace_summary"]}
        self.assertEqual(by_market["Amazon"]["skus"], 2)
        self.assertEqual(by_market["Amazon"]["gross_revenue"], 3000.0)
        self.assertEqual(by_market["Amazon"]["total_fees"], 700.0)
        self.assertEqual(by_market["Amazon"]["net_profit"], 1000.0)
        self.assertEqual(by_market["Amazon"]["net_margin_pct"], 33.3)
        self.assertEqual(by_market["Etsy"]["net_margin_pct"], 54.0)


class ValidationTest(unittest.TestCase):
    def test_missing_required_column(self):
        with self.assertRaises(fa.ValidationError) as cm:
            parse_text("sku_id,marketplace,product_name,units,gross_revenue\nA,Amazon,One,10,1000\n")
        self.assertIn("fulfillment_fees", str(cm.exception))

    def test_duplicate_sku_id(self):
        text = (
            "sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees\n"
            "A,Amazon,One,10,1000,150,50\n"
            "A,Amazon,Two,10,1200,150,50\n"
        )
        with self.assertRaises(fa.ValidationError) as cm:
            parse_text(text)
        self.assertIn("line 3", str(cm.exception))
        self.assertIn("duplicate sku_id", str(cm.exception))

    def test_bad_number_reports_line(self):
        text = "sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees\nA,Amazon,One,10,abc,150,50\n"
        with self.assertRaises(fa.ValidationError) as cm:
            parse_text(text)
        self.assertIn("line 2", str(cm.exception))
        self.assertIn("gross_revenue", str(cm.exception))

    def test_non_positive_gross_revenue_rejected(self):
        with self.assertRaises(fa.ValidationError):
            parse_text("sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees\nA,Amazon,One,10,0,150,50\n")

    def test_bad_units_rejected(self):
        with self.assertRaises(fa.ValidationError):
            parse_text("sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees\nA,Amazon,One,1.5,1000,150,50\n")
        with self.assertRaises(fa.ValidationError):
            parse_text("sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees\nA,Amazon,One,0,1000,150,50\n")

    def test_negative_money_rejected(self):
        with self.assertRaises(fa.ValidationError):
            parse_text("sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees\nA,Amazon,One,10,1000,-1,50\n")

    def test_bad_date_rejected(self):
        text = (
            "sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees,captured_at\n"
            "A,Amazon,One,10,1000,150,50,11/30/2026\n"
        )
        with self.assertRaises(fa.ValidationError):
            parse_text(text)

    def test_empty_csv_rejected(self):
        with self.assertRaises(fa.ValidationError):
            parse_text("sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees\n")


class CliTest(unittest.TestCase):
    def test_example_run_writes_three_outputs(self):
        with tempfile.TemporaryDirectory() as td:
            out_csv = Path(td) / "audit.csv"
            out_md = Path(td) / "summary.md"
            out_json = Path(td) / "audit.json"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "feeaudit.py"), str(SAMPLE),
                 "--csv", str(out_csv), "--md", str(out_md), "--json", str(out_json)],
                cwd=ROOT, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("SKUs audited: 16", proc.stdout)
            self.assertIn("Blended fee rate: 28.1%", proc.stdout)
            with open(out_csv, newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 16)
            self.assertIn("flags", rows[0])
            self.assertIn("verdict", rows[0])
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["count"], 16)
            self.assertEqual(data["summary"]["total_fees"], 16288.23)
            self.assertIn("WMT-4002", out_md.read_text(encoding="utf-8"))
            self.assertIn("-$440.00", out_md.read_text(encoding="utf-8"))

    def test_invalid_csv_exits_2_without_writing(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.csv"
            bad.write_text(
                "sku_id,marketplace,product_name,units,gross_revenue,marketplace_fees,fulfillment_fees\n"
                "A,Amazon,One,10,abc,150,50\n",
                encoding="utf-8",
            )
            out_csv = Path(td) / "audit.csv"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "feeaudit.py"), str(bad), "--csv", str(out_csv)],
                cwd=ROOT, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("line 2", proc.stderr)
            self.assertFalse(out_csv.exists())

    def test_quiet_prints_nothing(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "feeaudit.py"), str(SAMPLE), "--quiet"],
            cwd=ROOT, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scored, summary = fa.load_csv(SAMPLE)
        cls.server = fa.ThreadingHTTPServer(("127.0.0.1", 0), fa.make_handler(scored, summary))
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get(self, path):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=10) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_health_and_schema(self):
        status, data = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["service"], "marketplace-fee-audit")
        status, data = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertIn("input_schema", data)
        self.assertIn("output_schema", data)

    def test_skus_and_single_sku(self):
        status, data = self.get("/skus")
        self.assertEqual(status, 200)
        self.assertEqual(data["count"], 16)
        status, one = self.get("/skus/AMZ-1002")
        self.assertEqual(status, 200)
        self.assertEqual(one["sku_id"], "AMZ-1002")
        self.assertEqual(one["net_profit"], -455.6)
        self.assertEqual(one["verdict"], "loss")
        self.assertIn("negative_margin", one["flags"])
        status, missing = self.get("/skus/NOPE")
        self.assertEqual(status, 404)
        self.assertEqual(missing["error"], "not_found")

    def test_summary_and_unknown_route(self):
        status, data = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(data["skus_scored"], 16)
        self.assertEqual(data["total_gross_revenue"], 58010.0)
        self.assertEqual(data["flag_counts"]["negative_margin"], 2)
        status, data = self.get("/nope")
        self.assertEqual(status, 404)


class AssetTest(unittest.TestCase):
    def test_example_covers_every_flag_and_formula(self):
        scored, summary = fa.load_csv(SAMPLE)
        seen = {flag for s in scored for flag in s["json"]["flags"]}
        self.assertEqual(seen, set(fa.FLAG_ORDER))
        self.assertEqual(summary["skus_scored"], 16)
        self.assertEqual(summary["marketplaces_covered"], 5)
        self.assertEqual(summary["total_fees"], 16288.23)
        self.assertEqual(summary["total_net_profit"], 5174.17)
        self.assertEqual(summary["rows_missing_cogs"], 1)
        missing = next(s["json"] for s in scored if s["json"]["sku_id"] == "AMZ-1004")
        self.assertIsNone(missing["net_profit"])
        self.assertEqual(missing["total_fees"], 1807.0)

    def test_openapi_and_postman_are_valid_json(self):
        spec = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        for path in ("/skus", "/skus/{sku_id}", "/summary", "/schema", "/health"):
            self.assertIn(path, spec["paths"])
        col = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertIn("v2.1.0", col["info"]["schema"])
        self.assertTrue(col["item"])
        self.assertIn("{{baseUrl}}/skus", json.dumps(col))

    def test_manifests_and_docs_link_the_product(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "apis.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("marketplace-seller-fee-audit-pack", text)
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(context7["projectTitle"], "Marketplace Seller Fee & Margin Audit CLI")
        self.assertGreaterEqual(len(context7["rules"]), 4)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(GUMROAD, readme)
        self.assertIn("postman.com", readme)
        self.assertIn("$79", readme)
        self.assertIn("60-day money-back guarantee", readme)
        self.assertIn("python3 feeaudit.py examples/settlements.csv", readme)
        for item in ("800-row", "3-node n8n workflow", "NOTION_TEMPLATE.md", "calculator.csv", "PLAYBOOK.md"):
            self.assertIn(item, readme)
        skill = (ROOT / "skills" / "marketplace-seller-fee-audit-pack" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: marketplace-seller-fee-audit-pack\n"))
        self.assertIn("\ndescription: \"", skill)
        self.assertEqual(skill, (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["apis"][0]["humanURL"], GUMROAD)
        self.assertEqual(apis["apis"][0]["properties"][0]["url"], REPO + "/blob/main/openapi-3.1.json")

    def test_no_em_or_en_dashes_in_docs(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "context7.json", "apis.json", "openapi-3.1.json", "postman_collection.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
