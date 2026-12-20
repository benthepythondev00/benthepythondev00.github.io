"""Checks the public OSS Instagram Video Downloader Ops Pack starter folder and its committed outputs."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-instagram-video-downloader-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/hngpcu"
REPO_URL = "https://github.com/benthepythondev00/oss-instagram-video-downloader-ops-pack"
POSTMAN = "https://www.postman.com/benthepythondev0/instagram-video-downloader-ops-pack-starter/overview"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-instagram-video-downloader-ops-pack/main/"


class OssInstagramVideoStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_folder_contains_cli_docs_schemas_and_examples_without_web_ui(self):
        for name in (
            "reelops.py",
            "README.md",
            "SKILL.md",
            "LICENSE",
            ".gitignore",
            "llms.txt",
            "apis.json",
            "context7.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "examples/studio_reel_sample.csv",
            "examples/expected_flags.csv",
            "examples/time_budget_template.csv",
            "examples/sample_observations.csv",
            "examples/sample_flags.csv",
            "examples/sample_review.json",
            "examples/sample_summary.md",
            "tests/test_reelops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/reel-insights-review.yml",
        ):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertTrue((ASSET / "skills" / "instagram-video-downloader-ops-pack" / "SKILL.md").is_file())
        for pattern in (
            "*.html",
            "*.htm",
            "*.css",
            "*.scss",
            "*.jsx",
            "*.tsx",
            "*.vue",
            "*.svelte",
            "*.astro",
            "*.woff",
            "*.woff2",
            "*.png",
        ):
            self.assertEqual(list(ASSET.rglob(pattern)), [], pattern)

    def test_json_artifacts_parse_and_match_price_and_routes(self):
        spec = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(
            set(spec["paths"]),
            {
                "/health",
                "/schema",
                "/summary",
                "/observations",
                "/observations/{id}",
                "/series",
                "/changes",
            },
        )
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")
        collection = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in (
            "/health",
            "/schema",
            "/summary",
            "/observations",
            "/observations/{{id}}",
            "/series",
            "/changes",
        ):
            self.assertIn(route, raw_urls)
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        self.assertEqual(api["humanURL"], PRODUCT_URL)
        prop_urls = {prop["url"] for prop in api["properties"]}
        self.assertIn(RAW + "openapi-3.1.json", prop_urls)
        self.assertIn(RAW + "postman_collection.json", prop_urls)
        self.assertIn(REPO_URL, prop_urls)
        self.assertIn(POSTMAN, prop_urls)
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("reelops.py", json.dumps(context7))
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))

    def test_docs_link_live_product_repo_and_postman(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "instagram-video-downloader-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn("$59", text)
            self.assertIn("400 synthetic observations", text)
            self.assertIn("does not download Instagram videos", text)
            self.assertNotIn("benthepythondev00.github.io/oss-instagram-video-downloader-ops-pack", text)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertIn(POSTMAN, readme)
        self.assertIn(POSTMAN, llms)
        self.assertIn("python3 reelops.py review examples/studio_reel_sample.csv --threshold 10", readme)
        self.assertTrue(skill.startswith("---\nname: instagram-video-downloader-ops-pack\n"))
        for heading in ("## When to use", "## Run it", "## Input schema", "## What it computes", "## Limits"):
            self.assertIn(heading, skill)

    def test_no_em_or_en_dashes_in_asset_prose_and_metadata(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_examples_are_consistent_with_cli(self):
        sample = (ASSET / "examples" / "studio_reel_sample.csv").read_text(encoding="utf-8")
        self.assertEqual(len(sample.strip().splitlines()), 5)
        expected = (ASSET / "examples" / "expected_flags.csv").read_text(encoding="utf-8")
        self.assertEqual(
            expected,
            "id,entity_name,video_plays,unit,captured_at,previous,change_percent\n"
            "sample-1,Studio reel 1,6000,plays,2026-01-02T09:00:00Z,5000,20\n"
            "sample-1,Studio reel 1,4500,plays,2026-01-04T09:00:00Z,6000,-25\n",
        )
        report = json.loads((ASSET / "examples" / "sample_review.json").read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["observations"], 12)
        self.assertEqual(report["summary"]["series"], 3)
        self.assertEqual(report["summary"]["comparisons"], 9)
        self.assertEqual(report["summary"]["material_changes"], 5)
        self.assertEqual(report["summary"]["within_threshold"], 4)
        self.assertEqual(report["summary"]["increases"], 3)
        self.assertEqual(report["summary"]["decreases"], 2)
        self.assertEqual(report["summary"]["top_increase"]["id"], "reel-101")
        self.assertEqual(report["summary"]["top_increase"]["change_percent"], 20)
        self.assertEqual(report["summary"]["top_decrease"]["change_percent"], -25)
        self.assertEqual(report["attribution"]["price_usd"], "59.00")
        self.assertEqual(report["attribution"]["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", report["attribution"]["paid_pack_url"])
        self.assertNotIn("benthepythondev00.github.io/oss-instagram-video-downloader-ops-pack", json.dumps(report))
        summary = (ASSET / "examples" / "sample_summary.md").read_text(encoding="utf-8")
        for line in (
            "- Observations: 12",
            "- Series: 3",
            "- Comparisons: 9",
            "- Material changes: 5",
            "- Within threshold: 4",
            "- Top increase: reel-101 +20.00%",
            "- Top decrease: reel-101 -25.00%",
            "| post-201 | Carousel post 201 | plays | 2026-01-03T09:00:00Z | 800 | 720 | -10.00% |",
            "| reel-102 | Studio reel 102 | plays | 2026-01-02T09:00:00Z | 1,200 | 1,320 | +10.00% |",
        ):
            self.assertIn(line, summary)

    def test_cli_matches_expected_flags_and_budget_from_asset_folder(self):
        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            flags = Path(directory) / "flags.csv"
            review = subprocess.run(
                [
                    sys.executable,
                    str(ASSET / "reelops.py"),
                    "review",
                    str(ASSET / "examples" / "studio_reel_sample.csv"),
                    "--threshold",
                    "10",
                    "--csv",
                    str(flags),
                    "--quiet",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(review.returncode, 0, review.stderr)
            self.assertEqual(
                flags.read_text(encoding="utf-8"),
                (ASSET / "examples" / "expected_flags.csv").read_text(encoding="utf-8"),
            )
        budget = subprocess.run(
            [
                sys.executable,
                str(ASSET / "reelops.py"),
                "budget",
                str(ASSET / "examples" / "time_budget_template.csv"),
                "--set",
                "minutes_saved=5",
                "--set",
                "monthly_expenses_usd=50",
            ],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(budget.returncode, 0, budget.stderr)
        payload = json.loads(budget.stdout)
        self.assertEqual(payload["values"]["net_usd"], 250.0)
        self.assertEqual(payload["formula"], "=B2*B3/60*B4-B5")

    def test_retired_host_guard_passes(self):
        result = subprocess.run(
            [sys.executable, "scripts/retire_stale_copies.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
