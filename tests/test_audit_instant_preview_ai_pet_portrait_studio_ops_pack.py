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
import audit_instant_preview_ai_pet_portrait_studio_ops_pack as A  # noqa: E402
import build_instant_preview_ai_pet_portrait_studio_ops_pack as B  # noqa: E402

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


class AuditTest(unittest.TestCase):
    def test_isolated_execution_matches_reviewed_nodes(self):
        execution = json.loads((A.PACK / "n8n-execution.json").read_text())
        self.assertEqual(execution["status"], "success")
        self.assertTrue(execution["finished"])
        self.assertEqual(set(execution["data"]), {"resultData"})
        result = execution["data"]["resultData"]
        self.assertEqual(result["lastNodeExecuted"], CFG["processNodeName"])
        zf = zipfile.ZipFile(io.BytesIO(REFRESH))
        csv_name = f"{CFG['slug']}_sample_{CFG['datasetRows']}.csv"
        reader = csv.reader(io.StringIO(zf.read(csv_name).decode()))
        header = next(reader)
        sample = A._typed_csv_rows(header, list(reader)[:3])
        expected = {
            "Run example": [{}],
            CFG["sampleNodeName"]: sample,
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
            description="<p>Instant-Preview AI Pet Portrait Studio Ops Pack is a manual change-review kit.</p>",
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
        workflow["nodes"][2]["parameters"]["jsCode"] = code.replace("'print_ready'", "'invented_status'")
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        self.assertTrue(any("process node output disagrees" in finding for finding in findings))

        expected_name = f"{CFG['slug']}_expected_output.json"
        expected = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(expected_name))
        expected[0]["order_id"] = "ORD-9999"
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
        notion = zipfile.ZipFile(io.BytesIO(REFRESH)).read(notion_name).decode().replace("- View: Manual Review", "")
        findings = A.audit_refresh_archive(CFG, rewrite({notion_name: notion.encode()}))
        self.assertTrue(any("missing view 'Manual Review'" in finding for finding in findings))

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

    def test_independent_reference_rules_and_readiness_edge_cases(self):
        zf = zipfile.ZipFile(io.BytesIO(REFRESH))
        csv_name = f"{CFG['slug']}_sample_{CFG['datasetRows']}.csv"
        reader = csv.reader(io.StringIO(zf.read(csv_name).decode()))
        header = next(reader)
        body = list(reader)
        typed = A._typed_csv_rows(header, body)
        self.assertEqual(typed[:3], [
            {"order_id": "ORD-1001", "image_present": True, "image_width_px": 2400, "image_height_px": 3000, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "ORD-1002", "image_present": True, "image_width_px": 800, "image_height_px": 1000, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "ORD-1003", "image_present": False, "image_width_px": None, "image_height_px": None, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
        ])
        self.assertEqual(A.reference_outcomes(typed[:3]), CFG["sampleExpectedOutput"])
        workflow = json.loads(zf.read(CFG["workflowFilename"]))
        runtime_rows = A.run_code_node(workflow, CFG["sampleNodeName"], [])
        runtime_output = A.run_code_node(workflow, CFG["processNodeName"], runtime_rows)
        self.assertEqual(runtime_rows, typed[:3])
        self.assertEqual(runtime_output, CFG["sampleExpectedOutput"])
        self.assertEqual(A.reference_outcomes(typed), A.run_code_node(workflow, CFG["processNodeName"], typed))

        rotated = [{"order_id": "ORD-2001", "image_present": True, "image_width_px": 3000, "image_height_px": 2400, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300}]
        self.assertEqual(A.reference_outcomes(rotated)[0]["print_status"], "print_ready")
        self.assertEqual(A.reference_outcomes(rotated)[0]["effective_ppi"], 300)

        below = [{"order_id": "ORD-2002", "image_present": True, "image_width_px": 2399, "image_height_px": 2999, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300}]
        self.assertEqual(A.reference_outcomes(below)[0]["print_status"], "insufficient_resolution")
        self.assertEqual(A.reference_outcomes(below)[0]["reason"], "below_minimum_ppi")

        for flag in (False, "false", "False", "0"):
            missing = [{"order_id": "ORD-2003", "image_present": flag, "image_width_px": 2400, "image_height_px": 3000, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300}]
            self.assertEqual(A.reference_outcomes(missing)[0]["print_status"], "manual_review")
            self.assertEqual(A.reference_outcomes(missing)[0]["reason"], "absent_image")

        blank = [{"order_id": "ORD-2004", "image_present": True, "image_width_px": None, "image_height_px": "", "print_width_in": 8, "print_height_in": 10, "min_ppi": 300}]
        self.assertEqual(A.reference_outcomes(blank)[0]["print_status"], "manual_review")
        with self.assertRaises(ValueError):
            A.reference_outcomes([{"order_id": "ORD-2005", "image_present": True, "image_width_px": 2400, "image_height_px": 3000, "print_width_in": 0, "print_height_in": 10, "min_ppi": 300}])

    def test_calculator_recomputes_with_changed_inputs(self):
        zf = zipfile.ZipFile(io.BytesIO(REFRESH))
        calc_text = zf.read(f"{CFG['slug']}_calculator.csv").decode()
        defaults = A.calculator_values(calc_text)
        self.assertAlmostEqual(defaults[("C", 6)], 0.0, places=2)
        self.assertAlmostEqual(defaults[("C", 7)], 0.0, places=2)
        changed = A.calculator_values(calc_text, {("C", 2): 450.0, ("C", 3): 65.0, ("C", 4): 1.0, ("C", 5): 50.0})
        self.assertAlmostEqual(changed[("C", 6)], 450 / 60, places=2)
        self.assertAlmostEqual(changed[("C", 7)], (450 / 60) * 65 - 50, places=2)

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

    def test_live_cover_assets_must_match_reviewed_v2_artwork(self):
        p = product()
        public = public_page_data(p)
        files = {CFG["originalArchive"]["name"]: ORIGINAL, CFG["refreshArchive"]["name"]: REFRESH}
        self.assertEqual(A.audit_bundle(CFG, p, public, files, get=ok_get), [])

        hero = CFG["coverAssets"][0]
        preview = CFG["coverAssets"][1]

        def stale_get(url, headers=None, timeout=120, method="GET"):
            if url == hero["url"]:
                return 200, {"Content-Type": "image/png"}, (ROOT / preview["path"]).read_bytes()
            return ok_get(url)

        findings = A.audit_bundle(CFG, p, public, files, get=stale_get)
        self.assertTrue(any("does not match the reviewed V2 artwork" in finding for finding in findings), findings)

        def unreadable_get(url, headers=None, timeout=120, method="GET"):
            if url == preview["url"]:
                return 200, {"Content-Type": "image/png"}, b"not-an-image"
            return ok_get(url)

        findings = A.audit_bundle(CFG, p, public, files, get=unreadable_get)
        self.assertTrue(any("is not a readable image" in finding for finding in findings), findings)

        def wrong_type_get(url, headers=None, timeout=120, method="GET"):
            if url == hero["url"]:
                return 200, {"Content-Type": "text/html"}, b"<html></html>"
            return ok_get(url)

        findings = A.audit_bundle(CFG, p, public, files, get=wrong_type_get)
        self.assertTrue(any("expected an image" in finding for finding in findings), findings)

    def test_gumroad_cover_must_match_reviewed_hero_artwork(self):
        from PIL import Image

        p = product()
        public = public_page_data(p)
        files = {CFG["originalArchive"]["name"]: ORIGINAL, CFG["refreshArchive"]["name"]: REFRESH}
        hero_path = ROOT / CFG["coverAssets"][0]["path"]
        with Image.open(hero_path) as im:
            resized = im.convert("RGB").resize((670, 670), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            resized.save(buf, format="JPEG", quality=88)
        derivative = buf.getvalue()

        def derivative_get(url, headers=None, timeout=120, method="GET"):
            if url == COVER_URL:
                return 200, {"Content-Type": "image/jpeg"}, derivative
            return ok_get(url)

        self.assertEqual(A.audit_bundle(CFG, p, public, files, get=derivative_get), [])

        stale_cover = (ROOT / CFG["coverAssets"][1]["path"]).read_bytes()

        def stale_cover_get(url, headers=None, timeout=120, method="GET"):
            if url == COVER_URL:
                return 200, {"Content-Type": "image/png"}, stale_cover
            return ok_get(url)

        findings = A.audit_bundle(CFG, p, public, files, get=stale_cover_get)
        self.assertTrue(any("Gumroad cover" in finding and "does not match" in finding for finding in findings), findings)

        def bad_cover_get(url, headers=None, timeout=120, method="GET"):
            if url == COVER_URL:
                return 200, {"Content-Type": "image/png"}, b"broken"
            return ok_get(url)

        findings = A.audit_bundle(CFG, p, public, files, get=bad_cover_get)
        self.assertTrue(any("Gumroad cover" in finding and "not a readable image" in finding for finding in findings), findings)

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
