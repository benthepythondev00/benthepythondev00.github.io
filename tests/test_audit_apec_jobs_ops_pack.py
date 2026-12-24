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
import audit_apec_jobs_ops_pack as A  # noqa: E402
import build_apec_jobs_ops_pack as B  # noqa: E402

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
        "sales_count": 0,
        "sales_usd_cents": 0.0,
        "tags": ["n8n workflow", "csv dataset", "b2b ops pack", "recruiting ops"],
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
        raw = REFRESH
        self.assertEqual(len(raw), 5572)
        self.assertEqual(
            A.hashlib.sha256(raw).hexdigest(),
            "75596c78def6ea1912203eb1317d3178a57ae7fe7a4b3e501586861d08b04419",
        )
        self.assertEqual(
            A.hashlib.sha256(ORIGINAL).hexdigest(),
            "477b9891e97b054cd4927bd2dc5640ce1d88efa6c644ae42c41e93b6a8be230f",
        )
        self.assertEqual(len(ORIGINAL), 6651)
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            workflow = json.loads(zf.read(CFG["workflowFilename"]))
        self.assertEqual(A.workflow_logic_fingerprint(workflow), CFG["workflowFingerprint"])
        self.assertEqual(
            A.process_code_fingerprint(workflow["nodes"][2]["parameters"]["jsCode"]),
            CFG["processFingerprint"],
        )
        self.assertEqual(CFG["workflowFingerprint"], "195b12cf73afe0e5")
        self.assertEqual(CFG["processFingerprint"], "ee78f51195c72071")
        self.assertNotIn(CFG["workflowFingerprint"], A.LEGACY_GENERIC_FINGERPRINTS)


class AuditTest(unittest.TestCase):
    def test_refreshed_bundle_passes_every_check(self):
        p = product()
        public = public_page_data(p)
        files = {CFG["originalArchive"]["name"]: ORIGINAL, CFG["refreshArchive"]["name"]: REFRESH}
        self.assertEqual(A.audit_bundle(CFG, p, public, files, get=ok_get), [])
        self.assertEqual(A.parse_public_product(page_html(public))["id"], CFG["gumroadProductId"])

    def test_isolated_execution_matches_reviewed_nodes(self):
        execution = json.loads((A.PACK / "n8n-execution.json").read_text(encoding="utf-8"))
        self.assertEqual(execution["status"], "success")
        self.assertTrue(execution["finished"])
        self.assertEqual(set(execution["data"]), {"resultData"})
        result = execution["data"]["resultData"]
        self.assertEqual(result["lastNodeExecuted"], CFG["processNodeName"])
        expected = {
            "Run example": [{}],
            CFG["sampleNodeName"]: CFG["sampleRows"],
            CFG["processNodeName"]: CFG["sampleExpectedOutput"],
        }
        self.assertEqual(set(result["runData"]), set(expected))
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(CFG["workflowFilename"]))
        runtime_sample = A.run_code_node(workflow, CFG["sampleNodeName"], [])
        runtime_output = A.run_code_node(workflow, CFG["processNodeName"], runtime_sample)
        self.assertEqual(runtime_sample, CFG["sampleRows"])
        self.assertEqual(runtime_output, CFG["sampleExpectedOutput"])
        for node, rows in expected.items():
            run, = result["runData"][node]
            self.assertEqual(run["executionStatus"], "success")
            items, = run["data"]["main"]
            self.assertEqual([item["json"] for item in items], rows)

    def test_legacy_unrefreshed_listing_reports_missing_v2_and_stale_copy(self):
        legacy = product(
            files=[{"name": CFG["originalArchive"]["name"], "size": len(ORIGINAL), "url": "https://files.gumroad.com/attachments/original"}],
            description=(
                "<p>APEC Jobs Ops Pack is a manual change-review kit combining an importable "
                "n8n automation workflow with a 3-node automation pipeline ready to import.</p>"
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
        workflow["nodes"][2]["parameters"]["jsCode"] = code.replace("'repost'", "'invented_status'")
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        self.assertTrue(any("process node output disagrees" in finding for finding in findings))
        self.assertTrue(any("process code fingerprint" in finding or "workflow fingerprint" in finding for finding in findings))

        expected_name = f"{CFG['slug']}_expected_output.json"
        expected = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(expected_name))
        expected[0]["job_id"] = "APEC-999"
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
        notion = zipfile.ZipFile(io.BytesIO(REFRESH)).read(notion_name).decode().replace("- View: Reposted Vacancies", "")
        findings = A.audit_refresh_archive(CFG, rewrite({notion_name: notion.encode()}))
        self.assertTrue(any("missing view 'Reposted Vacancies'" in finding for finding in findings))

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
        self.assertEqual(sample_rows, CFG["sampleRows"])
        self.assertEqual(A.reference_outcomes(sample_rows), CFG["sampleExpectedOutput"])
        workflow = json.loads(zf.read(CFG["workflowFilename"]))
        runtime_rows = A.run_code_node(workflow, CFG["sampleNodeName"], [])
        runtime_output = A.run_code_node(workflow, CFG["processNodeName"], runtime_rows)
        self.assertEqual(runtime_rows, CFG["sampleRows"])
        self.assertEqual(runtime_output, CFG["sampleExpectedOutput"])

        full_reference = A.reference_outcomes(body)
        self.assertEqual(len(full_reference), 226)
        counts: dict[str, int] = {}
        for row in full_reference:
            counts[row["event_type"]] = counts.get(row["event_type"], 0) + 1
        self.assertEqual(counts, {"new_role": 151, "repost": 74, "closed_role": 1})
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], body), full_reference)
        self.assertTrue(all(row["region"].startswith("FR") or row["region"].startswith("France") for row in full_reference))

        edge_rows = [
            {"job_id": "APEC-201", "region": "France", "contract": "CDI", "executive_level": "directeur", "status": "open", "posted_date": "2026-12-10", "snapshot_date": "2026-12-18"},
            {"job_id": "APEC-202", "region": "FR-Bretagne", "contract": "CDI", "executive_level": "executive", "status": "open", "posted_date": "2026-12-10", "snapshot_date": "2026-12-18"},
            {"job_id": "APEC-204", "region": "FR-Bretagne", "contract": "CDI", "executive_level": "non_cadre", "status": "open", "posted_date": "2026-12-10", "snapshot_date": "2026-12-18"},
            {"job_id": "APEC-205", "region": "DE-Bavaria", "contract": "CDI", "executive_level": "cadre", "status": "open", "posted_date": "2026-12-10", "snapshot_date": "2026-12-18"},
            {"job_id": "APEC-206", "region": "FR-Occitanie", "contract": "CDI", "executive_level": "cadre", "status": "open", "posted_date": "2026-12-10", "snapshot_date": "2026-12-18"},
            {"job_id": "APEC-201", "region": "France", "contract": "CDI", "executive_level": "directeur", "status": "open", "posted_date": "2026-12-19", "snapshot_date": "2026-12-19"},
            {"job_id": "APEC-203", "region": "FR-Bretagne", "contract": "CDD", "executive_level": "manager", "status": "open", "posted_date": "2026-12-19", "snapshot_date": "2026-12-19"},
            {"job_id": "APEC-204", "region": "FR-Bretagne", "contract": "CDI", "executive_level": "non_cadre", "status": "open", "posted_date": "2026-12-19", "snapshot_date": "2026-12-19"},
            {"job_id": "APEC-205", "region": "DE-Bavaria", "contract": "CDI", "executive_level": "cadre", "status": "open", "posted_date": "2026-12-19", "snapshot_date": "2026-12-19"},
            {"job_id": "APEC-206", "region": "FR-Occitanie", "contract": "CDI", "executive_level": "cadre", "status": "open", "posted_date": "2026-12-10", "snapshot_date": "2026-12-19"},
        ]
        expected_edges = [
            {"event_type": "repost", "job_id": "APEC-201", "region": "France", "contract": "CDI", "previous_posted_date": "2026-12-10", "current_posted_date": "2026-12-19"},
            {"event_type": "closed_role", "job_id": "APEC-202", "region": "FR-Bretagne", "contract": "CDI", "previous_posted_date": "2026-12-10", "current_posted_date": None},
            {"event_type": "new_role", "job_id": "APEC-203", "region": "FR-Bretagne", "contract": "CDD", "previous_posted_date": None, "current_posted_date": "2026-12-19"},
        ]
        self.assertEqual(A.reference_outcomes(edge_rows), expected_edges)
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], edge_rows), expected_edges)
        self.assertFalse(any(item["job_id"] in {"APEC-204", "APEC-205", "APEC-206"} for item in expected_edges))

        for bad in (
            {"job_id": "", "region": "FR-Ile-de-France", "contract": "CDI", "executive_level": "cadre", "status": "open", "posted_date": "2026-12-10", "snapshot_date": "2026-12-18"},
            {"job_id": "APEC-X", "region": "FR-Ile-de-France", "contract": "CDI", "executive_level": "cadre", "status": "open", "posted_date": "not-a-date", "snapshot_date": "2026-12-18"},
            {"job_id": "APEC-X", "region": "FR-Ile-de-France", "contract": "CDI", "executive_level": "cadre", "status": "open", "posted_date": "2026-12-10", "snapshot_date": ""},
            {"job_id": "APEC-X", "region": "", "contract": "CDI", "executive_level": "cadre", "status": "open", "posted_date": "2026-12-10", "snapshot_date": "2026-12-18"},
            {"job_id": "APEC-X", "region": "FR-Ile-de-France", "contract": "CDI", "executive_level": "cadre", "status": "", "posted_date": "2026-12-10", "snapshot_date": "2026-12-18"},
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
        changed = A.calculator_values(calc_text, {("C", 2): 500.0, ("C", 3): 65.0, ("C", 4): 1.0, ("C", 5): 50.0})
        self.assertAlmostEqual(changed[("C", 6)], 500.0 / 60.0, places=2)
        self.assertAlmostEqual(changed[("C", 7)], (500.0 / 60.0) * 65.0 - 50.0, places=2)

    def test_listing_and_public_page_mismatches_are_named(self):
        bad = product(name="Wrong Pack", price=8900, custom_summary="Wrong summary", sales_count=1, tags=["a tag that is far too long"])
        bad_public = public_page_data(bad, price_cents=8900, covers=[], file_summaries={"product": {"count": 1, "total_size": 1}})
        findings = A.audit_listing(CFG, bad, bad_public, get=ok_get)
        joined = " ".join(findings)
        self.assertIn("seller title is 'Wrong Pack'", joined)
        self.assertIn("seller price is 8900", joined)
        self.assertIn("seller product has paid sales history", joined)
        self.assertIn("longer than Gumroad's 20-character cap", joined)
        self.assertIn("public page price is 8900", joined)
        self.assertIn("public page has no cover image", joined)
        self.assertIn("public page reports 1 files", joined)
        self.assertIn("public page total file size differs", joined)

    def test_cover_claim_findings_flag_stale_v1_claims(self):
        stale = (
            "APEC Jobs Ops Pack Scheduled cron trigger Live HTTP data pull Auto-synced table rows "
            "Flag material changes Sample observations 500 VERIFIED CSV ROWS 60-DAY GUARANTEE "
            "Automated Daily Sync Pipeline apec-jobs-ops_workflow.json 500-Row Jobs CSV"
        )
        findings = A.cover_claim_findings(stale)
        joined = " ".join(findings)
        self.assertIn("60-day guarantee", joined)
        self.assertIn("Scheduled cron trigger", joined)
        self.assertIn("Live HTTP data pull", joined)
        self.assertIn("Auto-synced table rows", joined)
        self.assertIn("verified CSV rows", joined)
        self.assertIn("Automated Daily Sync Pipeline", joined)
        self.assertIn("legacy Flag material changes node", joined)
        self.assertIn("legacy Sample observations node", joined)
        self.assertIn("legacy non-pack filenames", joined)
        self.assertEqual(A.cover_claim_findings("APEC Jobs Ops Pack $79 French executive vacancy diff offline n8n"), [])

    def test_fetch_cover_claims_ocrs_each_asset(self):
        p = product()
        public = public_page_data(p)
        with mock.patch.object(A, "ocr_image", return_value="Scheduled cron trigger 60-Day Guarantee"):
            findings = A.fetch_cover_claims(CFG, public, get=ok_get)
        urls = list(CFG["coverAssetUrls"]) + ["https://public-files.gumroad.com/cover"]
        self.assertEqual(len(findings), len(urls) * 2)
        for url in urls:
            self.assertTrue(any(finding.startswith(url + ":") for finding in findings))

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

    def test_config_truth_describes_v2_dataset_and_artwork(self):
        cfg = A.load_config()
        note = cfg["datasetNote"]
        for column in cfg["datasetColumns"]:
            self.assertIn(column, note)
        self.assertIn("V2 archive", note)
        self.assertIn("original archive remains attached", note)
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

        def refused(url, headers=None, timeout=120, method="GET"):
            if url in (COVER_URL, original_url):
                return 403, {"Content-Type": "application/xml"}, b"<Error>AccessDenied</Error>"
            return ok_get(url, headers=headers, timeout=timeout, method=method)

        findings = A.audit_listing(CFG, p, public, get=refused)
        self.assertTrue(any("answered HTTP 403" in finding for finding in findings))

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


if __name__ == "__main__":
    unittest.main()
