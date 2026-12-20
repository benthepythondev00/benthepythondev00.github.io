"""Checks the public OSS TikTok Profile Ops Pack starter folder and its committed outputs."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-tiktok-profile-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/zookrm"
REPO_URL = "https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack"


class OssTikTokStarterTest(unittest.TestCase):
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
            "tiktok_ops.py",
            "README.md",
            "SKILL.md",
            "LICENSE",
            ".gitignore",
            "llms.txt",
            "apis.json",
            "context7.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "examples/profile_snapshots.csv",
            "examples/pack_schema_sample.csv",
            "examples/sample_report.json",
            "examples/sample_changes.json",
            "tests/test_tiktok_ops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/tiktok-profile-audit.yml",
        ):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertTrue((ASSET / "skills" / "tiktok-profile-ops-pack" / "SKILL.md").is_file())
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])

    def test_json_artifacts_parse_and_match_price_and_routes(self):
        spec = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(set(spec["paths"]), {"/profiles", "/profiles/{profile_id}", "/summary", "/schema", "/health"})
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")
        collection = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in ("/profiles", "/profiles/{{profileId}}", "/summary", "/schema", "/health"):
            self.assertIn(route, raw_urls)
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertIn("openapi-3.1.json", json.dumps(apis))
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("tiktok_ops.py", json.dumps(context7))

    def test_docs_link_the_live_product_repo_and_postman(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "tiktok-profile-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn("$59", text)
            self.assertNotIn("benthepythondev00.github.io/oss-tiktok-profile-ops-pack", text)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertTrue(skill.startswith("---\nname: tiktok-profile-ops-pack\n"))
        for value in ("244,000", "22,181.82", "5,071,500", "38,690.91", "TT-1012", "+20.00%", "-25.00%"):
            self.assertIn(value, readme)
            self.assertIn(value, llms)

    def test_no_em_or_en_dashes_in_asset_docs(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_examples_are_consistent_with_cli(self):
        report = json.loads((ASSET / "examples" / "sample_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["snapshots_reviewed"], 12)
        self.assertEqual(report["summary"]["total_followers"], 244000)
        self.assertEqual(report["summary"]["avg_followers"], 22181.82)
        self.assertEqual(report["summary"]["total_likes"], 5071500)
        self.assertEqual(report["summary"]["avg_views_per_video"], 38690.91)
        self.assertEqual(report["attribution"]["price_usd"], "59.00")
        self.assertEqual(report["attribution"]["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", report["attribution"]["paid_pack_url"])
        changes = json.loads((ASSET / "examples" / "sample_changes.json").read_text(encoding="utf-8"))
        self.assertEqual(changes["summary"]["material_changes"], 4)
        self.assertEqual(changes["summary"]["top_increase"], {"id": "maker-profile-1", "change_percent": 20.0})
        self.assertEqual(changes["summary"]["top_decrease"], {"id": "maker-profile-1", "change_percent": -25.0})
        self.assertNotIn("benthepythondev00.github.io/oss-tiktok-profile-ops-pack", json.dumps(report))
        self.assertNotIn("benthepythondev00.github.io/oss-tiktok-profile-ops-pack", json.dumps(changes))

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
