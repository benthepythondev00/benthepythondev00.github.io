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
import audit_stock_sentiment_intelligence_ops_pack as A  # noqa: E402
import build_stock_sentiment_intelligence_ops_pack as B  # noqa: E402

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
    def test_committed_refresh_rebuilds_to_the_reviewed_bytes(self):
        built = B.build_bytes(CFG)
        self.assertEqual(built, REFRESH)
        self.assertEqual(B.main(["--check"]), 0)

    def test_committed_refresh_identity_and_workflow_fingerprints(self):
        raw = REFRESH
        self.assertEqual(len(raw), 5939)
        self.assertEqual(
            A.hashlib.sha256(raw).hexdigest(),
            "94a10e66308d6892ab5e8f4172b7191f24f040b482d39acacadc3b7d6863a66b",
        )
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            workflow = json.loads(zf.read(CFG["workflowFilename"]))
        self.assertEqual(A.workflow_logic_fingerprint(workflow), CFG["workflowFingerprint"])
        self.assertEqual(
            A.process_code_fingerprint(workflow["nodes"][2]["parameters"]["jsCode"]),
            CFG["processFingerprint"],
        )
        self.assertEqual(CFG["workflowFingerprint"], "8c7bc67af98c9e40")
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
                "<p>Stock Sentiment Intelligence Ops Pack is a manual change-review kit combining an importable "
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
        workflow["nodes"][2]["parameters"]["jsCode"] = code.replace("'empty_observation'", "'invented_status'")
        findings = A.audit_refresh_archive(CFG, rewrite({workflow_name: json.dumps(workflow).encode()}))
        self.assertTrue(any("process node output disagrees" in finding for finding in findings))
        self.assertTrue(any("process code fingerprint" in finding or "workflow fingerprint" in finding for finding in findings))

        expected_name = f"{CFG['slug']}_expected_output.json"
        expected = json.loads(zipfile.ZipFile(io.BytesIO(REFRESH)).read(expected_name))
        expected[0]["weighted_score"] = 0.9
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
        notion = zipfile.ZipFile(io.BytesIO(REFRESH)).read(notion_name).decode().replace("- View: Empty Observations", "")
        findings = A.audit_refresh_archive(CFG, rewrite({notion_name: notion.encode()}))
        self.assertTrue(any("missing view 'Empty Observations'" in finding for finding in findings))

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
        self.assertEqual(len(full_reference), 5)
        self.assertEqual(
            [(row["ticker"], row["window"], row["status"]) for row in full_reference],
            [
                ("ACME", "2026-W50", "scored"),
                ("ACME", "2026-W51", "scored"),
                ("DEMO", "2026-W51", "scored"),
                ("SYNT", "2026-W50", "scored"),
                ("ZERO", "2026-W51", "empty_observation"),
            ],
        )
        self.assertEqual(full_reference[0], {"ticker": "ACME", "window": "2026-W50", "sample_size": 2226, "weighted_score": 0.2091, "score_change": None, "status": "scored"})
        self.assertEqual(full_reference[1], {"ticker": "ACME", "window": "2026-W51", "sample_size": 40, "weighted_score": 0.7, "score_change": 0.4909, "status": "scored"})
        self.assertEqual(full_reference[4], {"ticker": "ZERO", "window": "2026-W51", "sample_size": 0, "weighted_score": None, "score_change": None, "status": "empty_observation"})
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], body), full_reference)

        edge_rows = [
            {"ticker": "acme", "source": "feed_a", "window": "2026-W50", "timestamp": "2026-12-10T10:00:00Z", "mentions": 10, "score": 0.2},
            {"ticker": "ACME", "source": "feed_b", "window": "2026-W50", "timestamp": "2026-12-11T10:00:00Z", "mentions": 30, "score": 0.6},
            {"ticker": "ACME", "source": "feed_a", "window": "2026-W51", "timestamp": "2026-12-17T10:00:00Z", "mentions": 20, "score": 0.8},
            {"ticker": "ACME", "source": "feed_b", "window": "2026-W51", "timestamp": "2026-12-18T10:00:00Z", "mentions": 20, "score": 0.5},
            {"ticker": "ZERO", "source": "feed_a", "window": "2026-W50", "timestamp": "2026-12-10T10:00:00Z", "mentions": 0, "score": ""},
            {"ticker": "ZERO", "source": "feed_a", "window": "2026-W51", "timestamp": "2026-12-17T10:00:00Z", "mentions": 5, "score": 0.4},
            {"ticker": "MISS", "source": "feed_a", "window": "2026-W51", "timestamp": "2026-12-17T10:00:00Z", "mentions": 5, "score": ""},
            {"ticker": "MISS", "source": "feed_b", "window": "2026-W51", "timestamp": "2026-12-18T10:00:00Z", "mentions": 15, "score": 0.6},
        ]
        expected_edges = [
            {"ticker": "ACME", "window": "2026-W50", "sample_size": 40, "weighted_score": 0.5, "score_change": None, "status": "scored"},
            {"ticker": "ACME", "window": "2026-W51", "sample_size": 40, "weighted_score": 0.65, "score_change": 0.15, "status": "scored"},
            {"ticker": "MISS", "window": "2026-W51", "sample_size": 15, "weighted_score": 0.6, "score_change": None, "status": "scored"},
            {"ticker": "ZERO", "window": "2026-W50", "sample_size": 0, "weighted_score": None, "score_change": None, "status": "empty_observation"},
            {"ticker": "ZERO", "window": "2026-W51", "sample_size": 5, "weighted_score": 0.4, "score_change": None, "status": "scored"},
        ]
        self.assertEqual(A.reference_outcomes(edge_rows), expected_edges)
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], edge_rows), expected_edges)

        unscored = [{"ticker": "NOSCORE", "window": "2026-W51", "timestamp": "2026-12-17T10:00:00Z", "mentions": 5, "score": ""}]
        self.assertEqual(
            A.reference_outcomes(unscored),
            [{"ticker": "NOSCORE", "window": "2026-W51", "sample_size": 0, "weighted_score": None, "score_change": None, "status": "empty_observation"}],
        )
        self.assertEqual(A.run_code_node(workflow, CFG["processNodeName"], unscored), A.reference_outcomes(unscored))

        for bad in (
            {"ticker": "", "window": "2026-W50", "timestamp": "2026-12-10T10:00:00Z", "mentions": 1, "score": 0.2},
            {"ticker": "X", "window": "", "timestamp": "2026-12-10T10:00:00Z", "mentions": 1, "score": 0.2},
            {"ticker": "X", "window": "2026-W50", "timestamp": "not-a-date", "mentions": 1, "score": 0.2},
            {"ticker": "X", "window": "2026-W50", "timestamp": "2026-12-10T10:00:00Z", "mentions": -1, "score": 0.2},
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
        self.assertAlmostEqual(changed[("C", 6)], 10.0, places=2)
        self.assertAlmostEqual(changed[("C", 7)], 600.0, places=2)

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
