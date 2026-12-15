"""Tests for the committed FMCSA Freight Broker Intake & Carrier Ops Pack and Gumroad listing copy."""
from __future__ import annotations

import ast
import csv
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_fmcsa_freight_broker_pack as B  # noqa: E402
import update_fmcsa_freight_broker_listing as L  # noqa: E402

PACK = ROOT / "products" / "fmcsa-freight-broker-intake-pack"
SAMPLE = PACK / "fmcsa-freight-broker-intake-pack_sample_600.csv"
ZIP_PATH = PACK / "files" / "fmcsa-freight-broker-intake-pack.zip"
CALC = PACK / "fmcsa-freight-broker-intake-pack_calculator.csv"
NOTION = PACK / "NOTION_TEMPLATE.md"
PLAYBOOK = PACK / "PLAYBOOK.md"
WORKFLOW = PACK / "fmcsa-freight-broker-intake-pack_workflow.json"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
DEMO = {
    "intake_id": "CI-DEMO",
    "carrier_legal_name": "Demo Freight LLC",
    "mc_number": "MC-999999",
    "dot_number": "2999999",
    "state": "TX",
    "fleet_size": "10",
    "authority_status": "ACTIVE",
    "authority_granted_date": "2024-01-01",
    "insurance_on_file": "yes",
    "insurance_limit_usd": "1000000",
    "insurance_expiry": "2027-01-01",
    "commodity": "General Freight",
    "intake_source": "Web Form",
    "last_verified_at": "2026-12-15",
}
DEMO_KEYS = list(B.COLUMNS)


def sample_rows():
    return list(csv.DictReader(io.StringIO(SAMPLE.read_text(encoding="utf-8"))))


def calculator_values():
    rows = list(csv.reader(io.StringIO(CALC.read_text(encoding="utf-8"))))
    values = {}
    for i, row in enumerate(rows, start=1):
        if i == 1 or len(row) < 3:
            continue
        cell = row[2].strip()
        if not cell.startswith("="):
            values[i] = float(cell)
            continue
        expr = cell[1:]
        for ref in sorted({int(m) for m in re.findall(r"B(\d+)", expr)}, reverse=True):
            if ref not in values:
                raise ValueError(f"row {i} refers to B{ref} before it is computed")
            expr = re.sub(rf"B{ref}(?!\d)", repr(values[ref]), expr)
        tree = ast.parse(expr, mode="eval")
        allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
                   ast.Mult, ast.Div, ast.USub, ast.UAdd, ast.Load)
        if any(not isinstance(n, allowed) for n in ast.walk(tree)):
            raise ValueError(f"row {i} is not plain arithmetic: {cell}")
        values[i] = float(eval(compile(tree, "<calc>", "eval")))  # noqa: S307 - arithmetic only
    return values


class PackBuildTest(unittest.TestCase):
    def test_committed_pack_is_current(self):
        r = subprocess.run([sys.executable, "scripts/build_fmcsa_freight_broker_pack.py", "--check"],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("committed pack is current", r.stdout)

    def test_sample_has_600_rows_and_every_decision_matches_the_rules(self):
        rows = sample_rows()
        self.assertEqual(len(rows), 600)
        self.assertEqual(list(rows[0].keys()), B.COLUMNS)
        self.assertEqual(len({r["intake_id"] for r in rows}), 600)
        self.assertEqual(len({r["mc_number"] for r in rows}), 600)
        self.assertEqual(len({r["dot_number"] for r in rows}), 600)
        decisions = {d: 0 for d in ("PASS", "REVIEW", "HOLD")}
        for row in rows:
            decision, score, reason = B.evaluate(row)
            self.assertEqual(row["vetting_decision"], decision, row["intake_id"])
            self.assertEqual(row["risk_score"], str(score), row["intake_id"])
            self.assertEqual(row["hold_reason"], reason, row["intake_id"])
            decisions[decision] += 1
            self.assertRegex(row["mc_number"], r"^MC-\d{6}$")
            self.assertRegex(row["dot_number"], r"^\d{7}$")
            self.assertIn(row["authority_status"], ("ACTIVE", "PENDING", "REVOKED", "INACTIVE"))
            self.assertLessEqual(row["authority_granted_date"], B.AS_OF.isoformat())
            self.assertLessEqual(row["last_verified_at"], B.AS_OF.isoformat())
            if row["vetting_decision"] == "PASS":
                self.assertEqual(row["hold_reason"], "")
            else:
                self.assertTrue(row["hold_reason"])
        self.assertGreater(decisions["PASS"], 100)
        self.assertGreater(decisions["REVIEW"], 100)
        self.assertGreater(decisions["HOLD"], 50)

    def test_sample_covers_every_rule_and_has_no_placeholder_rows(self):
        rows = sample_rows()
        reasons = " | ".join(r["hold_reason"] for r in rows)
        for needle in ("authority revoked", "authority pending", "authority inactive",
                       "missing insurance certificate", "insurance expired",
                       "insurance limit below $750k", "insurance limit below $1M underwriting target",
                       "new authority under 90 days", "small fleet under 3 power units"):
            self.assertIn(needle, reasons)
        for row in rows:
            self.assertNotRegex(row["carrier_legal_name"], r"(?i)record \d|carrier name|lorem|acme|example")
            self.assertNotIn("Freight Logistics Record", row["carrier_legal_name"])

    def test_zip_is_deterministic_and_holds_the_five_promised_files(self):
        first = B.build(write=False)
        second = B.build(write=False)
        self.assertEqual(first["zip"], second["zip"])
        self.assertGreater(first["zipBytes"], 20_000)
        self.assertEqual(first["zipBytes"], ZIP_PATH.stat().st_size)
        with zipfile.ZipFile(io.BytesIO(ZIP_PATH.read_bytes())) as zf:
            self.assertEqual(set(zf.namelist()), set(B.PACK_FILES.values()))
            self.assertEqual(zf.read("fmcsa-freight-broker-intake-pack_sample_600.csv"), SAMPLE.read_bytes())
            for name in zf.namelist():
                self.assertGreater(len(zf.read(name)), 200, name)


class CalculatorTest(unittest.TestCase):
    def test_model_rows_are_live_formulas_with_expected_values(self):
        rows = list(csv.reader(io.StringIO(CALC.read_text(encoding="utf-8"))))
        model = [row for row in rows[1:] if row and row[0] == "Model"]
        self.assertGreaterEqual(len(model), 6)
        for row in model:
            self.assertTrue(row[2].startswith("="), f"{row[1]} is not a formula")
        v = calculator_values()
        self.assertAlmostEqual(v[7], 100.0, places=6)          # 600 x (12 - 2) / 60
        self.assertAlmostEqual(v[8], 3200.0, places=2)         # 100 x $32
        self.assertAlmostEqual(v[9], 3700.0, places=2)         # + $500 SaaS
        self.assertAlmostEqual(v[11], 99 / (3700 / 30), places=6)
        self.assertAlmostEqual(v[12], 44301.0, places=2)       # 12 x 3700 - 99
        self.assertAlmostEqual(v[13], 7200.0, places=2)

    def test_playbook_numbers_match_the_calculator(self):
        v = calculator_values()
        text = PLAYBOOK.read_text(encoding="utf-8")
        self.assertIn(f"{v[7]:.2f} hours", text)
        self.assertIn(f"${v[8]:,.2f}", text)
        self.assertIn(f"${v[9]:,.2f}", text)
        self.assertIn(f"{v[11]:.2f}-day", text)
        self.assertIn(f"${v[12]:,.2f}", text)


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        self.by_name = {n["name"]: n for n in self.workflow["nodes"]}

    def test_importable_7_node_workflow_is_inactive_and_fully_wired(self):
        self.assertFalse(self.workflow["active"])
        self.assertEqual(self.workflow["pinData"], {})
        self.assertEqual(len(self.workflow["nodes"]), 7)
        self.assertEqual(len({n["id"] for n in self.workflow["nodes"]}), 7)
        self.assertEqual(len(self.by_name), 7)
        for node in self.workflow["nodes"]:
            self.assertTrue(node["type"].startswith("n8n-nodes-base."))
            self.assertTrue(node["parameters"], f"{node['name']} has empty parameters")
            self.assertEqual(len(node["position"]), 2)
        chain = ["Daily Intake Sync", "Vetting Rules", "Read Carrier Intake", "Score & Decide", "Is Hold?"]
        for source, target in zip(chain, chain[1:]):
            self.assertEqual(self.workflow["connections"][source]["main"][0][0]["node"], target)
        holds = self.workflow["connections"]["Is Hold?"]["main"]
        self.assertEqual(holds[0][0]["node"], "Append Hold Queue")
        self.assertEqual(holds[1][0]["node"], "Append Vetting Log")

    def test_rules_and_sheet_targets_are_real(self):
        rules = self.by_name["Vetting Rules"]["parameters"]["assignments"]["assignments"]
        names = {a["name"]: a["value"] for a in rules}
        self.assertEqual(names["as_of_date"], "2026-12-15")
        self.assertEqual(names["min_insurance_limit_usd"], 750000)
        self.assertEqual(names["target_insurance_limit_usd"], 1000000)
        self.assertEqual(names["max_new_authority_days"], 90)
        self.assertEqual(names["min_fleet_size"], 3)
        for name, sheet in (("Read Carrier Intake", "Carrier Intake"),
                            ("Append Hold Queue", "Hold Queue"),
                            ("Append Vetting Log", "Vetting Log")):
            params = self.by_name[name]["parameters"]
            self.assertEqual(params["documentId"]["value"], "YOUR_SPREADSHEET_ID")
            self.assertEqual(params["sheetName"]["value"], sheet)

    def test_code_node_matches_python_rules_on_real_rows(self):
        if not shutil.which("node"):
            self.skipTest("node is not installed")
        rows = sample_rows()[:80]
        with tempfile.TemporaryDirectory() as td:
            rows_path = Path(td) / "rows.json"
            settings_path = Path(td) / "settings.json"
            rows_path.write_text(json.dumps(rows), encoding="utf-8")
            settings_path.write_text(json.dumps(B.RULES), encoding="utf-8")
            r = subprocess.run(["node", str(HARNESS), str(WORKFLOW), "Score & Decide", str(rows_path), str(settings_path)],
                               capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(len(out), len(rows))
        for source, item in zip(rows, out):
            js = item["json"]
            decision, score, reason = B.evaluate(source)
            self.assertEqual(js["vetting_decision"], decision, source["intake_id"])
            self.assertEqual(int(js["risk_score"]), score, source["intake_id"])
            self.assertEqual(js["hold_reason"], reason, source["intake_id"])


class CopyTruthTest(unittest.TestCase):
    def test_playbook_names_every_file_and_the_limits(self):
        text = PLAYBOOK.read_text(encoding="utf-8")
        for name in B.PACK_FILES.values():
            self.assertIn(name, text)
        for claim in ("600", "17 columns", "7-node", "$99", "60-day money-back guarantee",
                      B.SUPPORT_EMAIL, "not legal advice", "synthetic", "FMCSA SAFER"):
            self.assertIn(claim, text)
        self.assertNotRegex(text, r"(?i)pre-wired|verified in code|live FMCSA leads|guaranteed approval")

    def test_notion_blueprint_has_three_databases_six_views_and_formulas(self):
        text = NOTION.read_text(encoding="utf-8")
        for db in ("Database 1: Carrier Intake Pipeline", "Database 2: Vetting Log", "Database 3: Insurance & Authority Follow-Ups"):
            self.assertIn(db, text)
        for view in ("Needs Review", "Hold Queue", "Insurance Expiring Soon", "Active Passed Carriers",
                     "Intake Source Breakdown", "High-Risk New Authorities"):
            self.assertIn(view, text)
        for prop in ("Carrier Legal Name", "MC Number", "DOT Number", "Authority Status", "Insurance Limit USD",
                     "Insurance Expiry", "Vetting Decision", "Risk Score"):
            self.assertIn(prop, text)
        self.assertIn('dateBetween(now(), prop("Authority Granted Date"), "days")', text)
        self.assertIn('dateBetween(prop("Insurance Expiry"), now(), "days")', text)

    def test_pack_has_no_generic_placeholder_copy(self):
        for path in (SAMPLE, CALC, NOTION, PLAYBOOK, WORKFLOW):
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertNotRegex(text, r"(?i)lorem|record \d|placeholder row|acme|jane doe|verified in code|pre-wired")
        self.assertNotIn("Freight Logistics Record", SAMPLE.read_text(encoding="utf-8"))


class ListingCopyTest(unittest.TestCase):
    def test_description_is_unique_meta_ready_and_backed_by_the_pack(self):
        desc = L.description_html()
        text = L.plain_text(desc)
        first = text.split(". ")[0]
        self.assertTrue(first.startswith(L.TITLE))
        self.assertLessEqual(len(first), 160)
        for needle in L.MUST_HAVE:
            self.assertIn(needle, text)
        for banned in L.MUST_NOT_HAVE:
            self.assertNotIn(banned.lower(), text.lower())
        self.assertIn(L.GUIDE_URL, desc)
        self.assertIn("<h3>", desc)

    def test_tags_fit_gumroad_cap_and_cover_buyer_intent(self):
        self.assertEqual(len(L.TAGS), len(set(L.TAGS)))
        for tag in L.TAGS:
            self.assertLessEqual(len(tag), 19, tag)
        self.assertIn("carrier vetting", L.TAGS)
        self.assertIn("freight broker", L.TAGS)

    def test_verify_product_accepts_the_planned_live_shape_and_rejects_the_old_pack(self):
        good = {
            "name": L.TITLE,
            "price": 9900,
            "published": True,
            "short_url": L.LISTING_URL,
            "tags": L.TAGS,
            "files": [{"name": L.FILE_NAME, "size": ZIP_PATH.stat().st_size}],
            "description": L.description_html(),
        }
        self.assertEqual(L.verify_product(good), [])
        old = {
            "name": "FMCSA Freight Broker Intake & Carrier Ops Pack",
            "price": 9900,
            "published": True,
            "short_url": L.LISTING_URL,
            "tags": ["n8n workflow", "csv dataset"],
            "files": [{"name": L.FILE_NAME, "size": 7592}],
            "description": "<p>ready-to-import kit, pre-wired, verified in code, designed with AI tools</p>",
        }
        bad = " ".join(L.verify_product(old))
        for needle in ("old placeholder pack", "title is", "tags are", "banned claim"):
            self.assertIn(needle, bad)

    def test_pack_price_is_untouched(self):
        self.assertEqual(B.PRICE_USD * 100, L.PRICE_CENTS)


class ProductStatsConfigTest(unittest.TestCase):
    def test_keywords_and_tags_stay_in_sync_across_config_builder_and_listing(self):
        cfg = json.loads((ROOT / "config" / "fmcsa-freight-broker-intake-pack.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["productId"], "prd_008e68f2b28b4f2d")
        self.assertEqual(cfg["keywords"], [p for p in __import__("build_packs_hub").PACKS if p.slug == cfg["slug"]][0].keywords)
        self.assertEqual(cfg["gumroadTags"], L.TAGS)
        self.assertEqual(cfg["checkoutUrl"], B.LISTING_URL)
        self.assertEqual(cfg["buyerGuideUrl"], B.GUIDE_URL)
        self.assertEqual(cfg["priceUsd"] * 100, L.PRICE_CENTS)
        self.assertEqual(cfg["seo_audit"]["signals"], cfg["keywords"])


class HubPageTest(unittest.TestCase):
    def test_fmcsa_guide_page_matches_the_built_pack_and_records_keywords(self):
        page = (ROOT / "packs" / "fmcsa-freight-broker-intake-pack" / "index.html").read_text(encoding="utf-8")
        self.assertIn('"@type": "SoftwareApplication"', page)
        self.assertIn('"@type": "FAQPage"', page)
        self.assertIn("https://benthepythondev.gumroad.com/l/wycmc", page)
        self.assertIn("25.1 KB", page)
        self.assertIn("7 nodes", page)
        self.assertIn("600", page)
        self.assertIn("Descartes MyCarrierPortal", page)
        self.assertIn("fmcsa freight broker intake pack", page.lower())
        self.assertIn("carrier vetting checklist template", page)
        llms = (ROOT / "packs" / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("FMCSA Freight Broker Intake & Carrier Ops Pack", llms)
        self.assertIn("fmcsa-freight-broker-intake-pack/", llms)
        self.assertIn("Tracked keywords:", llms)
        sample = {r["intake_id"]: r for r in sample_rows()}
        for intake_id in ("CI-0004", "CI-0005", "CI-0014", "CI-0018"):
            row = sample[intake_id]
            self.assertIn(row["carrier_legal_name"], page)
            self.assertIn(row["vetting_decision"], page)


if __name__ == "__main__":
    unittest.main()
