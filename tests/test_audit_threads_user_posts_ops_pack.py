import csv
import html
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_threads_user_posts_ops_pack as A  # noqa: E402
import build_threads_user_posts_ops_pack as B  # noqa: E402

CFG = A.load_config()
ORIGINAL = (A.PACK / "files" / CFG["originalArchive"]["name"]).read_bytes()
REFRESH = (A.PACK / "files" / CFG["refreshArchive"]["name"]).read_bytes()


def product(**over):
    p = {
        "id": CFG["gumroadProductId"],
        "name": CFG["name"],
        "price": CFG["priceCents"],
        "currency": "usd",
        "short_url": CFG["checkoutUrl"],
        "published": True,
        "deleted": False,
        "sales_count": 0,
        "sales_usd_cents": 0,
        "tags": ["n8n workflow", "csv dataset", "automation kit", "data template", "b2b ops pack", "dev data"],
        "variants": [],
        "sections": [],
        "bundle_products": [],
        "additional_details": [],
        "custom_delivery_url": None,
        "custom_html": None,
        "rich_content": [],
        "is_tiered_membership": False,
        "description": CFG["listingCopy"]["description"],
        "custom_summary": CFG["listingCopy"]["custom_summary"],
        "files": [
            {"name": CFG["originalArchive"]["name"], "size": len(ORIGINAL), "url": "https://files.gumroad.com/attachments/original"},
            {"name": CFG["refreshArchive"]["name"], "size": len(REFRESH), "url": "https://files.gumroad.com/attachments/refresh"},
        ],
        "covers": [{"type": "image", "url": "https://public-files.gumroad.com/cover", "width": 670, "height": 670}],
    }
    p.update(over)
    return p


def public_page_data(p=None, **over):
    p = p or product()
    public = {
        "id": p["id"],
        "long_url": p["short_url"],
        "is_published": p["published"],
        "name": p["name"],
        "price_cents": p["price"],
        "currency_code": p["currency"],
        "native_type": "digital",
        "description_html": p["description"],
        "summary": p["custom_summary"],
        "file_summaries": {
            "product": {
                "count": len(p["files"]),
                "total_size": sum(int(f["size"]) for f in p["files"]),
            }
        },
        "covers": list(p["covers"]),
    }
    public.update(over)
    return public


def page_html(public):
    return f'<div data-page="{html.escape(json.dumps({"props": {"product": public}}))}"></div>'


def ok_get(url, headers=None, timeout=120, method="GET"):
    return 200, {"Content-Type": "image/png"}, b"png"


def rewrite(replacements: dict[str, bytes]) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(REFRESH)) as src, zipfile.ZipFile(out, "w") as dst:
        for name in src.namelist():
            dst.writestr(zipfile.ZipInfo(name), replacements.get(name, src.read(name)), compress_type=zipfile.ZIP_DEFLATED)
    return out.getvalue()


class BuildTest(unittest.TestCase):
    def test_committed_refresh_rebuilds_to_the_reviewed_bytes(self):
        built = B.build_bytes(CFG)
        self.assertEqual(built, REFRESH)
        self.assertEqual(B.main(["--check"]), 0)


class AuditTest(unittest.TestCase):
    def test_isolated_execution_matches_reviewed_nodes(self):
        execution = json.loads((A.PACK / "n8n-execution.json").read_text())
        self.assertEqual(execution["status"], "success")
        self.assertTrue(execution["finished"])
        self.assertEqual(set(execution["data"]), {"resultData"})
        result = execution["data"]["resultData"]
        self.assertEqual(result["lastNodeExecuted"], CFG["processNodeName"])
        sample = list(csv.DictReader((A.PACK / f"{CFG['slug']}_sample_400.csv").read_text().splitlines()))
        expected = {
            "Run example": [{}],
            CFG["sampleNodeName"]: sample[:4],
            CFG["processNodeName"]: CFG["sampleExpectedOutput"],
        }
        self.assertEqual(result["runData"].keys(), expected.keys())
        for node, rows in expected.items():
            run, = result["runData"][node]
            self.assertEqual(run["executionStatus"], "success")
            items, = run["data"]["main"]
            self.assertEqual([item["json"] for item in items], rows)


    def test_refreshed_bundle_passes_every_check(self):
        p = product()
        public = public_page_data(p)
        files = {CFG["originalArchive"]["name"]: ORIGINAL, CFG["refreshArchive"]["name"]: REFRESH}
        self.assertEqual(A.audit_bundle(CFG, p, public, files, get=ok_get), [])
        self.assertEqual(A.parse_public_product(page_html(public))["id"], CFG["gumroadProductId"])

    def test_legacy_unrefreshed_listing_reports_missing_v2_and_stale_copy(self):
        legacy = product(
            files=[{"name": CFG["originalArchive"]["name"], "size": len(ORIGINAL), "url": "https://files.gumroad.com/attachments/original"}],
            description="<p>Threads User Posts Ops Pack is a manual change-review kit.</p>",
            custom_summary=None,
        )
        public = public_page_data(legacy)
        files = {CFG["originalArchive"]["name"]: ORIGINAL}
        findings = A.audit_bundle(CFG, legacy, public, files, get=ok_get)
        joined = " ".join(findings)
        self.assertIn("additive V2 domain refresh is not live", joined)
        self.assertIn("seller attachments are", joined)
        self.assertIn("seller description is not the V2 domain refresh copy", joined)
        self.assertIn("seller custom summary is not the V2 domain refresh summary", joined)

    def test_refresh_archive_detects_tampering_in_code_and_expected_output(self):
        workflow_name = CFG["workflowFilename"]
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(workflow_name))
        code = workflow["nodes"][2]["parameters"]["jsCode"]
        workflow["nodes"][2]["parameters"]["jsCode"] = code.replace("'new_post'", "'invented_event'")
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        self.assertTrue(any("process node output disagrees" in finding for finding in findings))

        expected_name = f"{CFG['slug']}_expected_output.json"
        expected = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(expected_name))
        expected[0]["post_id"] = "POST-999"
        findings = A.audit_refresh_archive(CFG, rewrite({expected_name: json.dumps(expected).encode()}))
        self.assertTrue(any("expected output differs" in finding for finding in findings))

    def test_refresh_archive_detects_author_redaction_leak(self):
        workflow_name = CFG["workflowFilename"]
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(workflow_name))
        code = workflow["nodes"][2]["parameters"]["jsCode"]
        workflow["nodes"][2]["parameters"]["jsCode"] = code.replace(
            "author_redacted: true, duplicates_suppressed: rec.dups",
            "author_redacted: false, author_handle: 'leaked', duplicates_suppressed: rec.dups",
        )
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        joined = " ".join(findings)
        self.assertIn("leaks the author_handle field", joined)
        self.assertIn("missing author_redacted: true", joined)

    def test_refresh_archive_detects_sample_calculator_notion_and_playbook_drift(self):
        csv_name = f"{CFG['slug']}_sample_{CFG['datasetRows']}.csv"
        rows = list(csv.reader(io.StringIO(zipfile.ZipFile(io.BytesIO(REFRESH)).read(csv_name).decode())))
        rows = rows[:6]
        buf = io.StringIO()
        csv.writer(buf).writerows(rows)
        findings = A.audit_refresh_archive(CFG, rewrite({csv_name: buf.getvalue().encode()}))
        self.assertTrue(any("V2 sample holds" in finding for finding in findings))

        calc_name = f"{CFG['slug']}_calculator.csv"
        calc = zipfile.ZipFile(io.BytesIO(REFRESH)).read(calc_name).decode().replace("=C2*C4/60", "=C2*C4/600")
        findings = A.audit_refresh_archive(CFG, rewrite({calc_name: calc.encode()}))
        self.assertTrue(any("hours_saved_per_month formula is wrong" in finding for finding in findings))

        notion_name = "NOTION_TEMPLATE.md"
        notion = zipfile.ZipFile(io.BytesIO(REFRESH)).read(notion_name).decode().replace("- View: Duplicate Suppression", "")
        findings = A.audit_refresh_archive(CFG, rewrite({notion_name: notion.encode()}))
        self.assertTrue(any("missing view 'Duplicate Suppression'" in finding for finding in findings))

        playbook_name = "PLAYBOOK.md"
        playbook = zipfile.ZipFile(io.BytesIO(REFRESH)).read(playbook_name).decode().replace(
            "Start with this V2 archive. The original archive remains attached for reference.", ""
        )
        findings = A.audit_refresh_archive(CFG, rewrite({playbook_name: playbook.encode()}))
        self.assertTrue(any("V2 playbook is missing" in finding for finding in findings))

    def test_original_archive_must_be_preserved(self):
        findings = A.audit_original_archive(CFG, REFRESH)
        joined = " ".join(findings)
        self.assertIn("original archive is", joined)
        self.assertIn("contents differ", joined)

    def test_independent_reference_rules_match_workflow_outputs(self):
        zf = zipfile.ZipFile(io.BytesIO(REFRESH))
        csv_name = f"{CFG['slug']}_sample_{CFG['datasetRows']}.csv"
        body = list(csv.DictReader(io.StringIO(zf.read(csv_name).decode())))
        self.assertEqual(A.reference_outcomes(body[:A.EXAMPLE_ROWS]), CFG["sampleExpectedOutput"])
        workflow = json.loads(zf.read(CFG["workflowFilename"]))
        runtime_rows = A.run_code_node(workflow, CFG["sampleNodeName"], [])
        runtime_output = A.run_code_node(workflow, CFG["processNodeName"], runtime_rows)
        self.assertEqual(runtime_rows, body[:A.EXAMPLE_ROWS])
        self.assertEqual(runtime_output, CFG["sampleExpectedOutput"])
        self.assertNotIn("@alice_demo", json.dumps(runtime_output))
        self.assertNotIn("@bob_demo", json.dumps(runtime_output))
        self.assertNotIn("author_handle", json.dumps(runtime_output))
        full_output = A.run_code_node(workflow, CFG["processNodeName"], body)
        self.assertEqual(full_output, A.reference_outcomes(body))
        self.assertEqual(len(full_output), 299)
        self.assertFalse(any("author_handle" in json.dumps(item) or "@" in json.dumps(item) for item in full_output))

    def test_reference_rules_reject_conflicts_and_need_two_snapshots(self):
        conflicting = [
            {"post_id": "POST-1", "author_handle": "@a", "edit_timestamp": "2026-12-18T08:00:00Z", "text_version": "v1", "snapshot_date": "2026-12-18"},
            {"post_id": "POST-1", "author_handle": "@a", "edit_timestamp": "2026-12-19T08:00:00Z", "text_version": "v1", "snapshot_date": "2026-12-19"},
            {"post_id": "POST-1", "author_handle": "@a", "edit_timestamp": "2026-12-19T09:00:00Z", "text_version": "v2", "snapshot_date": "2026-12-19"},
        ]
        with self.assertRaisesRegex(ValueError, "Conflicting post versions on 2026-12-19 for POST-1"):
            A.reference_outcomes(conflicting)

        single = [{"post_id": "POST-1", "author_handle": "@a", "edit_timestamp": "2026-12-18T08:00:00Z", "text_version": "v1", "snapshot_date": "2026-12-18"}]
        with self.assertRaisesRegex(ValueError, "at least two dated post snapshots"):
            A.reference_outcomes(single)

        stable = [
            {"post_id": "POST-1", "author_handle": "@a", "edit_timestamp": "2026-12-18T08:00:00Z", "text_version": "v1", "snapshot_date": "2026-12-18"},
            {"post_id": "POST-1", "author_handle": "@a", "edit_timestamp": "2026-12-18T08:00:00Z", "text_version": "v1", "snapshot_date": "2026-12-19"},
        ]
        self.assertEqual(A.reference_outcomes(stable), [])

    def test_calculator_recomputes_with_changed_inputs(self):
        zf = zipfile.ZipFile(io.BytesIO(REFRESH))
        calc_text = zf.read(f"{CFG['slug']}_calculator.csv").decode()
        defaults = A.calculator_values(calc_text)
        self.assertAlmostEqual(defaults[("C", 6)], 0.0, places=2)
        self.assertAlmostEqual(defaults[("C", 7)], 0.0, places=2)
        changed = A.calculator_values(calc_text, {("C", 2): 400.0, ("C", 3): 65.0, ("C", 4): 1.0, ("C", 5): 50.0})
        self.assertAlmostEqual(changed[("C", 6)], 400 / 60, places=2)
        self.assertAlmostEqual(changed[("C", 7)], (400 / 60) * 65 - 50, places=2)

    def test_listing_and_public_page_mismatches_are_named(self):
        bad = product(name="Wrong Pack", price=8900, custom_summary="Wrong summary", tags=["broken tag over 19 chars"])
        bad_public = public_page_data(bad, price_cents=8900, covers=[], file_summaries={"product": {"count": 1, "total_size": 1}})
        findings = A.audit_listing(CFG, bad, bad_public, get=ok_get)
        joined = " ".join(findings)
        self.assertIn("seller title is 'Wrong Pack'", joined)
        self.assertIn("seller price is 8900", joined)
        self.assertIn("seller tag", joined)
        self.assertIn("public page price is 8900", joined)
        self.assertIn("public page has no cover image", joined)
        self.assertIn("public page reports 1 files", joined)
        self.assertIn("public page total file size differs", joined)

    def test_stale_cover_claim_text_is_flagged(self):
        claims = A.cover_claim_findings(
            "THREADS-USER_WORKFLOW.JSON N8N V1; step_03 Flag material changes; Sample: PST-8921 @designops_daily 14.2k; 60-DAY GUARANTEE"
        )
        joined = " ".join(claims)
        self.assertIn("legacy N8N V1", joined)
        self.assertIn("Flag material changes", joined)
        self.assertIn("PST-8921", joined)
        self.assertIn("60-day guarantee", joined)
        self.assertEqual(A.cover_claim_findings("Threads User Posts Ops Pack $59 V2 Redacted Post Change Report"), [])

    def test_seller_download_tries_bearer_then_falls_back(self):
        calls = []

        def get(url, headers=None, timeout=120, method="GET"):
            calls.append(headers)
            if headers and "Authorization" in headers:
                return 403, {}, b"denied"
            return 200, {}, b"zip-bytes"

        with mock.patch.object(A, "token", return_value="test-token"):
            self.assertEqual(A.download_seller_file({"url": "https://files.gumroad.com/attachments/x"}, get=get), b"zip-bytes")
        self.assertEqual(calls[0], {"Authorization": "Bearer test-token"})
        self.assertIsNone(calls[1])

        calls.clear()

        def ok(url, headers=None, timeout=120, method="GET"):
            calls.append(headers)
            return 200, {}, b"direct"

        with mock.patch.object(A, "token", return_value="test-token"):
            self.assertEqual(A.download_seller_file({"url": "https://files.gumroad.com/attachments/x"}, get=ok), b"direct")
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
