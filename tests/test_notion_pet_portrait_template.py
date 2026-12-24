"""Verification tests for the free Notion pet portrait print-readiness template kit."""
from __future__ import annotations

import csv
import html
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_notion_pet_portrait_template as B  # noqa: E402

PRODUCT = ROOT / "products" / B.SLUG
NOTION = PRODUCT / "notion"
PUBLIC = ROOT / "notion-templates" / B.SLUG
PAGE = PUBLIC / "index.html"
ZIP = PRODUCT / "files" / f"{B.SLUG}.zip"
REFRESH_ZIP = PRODUCT / "files" / f"V2-{B.SLUG}.zip"
TEMPLATE_ZIP = NOTION / "notion-template.zip"
SOURCE_CSV = PRODUCT / f"{B.SLUG}_sample_450.csv"
EXPECTED = PRODUCT / f"{B.SLUG}_expected_output.json"
WORKFLOW = PRODUCT / f"{B.SLUG}_workflow_v2.json"


def run_node(workflow: Path, node: str, rows: list[dict], settings: dict | None = None) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as tmp:
        rows_path = Path(tmp) / "rows.json"
        settings_path = Path(tmp) / "settings.json"
        rows_path.write_text(json.dumps(rows), encoding="utf-8")
        settings_path.write_text(json.dumps(settings or {}), encoding="utf-8")
        return subprocess.run(
            [
                "node",
                str(ROOT / "scripts" / "run_n8n_code_node.mjs"),
                str(workflow),
                node,
                str(rows_path),
                str(settings_path),
            ],
            capture_output=True,
            text=True,
        )


class BuilderSyncTest(unittest.TestCase):
    def test_committed_files_match_builder(self):
        self.assertEqual(B.main(["--check"]), 0)
        self.assertEqual(B.check(B.build_outputs()), [])

    def test_exact_delivered_zip_identity(self):
        raw = ZIP.read_bytes()
        self.assertEqual(len(raw), B.ORIGINAL_ZIP_BYTES)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), B.ORIGINAL_ZIP_SHA256)
        with zipfile.ZipFile(ZIP) as archive:
            names = set(archive.namelist())
            self.assertEqual(len(names), 5)
            expected = {
                "PLAYBOOK.md", "NOTION_TEMPLATE.md",
                f"{B.SLUG}_calculator.csv",
                f"{B.SLUG}_sample_450.csv", f"{B.SLUG}_workflow.json",
            }
            self.assertEqual(names, expected)
        v2 = REFRESH_ZIP.read_bytes()
        self.assertEqual(len(v2), B.REFRESH_ZIP_BYTES)
        self.assertEqual(hashlib.sha256(v2).hexdigest(), B.REFRESH_ZIP_SHA256)
        with zipfile.ZipFile(REFRESH_ZIP) as archive:
            names = set(archive.namelist())
            self.assertEqual(len(names), 6)
            expected_v2 = {
                "PLAYBOOK.md", "NOTION_TEMPLATE.md",
                f"{B.SLUG}_calculator.csv", f"{B.SLUG}_expected_output.json",
                f"{B.SLUG}_sample_450.csv", f"{B.SLUG}_workflow_v2.json",
            }
            self.assertEqual(names, expected_v2)
            for name in expected_v2:
                self.assertEqual(archive.read(name), (PRODUCT / name).read_bytes(), name)

    def test_shipped_notion_stub_is_unchanged_and_replaced_by_the_kit(self):
        stub = (PRODUCT / "NOTION_TEMPLATE.md").read_bytes()
        self.assertEqual(len(stub), B.SHIPPED_STUB_BYTES)
        self.assertEqual(len(stub.splitlines()), B.SHIPPED_STUB_LINES)
        self.assertEqual(hashlib.sha256(stub).hexdigest(), B.SHIPPED_STUB_SHA256)
        self.assertNotEqual((NOTION / "template" / "Start Here.md").read_bytes(), stub)
        self.assertGreater((NOTION / "template" / "Start Here.md").stat().st_size, 4000)


class RuleParityTest(unittest.TestCase):
    def test_builtin_fixture_matches_expected_output(self):
        sample = run_node(WORKFLOW, "Sample print orders", [])
        self.assertEqual(sample.returncode, 0, sample.stderr)
        rows = [item["json"] for item in json.loads(sample.stdout)]
        out = run_node(WORKFLOW, "Check pixel dimensions & print PPI", rows)
        self.assertEqual(out.returncode, 0, out.stderr)
        actual = [item["json"] for item in json.loads(out.stdout)]
        expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
        self.assertEqual(actual, expected)
        mirror = [B.classify(r) for r in B.FIXTURE_ROWS]
        self.assertEqual(actual, mirror)
        self.assertEqual(
            [(r["order_id"], r["print_status"], r["reason"], r["effective_ppi"]) for r in actual],
            [
                ("ORD-1001", "print_ready", "meets_dimension_threshold", 300),
                ("ORD-1002", "insufficient_resolution", "below_minimum_ppi", 100),
                ("ORD-1003", "manual_review", "absent_image", None),
            ],
        )

    def test_full_450_rows_match_delivered_workflow(self):
        with SOURCE_CSV.open(encoding="utf-8", newline="") as handle:
            raw = list(csv.DictReader(handle))
        self.assertEqual(len(raw), 450)
        out = run_node(WORKFLOW, "Check pixel dimensions & print PPI", raw)
        self.assertEqual(out.returncode, 0, out.stderr)
        workflow_rows = [item["json"] for item in json.loads(out.stdout)]
        counts = Counter(item["print_status"] for item in workflow_rows)
        self.assertEqual(
            counts,
            {"print_ready": 269, "insufficient_resolution": 135, "manual_review": 46},
        )
        mirror = [B.classify(r) for r in raw]
        self.assertEqual(workflow_rows, mirror)
        first24 = mirror[:B.SAMPLE_ROWS]
        self.assertEqual(
            Counter(r["print_status"] for r in first24),
            {"print_ready": 13, "insufficient_resolution": 8, "manual_review": 3},
        )

    def test_boundaries_rotation_rounding_and_validation(self):
        cases = [
            {"order_id": "T-EXACT", "image_present": True, "image_width_px": 2400, "image_height_px": 3000, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "T-ROTATED", "image_present": True, "image_width_px": 3000, "image_height_px": 2400, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "T-ROUND", "image_present": True, "image_width_px": 2401, "image_height_px": 3001, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "T-LOW", "image_present": True, "image_width_px": 800, "image_height_px": 1000, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "T-NODIM", "image_present": True, "image_width_px": "", "image_height_px": "", "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "T-ABSENT", "image_present": False, "image_width_px": 2400, "image_height_px": 3000, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "T-ZERODIM", "image_present": True, "image_width_px": 0, "image_height_px": 3000, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "T-FRACTION", "image_present": True, "image_width_px": 1000, "image_height_px": 1250, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
        ]
        out = run_node(WORKFLOW, "Check pixel dimensions & print PPI", cases)
        self.assertEqual(out.returncode, 0, out.stderr)
        actual = [item["json"] for item in json.loads(out.stdout)]
        expected = [
            ("print_ready", "meets_dimension_threshold", 300),
            ("print_ready", "meets_dimension_threshold", 300),
            ("print_ready", "meets_dimension_threshold", 300.1),
            ("insufficient_resolution", "below_minimum_ppi", 100),
            ("manual_review", "absent_image", None),
            ("manual_review", "absent_image", None),
            ("manual_review", "absent_image", None),
            ("insufficient_resolution", "below_minimum_ppi", 125),
        ]
        self.assertEqual(
            [(r["print_status"], r["reason"], r["effective_ppi"]) for r in actual],
            expected,
        )
        mirror = [B.classify(case) for case in cases]
        for row, exp in zip(mirror, expected):
            self.assertEqual((row["print_status"], row["reason"], row["effective_ppi"]), exp)
        bad_cases = [
            {"order_id": "", "image_present": True, "image_width_px": 100, "image_height_px": 100, "print_width_in": 8, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "X", "image_present": True, "image_width_px": 100, "image_height_px": 100, "print_width_in": 0, "print_height_in": 10, "min_ppi": 300},
            {"order_id": "X", "image_present": True, "image_width_px": 100, "image_height_px": 100, "print_width_in": 8, "print_height_in": 10, "min_ppi": 0},
            {"order_id": "X", "image_present": True, "image_width_px": 100, "image_height_px": 100, "print_width_in": "abc", "print_height_in": 10, "min_ppi": 300},
        ]
        for bad in bad_cases:
            with self.assertRaises(ValueError) as ctx:
                B.classify(bad)
            self.assertEqual(str(ctx.exception), B.ERROR_TEXT)
        bad = run_node(WORKFLOW, "Check pixel dimensions & print PPI", [bad_cases[1]])
        self.assertNotEqual(bad.returncode, 0)


class TemplateFilesTest(unittest.TestCase):
    def test_template_zip_is_deterministic_and_complete(self):
        raw = TEMPLATE_ZIP.read_bytes()
        self.assertEqual(raw, (PUBLIC / B.ZIP_FILENAME).read_bytes())
        self.assertEqual(raw, B.build_outputs()[f"products/{B.SLUG}/notion/notion-template.zip"])
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            names = archive.namelist()
            self.assertEqual(names, [B.AGENT_PAGE, f"{B.DATABASE_NAME}.csv", "Start Here.md"])
            for info in archive.infolist():
                self.assertGreater(info.file_size, 100, info.filename)
            self.assertEqual(archive.read(f"{B.DATABASE_NAME}.csv").decode("utf-8"), (PUBLIC / B.SAMPLE_CSV_NAME).read_text(encoding="utf-8"))
            self.assertEqual(archive.read("Start Here.md").decode("utf-8"), (PUBLIC / "start-here.md").read_text(encoding="utf-8"))
            self.assertEqual(archive.read(B.AGENT_PAGE).decode("utf-8"), (PUBLIC / "custom-agent-print-triage-watch.md").read_text(encoding="utf-8"))

    def test_sample_csv_has_24_rows_14_columns_and_exact_counts(self):
        with (PUBLIC / B.SAMPLE_CSV_NAME).open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), B.SAMPLE_ROWS)
        self.assertEqual(list(rows[0].keys()), B.CSV_COLUMNS)
        counts = Counter(r["Print Status"] for r in rows)
        self.assertEqual(
            counts,
            {"print_ready": 13, "insufficient_resolution": 8, "manual_review": 3},
        )
        with SOURCE_CSV.open(encoding="utf-8", newline="") as handle:
            first = list(csv.DictReader(handle))[:B.SAMPLE_ROWS]
        for out_row, src_row in zip(rows, first):
            mirror = B.classify(src_row)
            self.assertEqual(out_row["Order ID"], src_row["order_id"])
            self.assertEqual(out_row["Print Status"], mirror["print_status"])
            self.assertEqual(out_row["Reason"], mirror["reason"])
            self.assertEqual(out_row["Quality Note"], B.NOTE)
            if mirror["effective_ppi"] is None:
                self.assertEqual(out_row["Effective PPI"], "")
            else:
                self.assertEqual(float(out_row["Effective PPI"]), float(mirror["effective_ppi"]))
        self.assertEqual(sum(1 for r in rows if r["Review Status"] == "To review"), 11)
        self.assertEqual([rows[0]["Print Status"], rows[1]["Print Status"], rows[2]["Print Status"]],
                         ["print_ready", "insufficient_resolution", "manual_review"])

    def test_notion_formulas_and_setup_truth(self):
        start = (PUBLIC / "start-here.md").read_text(encoding="utf-8")
        self.assertIn("https://www.notion.com/help/formula-syntax", (NOTION / "listing.json").read_text(encoding="utf-8"))
        for needle in (
            B.EFFECTIVE_PPI_FORMULA,
            B.PRINT_STATUS_FORMULA,
            B.REASON_FORMULA,
            B.GUMROAD_URL,
            "Print-Ready Queue",
            "Undersized Orders",
            "Manual Review",
            B.AGENT_PAGE,
            f"{B.DATABASE_NAME}.csv",
            "Settings -> Import",
            "synthetic and fictional",
            "Image Present | Checkbox",
            "24 synthetic sample rows",
            "13 `print_ready`",
            "8 `insufficient_resolution`",
            "3 `manual_review`",
            B.ERROR_TEXT,
            "Print specifications and minimum PPI requirements vary",
        ):
            self.assertIn(needle, start)
        self.assertEqual(start.count(B.GUMROAD_URL), 1)
        self.assertEqual(start.count("\u2014"), 0)
        self.assertEqual(start.count("\u2013"), 0)
        listing = json.loads((NOTION / "listing.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["template"]["formulas"]["Effective PPI"], B.EFFECTIVE_PPI_FORMULA)
        self.assertEqual(listing["template"]["formulas"]["Print Status"], B.PRINT_STATUS_FORMULA)
        self.assertEqual(listing["template"]["formulas"]["Reason"], B.REASON_FORMULA)

    def test_agent_page_is_read_only_and_has_test_evidence(self):
        page = (PUBLIC / "custom-agent-print-triage-watch.md").read_text(encoding="utf-8")
        for needle in (
            "read-only",
            "Do not browse the web",
            "ORD-1001",
            "300 PPI",
            "ORD-1002",
            "100 PPI",
            "ORD-1003",
            "absent_image",
            "Do not claim visual print quality",
            "Never invent",
            "Print Triage Watch",
            "do not send email",
        ):
            self.assertIn(needle, page)
        self.assertNotIn("\u2014", page)
        self.assertNotIn("\u2013", page)

    def test_listing_and_status_are_staged_not_live(self):
        listing = json.loads((NOTION / "listing.json").read_text(encoding="utf-8"))
        status = json.loads((NOTION / "status.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["product"]["engineProductId"], B.ENGINE_PRODUCT_ID)
        self.assertEqual(listing["product"]["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(listing["product"]["priceUsd"], 79)
        self.assertEqual(listing["submission"]["status"], "staged")
        self.assertEqual(listing["submission"]["type"], "free")
        self.assertEqual(listing["submission"]["priceUsd"], 0)
        self.assertIsNone(listing["submission"]["marketplaceUrl"])
        self.assertIsNone(listing["submission"]["templateSiteUrl"])
        self.assertEqual(listing["template"]["database"]["sampleRows"], 24)
        self.assertEqual(
            [v["name"] for v in listing["template"]["views"]],
            ["Print-Ready Queue", "Undersized Orders", "Manual Review"],
        )
        self.assertTrue(listing["premise"]["newListing"])
        self.assertEqual(status["lifecycle"]["staged"]["status"], True)
        self.assertEqual(status["lifecycle"]["submitted"]["status"], False)
        self.assertEqual(status["lifecycle"]["verified_public"]["status"], False)
        self.assertIsNone(status["lifecycle"]["verified_public"]["publicBuyerUrl"])
        self.assertEqual(status["outcomes"]["paid"]["count"], 0)
        self.assertEqual(status["verified"]["templateSample"]["rows"], 24)
        self.assertEqual(status["verified"]["templateSample"]["counts"], {
            "print_ready": 13, "insufficient_resolution": 8, "manual_review": 3,
        })
        self.assertEqual(status["verified"]["workflowParity"]["counts"], {
            "print_ready": 269, "insufficient_resolution": 135, "manual_review": 46,
        })
        self.assertEqual(status["verified"]["liveGumroad"]["priceUsd"], 79)
        self.assertEqual(status["verified"]["liveGumroad"]["refreshZipBytes"], B.REFRESH_ZIP_BYTES)
        self.assertEqual(status["verified"]["liveGumroad"]["refreshZipSha256"], B.REFRESH_ZIP_SHA256)
        self.assertIn("Notion login", status["blocker"]["reason"])


class PublicPageTest(unittest.TestCase):
    def test_page_matches_builder_checks_and_never_mentions_competitors_brands(self):
        page = PAGE.read_text(encoding="utf-8")
        self.assertEqual(page, B.render_page(B.load_sample_rows()))
        self.assertEqual(B.check(B.build_outputs()), [])
        for banned in ("Crown & Paw", "West & Willow", "Printify", "aggregateRating", "ratingValue"):
            self.assertNotIn(banned, page)

    def test_metadata_schema_attribution_and_llms(self):
        page = PAGE.read_text(encoding="utf-8")
        plain = re.sub(r"<[^>]+>", " ", page)
        self.assertIn(f"<title>{html.escape(B.TITLE)}</title>", page)
        self.assertIn(f'<meta name="description" content="{html.escape(B.META_DESC)}">', page)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', page)
        self.assertIn('<meta name="robots" content="index,follow">', page)
        self.assertIn("googletagmanager.com/gtm.js?id=", page)
        self.assertIn(B.GTM_ID, page)
        self.assertGreaterEqual(page.count(f'href="{B.GUMROAD_URL}"'), 4)
        self.assertIn("data-gumroad-checkout", page)
        self.assertIn("gclid", (PUBLIC / "attrib.js").read_text(encoding="utf-8"))
        for key in ("utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(key, (PUBLIC / "attrib.js").read_text(encoding="utf-8"))
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        self.assertEqual(len(blocks), 1)
        graph = json.loads(blocks[0])["@graph"]
        by_type = {n["@type"]: n for n in graph if n["@type"] != "SoftwareApplication"}
        self.assertEqual(by_type["WebPage"]["datePublished"], B.TODAY)
        template_app = next(n for n in graph if n.get("@id") == B.CANONICAL + "#template")
        self.assertEqual(template_app["operatingSystem"], "Notion")
        self.assertEqual(template_app["offers"]["price"], "0")
        self.assertEqual(template_app["mentions"]["@id"], B.GUMROAD_URL)
        companion = next(n for n in graph if n.get("@id") == B.CANONICAL + "#companion-pack")
        self.assertEqual(companion["offers"]["price"], "79.00")
        self.assertEqual(companion["url"], B.GUMROAD_URL)
        self.assertGreaterEqual(len(by_type["FAQPage"]["mainEntity"]), 5)
        llms = (PUBLIC / "llms.txt").read_text(encoding="utf-8")
        for needle in (
            B.CANONICAL,
            B.GUMROAD_URL,
            "Print Status",
            "insufficient_resolution",
            "manual_review",
            "24-row sample counts",
            "269 print_ready",
            "13 print_ready",
            "24 synthetic",
        ):
            self.assertIn(needle, llms)
        self.assertIn("Pet Portrait Print-Readiness", page)
        self.assertGreaterEqual(plain.count("What is this free Notion template?"), 3)
        self.assertTrue((PUBLIC / "og.png").is_file())
        self.assertTrue((PUBLIC / "style.css").is_file())
        self.assertTrue((PUBLIC / "rule.js").is_file())
        self.assertTrue((PUBLIC / "app.js").is_file())
        self.assertTrue((PUBLIC / "attrib.js").is_file())

    def test_no_em_or_en_dashes_in_generated_text(self):
        for path in (
            PAGE,
            PUBLIC / "llms.txt",
            PUBLIC / "start-here.md",
            PUBLIC / "custom-agent-print-triage-watch.md",
            PUBLIC / B.SAMPLE_CSV_NAME,
            NOTION / "README.md",
            NOTION / "listing.json",
            NOTION / "status.json",
        ):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, str(path))
            self.assertNotIn("\u2013", text, str(path))


if __name__ == "__main__":
    unittest.main()
