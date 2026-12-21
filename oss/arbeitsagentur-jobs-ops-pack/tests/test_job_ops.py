"""Standalone unit tests for job-ops CLI, local JSON API and OpenAPI/Postman specs."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import job_ops  # noqa: E402

SAMPLE = ROOT / "examples" / "sample_jobs.csv"
PACK_SAMPLE = ROOT / "examples" / "pack_schema_sample.csv"


def run_cli(*args: str):
    return subprocess.run(
        [sys.executable, str(ROOT / "job_ops.py"), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


class JobOpsServeTest(unittest.TestCase):
    def setUp(self):
        self.server = job_ops.make_server(str(SAMPLE), host="127.0.0.1", port=0)
        self.port = self.server.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def _get_json(self, path: str):
        with urllib.request.urlopen(f"{self.base}{path}", timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_health_schema_and_summary(self):
        status, health = self._get_json("/health")
        self.assertEqual(status, 200)
        self.assertEqual(health, {"status": "ok", "tool": "job-ops", "version": "1.0.0"})

        status, schema = self._get_json("/schema")
        self.assertEqual(status, 200)
        self.assertIn("job_id", schema["fields"])
        self.assertIn("salary", schema["aliases"])
        self.assertIn("invalid_salary", schema["warning_codes"])

        status, summary = self._get_json("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(summary["rows_read"], 20)
        self.assertEqual(summary["accepted"], 19)
        self.assertEqual(summary["duplicates"], 1)
        self.assertEqual(summary["warnings_count"], 10)

    def test_jobs_list_filters_and_single_lookup(self):
        status, all_jobs = self._get_json("/jobs")
        self.assertEqual(status, 200)
        self.assertEqual(all_jobs["total"], 19)
        self.assertEqual(all_jobs["count"], 19)

        status, berlin = self._get_json("/jobs?city=Berlin&remote=true&min_salary=70000")
        self.assertEqual(status, 200)
        ids = [j["job_id"] for j in berlin["jobs"]]
        self.assertEqual(ids, ["A-1001", "A-1007", "A-1016"])

        status, q_res = self._get_json("/jobs?q=Pflege")
        self.assertEqual(status, 200)
        self.assertEqual(q_res["count"], 2)

        status, one = self._get_json("/jobs/A-1001")
        self.assertEqual(status, 200)
        self.assertEqual(one["employer"], "Nordwind Software GmbH")
        self.assertEqual(one["salary"], "72000.00")

    def test_error_codes_400_404_405(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"{self.base}/jobs?min_salary=notanumber", timeout=5)
        self.assertEqual(ctx.exception.code, 400)
        ctx.exception.close()

        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"{self.base}/jobs?remote=maybe", timeout=5)
        self.assertEqual(ctx.exception.code, 400)
        ctx.exception.close()

        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"{self.base}/jobs/DOES-NOT-EXIST", timeout=5)
        self.assertEqual(ctx.exception.code, 404)
        ctx.exception.close()

        req = urllib.request.Request(f"{self.base}/jobs", method="POST", data=b"{}")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 405)
        ctx.exception.close()


class SpecsAndCliTest(unittest.TestCase):
    def test_cli_normalize_and_payback(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = run_cli("normalize", str(SAMPLE), "--out", tmp)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(json.loads(res.stdout)["accepted"], 19)
        res = run_cli("audit", str(PACK_SAMPLE), "--strict")
        self.assertEqual(res.returncode, 0, res.stderr)
        res = run_cli("payback")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(json.loads(res.stdout)["payback_days"], "2.67")

    def test_openapi_postman_apis_context7_specs(self):
        spec = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(
            set(spec["paths"].keys()),
            {"/health", "/schema", "/summary", "/jobs", "/jobs/{job_id}"},
        )

        collection = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        self.assertIn("https://benthepythondev.gumroad.com/l/zepsx", collection["info"]["description"])

        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        props = {p["type"]: p["url"] for p in apis["apis"][0]["properties"]}
        self.assertIn("OpenAPI", props)
        self.assertIn("Postman", props)
        self.assertIn("AI Skill", props)

        c7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(c7["$schema"], "https://context7.com/schema/context7.json")
        self.assertGreaterEqual(len(c7["rules"]), 5)


if __name__ == "__main__":
    unittest.main()
