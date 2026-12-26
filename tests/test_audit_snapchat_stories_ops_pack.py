import csv
import html
import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_snapchat_stories_ops_pack as A  # noqa: E402
import build_snapchat_stories_ops_pack as B  # noqa: E402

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


COVER_URL = "https://public-files.gumroad.com/cover"
ASSETS_BY_URL = {asset["url"]: ROOT / asset["path"] for asset in CFG["coverAssets"]}


def asset_bytes(url: str) -> bytes:
    if url in ASSETS_BY_URL:
        return ASSETS_BY_URL[url].read_bytes()
    if url == COVER_URL:
        return (ROOT / CFG["coverAssets"][0]["path"]).read_bytes()
    return b"png"


def ok_get(url, headers=None, timeout=120, method="GET"):
    return 200, {"Content-Type": "image/png"}, asset_bytes(url)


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

    def test_committed_refresh_identity_and_workflow_fingerprints(self):
        self.assertEqual(len(REFRESH), 4702)
        self.assertEqual(
            A.hashlib.sha256(REFRESH).hexdigest(),
            "5606c2d57c01a502ded4d9c8ca269d32040a287fa4f3a4dd1229a6be16a7b380",
        )
        with zipfile.ZipFile(io.BytesIO(REFRESH)) as zf:
            workflow = json.loads(zf.read(CFG["workflowFilename"]))
        self.assertEqual(A.workflow_logic_fingerprint(workflow), CFG["workflowFingerprint"])
        self.assertEqual(
            A.process_code_fingerprint(workflow["nodes"][2]["parameters"]["jsCode"]),
            CFG["processFingerprint"],
        )
        self.assertEqual(CFG["workflowFingerprint"], "7387f4b0b0ac87d1")
        self.assertEqual(CFG["processFingerprint"], "32b99a591d554796")
        self.assertNotIn(CFG["workflowFingerprint"], A.LEGACY_GENERIC_FINGERPRINTS)
        self.assertNotIn(CFG["workflowFingerprint"], A.KNOWN_DEFECT_FINGERPRINTS)


class AuditTest(unittest.TestCase):
    def test_http_get_marks_live_requests_with_qa_probe_header(self):
        captured = {}

        class Response:
            status = 200
            headers = {"Content-Type": "text/html"}

            def read(self):
                return b"ok"

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def fake_urlopen(req, timeout=0):
            captured["headers"] = dict(req.header_items())
            return Response()

        with mock.patch.object(A.urllib.request, "urlopen", fake_urlopen):
            self.assertEqual(A.http_get("https://example.test/page"), (200, {"Content-Type": "text/html"}, b"ok"))
        self.assertEqual(captured["headers"].get("X-ie-probe"), "1")

    def test_public_page_audit_flags_stale_v1_and_accepts_v2_copy(self):
        required = [
            CFG["workflowFilename"],
            CFG["sampleNodeName"],
            CFG["processNodeName"],
            f"{CFG['slug']}_expected_output.json",
            *CFG["datasetColumns"],
            *CFG["notionViews"],
            "Expired story",
            "New story",
            CFG["checkoutUrl"],
        ]
        v2_markup = "<p>" + " ".join(required) + "</p>"
        catalog_required = [
            CFG["workflowFilename"],
            CFG["datasetColumns"][0],
        ]
        v2_catalog = "<rss>" + " ".join(catalog_required) + "</rss>"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for rel in A.PUBLIC_PAGE_FILES:
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(v2_markup, encoding="utf-8")
            for rel in A.PUBLIC_CATALOG_FILES:
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(v2_catalog, encoding="utf-8")
            self.assertEqual(A.audit_public_pages(CFG, root=root), [])

            stale = root / A.PUBLIC_PAGE_FILES[0]
            stale.write_text("<p>Flag material changes and Sample observations 5.88 KB 134 series</p>", encoding="utf-8")
            stale_catalog = root / A.PUBLIC_CATALOG_FILES[0]
            stale_catalog.write_text("<p>manual change-review kit</p>", encoding="utf-8")
            findings = A.audit_public_pages(CFG, root=root)
            joined = " ".join(findings)
            self.assertIn("does not name V2 fact", joined)
            self.assertIn("still carries legacy V1 claim 'Flag material changes'", joined)
            self.assertIn("still carries legacy V1 claim 'manual change-review kit'", joined)

    def test_refreshed_bundle_passes_every_check(self):
        p = product()
        public = public_page_data(p)
        files = {CFG["originalArchive"]["name"]: ORIGINAL, CFG["refreshArchive"]["name"]: REFRESH}
        self.assertEqual(A.audit_bundle(CFG, p, public, files, get=ok_get), [])
        self.assertEqual(A.parse_public_product(page_html(public))["id"], CFG["gumroadProductId"])

    def test_legacy_unrefreshed_listing_reports_missing_v2_and_stale_copy(self):
        legacy = product(
            files=[{"name": CFG["originalArchive"]["name"], "size": len(ORIGINAL), "url": "https://files.gumroad.com/attachments/original"}],
            description="<p>Snapchat Stories Ops Pack is a manual change-review kit.</p>",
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
        workflow["nodes"][2]["parameters"]["jsCode"] = code.replace("'new_story'", "'invented_event'")
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        self.assertTrue(any("process node output disagrees" in finding for finding in findings))
        self.assertTrue(any("V2 workflow fingerprint is" in finding for finding in findings))
        self.assertTrue(any("process code fingerprint" in finding for finding in findings))

        expected_name = f"{CFG['slug']}_expected_output.json"
        expected = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(expected_name))
        expected[0]["story_id"] = "ST-99"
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
        notion = zipfile.ZipFile(io.BytesIO(REFRESH)).read(notion_name).decode().replace("- View: Failed Read Log", "")
        findings = A.audit_refresh_archive(CFG, rewrite({notion_name: notion.encode()}))
        self.assertTrue(any("missing view 'Failed Read Log'" in finding for finding in findings))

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

    def test_independent_reference_rules_and_failed_read_edge_cases(self):
        zf = zipfile.ZipFile(io.BytesIO(REFRESH))
        csv_name = f"{CFG['slug']}_sample_{CFG['datasetRows']}.csv"
        body = list(csv.DictReader(io.StringIO(zf.read(csv_name).decode())))
        self.assertEqual(A.reference_outcomes(body[:3]), CFG["sampleExpectedOutput"])
        self.assertEqual(len(body), CFG["datasetRows"])
        workflow = json.loads(zf.read(CFG["workflowFilename"]))
        runtime_rows = A.run_code_node(workflow, CFG["sampleNodeName"], [])
        runtime_output = A.run_code_node(workflow, CFG["processNodeName"], runtime_rows)
        self.assertEqual(runtime_rows, body[:3])
        self.assertEqual(runtime_output, CFG["sampleExpectedOutput"])
        full_output = A.run_code_node(workflow, CFG["processNodeName"], body)
        full_reference = A.reference_outcomes(body)
        self.assertEqual(len(full_output), 399)
        self.assertEqual(full_output, full_reference)

        failed_latest = [
            {"story_id": "ST-01", "timestamp": "2026-12-18T10:00:00Z", "visibility": "public", "expiry": "2026-12-19T08:00:00Z", "read_status": "ok"},
            {"story_id": "", "timestamp": "2026-12-19T09:00:00Z", "visibility": "public", "expiry": "", "read_status": "failed"},
        ]
        self.assertEqual(A.reference_outcomes(failed_latest), [{
            "story_id": None,
            "event_type": "read_failed_state_preserved",
            "visibility": None,
            "expiry": None,
            "failed_reads_ignored": 1,
        }])
        unexpired_missing = [
            {"story_id": "ST-01", "timestamp": "2026-12-18T10:00:00Z", "visibility": "public", "expiry": "2026-12-20T08:00:00Z", "read_status": "ok"},
            {"story_id": "ST-02", "timestamp": "2026-12-19T09:00:00Z", "visibility": "public", "expiry": "2026-12-21T08:00:00Z", "read_status": "ok"},
        ]
        self.assertEqual(
            A.reference_outcomes(unexpired_missing),
            [
                {"story_id": "ST-01", "event_type": "missing_before_expiry", "visibility": "public",
                 "expiry": "2026-12-20T08:00:00Z", "failed_reads_ignored": 0},
                {"story_id": "ST-02", "event_type": "new_story", "visibility": "public",
                 "expiry": "2026-12-21T08:00:00Z", "failed_reads_ignored": 0},
            ],
        )
        self.assertEqual(A.reference_outcomes(unexpired_missing[:1]), [])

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
        bad = product(name="Wrong Pack", price=8900, custom_summary="Wrong summary")
        bad_public = public_page_data(bad, price_cents=8900, covers=[], file_summaries={"product": {"count": 1, "total_size": 1}})
        findings = A.audit_listing(CFG, bad, bad_public, get=ok_get)
        joined = " ".join(findings)
        self.assertIn("seller title is 'Wrong Pack'", joined)
        self.assertIn("seller price is 8900", joined)
        self.assertIn("public page price is 8900", joined)
        self.assertIn("public page has no cover image", joined)
        self.assertIn("public page reports 1 files", joined)
        self.assertIn("public page total file size differs", joined)

    def test_cover_ocr_flags_stale_v1_claims_and_ignores_current_copy(self):
        stale = (
            "SNAPCHAT_WORKFLOW.JSON AUTOMATION PIPELINE 3 CONNECTED NODES "
            "Scheduled cron trigger Live HTTP data pull Auto-synced table rows "
            "Sample observations Flag material changes n8n Social Sync Research ROI Sheet "
            "400 VERIFIED CSV ROWS 60-DAY GUARANTEE"
        )
        findings = A.cover_claim_findings(stale)
        joined = " ".join(findings)
        self.assertIn("Scheduled cron trigger", joined)
        self.assertIn("Live HTTP data pull", joined)
        self.assertIn("Auto-synced table rows", joined)
        self.assertIn("automation pipeline", joined)
        self.assertIn("verified CSV rows", joined)
        self.assertIn("60-day guarantee", joined)
        self.assertIn("legacy non-pack workflow filename", joined)
        self.assertIn("Flag material changes", joined)
        self.assertIn("Sample observations", joined)
        self.assertEqual(A.cover_claim_findings("Sample story reads Separate new vs expired stories safely 400 synthetic rows"), [])

        def get(url, headers=None, timeout=120, method="GET"):
            return 200, {"Content-Type": "image/png"}, b"png"

        with mock.patch.object(A, "ocr_image", return_value="Scheduled cron trigger 60-Day Guarantee"), mock.patch.object(
            A, "http_get", get
        ):
            bad = A.fetch_cover_claims(CFG, public_page_data(), get=get)
        self.assertTrue(any("cron trigger" in finding for finding in bad))
        self.assertTrue(any("60-day guarantee" in finding for finding in bad))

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

    def test_live_cover_assets_must_match_reviewed_v2_artwork(self):
        p = product()
        public = public_page_data(p)
        hero_url = CFG["coverAssets"][0]["url"]
        preview_bytes = (ROOT / CFG["coverAssets"][1]["path"]).read_bytes()

        def stale_hero(url, headers=None, timeout=120, method="GET"):
            if url == hero_url:
                return 200, {"Content-Type": "image/png"}, preview_bytes
            return ok_get(url, headers=headers, timeout=timeout, method=method)

        findings = A.audit_listing(CFG, p, public, get=stale_hero)
        self.assertTrue(any("does not match the reviewed V2 artwork" in finding for finding in findings))

        def stale_cover(url, headers=None, timeout=120, method="GET"):
            if url == COVER_URL:
                return 200, {"Content-Type": "image/png"}, preview_bytes
            return ok_get(url, headers=headers, timeout=timeout, method=method)

        findings = A.audit_listing(CFG, p, public, get=stale_cover)
        self.assertTrue(any("does not match the reviewed V2 hero artwork" in finding for finding in findings))

    def test_config_cover_assets_match_committed_artwork(self):
        cfg = A.load_config()
        self.assertEqual(len(cfg["coverAssetUrls"]), 2)
        self.assertEqual([a["role"] for a in cfg["coverAssets"]], ["hero", "preview"])
        self.assertEqual([a["url"] for a in cfg["coverAssets"]], cfg["coverAssetUrls"])
        for asset in cfg["coverAssets"]:
            path = ROOT / asset["path"]
            self.assertTrue(path.is_file())
            self.assertEqual(A.hashlib.sha256(path.read_bytes()).hexdigest(), asset["sha256"])
            self.assertEqual((asset["width"], asset["height"]), (2000, 2000))

    def test_public_cover_falls_back_to_original_url_when_rendition_is_refused(self):
        hero_bytes = (ROOT / CFG["coverAssets"][0]["path"]).read_bytes()
        original_url = "https://public-files.gumroad.com/original.png"
        p = product(covers=[{
            "type": "image",
            "url": COVER_URL,
            "original_url": original_url,
            "width": 670,
            "height": 670,
        }])
        public = public_page_data(p, covers=p["covers"])

        def get(url, headers=None, timeout=120, method="GET"):
            if url == COVER_URL:
                return 403, {"Content-Type": "application/xml"}, b"<Error>AccessDenied</Error>"
            if url == original_url:
                return 200, {"Content-Type": "image/png"}, hero_bytes
            return ok_get(url, headers=headers, timeout=timeout, method=method)

        self.assertEqual(A.audit_listing(CFG, p, public, get=get), [])


if __name__ == "__main__":
    unittest.main()
