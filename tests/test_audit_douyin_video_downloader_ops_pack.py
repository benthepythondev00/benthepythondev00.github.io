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
import audit_douyin_video_downloader_ops_pack as A  # noqa: E402
import build_douyin_video_downloader_ops_pack as B  # noqa: E402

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
    def test_config_names_archives_and_copy_consistently(self):
        self.assertEqual(CFG["productId"], "prd_c8607ed9c1ed4aa8")
        self.assertEqual(CFG["priceCents"], 5900)
        self.assertEqual(CFG["originalArchive"]["name"], f"{CFG['slug']}.zip")
        self.assertEqual(CFG["refreshArchive"]["name"], f"V2-{CFG['slug']}.zip")
        self.assertEqual(CFG["listingCopy"]["name"], CFG["name"])
        self.assertIn(f"${CFG['priceUsd']}", CFG["listingCopy"]["description"])
        self.assertIn(f"{CFG['datasetRows']} rows with columns", CFG["listingCopy"]["description"])
        self.assertEqual(len(CFG["coverAssetUrls"]), 2)

    def test_committed_refresh_rebuilds_to_the_reviewed_bytes(self):
        built = B.build_bytes(CFG)
        self.assertEqual(built, REFRESH)
        self.assertEqual(B.main(["--check"]), 0)

    def test_committed_refresh_identity_and_workflow_fingerprints(self):
        raw = REFRESH
        self.assertEqual(len(raw), 4878)
        self.assertEqual(
            A.hashlib.sha256(raw).hexdigest(),
            "6d997648721b2f12fb96b4d2d0265369ba97ec0eafd708d4e7d41cacf9167edf",
        )
        self.assertEqual(
            A.hashlib.sha256(ORIGINAL).hexdigest(),
            "fd33e0d69045ae81a810c778c1808d9aeaddacfea7b9ccb52d5df7a19fd4a32e",
        )
        self.assertEqual(len(ORIGINAL), 6123)
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            workflow = json.loads(zf.read(CFG["workflowFilename"]))
        self.assertEqual(A.workflow_logic_fingerprint(workflow), CFG["workflowFingerprint"])
        self.assertEqual(
            A.process_code_fingerprint(workflow["nodes"][2]["parameters"]["jsCode"]),
            CFG["processFingerprint"],
        )
        self.assertEqual(CFG["workflowFingerprint"], "6cd7d8066729b4af")
        self.assertEqual(CFG["processFingerprint"], "4c8bf3186f69feb7")
        self.assertNotIn(CFG["workflowFingerprint"], A.LEGACY_GENERIC_FINGERPRINTS)
        self.assertNotIn(CFG["workflowFingerprint"], A.KNOWN_DEFECT_FINGERPRINTS)
        self.assertIn("804b900c58d4c780", A.KNOWN_DEFECT_FINGERPRINTS)


class AuditTest(unittest.TestCase):
    def test_refreshed_bundle_passes_every_check(self):
        p = product()
        public = public_page_data(p)
        files = {CFG["originalArchive"]["name"]: ORIGINAL, CFG["refreshArchive"]["name"]: REFRESH}
        self.assertEqual(A.audit_bundle(CFG, p, public, files, get=ok_get), [])
        self.assertEqual(A.parse_public_product(page_html(public))["id"], CFG["gumroadProductId"])

    def test_legacy_unrefreshed_listing_reports_missing_v2_and_stale_copy(self):
        legacy = product(
            files=[{"name": CFG["originalArchive"]["name"], "size": len(ORIGINAL), "url": "https://files.gumroad.com/attachments/original"}],
            description=(
                "<p><strong>Douyin Video &amp; Downloader Ops Pack</strong> is a manual change-review kit for Dev &amp; "
                "Data teams combining an importable n8n automation workflow, a 400-row synthetic dataset, "
                "a Notion workspace blueprint, and an ROI spreadsheet calculator for a one-time payment of "
                "<strong>$59</strong>.</p><p>Importable n8n Workflow: 3-node automation pipeline ready to import "
                "directly into your n8n workspace.</p>"
            ),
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
        self.assertIn("overclaim 'automation pipeline'", joined)

    def test_refresh_archive_detects_tampering_in_code_and_expected_output(self):
        workflow_name = CFG["workflowFilename"]
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(workflow_name))
        code = workflow["nodes"][2]["parameters"]["jsCode"]
        workflow["nodes"][2]["parameters"]["jsCode"] = code.replace("'excluded_unverified_rights'", "'invented_status'")
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        self.assertTrue(any("process node output disagrees" in finding for finding in findings))
        self.assertTrue(any("process code fingerprint" in finding or "workflow fingerprint" in finding for finding in findings))

        expected_name = f"{CFG['slug']}_expected_output.json"
        expected = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(expected_name))
        expected[0]["checklist_status"] = "invented_status"
        findings = A.audit_refresh_archive(CFG, rewrite({expected_name: json.dumps(expected).encode()}))
        self.assertTrue(any("expected output differs" in finding for finding in findings))

    def test_refresh_archive_detects_sample_calculator_notion_and_playbook_drift(self):
        csv_name = f"{CFG['slug']}_sample_{CFG['datasetRows']}.csv"
        rows = list(csv.reader(io.StringIO(zipfile.ZipFile(io.BytesIO(REFRESH)).read(csv_name).decode())))
        rows = rows[:5]
        buf = io.StringIO()
        csv.writer(buf).writerows(rows)
        findings = A.audit_refresh_archive(CFG, rewrite({csv_name: buf.getvalue().encode()}))
        self.assertTrue(any("V2 sample holds" in finding for finding in findings))

        calc_name = f"{CFG['slug']}_calculator.csv"
        calc = zipfile.ZipFile(io.BytesIO(REFRESH)).read(calc_name).decode().replace("=C2*C4/60", "=C2*C4/600")
        findings = A.audit_refresh_archive(CFG, rewrite({calc_name: calc.encode()}))
        self.assertTrue(any("hours_saved_per_month formula is wrong" in finding for finding in findings))

        notion_name = "NOTION_TEMPLATE.md"
        notion = zipfile.ZipFile(io.BytesIO(REFRESH)).read(notion_name).decode().replace("- View: Format Issues", "")
        findings = A.audit_refresh_archive(CFG, rewrite({notion_name: notion.encode()}))
        self.assertTrue(any("missing view 'Format Issues'" in finding for finding in findings))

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

    def test_independent_reference_rules_and_edge_cases(self):
        zf = zipfile.ZipFile(io.BytesIO(REFRESH))
        csv_name = f"{CFG['slug']}_sample_{CFG['datasetRows']}.csv"
        body = list(csv.DictReader(io.StringIO(zf.read(csv_name).decode())))
        self.assertEqual(len(body), CFG["datasetRows"])
        sample_rows = body[:len(CFG["sampleRows"])]
        self.assertEqual(A.reference_outcomes(sample_rows), CFG["sampleExpectedOutput"])
        self.assertEqual([A._sample_row(row) for row in sample_rows], CFG["sampleRows"])
        workflow = json.loads(zf.read(CFG["workflowFilename"]))
        runtime_rows = A.run_code_node(workflow, CFG["sampleNodeName"], [])
        runtime_output = A.run_code_node(workflow, CFG["processNodeName"], runtime_rows)
        self.assertEqual(runtime_rows, CFG["sampleRows"])
        self.assertEqual(runtime_output, CFG["sampleExpectedOutput"])

        full_reference = A.reference_outcomes(body)
        self.assertEqual(len(full_reference), 400)
        self.assertEqual(sum(1 for row in full_reference if row["checklist_status"] == "export_ready"), 265)
        self.assertEqual(sum(1 for row in full_reference if row["checklist_status"] == "format_issue"), 68)
        self.assertEqual(sum(1 for row in full_reference if row["checklist_status"] == "excluded_unverified_rights"), 67)
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], body), full_reference)

        edge_rows = [
            {"clip_id": "EDGE-1", "owner_permission": "authorized", "format": "mov", "duration_sec": 45, "export_status": "ready"},
            {"clip_id": "EDGE-2", "owner_permission": "Authorized", "format": "MP4", "duration_sec": 3600, "export_status": "completed"},
            {"clip_id": "EDGE-3", "owner_permission": "authorized", "format": "mp4", "duration_sec": 0, "export_status": "ready"},
            {"clip_id": "EDGE-4", "owner_permission": "authorized", "format": "mp4", "duration_sec": -5, "export_status": "ready"},
            {"clip_id": "EDGE-5", "owner_permission": "authorized", "format": "mp4", "duration_sec": 3601, "export_status": "ready"},
            {"clip_id": "EDGE-6", "owner_permission": "authorized", "format": "mp4", "duration_sec": "abc", "export_status": "ready"},
            {"clip_id": "EDGE-7", "owner_permission": "authorized", "format": "", "duration_sec": 30, "export_status": "ready"},
            {"clip_id": "EDGE-8", "owner_permission": "authorized", "format": "mov", "duration_sec": 30, "export_status": ""},
            {"clip_id": "EDGE-9", "owner_permission": "authorized", "format": "mov", "duration_sec": 30, "export_status": "pending"},
            {"clip_id": "EDGE-10", "owner_permission": "unknown", "format": "flv", "duration_sec": 10, "export_status": "ready"},
            {"clip_id": "EDGE-11", "owner_permission": "authorized", "format": "mp4", "duration_sec": 45.5, "export_status": "ready"},
        ]
        expected_edges = [
            {"clip_id": "EDGE-1", "checklist_status": "export_ready", "export_eligible": True, "reason": "authorized_and_valid", "format": "mov", "duration_sec": 45},
            {"clip_id": "EDGE-2", "checklist_status": "export_ready", "export_eligible": True, "reason": "authorized_and_valid", "format": "mp4", "duration_sec": 3600},
            {"clip_id": "EDGE-3", "checklist_status": "format_issue", "export_eligible": False, "reason": "invalid_duration", "format": "mp4", "duration_sec": 0},
            {"clip_id": "EDGE-4", "checklist_status": "format_issue", "export_eligible": False, "reason": "invalid_duration", "format": "mp4", "duration_sec": -5},
            {"clip_id": "EDGE-5", "checklist_status": "format_issue", "export_eligible": False, "reason": "invalid_duration", "format": "mp4", "duration_sec": 3601},
            {"clip_id": "EDGE-6", "checklist_status": "format_issue", "export_eligible": False, "reason": "invalid_duration", "format": "mp4", "duration_sec": None},
            {"clip_id": "EDGE-7", "checklist_status": "format_issue", "export_eligible": False, "reason": "unsupported_format", "format": None, "duration_sec": 30},
            {"clip_id": "EDGE-8", "checklist_status": "export_blocked", "export_eligible": False, "reason": "export_status_missing", "format": "mov", "duration_sec": 30},
            {"clip_id": "EDGE-9", "checklist_status": "export_blocked", "export_eligible": False, "reason": "export_status_pending", "format": "mov", "duration_sec": 30},
            {"clip_id": "EDGE-10", "checklist_status": "excluded_unverified_rights", "export_eligible": False, "reason": "unknown_usage_rights", "format": "flv", "duration_sec": 10},
            {"clip_id": "EDGE-11", "checklist_status": "export_ready", "export_eligible": True, "reason": "authorized_and_valid", "format": "mp4", "duration_sec": 45.5},
        ]
        self.assertEqual(A.reference_outcomes(edge_rows), expected_edges)
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], edge_rows), expected_edges)

        for bad in (
            {"clip_id": "", "owner_permission": "authorized", "format": "mp4", "duration_sec": 30, "export_status": "ready"},
            {"owner_permission": "authorized", "format": "mp4", "duration_sec": 30, "export_status": "ready"},
        ):
            with self.assertRaises(ValueError):
                A.reference_outcomes([bad])
            with self.assertRaises(ValueError):
                A.run_code_node(workflow, CFG["processNodeName"], [bad])

    def test_calculator_recomputes_with_changed_inputs(self):
        zf = zipfile.ZipFile(io.BytesIO(REFRESH))
        calc_text = zf.read(f"{CFG['slug']}_calculator.csv").decode()
        defaults = A.calculator_values(calc_text)
        self.assertAlmostEqual(defaults[("C", 6)], 0.0, places=2)
        self.assertAlmostEqual(defaults[("C", 7)], 0.0, places=2)
        changed = A.calculator_values(calc_text, {("C", 2): 400.0, ("C", 3): 65.0, ("C", 4): 1.0, ("C", 5): 50.0})
        self.assertAlmostEqual(changed[("C", 6)], 400.0 / 60.0, places=2)
        self.assertAlmostEqual(changed[("C", 7)], 400.0 / 60.0 * 65.0 - 50.0, places=2)

    def test_listing_and_public_page_mismatches_are_named(self):
        bad = product(name="Wrong Pack", price=4900, custom_summary="Wrong summary")
        bad_public = public_page_data(bad, price_cents=4900, covers=[], file_summaries={"product": {"count": 1, "total_size": 1}})
        findings = A.audit_listing(CFG, bad, bad_public, get=ok_get)
        joined = " ".join(findings)
        self.assertIn("seller title is 'Wrong Pack'", joined)
        self.assertIn("seller price is 4900", joined)
        self.assertIn("public page price is 4900", joined)
        self.assertIn("public page has no cover image", joined)
        self.assertIn("public page reports 1 files", joined)
        self.assertIn("public page total file size differs", joined)

    def test_cover_asset_failures_are_reported(self):
        def get(url, headers=None, timeout=120, method="GET"):
            if "hero" in url:
                return 404, {}, b"missing"
            return 200, {"Content-Type": "text/html"}, b"<html>"

        findings = A.audit_listing(CFG, product(), public_page_data(), get=get)
        joined = " ".join(findings)
        self.assertIn("live cover asset", joined)
        self.assertIn("HTTP 404", joined)
        self.assertIn("expected an image", joined)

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
        self.assertEqual(len(calls), 2)
        self.assertIsNone(calls[1])

        calls.clear()

        def ok(url, headers=None, timeout=120, method="GET"):
            calls.append(headers)
            return 200, {}, b"direct"

        with mock.patch.object(A, "token", return_value="test-token"):
            self.assertEqual(A.download_seller_file({"url": "https://files.gumroad.com/attachments/x"}, get=ok), b"direct")
        self.assertEqual(len(calls), 1)

    def test_refresh_archive_checks_workflow_instance_id(self):
        workflow_name = CFG["workflowFilename"]
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(workflow_name))
        workflow["meta"] = {"instanceId": "wrong-instance"}
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        self.assertTrue(any("instanceId does not match" in finding for finding in findings))

    def test_cover_claim_findings_catches_stale_v1_and_passes_clean_v2(self):
        stale = (
            "AUTOMATION PIPELINE 3 CONNECTED NODES Scheduled cron trigger "
            "Sample observations Live HTTP data pull Flag material changes "
            "Auto-synced table rows n8n Social Sync Research ROI Sheet "
            "60-DAY GUARANTEE 400 VERIFIED CSV ROWS douyin-video_workflow.json "
            "Automated Daily Sync Pipeline entity_name metric_value"
        )
        findings = A.cover_claim_findings(stale)
        joined = " ".join(findings)
        self.assertIn("automation pipeline", joined)
        self.assertIn("60-day guarantee", joined)
        self.assertIn("Scheduled cron trigger", joined)
        self.assertIn("Live HTTP data pull", joined)
        self.assertIn("Auto-synced table rows", joined)
        self.assertIn("verified CSV rows", joined)
        self.assertIn("Flag material changes", joined)
        self.assertIn("Sample observations", joined)
        self.assertIn("legacy non-pack filenames", joined)
        self.assertIn("n8n Social Sync", joined)
        self.assertIn("Research ROI Sheet", joined)
        self.assertIn("Automated Daily Sync Pipeline", joined)
        self.assertIn("legacy generic CSV columns", joined)

        clean = (
            "Douyin Video & Downloader Ops Pack V2 $59 One-Time "
            "Offline n8n Authorized Clip Export Checklist "
            "Run example -> Sample clip inventory -> Enforce rights & validate export format "
            "400 synthetic clip rows (clip_id, owner_permission, format, duration_sec, export_status)"
        )
        self.assertEqual(A.cover_claim_findings(clean), [])

    def test_cover_probe_and_ocr_fall_back_to_original_url(self):
        p = product(
            covers=[
                {
                    "type": "image",
                    "url": "https://public-files.gumroad.com/resized-blocked",
                    "original_url": "https://public-files.gumroad.com/original-ok",
                    "width": 670,
                    "height": 670,
                }
            ]
        )
        public = public_page_data(p)

        def get(url, headers=None, timeout=120, method="GET"):
            if "resized-blocked" in url:
                return 403, {}, b""
            return 200, {"Content-Type": "image/png"}, b"png-bytes"

        self.assertEqual(A.audit_listing(CFG, p, public, get=get), [])
        with mock.patch.object(A, "ocr_image", return_value="Scheduled cron trigger 60-day guarantee"):
            ocr_findings = A.fetch_cover_claims(CFG, public, get=get)
        self.assertTrue(any("Scheduled cron trigger" in f for f in ocr_findings))
        self.assertTrue(any("60-day guarantee" in f for f in ocr_findings))

        files = {CFG["originalArchive"]["name"]: ORIGINAL, CFG["refreshArchive"]["name"]: REFRESH}
        with mock.patch.object(A, "ocr_image", return_value="Offline n8n Authorized Clip Export Checklist"):
            self.assertEqual(A.run_audit(CFG, p, public, files, get=get, check_cover_claims=True), [])


if __name__ == "__main__":
    unittest.main()
