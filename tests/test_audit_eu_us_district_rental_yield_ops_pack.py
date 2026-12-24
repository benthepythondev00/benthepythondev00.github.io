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
import audit_eu_us_district_rental_yield_ops_pack as A  # noqa: E402
import build_eu_us_district_rental_yield_ops_pack as B  # noqa: E402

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
    def test_config_names_archives_and_copy_consistently(self):
        self.assertEqual(CFG["productId"], "prd_b9e6d367b0de4980")
        self.assertEqual(CFG["priceCents"], 11900)
        self.assertEqual(CFG["originalArchive"]["name"], f"{CFG['slug']}.zip")
        self.assertEqual(CFG["refreshArchive"]["name"], f"V2-{CFG['slug']}.zip")
        self.assertEqual(CFG["listingCopy"]["name"], CFG["name"])
        self.assertIn(f"${CFG['priceUsd']}", CFG["listingCopy"]["description"])
        self.assertIn(f"{CFG['datasetRows']} rows with columns", CFG["listingCopy"]["description"])
        self.assertEqual(len(CFG["coverAssetUrls"]), 2)
        self.assertEqual([a["role"] for a in CFG["coverAssets"]], ["hero", "preview"])
        self.assertEqual([a["url"] for a in CFG["coverAssets"]], CFG["coverAssetUrls"])
        for asset in CFG["coverAssets"]:
            path = ROOT / asset["path"]
            self.assertTrue(path.is_file())
            self.assertEqual(A.hashlib.sha256(path.read_bytes()).hexdigest(), asset["sha256"])
            self.assertEqual((asset["width"], asset["height"]), (2000, 2000))
        note = CFG["datasetNote"]
        for column in CFG["datasetColumns"]:
            self.assertIn(column, note)
        self.assertIn("V2 archive", note)
        self.assertIn("original archive remains attached", note)

    def test_committed_refresh_rebuilds_to_the_reviewed_bytes(self):
        built = B.build_bytes(CFG)
        self.assertEqual(built, REFRESH)
        self.assertEqual(B.main(["--check"]), 0)

    def test_committed_refresh_identity_and_workflow_fingerprints(self):
        raw = REFRESH
        self.assertEqual(len(raw), 6040)
        self.assertEqual(
            A.hashlib.sha256(raw).hexdigest(),
            "59c14d89fd872f032b7734e92762a506465ddcab0206b629d4aaa04366e62095",
        )
        self.assertEqual(
            A.hashlib.sha256(ORIGINAL).hexdigest(),
            "f873c848184b161ced338494b135f1a51f434615ba4b06b0ec1da6a64d625095",
        )
        self.assertEqual(len(ORIGINAL), 7643)
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            workflow = json.loads(zf.read(CFG["workflowFilename"]))
        self.assertEqual(A.workflow_logic_fingerprint(workflow), CFG["workflowFingerprint"])
        self.assertEqual(
            A.process_code_fingerprint(workflow["nodes"][2]["parameters"]["jsCode"]),
            CFG["processFingerprint"],
        )
        self.assertEqual(CFG["workflowFingerprint"], "60bf2469b69d8c9b")
        self.assertEqual(CFG["processFingerprint"], "1172217f45f3f574")
        self.assertNotIn(CFG["workflowFingerprint"], A.LEGACY_GENERIC_FINGERPRINTS)
        self.assertNotIn(CFG["workflowFingerprint"], A.KNOWN_DEFECT_FINGERPRINTS)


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
                "<p><strong>EU &amp; US District Rental Yield Ops Pack</strong> is a manual change-review kit for "
                "PropTech &amp; Real Estate teams combining an importable n8n automation workflow, a 600-row "
                "synthetic dataset, a Notion workspace blueprint, and an ROI spreadsheet calculator for a "
                "one-time payment of <strong>$119</strong>.</p><p>Importable n8n Workflow: 3-node automation "
                "pipeline ready to import directly into your n8n workspace.</p>"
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
        workflow["nodes"][2]["parameters"]["jsCode"] = code.replace("'invalid_or_zero_purchase_price'", "'invented_reason'")
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        self.assertTrue(any("process node output disagrees" in finding for finding in findings))
        self.assertTrue(any("process code fingerprint" in finding or "workflow fingerprint" in finding for finding in findings))

        expected_name = f"{CFG['slug']}_expected_output.json"
        expected = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(expected_name))
        expected[0]["gross_yield_pct"] = 6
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
        notion = zipfile.ZipFile(io.BytesIO(REFRESH)).read(notion_name).decode().replace("- View: Excluded Rows Audit", "")
        findings = A.audit_refresh_archive(CFG, rewrite({notion_name: notion.encode()}))
        self.assertTrue(any("missing view 'Excluded Rows Audit'" in finding for finding in findings))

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
        self.assertEqual(len(full_reference), 600)
        self.assertEqual(sum(1 for row in full_reference if row["included"]), 496)
        self.assertEqual(sum(1 for row in full_reference if row["exclude_reason"] == "invalid_or_zero_purchase_price"), 41)
        self.assertEqual(sum(1 for row in full_reference if row["exclude_reason"] == "incomparable_currency"), 34)
        self.assertEqual(sum(1 for row in full_reference if row["exclude_reason"] == "missing_or_unsupported_rent_interval"), 29)
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], body), full_reference)

        edge_rows = [
            {"listing_id": "EDGE-1", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-2", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 12000, "rent_interval": "annual", "currency": "EUR"},
            {"listing_id": "EDGE-3", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 12000, "rent_interval": "yearly", "currency": "eur"},
            {"listing_id": "EDGE-4", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 3000, "rent_interval": "quarterly", "currency": "EUR"},
            {"listing_id": "EDGE-5", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 100, "rent_interval": "weekly", "currency": "EUR"},
            {"listing_id": "EDGE-6", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "MONTHLY", "currency": "EUR"},
            {"listing_id": "EDGE-7", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "", "currency": "EUR"},
            {"listing_id": "EDGE-8", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "daily", "currency": "EUR"},
            {"listing_id": "EDGE-9", "district": "D-EDGE", "purchase_price": 0, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-10", "district": "D-EDGE", "purchase_price": -1000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-11", "district": "D-EDGE", "purchase_price": "", "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-12", "district": "D-EDGE", "purchase_price": "abc", "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-13", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 0, "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-14", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": -100, "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-15", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": "", "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-16", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": "xyz", "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-17", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": ""},
            {"listing_id": "EDGE-18", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "USD"},
            {"listing_id": "EDGE-19", "district": "D-USD", "purchase_price": 300000, "rent_amount": 1000.5, "rent_interval": "monthly", "currency": "usd"},
            {"listing_id": "EDGE-20", "district": "D-USD", "purchase_price": 300000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR", "base_currency": "USD"},
            {"listing_id": "EDGE-21", "district": "D-BASE", "purchase_price": 300000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "USD", "base_currency": "EUR"},
        ]
        reference_edges = A.reference_outcomes(edge_rows)
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], edge_rows), reference_edges)
        by_id = {item["listing_id"]: item for item in reference_edges}
        self.assertEqual(by_id["EDGE-1"]["gross_yield_pct"], 5)
        self.assertEqual(by_id["EDGE-2"]["gross_yield_pct"], 5)
        self.assertEqual(by_id["EDGE-3"]["gross_yield_pct"], 5)
        self.assertEqual(by_id["EDGE-4"]["gross_yield_pct"], 5)
        self.assertEqual(by_id["EDGE-5"]["annual_rent"], 5200)
        self.assertEqual(by_id["EDGE-5"]["gross_yield_pct"], 2.17)
        self.assertEqual(by_id["EDGE-6"]["gross_yield_pct"], 5)
        self.assertEqual(by_id["EDGE-7"]["exclude_reason"], "missing_or_unsupported_rent_interval")
        self.assertEqual(by_id["EDGE-8"]["exclude_reason"], "missing_or_unsupported_rent_interval")
        for key in ("EDGE-9", "EDGE-10", "EDGE-11", "EDGE-12"):
            self.assertEqual(by_id[key]["exclude_reason"], "invalid_or_zero_purchase_price")
        for key in ("EDGE-13", "EDGE-14", "EDGE-15", "EDGE-16"):
            self.assertEqual(by_id[key]["exclude_reason"], "invalid_or_zero_rent_amount")
        self.assertEqual(by_id["EDGE-17"]["exclude_reason"], "missing_currency")
        self.assertEqual(by_id["EDGE-17"]["currency"], None)
        self.assertEqual(by_id["EDGE-18"]["exclude_reason"], "incomparable_currency")
        self.assertEqual(by_id["EDGE-19"]["gross_yield_pct"], 4)
        self.assertEqual(by_id["EDGE-20"]["exclude_reason"], "incomparable_currency")
        self.assertEqual(by_id["EDGE-21"]["exclude_reason"], "incomparable_currency")

        for bad in (
            {"listing_id": "", "district": "D-EDGE", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
            {"listing_id": "EDGE-23", "district": "", "purchase_price": 240000, "rent_amount": 1000, "rent_interval": "monthly", "currency": "EUR"},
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
        changed = A.calculator_values(calc_text, {("C", 2): 600.0, ("C", 3): 65.0, ("C", 4): 1.0, ("C", 5): 50.0})
        self.assertAlmostEqual(changed[("C", 6)], 600.0 / 60.0, places=2)
        self.assertAlmostEqual(changed[("C", 7)], 600.0 / 60.0 * 65.0 - 50.0, places=2)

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
        hero_url = CFG["coverAssets"][0]["url"]

        def get(url, headers=None, timeout=120, method="GET"):
            if url == hero_url:
                return 404, {}, b"missing"
            return 200, {"Content-Type": "text/html"}, b"<html>"

        findings = A.audit_listing(CFG, product(), public_page_data(), get=get)
        joined = " ".join(findings)
        self.assertIn("live cover asset", joined)
        self.assertIn("HTTP 404", joined)
        self.assertIn("expected an image", joined)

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

    def test_isolated_n8n_execution_matches_reviewed_nodes(self):
        execution = json.loads((A.PACK / "n8n-execution.json").read_text())
        self.assertEqual(execution["status"], "success")
        self.assertTrue(execution["finished"])
        self.assertEqual(set(execution["data"]), {"resultData"})
        result = execution["data"]["resultData"]
        self.assertNotIn("error", result)
        self.assertEqual(result["lastNodeExecuted"], CFG["processNodeName"])
        run_data = result["runData"]
        self.assertEqual(
            list(run_data),
            ["Run example", CFG["sampleNodeName"], CFG["processNodeName"]],
        )
        expected = {
            "Run example": [{}],
            CFG["sampleNodeName"]: [dict(r) for r in CFG["sampleRows"]],
            CFG["processNodeName"]: CFG["sampleExpectedOutput"],
        }
        for node, want in expected.items():
            runs = run_data[node]
            self.assertEqual(len(runs), 1)
            self.assertEqual(runs[0]["executionStatus"], "success")
            items = [item["json"] for item in runs[0]["data"]["main"][0]]
            self.assertEqual(items, want)

    def test_cover_ocr_flags_stale_v1_claims(self):
        stale = (
            "3 NODES READY 60-DAY GUARANTEE Workflow Automated Daily Sync Pipeline "
            "3-node scheduled feed n8n Comps Sync Notion Deal Hub Table, Pipeline & Alerts "
            "Sample observations Flag material changes eu-us-district_workflow.json "
            "id entity_name metric_value currency captured_at"
        )
        findings = A.cover_claim_findings(stale)
        joined = " ".join(findings)
        for needle in (
            "Automated Daily Sync Pipeline",
            "60-day guarantee",
            "scheduled feed",
            "n8n comps sync",
            "Notion Deal Hub",
            "tables, pipeline and alerts",
            "legacy Flag material changes",
            "legacy Sample observations",
            "legacy non-pack filenames",
            "legacy generic schema columns",
        ):
            self.assertIn(needle, joined)
        self.assertEqual(A.cover_claim_findings("EU & US District Rental Yield Ops Pack $119 One-Time 600 rows"), [])

        def get(url, headers=None, timeout=120, method="GET"):
            return 200, {"Content-Type": "image/png"}, b"png"

        with mock.patch.object(A, "ocr_image", return_value="60-DAY GUARANTEE Automated Daily Sync Pipeline"):
            findings = A.fetch_cover_claims(CFG, public_page_data(), get=get)
        self.assertTrue(any("60-day guarantee" in finding for finding in findings))
        self.assertTrue(any("Automated Daily Sync Pipeline" in finding for finding in findings))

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
