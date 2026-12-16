"""Checks the public OSS Facebook profile audit starter bundle committed under oss/."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss" / "facebook-profile-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/kltowm"
STARTER = "https://github.com/benthepythondev00/oss-facebook-profile-ops-pack"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-facebook-profile-ops-pack/main/"


class FacebookProfileOpsStarterTest(unittest.TestCase):
    def test_starter_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_bundle_files_are_present_and_no_web_ui_is_shipped(self):
        for rel in (
            "README.md",
            "SKILL.md",
            "llms.txt",
            "LICENSE",
            ".gitignore",
            "context7.json",
            "apis.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "facebook_profile_ops.py",
            "examples/sample_profiles.csv",
            "examples/pack_schema_sample.csv",
            "tests/test_facebook_profile_ops.py",
            ".github/workflows/ci.yml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])

    def test_readme_skill_and_llms_link_the_starter_and_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$59", text)
        self.assertIn(STARTER, readme)
        self.assertIn(STARTER, skill)
        self.assertIn(STARTER, llms)
        self.assertIn("python3 facebook_profile_ops.py normalize examples/sample_profiles.csv --out reports", readme)
        self.assertTrue(skill.startswith("---\nname: facebook-profile-ops\n"))
        for heading in ("## When to use", "## Run it", "## Input schema", "## Scoring rules", "## Limits"):
            self.assertIn(heading, skill)
        self.assertNotIn("benthepythondev00.github.io", readme + skill + llms)

    def test_schemas_and_manifests_are_valid_json(self):
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        openapi = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        postman = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(context7["projectTitle"], "Facebook Profile Ops CLI")
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertEqual(apis["aid"], "benthepythondev:facebook-profile-ops-pack")
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertEqual(apis["apis"][0]["properties"][0]["url"], RAW + "openapi-3.1.json")
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertEqual(set(openapi["paths"]), {"/health", "/schema", "/summary", "/profiles", "/profiles/{profile_id}"})
        self.assertEqual(postman["info"]["schema"], "https://schema.getpostman.com/json/collection/v2.1.0/collection.json")
        self.assertGreaterEqual(len(postman["item"]), 5)
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))
        self.assertNotIn("benthepythondev00.github.io", json.dumps(apis))

    def test_no_em_or_en_dashes_in_prose_and_metadata(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "context7.json", "apis.json"):
            text = (ASSET / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, name)
            self.assertNotIn("\u2013", text, name)

    def test_sample_files_are_fictional_and_small(self):
        sample = (ASSET / "examples" / "sample_profiles.csv").read_text(encoding="utf-8")
        self.assertEqual(len(sample.strip().splitlines()), 13)
        self.assertIn("Fictional sample page", sample)
        pack = (ASSET / "examples" / "pack_schema_sample.csv").read_text(encoding="utf-8")
        self.assertTrue(pack.startswith("id,entity_name,metric_value,currency,captured_at\n"))
        self.assertEqual(len(pack.strip().splitlines()), 5)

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
