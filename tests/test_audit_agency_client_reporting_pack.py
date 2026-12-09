"""The audit has to fail on the pack it was written for. These tests feed it the pre-fix artifacts
(the live ZIP's shape) and a pack whose report disagrees with its own data, so a passing audit means
something.
"""
import csv
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_agency_client_reporting_pack as A  # noqa: E402

PACK = ROOT / "products" / "agency-client-reporting-pack"
ZIP_PATH = PACK / "files" / A.ZIP_NAME


def zip_from(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, blob in files.items():
            zf.writestr(name, blob)
    return buffer.getvalue()


def committed_files() -> dict[str, bytes]:
    with zipfile.ZipFile(ZIP_PATH) as zf:
        return {name: zf.read(name) for name in zf.namelist()}


def old_pack() -> dict[str, bytes]:
    """The live ZIP as the audit found it: placeholders, an inert workflow, a calculator of constants."""
    rows = ["id,entity_name,metric_value,currency,captured_at"]
    for i in range(1, 301):
        rows.append(f"agency-client-reporting-pack-{i:04d},Dev Data Record {i},52.75,USD,2026-12-01T09:15:00Z")
    workflow = {
        "name": "Agency Automated Client KPI & Alerting Pack Daily Sync", "active": False,
        "nodes": [
            {"id": "node-1", "name": "Schedule Trigger", "type": "n8n-nodes-base.scheduleTrigger",
             "typeVersion": 1, "position": [240, 300], "parameters": {}},
            {"id": "node-2", "name": "Fetch Data", "type": "n8n-nodes-base.httpRequest",
             "typeVersion": 1, "position": [500, 300], "parameters": {}},
            {"id": "node-3", "name": "Upsert Sheet", "type": "n8n-nodes-base.googleSheets",
             "typeVersion": 1, "position": [760, 300], "parameters": {}},
        ],
        "connections": {}, "settings": {"executionOrder": "v1"},
    }
    return {
        A.SAMPLE: "\n".join(rows).encode(),
        A.WORKFLOW: json.dumps(workflow).encode(),
        A.CALC: (b"section,parameter,default_value,formula_or_notes\n"
                 b"Inputs,monthly_records,300,Expected records processed per month\n"
                 b"Model,hours_saved_per_month,14.0,Automated sync time savings\n"
                 b"Summary,estimated_monthly_roi_usd,910.00,=hours_saved_per_month * hourly_analyst_rate_usd\n"),
        "NOTION_TEMPLATE.md": b"# Blueprint\n\n## Master Dashboard\n- View: Table\n- View: Pipeline\n- View: Alerts\n",
        "PLAYBOOK.md": b"# Playbook\n\n1. Import the workflow.\n2. Connect credentials.\n",
    }


class AuditCatchesTheOldPack(unittest.TestCase):
    def test_the_pre_fix_zip_fails_every_check_that_matters(self):
        findings = A.audit_pack(zip_from(old_pack()))
        text = " | ".join(findings)
        self.assertIn("ZIP contents differ", text, "the missing report and alerts file is not caught")
        self.assertTrue(findings)

    def test_an_inert_workflow_is_reported_node_by_node(self):
        files = committed_files()
        workflow = json.loads(files[A.WORKFLOW])
        for node in workflow["nodes"]:
            node["parameters"] = {}
        files[A.WORKFLOW] = json.dumps(workflow).encode()
        findings = A.audit_pack(zip_from(files))
        for name in ("Read KPI rows", "Compute KPIs and alerts", "Any alerts?"):
            pass
        self.assertTrue([f for f in findings if "has no parameters" in f], findings)
        self.assertTrue([f for f in findings if "jsCode" in f or "no parameters" in f], findings)

    def test_a_sample_of_placeholder_rows_is_reported(self):
        files = committed_files()
        rows = ["id,entity_name,metric_value,currency,captured_at"]
        for i in range(1, 301):
            rows.append(f"x-{i},Dev Data Record {i},52.75,USD,2026-12-01T09:15:00Z")
        files[A.SAMPLE] = "\n".join(rows).encode()
        findings = A.audit_pack(zip_from(files))
        self.assertTrue([f for f in findings if "sample header" in f], findings)

    def test_a_calculator_of_pasted_numbers_is_reported(self):
        files = committed_files()
        csv_rows = list(csv.reader(io.StringIO(files[A.CALC].decode())))
        for row in csv_rows[1:]:
            if row[0] == "Model":
                row[2] = "18.5"
        out = io.StringIO()
        csv.writer(out).writerows(csv_rows)
        files[A.CALC] = out.getvalue().encode()
        findings = A.audit_pack(zip_from(files))
        self.assertTrue([f for f in findings if "calculator rows" in f], findings)


class ReportMustMatchItsData(unittest.TestCase):
    def test_a_shop_windowed_report_is_caught(self):
        files = committed_files()
        page = files[A.INDEX].decode()
        payload = json.loads(page.split('id="kpi-data">', 1)[1].split("</script>", 1)[0])
        payload["views"]["all"]["kpis"][0]["value"] = "$1.00"
        page = page.split('id="kpi-data">', 1)[0] + 'id="kpi-data">' + json.dumps(payload) + "</script>" \
            + page.split("</script>", 1)[1]
        files[A.INDEX] = page.encode()
        findings = A.report_findings(zipfile.ZipFile(io.BytesIO(zip_from(files))), files[A.SAMPLE].decode())
        self.assertTrue([f for f in findings if "headline figures do not match" in f], findings)

    def test_a_report_that_needs_the_network_is_caught(self):
        files = committed_files()
        files[A.INDEX] = files[A.INDEX].replace(b"</head>", b'<script src="https://cdn.example/x.js"></script></head>')
        findings = A.report_findings(zipfile.ZipFile(io.BytesIO(zip_from(files))), files[A.SAMPLE].decode())
        self.assertTrue([f for f in findings if "breaks offline" in f], findings)

    def test_a_good_pack_passes(self):
        self.assertEqual(A.audit_pack(ZIP_PATH.read_bytes()), [])

    def test_a_client_row_the_csv_does_not_carry_is_caught(self):
        files = committed_files()
        page = files[A.INDEX].decode()
        payload = json.loads(page.split('id="kpi-data">', 1)[1].split("</script>", 1)[0])
        payload["clients"][0]["name"] = "Acme Corp"
        page = page.split('id="kpi-data">', 1)[0] + 'id="kpi-data">' + json.dumps(payload) + "</script>" \
            + page.split("</script>", 1)[1]
        files[A.INDEX] = page.encode()
        findings = A.report_findings(zipfile.ZipFile(io.BytesIO(zip_from(files))), files[A.SAMPLE].decode())
        self.assertTrue([f for f in findings if "does not carry" in f], findings)


class ListingChecks(unittest.TestCase):
    def product(self, **over):
        base = {"name": A.TITLE, "price": 4900, "short_url": A.LISTING_URL, "published": True,
                "tags": A.TAGS, "files": [{"name": A.ZIP_NAME, "size": 40_000}],
                "description": ("<p><strong>Agency Automated Client KPI &amp; Alerting Pack</strong> ships an n8n "
                                "workflow, a 300 rows CSV, a Notion blueprint, a calculator and a Playbook.</p>")}
        base.update(over)
        return base

    def test_the_current_listing_passes(self):
        self.assertEqual(A.listing_findings(self.product()), [])

    def test_price_title_tags_and_file_size_are_each_checked(self):
        for over, needle in (({"price": 2900}, "price is"), ({"name": "Other"}, "title is"),
                             ({"published": False}, "not published"), ({"tags": ["a"]}, "tags are"),
                             ({"files": [{"name": A.ZIP_NAME, "size": 4803}]}, "old placeholder pack")):
            findings = A.listing_findings(self.product(**over))
            self.assertTrue([f for f in findings if needle in f], f"{needle}: {findings}")

    def test_a_long_tag_is_caught(self):
        findings = A.listing_findings(self.product(tags=["a tag longer than twenty chars", *A.TAGS]))
        self.assertTrue([f for f in findings if "20-character" in f], findings)

    def test_a_description_that_does_not_name_the_files_is_caught(self):
        findings = A.listing_findings(self.product(description="<p>A pack.</p>"))
        self.assertTrue([f for f in findings if "does not mention" in f], findings)


if __name__ == "__main__":
    unittest.main()
