"""Truth checks for the free douyin-video-downloader-ops-pack OSS starter (douyin-ops).

Runs the committed CLI on the committed examples and checks the counts, warnings,
files, plan, monitor state, local JSON API, developer kit and documentation that a
reader is told to expect. The same file works from the repository root and from
the starter repo copy under tests/.
"""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve()
if (HERE.parents[1] / "douyin_ops.py").exists():
    STARTER = HERE.parents[1]
    ROOT = HERE.parents[1]
else:
    ROOT = HERE.parents[1]
    STARTER = ROOT / "oss" / "douyin-video-downloader-ops-pack"
CLI = STARTER / "douyin_ops.py"
SAMPLE = STARTER / "examples" / "sample_posts.json"
PACK_SAMPLE = STARTER / "examples" / "pack_schema_sample.csv"
SAMPLE_RUN = STARTER / "examples" / "sample_run.json"
README = STARTER / "README.md"
SKILL = STARTER / "SKILL.md"
SKILL_MIRROR = STARTER / "skills" / "douyin-video-downloader-ops-pack" / "SKILL.md"
LLMS = STARTER / "llms.txt"
OPENAPI = STARTER / "openapi-3.1.json"
POSTMAN = STARTER / "postman_collection.json"
APIS = STARTER / "apis.json"
CONTEXT7 = STARTER / "context7.json"
CI = STARTER / ".github" / "workflows" / "ci.yml"
PACK_URL = "https://benthepythondev.gumroad.com/l/uandnc"
REPO = "https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack"


def load_module():
    spec = importlib.util.spec_from_file_location("douyin_ops_starter", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


douyin_ops = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=STARTER,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


def http_json(url: str, method: str = "GET"):
    request = urllib.request.Request(url, method=method)
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


class NormalizeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "out"
        r = run_cli("normalize", str(SAMPLE), "--out", str(self.out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.summary = json.loads(r.stdout)
        self.report = json.loads((self.out / "report.json").read_text(encoding="utf-8"))
        self.records = [
            json.loads(line)
            for line in (self.out / "posts.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.handoff = json.loads((self.out / "posts_handoff.json").read_text(encoding="utf-8"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_is_the_documented_sample_run(self):
        self.assertEqual(self.summary, {
            "accepted": 12,
            "duplicates": 1,
            "out": str(self.out),
            "rows_read": 13,
            "warnings_count": 10,
        })

    def test_counts_match_the_rows(self):
        self.assertEqual(self.report["warning_counts"], {
            "invalid_count": 1,
            "invalid_currency": 1,
            "invalid_duration": 1,
            "invalid_timestamp": 2,
            "invalid_type": 1,
            "invalid_url": 2,
            "missing_post_id": 1,
            "negative_count": 1,
        })
        self.assertEqual(self.report["type_counts"], {"imageText": 1, "video": 11})
        self.assertEqual(self.report["status_counts"], {"not_found": 1, "ok": 10, "private": 1})
        self.assertEqual(self.report["quality_counts"], {"1080p": 3, "540p": 1, "720p": 2, "none": 6})
        self.assertEqual(self.report["totals"], {
            "comments": 164554, "likes": 4155393, "saves": 860767, "shares": 5189501,
        })
        self.assertEqual(self.report["accepted"], len(self.records))
        self.assertEqual(self.handoff["count"], 12)
        self.assertEqual(self.handoff["generated_by"], "douyin-ops 1.0.0")
        self.assertEqual(self.handoff["posts"], self.records)

    def test_duplicate_is_the_eleventh_row_for_7000000000000000001(self):
        rows = list(csv.DictReader(io.StringIO((self.out / "duplicates.csv").read_text(encoding="utf-8"))))
        self.assertEqual([(r["row"], r["post_id"], r["duplicate_of_row"], r["reason"]) for r in rows], [
            ("11", "7000000000000000001", "1", "post_id"),
        ])
        ids = [r["post_id"] for r in self.records]
        self.assertEqual(ids.count("7000000000000000001"), 1)

    def test_bad_values_are_flagged_not_crashed(self):
        by_id = {r["post_id"]: r for r in self.records}
        first = by_id["7000000000000000001"]
        self.assertEqual(first["author_name"], "Test Kitchen Studio")
        self.assertEqual(first["author_id"], "7000000000000000101")
        self.assertEqual(first["hashtags"], ["noodles", "homecooking"])
        self.assertEqual(first["create_time"], "2026-11-28T09:00:00Z")
        self.assertEqual(first["duration_seconds"], "95.40")
        self.assertEqual(first["video_quality"], "1080p")
        self.assertEqual(first["digg_count"], 4063751)
        self.assertEqual(first["comment_count"], 163211)
        self.assertEqual(first["share_count"], 5188056)
        self.assertEqual(first["collect_count"], 855106)
        self.assertEqual(first["music_title"], "Original sound - Test Kitchen Studio")
        self.assertEqual(first["captured_at"], "2026-12-10T08:00:00Z")

        second = by_id["7000000000000000002"]
        self.assertEqual(second["create_time"], "2026-12-01T10:30:00Z")
        self.assertEqual(second["hashtags"], ["beefstew"])
        self.assertEqual(second["author_name"], "Slow Pot Dinners")

        photo = by_id["7000000000000000003"]
        self.assertEqual(photo["type"], "imageText")
        self.assertEqual(photo["image_count"], 2)
        self.assertEqual(photo["images"], [
            "https://cdn.example.com/photo/7000000000000000003-1.jpg",
            "https://cdn.example.com/photo/7000000000000000003-2.jpg",
        ])
        self.assertEqual(photo["video_url"], "")

        self.assertEqual(by_id["7000000000000000004"]["status"], "not_found")
        self.assertIn("SYSTEM_ITEM_NOT_EXIST", by_id["7000000000000000004"]["status_reason"])
        self.assertIsNone(by_id["7000000000000000004"]["digg_count"])
        self.assertEqual(by_id["7000000000000000005"]["status"], "private")
        self.assertEqual(by_id["7000000000000000005"]["url"], "https://www.iesdouyin.com/share/video/7000000000000000005/")

        share_only = by_id["7000000000000000006"]
        self.assertEqual(share_only["post_id"], "7000000000000000006")
        self.assertEqual(share_only["url"], "https://www.iesdouyin.com/share/video/7000000000000000006/")
        self.assertEqual(share_only["video_quality"], "540p")

        broken = by_id["7000000000000000007"]
        self.assertEqual(broken["video_url"], "")
        self.assertEqual(broken["cover_url"], "")
        self.assertEqual(broken["audio_url"], "https://cdn.example.com/audio/7000000000000000007.mp3")

        counts = by_id["7000000000000000008"]
        self.assertIsNone(counts["digg_count"])
        self.assertEqual(counts["comment_count"], -5)
        self.assertIsNone(counts["share_count"])
        self.assertEqual(counts["collect_count"], 4)

        bad_fields = by_id["7000000000000000009"]
        self.assertIsNone(bad_fields["duration_seconds"])
        self.assertIsNone(bad_fields["create_time"])
        self.assertIsNone(bad_fields["captured_at"])
        self.assertEqual(bad_fields["currency"], "RMB1")
        self.assertEqual(by_id["7000000000000000010"]["type"], "video")
        self.assertEqual(by_id["7000000000000000010"]["video_url"], "https://cdn.example.com/video/7000000000000000010.mp4")

        generated = by_id["POST-0012"]
        self.assertEqual(generated["text"], "No id and no link, a generated id is assigned")
        self.assertEqual(generated["url"], "")

        flat = by_id["7000000000000000013"]
        self.assertEqual(flat["author_name"], "Travel Frame Studio")
        self.assertEqual(flat["hashtags"], ["shanghai", "market"])
        self.assertEqual(flat["create_time"], "2026-12-05T00:00:00Z")
        self.assertEqual(flat["digg_count"], 2300)
        self.assertEqual(flat["url"], "https://www.douyin.com/video/7000000000000000013")

        codes = {(w["row"], w["code"], w["field"]) for w in self.report["warnings"]}
        self.assertIn((7, "invalid_url", "video_url"), codes)
        self.assertIn((7, "invalid_url", "cover_url"), codes)
        self.assertIn((8, "invalid_count", "digg_count"), codes)
        self.assertIn((8, "negative_count", "comment_count"), codes)
        self.assertIn((9, "invalid_duration", "duration_seconds"), codes)
        self.assertIn((9, "invalid_timestamp", "create_time"), codes)
        self.assertIn((9, "invalid_timestamp", "captured_at"), codes)
        self.assertIn((9, "invalid_currency", "currency"), codes)
        self.assertIn((10, "invalid_type", "type"), codes)
        self.assertIn((12, "missing_post_id", "post_id"), codes)

    def test_sheets_csv_header_and_rows(self):
        rows = list(csv.DictReader(io.StringIO((self.out / "sheets.csv").read_text(encoding="utf-8"))))
        self.assertEqual(rows[0].keys(), {
            "Post ID", "Type", "Status", "Author", "Text", "Hashtags", "Likes", "Comments",
            "Shares", "Saves", "Video Quality", "Duration Seconds", "Video URL", "Audio URL",
            "Cover URL", "Images", "Create Time", "URL",
        })
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0]["Post ID"], "7000000000000000001")
        self.assertEqual(rows[0]["Hashtags"], "#noodles #homecooking")
        self.assertEqual(rows[0]["Likes"], "4063751")
        self.assertEqual(rows[0]["Images"], "")
        photo = next(r for r in rows if r["Post ID"] == "7000000000000000003")
        self.assertEqual(photo["Type"], "imageText")
        self.assertEqual(photo["Images"], "2")

    def test_outputs_are_deterministic(self):
        out2 = Path(self.tmp.name) / "out2"
        r = run_cli("normalize", str(SAMPLE), "--out", str(out2))
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("posts.jsonl", "posts_handoff.json", "sheets.csv", "duplicates.csv", "report.json"):
            self.assertEqual((self.out / name).read_bytes(), (out2 / name).read_bytes(), name)

    def test_strict_and_audit(self):
        r = run_cli("audit", str(SAMPLE))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["warnings_count"], 10)
        r = run_cli("audit", str(SAMPLE), "--strict")
        self.assertEqual(r.returncode, 1)
        r = run_cli("normalize", str(SAMPLE), "--out", str(Path(self.tmp.name) / "strict"), "--strict")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(json.loads(r.stdout)["strict_failed"])

    def test_pack_five_column_schema_maps_cleanly(self):
        r = run_cli("audit", str(PACK_SAMPLE))
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["accepted"], 5)
        self.assertEqual(report["duplicates"], 0)
        self.assertEqual(report["warnings_count"], 0)
        self.assertEqual(report["totals"]["likes"], 19789)
        self.assertEqual(report["type_counts"], {"video": 5})
        out = Path(self.tmp.name) / "pack"
        r = run_cli("normalize", str(PACK_SAMPLE), "--out", str(out))
        self.assertEqual(r.returncode, 0, r.stderr)
        record = json.loads((out / "posts.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(record["post_id"], "7000000000000001001")
        self.assertEqual(record["author_name"], "Northwind Food Studio")
        self.assertEqual(record["digg_count"], 12400)
        self.assertEqual(record["currency"], "CNY")
        self.assertEqual(record["captured_at"], "2026-12-01T09:00:00Z")
        self.assertEqual(record["url"], "https://www.douyin.com/video/7000000000000001001")

    def test_stdin_csv_and_bad_input(self):
        text = "id,author,caption,likes,video_url,video_quality\n9,Acme,Test post #one,10,https://cdn.example.com/v.mp4,720p\n"
        out = Path(self.tmp.name) / "stdin"
        r = run_cli("normalize", "-", "--out", str(out), stdin_text=text)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["accepted"], 1)
        record = json.loads((out / "posts.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(record["post_id"], "9")
        self.assertEqual(record["hashtags"], ["one"])
        self.assertEqual(record["digg_count"], 10)
        bad = Path(self.tmp.name) / "bad.json"
        bad.write_text('{"not": "a list"}', encoding="utf-8")
        r = run_cli("audit", str(bad))
        self.assertEqual(r.returncode, 2)
        self.assertIn("douyin-ops:", r.stderr)

    def test_actor_create_time_and_nested_media_fallbacks(self):
        posts, duplicates, warnings = douyin_ops.normalize_rows([{
            "id": "7000000000000000099",
            "type": "video",
            "status": "ok",
            "createTime": 1764320400,
            "authorMeta": {"id": "1", "name": "Fallback Studio"},
            "musicMeta": {"title": "Sound", "playUrl": "https://cdn.example.com/a.mp3"},
            "videoMeta": {"cover": "https://cdn.example.com/c.jpg"},
        }])
        self.assertEqual(duplicates, [])
        self.assertEqual(warnings, [])
        post = posts[0]
        self.assertEqual(post["create_time"], "2025-11-28T09:00:00Z")
        self.assertEqual(post["audio_url"], "https://cdn.example.com/a.mp3")
        self.assertEqual(post["cover_url"], "https://cdn.example.com/c.jpg")
        self.assertEqual(post["author_name"], "Fallback Studio")


class MonitorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.state = self.dir / "state.json"

    def tearDown(self):
        self.tmp.cleanup()

    def _write(self, name: str, rows) -> Path:
        path = self.dir / name
        path.write_text(json.dumps(rows), encoding="utf-8")
        return path

    def test_first_run_then_unchanged_then_new_and_changed(self):
        v1 = self._write("v1.json", [
            {"id": "7001", "status": "ok", "type": "video", "text": "First video", "author": "Acme", "videoQuality": "1080p", "createDate": "2026-12-01T00:00:00Z", "statistics": {"diggCount": 10}, "scrapedAt": "2026-12-01T01:00:00Z"},
            {"id": "7002", "status": "ok", "type": "video", "text": "Second video", "author": "Beta", "videoQuality": "720p", "createDate": "2026-12-02T00:00:00Z", "statistics": {"diggCount": 20}, "scrapedAt": "2026-12-01T01:00:00Z"},
            {"id": "7003", "status": "ok", "type": "imageText", "text": "Photo set", "author": "Gamma", "images": [{"url": "https://cdn.example.com/1.jpg"}], "scrapedAt": "2026-12-01T01:00:00Z"},
        ])
        out1 = self.dir / "m1"
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out1), "--monitor-id", "test-monitor", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {
            "accepted": 3, "changed": 0, "duplicates": 0, "monitor_id": "test-monitor",
            "new": 3, "out": str(out1), "rows_read": 3, "unchanged": 0, "warnings_count": 0,
        })
        self.assertEqual(len((out1 / "new_posts.jsonl").read_text(encoding="utf-8").splitlines()), 3)
        self.assertEqual(json.loads((out1 / "new_posts.json").read_text(encoding="utf-8"))["count"], 3)
        with (out1 / "new_posts.csv").open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["Change Type"], "new")

        # A fresh scrape with new like counts, new scrapedAt and rotated links is unchanged.
        v2 = self._write("v2.json", [
            {"id": "7001", "status": "ok", "type": "video", "text": "First video", "author": "Acme", "videoQuality": "1080p", "createDate": "2026-12-01T00:00:00Z", "statistics": {"diggCount": 150}, "videoUrl": "https://cdn.example.com/rotated-1.mp4", "scrapedAt": "2026-12-16T01:00:00Z"},
            {"id": "7002", "status": "ok", "type": "video", "text": "Second video", "author": "Beta", "videoQuality": "720p", "createDate": "2026-12-02T00:00:00Z", "statistics": {"diggCount": 20}, "scrapedAt": "2026-12-16T01:00:00Z"},
            {"id": "7003", "status": "ok", "type": "imageText", "text": "Photo set", "author": "Gamma", "images": [{"url": "https://cdn.example.com/1.jpg"}], "scrapedAt": "2026-12-16T01:00:00Z"},
            {"id": "7004", "status": "ok", "type": "video", "text": "Changed caption", "author": "Beta", "videoQuality": "720p", "createDate": "2026-12-02T00:00:00Z", "scrapedAt": "2026-12-16T01:00:00Z"},
        ])
        out2 = self.dir / "m2"
        r = run_cli("monitor", str(v2), "--state", str(self.state), "--out", str(out2), "--monitor-id", "test-monitor", "--now", "2026-12-16T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        summary = json.loads(r.stdout)
        self.assertEqual((summary["new"], summary["changed"], summary["unchanged"]), (1, 0, 3))

        v3 = self._write("v3.json", [
            {"id": "7001", "status": "ok", "type": "video", "text": "First video", "author": "Acme", "videoQuality": "1080p", "createDate": "2026-12-01T00:00:00Z", "scrapedAt": "2026-12-17T01:00:00Z"},
            {"id": "7002", "status": "ok", "type": "video", "text": "Second video re-edited", "author": "Beta", "videoQuality": "720p", "createDate": "2026-12-02T00:00:00Z", "scrapedAt": "2026-12-17T01:00:00Z"},
            {"id": "7003", "status": "ok", "type": "imageText", "text": "Photo set", "author": "Gamma", "images": [{"url": "https://cdn.example.com/1.jpg"}], "scrapedAt": "2026-12-17T01:00:00Z"},
            {"id": "7004", "status": "ok", "type": "video", "text": "Changed caption", "author": "Beta", "videoQuality": "720p", "createDate": "2026-12-02T00:00:00Z", "scrapedAt": "2026-12-17T01:00:00Z"},
            {"id": "7005", "status": "ok", "type": "video", "text": "Brand new", "author": "Delta", "videoQuality": "1080p", "createDate": "2026-12-03T00:00:00Z", "scrapedAt": "2026-12-17T01:00:00Z"},
        ])
        out3 = self.dir / "m3"
        r = run_cli("monitor", str(v3), "--state", str(self.state), "--out", str(out3), "--monitor-id", "test-monitor", "--now", "2026-12-17T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        summary = json.loads(r.stdout)
        self.assertEqual((summary["new"], summary["changed"], summary["unchanged"]), (1, 1, 3))
        emitted = [json.loads(line) for line in (out3 / "new_posts.jsonl").read_text(encoding="utf-8").splitlines()]
        by_id = {row["post_id"]: row for row in emitted}
        self.assertEqual(set(by_id), {"7002", "7005"})
        self.assertEqual(by_id["7002"]["change_type"], "changed")
        self.assertEqual(by_id["7005"]["change_type"], "new")
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertEqual(state["monitor_id"], "test-monitor")
        self.assertEqual(state["posts"]["7001"]["first_seen"], "2026-12-15T10:00:00Z")
        self.assertEqual(state["posts"]["7001"]["last_seen"], "2026-12-17T10:00:00Z")
        self.assertEqual(state["posts"]["7002"]["last_changed"], "2026-12-17T10:00:00Z")

    def test_dry_run_leaves_state_untouched_and_wrong_monitor_id_fails(self):
        v1 = self._write("v1.json", [{"id": "7001", "text": "First"}])
        out = self.dir / "dry"
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out), "--monitor-id", "one", "--dry-run", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(self.state.exists())
        self.assertEqual(len((out / "new_posts.jsonl").read_text(encoding="utf-8").splitlines()), 1)

        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out), "--monitor-id", "one", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out), "--monitor-id", "two", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 2)
        self.assertIn("belongs to monitor_id", r.stderr)

    def test_duplicate_rows_are_reported_by_monitor(self):
        v1 = self._write("dup.json", [
            {"id": "7001", "text": "First", "likes": "10"},
            {"id": "7001", "text": "Second", "likes": "20"},
        ])
        out = self.dir / "dup"
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out), "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        summary = json.loads(r.stdout)
        self.assertEqual((summary["accepted"], summary["duplicates"], summary["new"]), (1, 1, 1))
        self.assertEqual(json.loads((out / "report.json").read_text(encoding="utf-8"))["duplicates"], 1)


class PlanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_video_plan_matches_the_documented_sample(self):
        out = self.dir / "video"
        r = run_cli("plan", str(SAMPLE), "--out", str(out), "--kind", "video")
        self.assertEqual(r.returncode, 0, r.stderr)
        summary = json.loads(r.stdout)
        self.assertEqual(summary["downloads"], 6)
        self.assertEqual(summary["kinds"], {"video": 6})
        self.assertEqual(summary["posts_read"], 13)
        self.assertEqual(summary["skipped"], 6)
        plan = json.loads((out / "download_plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["generated_by"], "douyin-ops 1.0.0")
        self.assertEqual([d["post_id"] for d in plan["downloads"]], [
            "7000000000000000001", "7000000000000000002", "7000000000000000006",
            "7000000000000000008", "7000000000000000010", "7000000000000000013",
        ])
        self.assertEqual(plan["downloads"][0]["filename"], "7000000000000000001-video.mp4")
        self.assertEqual(plan["downloads"][0]["quality"], "1080p")
        self.assertTrue((out / "download_plan.csv").is_file())
        script = (out / "download.sh").read_text(encoding="utf-8")
        self.assertTrue(script.startswith("#!/bin/sh\n"))
        self.assertIn("mkdir -p downloads", script)
        self.assertEqual(script.count("curl -L --fail --retry 2 --output "), 6)
        self.assertIn("downloads/7000000000000000001-video.mp4", script)
        # Status not_found, private rows and posts with cleared media links are never planned.
        self.assertNotIn("7000000000000000004", script)
        self.assertNotIn("7000000000000000005", script)
        self.assertNotIn("7000000000000000007", script)
        self.assertNotIn("7000000000000000009", script)

    def test_all_kinds_plan_and_images(self):
        out = self.dir / "all"
        r = run_cli("plan", str(SAMPLE), "--out", str(out), "--kind", "all")
        self.assertEqual(r.returncode, 0, r.stderr)
        summary = json.loads(r.stdout)
        self.assertEqual(summary["downloads"], 19)
        self.assertEqual(summary["kinds"], {"audio": 5, "cover": 6, "images": 2, "video": 6})
        self.assertEqual(summary["skipped"], 4)
        plan = json.loads((out / "download_plan.json").read_text(encoding="utf-8"))
        photo_items = [d for d in plan["downloads"] if d["post_id"] == "7000000000000000003"]
        self.assertEqual([d["filename"] for d in photo_items], [
            "7000000000000000003-audio.mp3",
            "7000000000000000003-cover.jpg",
            "7000000000000000003-image-1.jpg",
            "7000000000000000003-image-2.jpg",
        ])
        images_out = self.dir / "images"
        r = run_cli("plan", str(SAMPLE), "--out", str(images_out), "--kind", "images")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["downloads"], 2)


class PaybackTest(unittest.TestCase):
    def test_default_model_matches_documented_values(self):
        r = run_cli("payback")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["monthly_time_value_usd"], "1126.67")
        self.assertEqual(result["monthly_benefit_usd"], "1126.67")
        self.assertEqual(result["payback_days"], "1.59")
        self.assertEqual(result["first_year_net_usd"], "13461.04")
        self.assertEqual(result["inputs"]["pack_price_usd"], "59")

    def test_override_flags_change_the_model(self):
        r = run_cli("payback", "--hours-saved-weekly", "8", "--hourly-rate", "100", "--saas-monthly", "50", "--pack-price", "59")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["monthly_time_value_usd"], "3466.67")
        self.assertEqual(result["monthly_benefit_usd"], "3516.67")
        self.assertNotEqual(result["payback_days"], "1.59")
        self.assertGreater(float(result["first_year_net_usd"]), 40000)

    def test_zero_benefit_has_no_payback_days(self):
        result = douyin_ops.compute_payback(
            douyin_ops.Decimal("0"), douyin_ops.Decimal("65"), douyin_ops.Decimal("0"), douyin_ops.Decimal("59")
        )
        self.assertIsNone(result["payback_days"])


class ApiKitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = douyin_ops.make_server(str(SAMPLE), "127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get(self, path: str):
        return http_json(self.base + path)

    def test_health_schema_and_summary(self):
        status, health = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(health, {"status": "ok", "tool": "douyin-ops", "version": "1.0.0"})
        status, schema = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertIn("post_id", schema["fields"])
        self.assertIn("aweme id", schema["aliases"]["post_id"])
        self.assertIn("missing_post_id", schema["warning_codes"])
        status, summary = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(summary["accepted"], 12)
        self.assertEqual(summary["totals"]["likes"], 4155393)

    def test_posts_filters_and_single_post(self):
        status, body = self.get("/posts")
        self.assertEqual(status, 200)
        self.assertEqual((body["total"], body["count"]), (12, 12))
        status, body = self.get("/posts?type=video")
        self.assertEqual(body["count"], 11)
        status, body = self.get("/posts?type=imageText")
        self.assertEqual([p["post_id"] for p in body["posts"]], ["7000000000000000003"])
        status, body = self.get("/posts?type=video&min_likes=1000")
        self.assertEqual(body["count"], 4)
        status, body = self.get("/posts?q=noodles")
        self.assertEqual([p["post_id"] for p in body["posts"]], ["7000000000000000001"])
        status, body = self.get("/posts?status=not_found")
        self.assertEqual(body["count"], 1)
        status, body = self.get("/posts?quality=1080p")
        self.assertEqual(body["count"], 3)
        status, body = self.get("/posts?author=studio")
        self.assertEqual(body["count"], 2)
        status, body = self.get("/posts?min_likes=abc")
        self.assertEqual(status, 400)
        self.assertIn("min_likes", body["error"])
        status, post = self.get("/posts/7000000000000000001")
        self.assertEqual(status, 200)
        self.assertEqual(post["author_name"], "Test Kitchen Studio")
        status, missing = self.get("/posts/does-not-exist")
        self.assertEqual(status, 404)
        self.assertEqual(missing["error"], "post not found")
        status, missing = self.get("/nope")
        self.assertEqual(status, 404)
        status, body = http_json(self.base + "/posts", method="POST")
        self.assertEqual(status, 405)

    def test_openapi_postman_and_manifest_are_consistent(self):
        spec = json.loads(OPENAPI.read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(spec["info"]["title"], "Douyin Video & Downloader Ops Local API")
        self.assertEqual(spec["servers"][0]["url"], "http://127.0.0.1:8765")
        self.assertEqual(set(spec["paths"]), {"/health", "/schema", "/summary", "/posts", "/posts/{post_id}"})
        for path, methods in spec["paths"].items():
            self.assertIn("get", methods, path)
            self.assertIn("200", methods["get"]["responses"], path)
        post_schema = spec["components"]["schemas"]["Post"]
        self.assertIn("post_id", post_schema["required"])
        self.assertIn("digg_count", post_schema["properties"])
        self.assertIn("min_likes", [p["name"] for p in spec["paths"]["/posts"]["get"]["parameters"]])

        collection = json.loads(POSTMAN.read_text(encoding="utf-8"))
        self.assertEqual(collection["info"]["schema"], "https://schema.getpostman.com/json/collection/v2.1.0/collection.json")
        urls = [item["request"]["url"]["raw"] for folder in collection["item"] for item in folder["item"]]
        for expected in ("{{baseUrl}}/health", "{{baseUrl}}/schema", "{{baseUrl}}/summary",
                         "{{baseUrl}}/posts", "{{baseUrl}}/posts?type=video&min_likes=1000",
                         "{{baseUrl}}/posts/{{post_id}}"):
            self.assertIn(expected, urls)
        self.assertTrue(all(req["request"]["method"] == "GET" for folder in collection["item"] for req in folder["item"]))

        apis = json.loads(APIS.read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        self.assertEqual(api["humanURL"], PACK_URL)
        self.assertEqual(api["baseURL"], "http://127.0.0.1:8765")
        props = {prop["type"]: prop["url"] for prop in api["properties"]}
        self.assertEqual(props["GitHub"], REPO)
        self.assertEqual(props["Documentation"], REPO)
        self.assertEqual(props["OpenAPI"], f"https://raw.githubusercontent.com/benthepythondev00/oss-douyin-video-downloader-ops-pack/main/openapi-3.1.json")
        self.assertEqual(props["Postman"], f"https://raw.githubusercontent.com/benthepythondev00/oss-douyin-video-downloader-ops-pack/main/postman_collection.json")
        self.assertEqual(props["AI Skill"], f"https://raw.githubusercontent.com/benthepythondev00/oss-douyin-video-downloader-ops-pack/main/SKILL.md")

        context7 = json.loads(CONTEXT7.read_text(encoding="utf-8"))
        self.assertEqual(context7["$schema"], "https://context7.com/schema/context7.json")
        self.assertEqual(context7["folders"], ["."])
        self.assertGreaterEqual(len(context7["rules"]), 5)


class SampleRunTest(unittest.TestCase):
    def test_committed_sample_run_matches_a_fresh_normalize(self):
        committed = json.loads(SAMPLE_RUN.read_text(encoding="utf-8"))
        rows = douyin_ops.load_rows(str(SAMPLE))
        posts, duplicates, warnings = douyin_ops.normalize_rows(rows)
        report = douyin_ops.build_report(rows, posts, duplicates, warnings)
        self.assertEqual(committed["generated_by"], "douyin-ops 1.0.0")
        self.assertEqual(committed["source"], "examples/sample_posts.json")
        self.assertEqual(committed["summary"], {
            "accepted": 12, "duplicates": 1, "rows_read": 13, "warnings_count": 10,
        })
        self.assertEqual(committed["posts"], posts)
        self.assertEqual(committed["report"], report)
        self.assertEqual(len(committed["posts"]), 12)


class DocsTest(unittest.TestCase):
    def test_version_flag(self):
        r = run_cli("--version")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "douyin-ops 1.0.0")

    def test_readme_skill_llms_state_commands_and_attribution(self):
        readme = README.read_text(encoding="utf-8")
        skill = SKILL.read_text(encoding="utf-8")
        llms = LLMS.read_text(encoding="utf-8")
        for needle in (
            "python3 douyin_ops.py normalize examples/sample_posts.json --out out",
            '"accepted": 12, "duplicates": 1',
            'rows_read": 13',
            'warnings_count": 10',
            "$1,126.67",
            "$13,461.04",
            "1.59 days",
            PACK_URL,
            "$59 one-time",
            REPO,
            "Mirror in the site repository: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/douyin-video-downloader-ops-pack",
            "curl -L --fail --retry 2",
        ):
            self.assertIn(needle, readme)
        self.assertIn("python3 douyin_ops.py monitor", readme)
        self.assertIn("python3 douyin_ops.py plan", readme)
        self.assertIn("python3 douyin_ops.py serve", readme)
        self.assertIn("Source: " + REPO, skill)
        self.assertIn(PACK_URL, skill)
        self.assertIn(REPO, skill)
        self.assertIn("Source: " + REPO, llms)
        self.assertIn(PACK_URL, llms)
        self.assertIn("MIT", llms)
        self.assertIn("openapi-3.1.json", llms)
        self.assertIn("postman_collection.json", llms)
        self.assertIn("12 accepted", llms)
        self.assertEqual(SKILL_MIRROR.read_text(encoding="utf-8"), skill)
        self.assertNotIn("benthepythondev00.github.io/oss/douyin-video-downloader-ops-pack", readme + skill + llms)
        ci = CI.read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s tests -v", ci)
        self.assertIn("examples/sample_posts.json", ci)

    def test_starter_ships_no_web_landing_assets(self):
        shipped = [p.relative_to(STARTER).as_posix() for p in STARTER.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
        forbidden = [p for p in shipped if re.search(r"\.(?:html?|css|scss|sass|less|jsx|tsx|vue|svelte|astro|woff2?)$", p, re.I)]
        self.assertEqual(forbidden, [])
        self.assertNotIn("attrib.js", shipped)
        self.assertNotIn("sample.js", shipped)
        self.assertIn("douyin_ops.py", shipped)
        self.assertIn("openapi-3.1.json", shipped)
        self.assertIn("postman_collection.json", shipped)
        self.assertIn("skills/douyin-video-downloader-ops-pack/SKILL.md", shipped)
        self.assertIn(".github/workflows/ci.yml", shipped)

    def test_no_em_or_en_dashes_in_any_starter_file(self):
        for path in (
            README, SKILL, SKILL_MIRROR, LLMS, CLI,
            STARTER / "examples" / "sample_posts.json",
            STARTER / "examples" / "pack_schema_sample.csv",
            STARTER / "examples" / "sample_run.json",
            STARTER / "apis.json",
            STARTER / "context7.json",
            STARTER / "openapi-3.1.json",
            STARTER / "postman_collection.json",
            CI,
        ):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, path.name)
            self.assertNotIn("\u2013", text, path.name)


if __name__ == "__main__":
    unittest.main()
