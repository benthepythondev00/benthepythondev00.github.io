"""Checks the public OSS Threads User Posts starter folder and its committed outputs."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-threads-user-posts-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/fcdxen"
REPO_URL = "https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter"
POSTMAN = "https://www.postman.com/benthepythondev0/threads-user-posts-ops-pack-starter/overview"


class OssThreadsStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_folder_contains_cli_docs_schemas_and_examples(self):
        for name in (
            "threads_ops.py",
            "README.md",
            "SKILL.md",
            "LICENSE",
            "llms.txt",
            "apis.json",
            "context7.json",
            "openapi-3.1.json",
            "postman_collection.json",
        ):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertTrue((ASSET / "skills" / "threads-user-posts-ops-pack" / "SKILL.md").is_file())
        self.assertTrue((ASSET / "examples" / "threads_posts.csv").is_file())
        self.assertTrue((ASSET / "examples" / "sample_report.json").is_file())
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])

    def test_json_artifacts_parse_and_match_price_and_routes(self):
        spec = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(set(spec["paths"]), {"/posts", "/posts/{post_id}", "/summary", "/schema", "/health"})
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")
        collection = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in ("/posts", "/posts/{{postId}}", "/summary", "/schema", "/health"):
            self.assertIn(route, raw_urls)
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertIn("openapi-3.1.json", json.dumps(apis))
        self.assertIn(POSTMAN, json.dumps(apis))
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("threads_ops.py", json.dumps(context7))

    def test_docs_link_the_live_product_repo_and_postman(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "threads-user-posts-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn("$59", text)
            self.assertNotIn("benthepythondev00.github.io/oss-threads-user-posts-ops-pack", text)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertIn(POSTMAN, llms)
        self.assertIn(POSTMAN, readme)
        self.assertTrue(skill.startswith("---\nname: threads-user-posts-ops-pack\n"))
        for value in ("7,951", "1.01%", "786,500", "TH-1004", "3,985", "2.95"):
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
        self.assertEqual(report["summary"]["total_posts"], 16)
        self.assertEqual(report["summary"]["total_engagement"], 7951)
        self.assertEqual(report["attribution"]["price_usd"], "59.00")
        self.assertEqual(report["attribution"]["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", report["attribution"]["paid_pack_url"])
        changes = json.loads((ASSET / "examples" / "sample_changes.json").read_text(encoding="utf-8"))
        self.assertEqual(changes["summary"]["material_changes"], 4)
        self.assertNotIn("benthepythondev00.github.io/oss-threads-user-posts-ops-pack", json.dumps(report))
        self.assertNotIn("benthepythondev00.github.io/oss-threads-user-posts-ops-pack", json.dumps(changes))


if __name__ == "__main__":
    unittest.main()
