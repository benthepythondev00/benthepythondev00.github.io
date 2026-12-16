"""Tests for the committed Remote Jobs Ops Pack, its Gumroad copy and buyer guide."""
from __future__ import annotations

import ast
import csv
import html
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_remote_jobs_ops_pack as B  # noqa: E402
import update_remote_jobs_ops_pack as L  # noqa: E402

PACK = ROOT / "products" / "remote-jobs-ops-pack"
SAMPLE = PACK / "remote-jobs-ops-pack_sample_500.csv"
ZIP_PATH = PACK / "files" / "remote-jobs-ops-pack.zip"
CALC = PACK / "remote-jobs-ops-pack_calculator.csv"
NOTION = PACK / "NOTION_TEMPLATE.md"
PLAYBOOK = PACK / "PLAYBOOK.md"
WORKFLOW = PACK / "remote-jobs-ops-pack_workflow.json"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
CONFIG = json.loads((ROOT / "config" / "remote-jobs-ops-pack.json").read_text(encoding="utf-8"))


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
        for ref in sorted({int(m) for m in re.findall(r"C(\d+)", expr)}, reverse=True):
            if ref not in values:
                raise ValueError(f"row {i} refers to C{ref} before it is computed")
            expr = re.sub(rf"C{ref}(?!\d)", repr(values[ref]), expr)
        tree = ast.parse(expr, mode="eval")
        allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
                   ast.Mult, ast.Div, ast.USub, ast.UAdd, ast.Load)
        if any(not isinstance(n, allowed) for n in ast.walk(tree)):
            raise ValueError(f"row {i} is not plain arithmetic: {cell}")
        values[i] = float(eval(compile(tree, "<calc>", "eval")))  # noqa: S307 - arithmetic only
    return values


class PackBuildTest(unittest.TestCase):
    def test_committed_pack_is_current(self):
        r = subprocess.run([sys.executable, "scripts/build_remote_jobs_ops_pack.py", "--check"],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("committed pack is current", r.stdout)

    def test_sample_has_500_real_jobicy_rows_and_13_columns(self):
        rows = sample_rows()
        self.assertEqual(len(rows), 500)
        self.assertEqual(list(rows[0].keys()), B.COLUMNS)
        self.assertEqual(len({r["job_id"] for r in rows}), 500)
        self.assertEqual(len({r["url"] for r in rows}), 500)
        self.assertEqual(len({r["company"] for r in rows}), 198)
        for row in rows:
            self.assertRegex(row["job_id"], r"^\d+$")
            self.assertTrue(row["url"].startswith("https://jobicy.com/jobs/"), row["url"])
            self.assertTrue(row["title"] and row["company"] and row["published_at"] and row["expires_at"])
            self.assertEqual(row["source"], "jobicy")
            self.assertEqual(row["fetched_at"], B.AS_OF)
            self.assertNotRegex(row["title"], r"(?i)record \d|placeholder|lorem")
            self.assertNotRegex(row["company"], r"(?i)record \d|placeholder|lorem|acme")
        self.assertEqual(B.configured_keywords() if hasattr(B, "configured_keywords") else CONFIG["keywords"], CONFIG["keywords"])

    def test_zip_is_deterministic_and_holds_the_five_promised_files(self):
        first = B.build(write=False)
        second = B.build(write=False)
        self.assertEqual(first["zip"], second["zip"])
        self.assertGreater(first["zipBytes"], 20_000)
        self.assertEqual(first["zipBytes"], ZIP_PATH.stat().st_size)
        with zipfile.ZipFile(io.BytesIO(ZIP_PATH.read_bytes())) as zf:
            self.assertEqual(set(zf.namelist()), set(B.PACK_FILES.values()))
            self.assertEqual(zf.read("remote-jobs-ops-pack_sample_500.csv"), SAMPLE.read_bytes())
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
        self.assertAlmostEqual(v[9], 6000.0, places=6)
        self.assertAlmostEqual(v[10], 12.5, places=6)
        self.assertAlmostEqual(v[11], 10.0, places=6)
        self.assertAlmostEqual(v[12], 650.0, places=2)
        self.assertAlmostEqual(v[13], 7800.0, places=2)
        self.assertAlmostEqual(v[16], 7512.0, places=2)
        self.assertAlmostEqual(v[17], 99 / (7512 / 365), places=6)
        self.assertAlmostEqual(v[18], 7413.0, places=2)
        self.assertAlmostEqual(v[19], 7413 / 99, places=6)

    def test_playbook_numbers_match_the_calculator(self):
        v = calculator_values()
        text = PLAYBOOK.read_text(encoding="utf-8")
        self.assertIn(f"{v[11]:.2f} hours", text)
        self.assertIn(f"${v[12]:,.2f}", text)
        self.assertIn(f"${v[16]:,.2f}", text)
        self.assertIn(f"{v[17]:.2f}-day", text)
        self.assertIn(f"${v[18]:,.2f}", text)


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        self.by_name = {n["name"]: n for n in self.workflow["nodes"]}

    def test_importable_4_node_workflow_is_inactive_and_fully_wired(self):
        self.assertFalse(self.workflow["active"])
        self.assertEqual(self.workflow["pinData"], {})
        self.assertEqual(len(self.workflow["nodes"]), 4)
        self.assertEqual(len({n["id"] for n in self.workflow["nodes"]}), 4)
        self.assertEqual(len(self.by_name), 4)
        for node in self.workflow["nodes"]:
            self.assertTrue(node["type"].startswith("n8n-nodes-base."))
            self.assertTrue(node["parameters"], f"{node['name']} has empty parameters")
            self.assertEqual(len(node["position"]), 2)
        chain = ["Daily remote jobs sync", "Fetch Jobicy remote jobs", "Normalize Jobicy rows", "Append to Remote Jobs sheet"]
        for source, target in zip(chain, chain[1:]):
            self.assertEqual(self.workflow["connections"][source]["main"][0][0]["node"], target)

    def test_request_and_sheet_targets_are_real(self):
        req = self.by_name["Fetch Jobicy remote jobs"]["parameters"]
        self.assertEqual(req["method"], "GET")
        self.assertEqual(req["url"], "https://jobicy.com/api/v2/remote-jobs?count=100")
        sheet = self.by_name["Append to Remote Jobs sheet"]["parameters"]
        self.assertEqual(sheet["operation"], "append")
        self.assertEqual(sheet["documentId"]["value"], "YOUR_SPREADSHEET_ID")
        self.assertEqual(sheet["sheetName"]["value"], "Remote Jobs")

    def test_code_node_normalizes_a_jobicy_payload(self):
        if not shutil.which("node"):
            self.skipTest("node is not installed")
        rows = sample_rows()[:5]
        payload = [{
            "jobs": [
                {
                    "id": r["job_id"], "jobTitle": r["title"], "companyName": r["company"],
                    "jobIndustry": f"['{r['category']}']" if ";" not in r["category"] else r["category"].split("; "),
                    "jobType": f"['{r['job_type']}']", "jobLevel": r["experience_level"],
                    "jobGeo": r["location"], "pubDate": r["published_at"], "expiryDate": r["expires_at"],
                    "url": r["url"],
                }
                for r in rows
            ]
        }]
        today_before = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with tempfile.TemporaryDirectory() as td:
            rows_path = Path(td) / "rows.json"
            settings_path = Path(td) / "settings.json"
            rows_path.write_text(json.dumps(payload), encoding="utf-8")
            settings_path.write_text("{}", encoding="utf-8")
            proc = subprocess.run(["node", str(HARNESS), str(WORKFLOW), "Normalize Jobicy rows", str(rows_path), str(settings_path)],
                                  capture_output=True, text=True, cwd=ROOT)
        today_after = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = json.loads(proc.stdout)
        self.assertEqual(len(out), len(rows))
        for source, item in zip(rows, out):
            js = item["json"]
            for col in ("job_id", "title", "company", "category", "job_type", "location", "published_at", "expires_at", "url", "source", "tags"):
                self.assertEqual(js[col], source[col], (col, source["job_id"]))
            self.assertIn(js["fetched_at"], {today_before, today_after})


class CopyTruthTest(unittest.TestCase):
    def test_playbook_names_every_file_and_the_limits(self):
        text = PLAYBOOK.read_text(encoding="utf-8")
        for name in B.PACK_FILES.values():
            self.assertIn(name, text)
        for claim in ("500", "13 columns", "4-node", "$99", "60-day money-back guarantee",
                      B.SUPPORT_EMAIL, "Jobicy", "point-in-time", "not a hosted job board", "Google Sheets"):
            self.assertIn(claim, text)
        self.assertNotRegex(text, r"(?i)pre-wired|verified in code|guaranteed|scrape linkedin")

    def test_notion_blueprint_has_two_databases_three_views_and_formulas(self):
        text = NOTION.read_text(encoding="utf-8")
        for db in ("Remote Jobs", "Recruiting Pipeline"):
            self.assertIn(db, text)
        for view in ("New Remote Jobs", "Recruiting Pipeline", "Follow-ups Due"):
            self.assertIn(view, text)
        self.assertIn('dateBetween(now(), prop("Published"), "days")', text)
        self.assertIn('if(prop("Expires") < dateAdd(now(), 7, "days"), "yes", "no")', text)

    def test_pack_has_no_generic_placeholder_copy(self):
        for path in (SAMPLE, CALC, NOTION, PLAYBOOK, WORKFLOW):
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertNotRegex(text, r"(?i)lorem|recruiting ops record|placeholder row|acme|jane doe|verified in code|pre-wired")
        self.assertNotIn("metric_value", SAMPLE.read_text(encoding="utf-8"))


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
        self.assertIn("remote jobs", L.TAGS)
        self.assertIn("recruiting ops", L.TAGS)
        self.assertIn("n8n workflow", L.TAGS)
        self.assertEqual(CONFIG["gumroadTags"], L.TAGS)

    def test_verify_product_accepts_the_planned_live_shape_and_rejects_the_old_pack(self):
        good = {
            "name": L.TITLE,
            "custom_summary": L.SUBTITLE,
            "price": 9900,
            "published": True,
            "short_url": L.LISTING_URL,
            "tags": L.TAGS,
            "files": [{"name": L.FILE_NAME, "size": ZIP_PATH.stat().st_size}],
            "description": L.description_html(),
        }
        self.assertEqual(L.verify_product(good), [])
        old = {**good, "name": "Remote Jobs Ops Pack", "custom_summary": None, "tags": ["b2b ops pack"],
               "files": [{"name": "remote-jobs-ops-pack.zip", "size": 6563}],
               "description": "<p>Remote Jobs Ops Pack is a ready-to-deploy kit verified in code.</p>"}
        bad = "\n".join(L.verify_product(old))
        self.assertIn("title", bad)
        self.assertIn("subtitle", bad)
        self.assertIn("tag", bad)
        self.assertIn("old placeholder", bad)

    def test_config_records_keywords_and_the_buyer_guide_matches(self):
        self.assertGreaterEqual(len(CONFIG["keywords"]), 6)
        self.assertEqual(CONFIG["seo_audit"]["signals"], CONFIG["keywords"])
        self.assertEqual(CONFIG["gumroadProductId"], L.PRODUCT_ID)
        from scripts.build_packs_hub import PACKS
        spec = next(p for p in PACKS if p.slug == "remote-jobs-ops-pack")
        self.assertEqual(spec.keywords, CONFIG["keywords"])
        self.assertEqual(spec.gumroad_url, L.LISTING_URL)
        page = (ROOT / "packs" / "remote-jobs-ops-pack" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Remote Jobs Ops Pack", page)
        self.assertIn("FAQPage", page)
        self.assertIn("SoftwareApplication", page)
        self.assertIn("remote jobs ops pack", page)
        for kw in CONFIG["keywords"]:
            self.assertIn(html.escape(kw, quote=True), page)


if __name__ == "__main__":
    unittest.main()
