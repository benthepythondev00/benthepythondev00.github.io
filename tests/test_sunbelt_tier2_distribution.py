"""Unit tests for Sunbelt Tier-2 post-live distribution, dataset packaging, and outreach/listing copy."""
from __future__ import annotations

import csv
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_sunbelt_tier2_dataset as DS  # noqa: E402
import distribute_sunbelt_tier2 as DIST  # noqa: E402
import publish_sunbelt_tier2_dataset as PUB  # noqa: E402


class Tier2DatasetTests(unittest.TestCase):
    def test_generated_package_passes_all_red_lines(self):
        info = PUB.check_package(ROOT / "datasets" / "sunbelt-tier2-zips")
        self.assertEqual(info["rows"], 50)
        self.assertIn("sunbelt-tier2-zips-monthly.csv", info["files"])
        self.assertIn("README.md", info["files"])
        self.assertIn("dataset-metadata.json", info["files"])

        csv_path = ROOT / "datasets" / "sunbelt-tier2-zips" / DS.CSV_NAME
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 50)

        by_metro: dict[str, int] = {}
        clusters = 0
        for r in rows:
            by_metro[r["metro_slug"]] = by_metro.get(r["metro_slug"], 0) + 1
            self.assertGreaterEqual(int(r["exact_properties"]), 60)
            if "+" in r["zips"]:
                self.assertEqual(r["is_cluster"], "true")
                clusters += 1
            else:
                self.assertEqual(r["is_cluster"], "false")
            # 30-day rent cuts stay empty on Week 1
            self.assertEqual(r["rent_cuts_30d_count"], "")
            self.assertEqual(r["rent_cuts_30d_share_pct"], "")
            # Bedroom medians withheld below n=20
            for _, prefix in DS.BED_COLUMNS:
                if int(r[f"{prefix}_n"]) < 20:
                    self.assertEqual(r[f"{prefix}_headline_median"], "")
                    self.assertEqual(r[f"{prefix}_net_effective_median"], "")
            self.assertTrue(r["submarket_page_url"].startswith("https://benthepythondev00.github.io/rent-drops/"))

        self.assertEqual(
            by_metro,
            {"charlotte-nc": 10, "nashville-tn": 10, "orlando-fl": 10, "raleigh-nc": 10, "tampa-fl": 10},
        )
        self.assertEqual(clusters, 10)

        readme = (ROOT / "datasets" / "sunbelt-tier2-zips" / "README.md").read_text(encoding="utf-8")
        self.assertIn("publicly advertised asking rents and move-in specials", readme.lower())
        self.assertIn("https://benthepythondev00.github.io/rent-drops/", readme)
        self.assertIn("utm_source=huggingface", readme)
        self.assertIsNone(DS.PII_RE.search(readme))

        meta = json.loads((ROOT / "datasets" / "sunbelt-tier2-zips" / "dataset-metadata.json").read_text(encoding="utf-8"))
        self.assertLessEqual(len(meta["title"]), 50)
        self.assertLessEqual(len(meta["subtitle"]), 80)
        self.assertIn("https://benthepythondev00.github.io/rent-drops/", meta["description"])
        self.assertIn("utm_source=kaggle", meta["description"])
        self.assertIn("publicly advertised asking rents", meta["description"].lower())

    def test_builder_tolerates_fewer_kept_submarkets(self):
        snap = json.loads((ROOT / "data" / "rent-drops" / "zips" / "latest.json").read_text(encoding="utf-8"))
        kept = [dict(s) for s in snap["submarkets"][:45]]
        kept[0]["rent_cuts_30d"] = {"unlocked": True, "count": 7, "share_pct": 11.5}
        snap = {**snap, "snapshot_date": "2026-12-10", "iso_week": "2026-W50", "submarkets": kept}
        existing = DS.read_panel(ROOT / "datasets" / "sunbelt-tier2-zips" / DS.CSV_NAME)

        rows = DS.build_rows([snap], existing)
        self.assertEqual(len(rows), 45)
        self.assertEqual({r["submarket_slug"] for r in rows}, {s["slug"] for s in kept})
        unlocked = next(r for r in rows if r["rent_cuts_30d_count"] != "")
        self.assertEqual((str(unlocked["rent_cuts_30d_count"]), unlocked["rent_cuts_30d_share_pct"]), ("7", "11.50"))
        self.assertEqual(DS.stats(rows)["submarkets"], 45)

        with tempfile.TemporaryDirectory() as td:
            DS.write_dataset(rows, Path(td))
            readme = (Path(td) / "README.md").read_text(encoding="utf-8")
            self.assertIn("across **45 submarkets**", readme)
            self.assertIn("Browse all 45 Southeast Sunbelt submarkets", readme)
            meta = json.loads((Path(td) / "dataset-metadata.json").read_text(encoding="utf-8"))
            self.assertIn("in 45 Sunbelt submarkets", meta["subtitle"])
            self.assertIn("across 45 Southeast Sunbelt submarkets", meta["description"])
            self.assertEqual(PUB.check_package(Path(td))["rows"], 45)

        with self.assertRaises(DS.DatasetError):
            DS.build_rows([{**snap, "submarkets": []}], existing)
        extra = [dict(s, slug=f"extra-{s['slug']}") for s in kept[:6]]
        with self.assertRaises(DS.DatasetError):
            DS.build_rows([{**snap, "submarkets": kept + extra}], existing)

    def test_validate_rows_rejects_red_line_violations(self):
        csv_path = ROOT / "datasets" / "sunbelt-tier2-zips" / DS.CSV_NAME
        with csv_path.open(newline="", encoding="utf-8") as fh:
            base = list(csv.DictReader(fh))

        # 1. PII in a field
        bad_pii = [dict(r) for r in base]
        bad_pii[0]["submarket_name"] = "Leasing agent@example.com"
        with self.assertRaises(DS.DatasetError):
            DS.validate_rows(bad_pii)

        # 2. Unlabeled 2-ZIP cluster
        bad_cluster = [dict(r) for r in base]
        bad_cluster[0]["zips"] = "27609+27612"
        bad_cluster[0]["is_cluster"] = "false"
        with self.assertRaises(DS.DatasetError):
            DS.validate_rows(bad_cluster)

        # 3. Bedroom median with n < 20
        bad_med = [dict(r) for r in base]
        bad_med[0]["studio_n"] = "12"
        bad_med[0]["studio_headline_median"] = "1500.00"
        with self.assertRaises(DS.DatasetError):
            DS.validate_rows(bad_med)

        # 4. Exact properties below 60
        bad_floor = [dict(r) for r in base]
        bad_floor[0]["exact_properties"] = "58"
        with self.assertRaises(DS.DatasetError):
            DS.validate_rows(bad_floor)

    def test_copy_for_upload_replaces_owner_placeholder(self):
        tmp = PUB.copy_for_upload("ben-owner", ROOT / "datasets" / "sunbelt-tier2-zips")
        try:
            text = (tmp / "README.md").read_text(encoding="utf-8")
            self.assertNotIn("<owner>", text)
            self.assertIn("hf://datasets/ben-owner/southeast-sunbelt-zip-apartment-concessions/", text)
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


class Tier2DistributionGateTests(unittest.TestCase):
    def test_robots_txt_allows_all_required_crawlers_and_llms_clean(self):
        robots = DIST.check_robots_crawlers((ROOT / "robots.txt").read_text(encoding="utf-8"))
        self.assertTrue(robots["all_bots_allowed"])
        for bot in DIST.REQUIRED_BOTS:
            self.assertTrue(robots["bots"][bot]["allowed"], bot)
            self.assertTrue(robots["bots"][bot]["explicit_block"], bot)

        snap = json.loads((ROOT / "data" / "rent-drops" / "zips" / "latest.json").read_text(encoding="utf-8"))
        llms = DIST.check_no_llms_txt_batch2(ROOT / "llms.txt", snap["submarkets"])
        self.assertTrue(llms["ok"])
        self.assertEqual(llms["matches"], [])

    def test_robots_detects_disallowed_ai_bot(self):
        blocked = "User-agent: PerplexityBot\nDisallow: /rent-drops/\n\nUser-agent: *\nAllow: /\n"
        res = DIST.check_robots_crawlers(blocked)
        self.assertFalse(res["all_bots_allowed"])
        self.assertFalse(res["bots"]["PerplexityBot"]["allowed"])

    def test_distribution_refuses_while_batch1_gate_closed(self):
        called = {"gsc": 0, "bing": 0, "indexnow": 0}

        def fail_if_called(*args, **kwargs):
            called["gsc"] += 1
            return {"submitted": True}

        code_dry, report_dry = DIST.run_distribution(apply=False, env_enabled=False)
        self.assertEqual(code_dry, 0)
        self.assertFalse(report_dry["gate"]["gate_passed"])
        self.assertTrue(report_dry["refused_by_gate"])
        self.assertFalse(report_dry["submitted"])

        code_apply, report_apply = DIST.run_distribution(
            apply=True,
            env_enabled=True,  # even with env opt-in, config + Batch 1 gate must block
            gsc_submitter=fail_if_called,
            bing_submitter=fail_if_called,
            indexnow_submitter=fail_if_called,
        )
        self.assertEqual(code_apply, 2)
        self.assertTrue(report_apply["refused_by_gate"])
        self.assertFalse(report_apply["submitted"])
        self.assertEqual(called["gsc"], 0)

    def test_distribution_submits_only_when_batch1_gate_and_audits_pass(self):
        zip_snap = json.loads((ROOT / "data" / "rent-drops" / "zips" / "latest.json").read_text(encoding="utf-8"))
        expected_urls = DIST.expected_batch2_urls(zip_snap)
        self.assertEqual(len(expected_urls), 50)

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            cfg = json.loads((ROOT / "config" / "sunbelt_zips.json").read_text(encoding="utf-8"))
            cfg["batches"]["1"]["indexable"] = True
            cfg["batches"]["1"]["live_date"] = "2026-12-01"
            cfg["batches"]["1"]["gsc_total_pages"] = 50
            cfg["batches"]["1"]["gsc_indexed_count"] = 28
            cfg["batches"]["2"]["indexable"] = True
            cfg_path = tdp / "sunbelt_zips.json"
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")

            robots_path = tdp / "robots.txt"
            robots_path.write_text(
                (ROOT / "robots.txt").read_text(encoding="utf-8").strip()
                + f"\nSitemap: {DIST.SITEMAP_URL}\n",
                encoding="utf-8",
            )

            sm_lines = ['<?xml version="1.0" encoding="UTF-8"?>',
                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
            for u in expected_urls:
                sm_lines.append(f"  <url><loc>{u}</loc><lastmod>2026-12-20</lastmod></url>")
            sm_lines.append("</urlset>\n")
            (tdp / DIST.SITEMAP_NAME).write_text("\n".join(sm_lines), encoding="utf-8")

            calls = []

            def fake_live_check(url, key=None):
                return {"url": url, "audit_passed": True, "failing_checks": [], "indexnow_key": {"served": True}}

            def fake_gsc(sm_url):
                calls.append(("gsc", sm_url))
                return {"submitted": True, "put_status": 204}

            def fake_bing(sm_url):
                calls.append(("bing", sm_url))
                return {"submitted": True, "status": 200}

            def fake_idx(urls):
                calls.append(("indexnow", len(urls)))
                return {"submitted": True, "status": 200, "url_count": len(urls)}

            code, report = DIST.run_distribution(
                apply=True,
                config_path=cfg_path,
                zip_snap_path=ROOT / "data" / "rent-drops" / "zips" / "latest.json",
                robots_path=robots_path,
                llms_path=ROOT / "llms.txt",
                sitemap_dir=tdp,
                today="2026-12-20",
                env_enabled=True,
                live_checker=fake_live_check,
                gsc_submitter=fake_gsc,
                bing_submitter=fake_bing,
                indexnow_submitter=fake_idx,
            )
            self.assertEqual(code, 0)
            self.assertTrue(report["gate"]["gate_passed"])
            self.assertTrue(report["submitted"])
            self.assertEqual(report["live_audit"]["checked"], 5)
            self.assertEqual(
                calls,
                [("gsc", DIST.SITEMAP_URL), ("bing", DIST.SITEMAP_URL), ("indexnow", 50)],
            )


class ListingCopyAndOutreachDraftsTests(unittest.TestCase):
    def test_alternativeto_copy_obeys_directory_rules(self):
        text = (ROOT / "docs" / "rent-drops" / "tier2-sunbelt-alternativeto.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```\n(.*?)\n```", text, re.S)
        self.assertGreaterEqual(len(blocks), 2)
        for blk in blocks:
            self.assertNotIn("http://", blk)
            self.assertNotIn("https://", blk)
            self.assertIsNone(DS.PII_RE.search(blk))
        self.assertIn("publicly advertised asking rents and move-in specials", text.lower())
        self.assertIn("https://benthepythondev00.github.io/rent-drops/", text)

    def test_outreach_drafts_follow_style_and_disclosures(self):
        text = (ROOT / "docs" / "rent-drops" / "tier2-sunbelt-outreach-drafts.md").read_text(encoding="utf-8")
        self.assertNotIn("\u2014", text, "no em dashes in outreach drafts")
        self.assertIn("https://benthepythondev00.github.io/rent-drops/", text)
        self.assertIn("publicly advertised", text.lower())
        blocks = re.findall(r"```\n(.*?)\n```", text, re.S)
        self.assertGreaterEqual(len(blocks), 4)


if __name__ == "__main__":
    unittest.main()
