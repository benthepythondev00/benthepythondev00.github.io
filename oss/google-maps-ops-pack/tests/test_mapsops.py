"""Unit, CLI, HTTP API and repository asset tests for the Google Maps Ops starter."""

from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import mapsops as mo  # noqa: E402

GUMROAD = "https://benthepythondev.gumroad.com/l/boyksz"
REPO = "https://github.com/benthepythondev00/google-maps-ops-pack-starter"
DOCS = "https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md"
I18N = "https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/README.md"
POSTMAN = "https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/e8194de6-cabc-4563-ba1c-b2c7c93a21d3"

BASE_FIELDS = [
    "place_id", "name", "city", "state", "category", "rating", "review_count",
    "phone", "website", "address", "has_hours", "latitude", "longitude", "captured_at",
]


def raw_row(**over):
    base = {
        "place_id": "T-1",
        "name": "Test Cafe",
        "city": "Austin",
        "state": "TX",
        "category": "Coffee Shop",
        "rating": "4.6",
        "review_count": "40",
        "phone": "+1-512-555-0100",
        "website": "https://testcafe.example.com",
        "address": "1 Main St",
        "has_hours": "yes",
        "latitude": "30.2672",
        "longitude": "-97.7431",
        "captured_at": "2026-12-15",
    }
    base.update(over)
    return base


def parse_csv_text(text: str):
    return mo.parse_rows(csv.DictReader(io.StringIO(text)))


def to_csv(rows: list[dict]) -> str:
    keys = list(rows[0].keys())
    lines = [",".join(keys)]
    for row in rows:
        lines.append(",".join(row.get(k, "") for k in keys))
    return "\n".join(lines) + "\n"


def scored_one(**over):
    row = raw_row(**over)
    rows = parse_csv_text(to_csv([row]))
    return mo.score_rows(rows)


class FormulaTest(unittest.TestCase):
    def test_profile_score_full_and_missing_fields(self):
        scored, _ = scored_one()
        self.assertEqual(scored[0]["json"]["profile_score"], 100)

        scored, _ = scored_one(phone="", website="", has_hours="no", address="", latitude="", longitude="", rating="", review_count="0")
        out = scored[0]["json"]
        # category 10 + state 5 only
        self.assertEqual(out["profile_score"], 15)
        self.assertEqual(
            out["flags"],
            [
                "missing_phone", "missing_website", "missing_address", "missing_hours",
                "missing_coordinates", "missing_rating", "low_reviews", "no_reviews",
            ],
        )

    def test_medians_are_grouped_by_category_and_city(self):
        rows = [
            raw_row(place_id="A", category="Coffee Shop", city="Austin", review_count="10", rating="4.0"),
            raw_row(place_id="B", category="Coffee Shop", city="Austin", review_count="30", rating="4.4"),
            raw_row(place_id="C", category="Coffee Shop", city="Austin", review_count="20", rating="4.8"),
            raw_row(place_id="D", category="Dentist", city="Austin", review_count="100", rating="5.0"),
            raw_row(place_id="E", category="Coffee Shop", city="Denver", review_count="500", rating="4.9"),
        ]
        scored, summary = mo.score_rows(parse_csv_text(to_csv(rows)))
        by_id = {s["json"]["place_id"]: s["json"] for s in scored}
        self.assertEqual(by_id["A"]["category_city_median_reviews"], 20)
        self.assertEqual(by_id["A"]["category_city_median_rating"], 4.4)
        self.assertEqual(by_id["A"]["reviews_gap"], -10)
        self.assertEqual(by_id["A"]["rating_gap"], -0.4)
        self.assertEqual(by_id["D"]["category_city_median_reviews"], 100)
        self.assertEqual(by_id["E"]["category_city_median_reviews"], 500)
        self.assertEqual(len(summary["group_summary"]), 3)

    def test_reviews_gap_half_point_median(self):
        rows = [
            raw_row(place_id="A", review_count="10", rating="4.0"),
            raw_row(place_id="B", review_count="11", rating="4.0"),
        ]
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)))
        self.assertEqual(scored[0]["json"]["category_city_median_reviews"], 10.5)
        self.assertEqual(scored[0]["json"]["reviews_gap"], -0.5)

    def test_review_tiers(self):
        counts = {"A": 0, "B": 1, "C": 9, "D": 10, "E": 49, "F": 50, "G": 199, "H": 200}
        rows = [raw_row(place_id=pid, review_count=str(n), rating="4.5") for pid, n in counts.items()]
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)))
        tiers = {s["json"]["place_id"]: s["json"]["review_tier"] for s in scored}
        self.assertEqual(tiers, {"A": "none", "B": "low", "C": "low", "D": "building", "E": "building", "F": "established", "G": "established", "H": "authority"})

    def test_low_reviews_boundary_and_threshold(self):
        rows = [raw_row(place_id="A", review_count="9"), raw_row(place_id="B", review_count="10")]
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)))
        by_id = {s["json"]["place_id"]: s["json"] for s in scored}
        self.assertIn("low_reviews", by_id["A"]["flags"])
        self.assertNotIn("low_reviews", by_id["B"]["flags"])

        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)), low_reviews=5)
        by_id = {s["json"]["place_id"]: s["json"] for s in scored}
        self.assertNotIn("low_reviews", by_id["A"]["flags"])

    def test_rating_risk_boundary(self):
        rows = [
            raw_row(place_id="A", rating="3.9", review_count="5"),
            raw_row(place_id="B", rating="4.0", review_count="5"),
            raw_row(place_id="C", rating="3.5", review_count="4"),
            raw_row(place_id="D", rating="3.5", review_count="5"),
        ]
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)))
        by_id = {s["json"]["place_id"]: s["json"] for s in scored}
        for pid in ("A", "D"):
            self.assertIn("rating_risk", by_id[pid]["flags"])
            self.assertEqual(by_id[pid]["next_action"], "reputation_response")
        for pid in ("B", "C"):
            self.assertNotIn("rating_risk", by_id[pid]["flags"])

    def test_custom_rating_risk_threshold(self):
        rows = [raw_row(place_id="A", rating="3.4", review_count="20")]
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)), rating_risk=Decimal("3.5"))
        self.assertIn("rating_risk", scored[0]["json"]["flags"])
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)), rating_risk=Decimal("3.0"))
        self.assertNotIn("rating_risk", scored[0]["json"]["flags"])

    def test_duplicate_phone_and_website_normalization(self):
        rows = [
            raw_row(place_id="A", phone="+1 (512) 555-0100", website="https://www.same.example.com/a"),
            raw_row(place_id="B", phone="15125550100", website="http://same.example.com/b"),
            raw_row(place_id="C", phone="+1-512-555-0199", website="https://other.example.com"),
        ]
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)))
        by_id = {s["json"]["place_id"]: s["json"] for s in scored}
        self.assertIn("duplicate_phone", by_id["A"]["flags"])
        self.assertIn("duplicate_phone", by_id["B"]["flags"])
        self.assertIn("duplicate_website", by_id["A"]["flags"])
        self.assertIn("duplicate_website", by_id["B"]["flags"])
        self.assertNotIn("duplicate_phone", by_id["C"]["flags"])
        self.assertNotIn("duplicate_website", by_id["C"]["flags"])

    def test_missing_optional_columns_are_flagged_not_invented(self):
        text = "place_id,name,city,category,rating,review_count\nA,One,Austin,Coffee Shop,,0\n"
        rows = parse_csv_text(text)
        scored, _ = mo.score_rows(rows)
        out = scored[0]["json"]
        self.assertIsNone(out["rating"])
        self.assertIsNone(out["phone"])
        self.assertIsNone(out["website"])
        self.assertIsNone(out["latitude"])
        self.assertEqual(out["has_hours"], False)
        self.assertEqual(out["profile_score"], 10)
        self.assertEqual(out["next_action"], "complete_profile")

    def test_next_action_order(self):
        rows = [
            raw_row(place_id="A", phone="", review_count="0", rating=""),
            raw_row(place_id="B", review_count="0", rating=""),
            raw_row(place_id="C", rating="3.2", review_count="10"),
            raw_row(place_id="D", rating="4.8", review_count="5"),
            raw_row(place_id="E", rating="4.8", review_count="500"),
        ]
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)))
        actions = {s["json"]["place_id"]: s["json"]["next_action"] for s in scored}
        self.assertEqual(actions["A"], "complete_profile")
        self.assertEqual(actions["B"], "request_first_reviews")
        self.assertEqual(actions["C"], "reputation_response")
        self.assertEqual(actions["D"], "grow_reviews")
        self.assertEqual(actions["E"], "monitor")

    def test_opportunity_score_weights(self):
        rows = [
            raw_row(place_id="A", phone="", website="", address="", has_hours="no", latitude="", longitude="",
                    rating="", review_count="0"),
        ]
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)))
        # missing_phone 15 + missing_website 15 + missing_address 5 + missing_hours 5
        # + missing_coordinates 5 + low_reviews 10 + no_reviews 15
        self.assertEqual(scored[0]["json"]["opportunity_score"], 70)
        self.assertLessEqual(scored[0]["json"]["opportunity_score"], 100)

        rows.append(raw_row(place_id="B", review_count="100"))
        scored, _ = mo.score_rows(parse_csv_text(to_csv(rows)))
        self.assertEqual(scored[0]["json"]["opportunity_score"], 80)

    def test_summary_totals(self):
        rows = [
            raw_row(place_id="A", rating="4.0", review_count="10"),
            raw_row(place_id="B", rating="5.0", review_count="30"),
        ]
        _, summary = mo.score_rows(parse_csv_text(to_csv(rows)))
        self.assertEqual(summary["businesses_scored"], 2)
        self.assertEqual(summary["average_rating"], 4.5)
        self.assertEqual(summary["total_reviews"], 40)
        self.assertEqual(summary["median_reviews"], 20)
        self.assertEqual(summary["average_profile_score"], 100.0)


class ValidationTest(unittest.TestCase):
    def test_missing_required_column(self):
        with self.assertRaises(mo.ValidationError) as cm:
            parse_csv_text("place_id,name,city,category,rating\nA,One,Austin,Coffee Shop,4.5\n")
        self.assertIn("review_count", str(cm.exception))

    def test_duplicate_place_id(self):
        text = "place_id,name,city,category,rating,review_count\nA,One,Austin,Coffee Shop,4.5,10\nA,Two,Austin,Coffee Shop,4.6,12\n"
        with self.assertRaises(mo.ValidationError) as cm:
            parse_csv_text(text)
        self.assertEqual(cm.exception.line, 3)
        self.assertIn("duplicate place_id", str(cm.exception))

    def test_bad_rating_reports_line(self):
        text = "place_id,name,city,category,rating,review_count\nA,One,Austin,Coffee Shop,6.0,10\n"
        with self.assertRaises(mo.ValidationError) as cm:
            parse_csv_text(text)
        self.assertEqual(cm.exception.line, 2)
        self.assertIn("rating", str(cm.exception))

    def test_non_numeric_rating_rejected(self):
        text = "place_id,name,city,category,rating,review_count\nA,One,Austin,Coffee Shop,abc,10\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)

    def test_negative_review_count_rejected(self):
        text = "place_id,name,city,category,rating,review_count\nA,One,Austin,Coffee Shop,4.5,-1\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)

    def test_fractional_review_count_rejected(self):
        text = "place_id,name,city,category,rating,review_count\nA,One,Austin,Coffee Shop,4.5,1.5\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)

    def test_invalid_has_hours_rejected(self):
        text = "place_id,name,city,category,rating,review_count,has_hours\nA,One,Austin,Coffee Shop,4.5,10,maybe\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)

    def test_invalid_coordinates_rejected(self):
        text = "place_id,name,city,category,rating,review_count,latitude,longitude\nA,One,Austin,Coffee Shop,4.5,10,91,-97\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)
        text = "place_id,name,city,category,rating,review_count,latitude,longitude\nA,One,Austin,Coffee Shop,4.5,10,30,181\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)

    def test_invalid_phone_rejected(self):
        text = "place_id,name,city,category,rating,review_count,phone\nA,One,Austin,Coffee Shop,4.5,10,123\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)

    def test_invalid_website_rejected(self):
        text = "place_id,name,city,category,rating,review_count,website\nA,One,Austin,Coffee Shop,4.5,10,notawebsite\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)

    def test_bad_date_rejected(self):
        text = "place_id,name,city,category,rating,review_count,captured_at\nA,One,Austin,Coffee Shop,4.5,10,12/15/2026\n"
        with self.assertRaises(mo.ValidationError):
            parse_csv_text(text)

    def test_empty_csv_rejected(self):
        with self.assertRaises(mo.ValidationError):
            parse_csv_text("place_id,name,city,category,rating,review_count\n")

    def test_blank_row_is_skipped(self):
        text = "place_id,name,city,category,rating,review_count\nA,One,Austin,Coffee Shop,4.5,10\n,,\n"
        self.assertEqual(len(parse_csv_text(text)), 1)


class CliTest(unittest.TestCase):
    def test_example_run_writes_three_outputs(self):
        with tempfile.TemporaryDirectory() as td:
            out_csv = Path(td) / "audit.csv"
            out_md = Path(td) / "summary.md"
            out_json = Path(td) / "audit.json"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "mapsops.py"), str(ROOT / "examples" / "businesses.csv"),
                 "--csv", str(out_csv), "--md", str(out_md), "--json", str(out_json)],
                cwd=ROOT, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("Businesses scored: 14", proc.stdout)
            with open(out_csv, newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 14)
            self.assertIn("profile_score", rows[0])
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["count"], 14)
            self.assertIn("GM-1004", out_md.read_text(encoding="utf-8"))

    def test_invalid_csv_exits_2_without_writing(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.csv"
            bad.write_text("place_id,name,city,category,rating,review_count\nA,One,Austin,Coffee Shop,abc,10\n", encoding="utf-8")
            out_csv = Path(td) / "audit.csv"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "mapsops.py"), str(bad), "--csv", str(out_csv)],
                cwd=ROOT, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("line 2", proc.stderr)
            self.assertFalse(out_csv.exists())

    def test_custom_threshold_options(self):
        with tempfile.TemporaryDirectory() as td:
            csv_path = Path(td) / "small.csv"
            csv_path.write_text(
                "place_id,name,city,category,rating,review_count\n"
                "A,One,Austin,Coffee Shop,3.4,8\n",
                encoding="utf-8",
            )
            out_json = Path(td) / "out.json"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "mapsops.py"), str(csv_path), "--json", str(out_json),
                 "--low-reviews", "5", "--rating-risk", "3.5", "--quiet"],
                cwd=ROOT, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            flags = data["businesses"][0]["flags"]
            self.assertIn("rating_risk", flags)
            self.assertNotIn("low_reviews", flags)

    def test_quiet_prints_nothing(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "mapsops.py"), str(ROOT / "examples" / "businesses.csv"), "--quiet"],
            cwd=ROOT, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")

    def test_extra_columns_preserved(self):
        with tempfile.TemporaryDirectory() as td:
            csv_path = Path(td) / "extra.csv"
            csv_path.write_text(
                "place_id,name,city,category,rating,review_count,owner_note\n"
                "A,One,Austin,Coffee Shop,4.5,10,call on Monday\n",
                encoding="utf-8",
            )
            out_csv = Path(td) / "out.csv"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "mapsops.py"), str(csv_path), "--csv", str(out_csv), "--quiet"],
                cwd=ROOT, capture_output=True, text=True, timeout=60,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with open(out_csv, newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(rows[0]["owner_note"], "call on Monday")


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scored, summary = mo.load_csv(ROOT / "examples" / "businesses.csv")
        cls.server = mo.ThreadingHTTPServer(("127.0.0.1", 0), mo.make_handler(scored, summary))
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get(self, path):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=10) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_health_and_schema(self):
        status, data = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "ok")
        status, data = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertIn("input_schema", data)
        self.assertIn("output_schema", data)

    def test_businesses_and_single_business(self):
        status, data = self.get("/businesses")
        self.assertEqual(status, 200)
        self.assertEqual(data["count"], 14)
        status, one = self.get("/businesses/GM-1004")
        self.assertEqual(status, 200)
        self.assertEqual(one["place_id"], "GM-1004")
        self.assertEqual(one["profile_score"], 40)
        self.assertIn("missing_phone", one["flags"])
        status, missing = self.get("/businesses/GM-9999")
        self.assertEqual(status, 404)
        self.assertEqual(missing["error"], "not_found")

    def test_summary_and_unknown_route(self):
        status, data = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(data["businesses_scored"], 14)
        self.assertEqual(data["flag_counts"]["rating_risk"], 2)
        status, data = self.get("/nope")
        self.assertEqual(status, 404)


class AssetTest(unittest.TestCase):
    def test_example_covers_every_flag(self):
        scored, _ = mo.load_csv(ROOT / "examples" / "businesses.csv")
        seen = {flag for s in scored for flag in s["json"]["flags"]}
        self.assertEqual(seen, set(mo.FLAG_ORDER))

    def test_openapi_and_postman_are_valid_json(self):
        spec = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        for path in ("/businesses", "/businesses/{place_id}", "/summary", "/schema", "/health"):
            self.assertIn(path, spec["paths"])
        col = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertIn("v2.1.0", col["info"]["schema"])
        self.assertTrue(col["item"])

    def test_manifests_and_docs_link_the_product(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "apis.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("google-maps-ops-pack", text)
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(context7["projectTitle"], "Google Maps Ops CLI")
        self.assertGreaterEqual(len(context7["rules"]), 7)
        self.assertIn("i18n", json.dumps(context7))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(GUMROAD, readme)
        self.assertIn("$79", readme)
        self.assertIn("python3 mapsops.py examples/businesses.csv", readme)
        self.assertIn(DOCS, readme)
        self.assertIn(I18N, readme)
        self.assertIn("scripts/build_i18n_docs.py", readme)
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(DOCS, llms)
        self.assertIn(I18N, llms)
        self.assertIn(POSTMAN, llms)
        skill = (ROOT / "skills" / "google-maps-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: google-maps-ops-pack\n"))
        self.assertIn("\ndescription: \"", skill)
        self.assertEqual(skill, (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["apis"][0]["humanURL"], GUMROAD)
        self.assertEqual(apis["apis"][0]["properties"][0]["url"], REPO + "/blob/main/openapi-3.1.json")
        prop_urls = {prop["url"] for prop in apis["apis"][0]["properties"]}
        self.assertIn(DOCS, prop_urls)
        self.assertIn(POSTMAN, prop_urls)
        self.assertIn(I18N, prop_urls)

    def test_docs_describe_the_live_start_here_pack(self):
        docs = "\n".join(
            (ROOT / name).read_text(encoding="utf-8")
            for name in ("README.md", "SKILL.md", "llms.txt", "context7.json", "apis.json")
        )
        for needle in (
            "450 synthetic observations",
            "direction_requests",
            "expected.csv",
            "review_queue.csv",
            "time_budget.csv",
            "START_HERE.md",
            "review_workflow.json",
            "inactive 3-node",
            "10%",
            "no live feed",
        ):
            self.assertIn(needle, docs)
        for stale in (
            "Notion workspace blueprint",
            "ROI spreadsheet calculator",
            "PLAYBOOK.md",
            "metric_value",
            "google-maps-ops-pack_sample_450.csv",
            "google-maps-ops-pack_workflow.json",
            "NOTION_TEMPLATE.md",
            "google-maps-ops-pack_calculator.csv",
            "60-day money-back guarantee",
            "benthepythondev00.github.io/google-maps-ops-pack/",
        ):
            self.assertNotIn(stale, docs)

    def test_no_em_or_en_dashes_in_docs(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "context7.json", "apis.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
