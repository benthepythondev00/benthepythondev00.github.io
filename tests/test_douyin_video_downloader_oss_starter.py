"""Checks the free douyin-video-downloader-ops-pack OSS starter and its developer kit.

The starter lives at oss/douyin-video-downloader-ops-pack and is mirrored to the
public GitHub repo https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack.
Its own test suite under tests/ covers the CLI, monitor, plan, payback model and
local JSON API. This file runs that suite and checks the repo-level packaging.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "oss" / "douyin-video-downloader-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/uandnc"
REPO = "https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack"
RETIRED_PAGE = "benthepythondev00.github.io/oss/douyin-video-downloader-ops-pack"


class DouyinOssStarterTest(unittest.TestCase):
    def test_starter_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(STARTER / "tests")],
            cwd=STARTER,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_readme_skill_and_llms_link_live_product_and_repo(self):
        readme = (STARTER / "README.md").read_text(encoding="utf-8")
        skill = (STARTER / "SKILL.md").read_text(encoding="utf-8")
        llms = (STARTER / "llms.txt").read_text(encoding="utf-8")
        for name, text in (("README.md", readme), ("SKILL.md", skill), ("llms.txt", llms)):
            self.assertIn(PRODUCT_URL, text, name)
            self.assertIn(REPO, text, name)
            self.assertNotIn(RETIRED_PAGE, text, name)
        self.assertIn("$59 one-time", readme)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("python3 douyin_ops.py normalize examples/sample_posts.json --out out", readme)
        self.assertIn("python3 douyin_ops.py monitor", readme)
        self.assertIn("python3 douyin_ops.py plan", readme)
        self.assertIn("python3 douyin_ops.py serve", readme)

    def test_developer_kit_files_are_present_and_valid(self):
        openapi = json.loads((STARTER / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertEqual(set(openapi["paths"]), {"/health", "/schema", "/summary", "/posts", "/posts/{post_id}"})
        self.assertIn("min_likes", [p["name"] for p in openapi["paths"]["/posts"]["get"]["parameters"]])

        postman = json.loads((STARTER / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            postman["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        self.assertTrue(all(req["request"]["method"] == "GET" for folder in postman["item"] for req in folder["item"]))

        apis = json.loads((STARTER / "apis.json").read_text(encoding="utf-8"))
        api_entry = apis["apis"][0]
        self.assertEqual(api_entry["humanURL"], PRODUCT_URL)
        props = {prop["type"]: prop["url"] for prop in api_entry["properties"]}
        self.assertEqual(props["GitHub"], REPO)
        self.assertEqual(
            props["OpenAPI"],
            "https://raw.githubusercontent.com/benthepythondev00/oss-douyin-video-downloader-ops-pack/main/openapi-3.1.json",
        )

        context7 = json.loads((STARTER / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(context7["$schema"], "https://context7.com/schema/context7.json")
        self.assertGreaterEqual(len(context7["rules"]), 5)

        mirror_skill = STARTER / "skills" / "douyin-video-downloader-ops-pack" / "SKILL.md"
        self.assertEqual(mirror_skill.read_text(encoding="utf-8"), (STARTER / "SKILL.md").read_text(encoding="utf-8"))
        self.assertTrue((STARTER / ".github" / "workflows" / "ci.yml").is_file())
        self.assertTrue((STARTER / "pyproject.toml").is_file())
        self.assertTrue((STARTER / "LICENSE").is_file())

    def test_starter_stays_non_ui_per_oss_scope(self):
        shipped = [
            p.relative_to(STARTER).as_posix()
            for p in STARTER.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        ]
        forbidden = [
            p for p in shipped
            if re.search(r"\.(?:html?|css|scss|sass|less|jsx|tsx|vue|svelte|astro|woff2?)$", p, re.I)
        ]
        self.assertEqual(forbidden, [])
        self.assertNotIn("attrib.js", shipped)
        self.assertNotIn("sample.js", shipped)
        self.assertNotIn("fonts/README.txt", shipped)

    def test_generated_artifacts_are_not_tracked(self):
        tracked = subprocess.run(
            ["git", "ls-files", "oss/douyin-video-downloader-ops-pack"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
        self.assertFalse([p for p in tracked if "__pycache__" in p or p.endswith((".pyc", ".woff2", ".html"))])


if __name__ == "__main__":
    unittest.main()
