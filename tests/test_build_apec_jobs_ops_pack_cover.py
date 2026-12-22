"""Unit tests for the V2 APEC Jobs Ops Pack cover and preview artwork."""

from __future__ import annotations

import html
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_apec_jobs_ops_pack_cover as C  # noqa: E402


def normalized(html_text: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_text)).strip())


class ApecV2ArtworkTests(unittest.TestCase):
    def test_hero_and_preview_pngs_exist_with_exact_dimensions(self):
        for path in (C.HERO_PATH, C.PREVIEW_PATH):
            self.assertTrue(path.is_file(), f"missing artwork at {path}")
            fp = C.compute_fingerprint(path)
            self.assertEqual((fp["width"], fp["height"]), (C.COVER_SIZE, C.COVER_SIZE))
            self.assertGreater(fp["bytes"], 20_000)

    def test_artwork_passes_dhash_uniqueness_and_hero_preview_differ(self):
        hero = C.compute_fingerprint(C.HERO_PATH)
        preview = C.compute_fingerprint(C.PREVIEW_PATH)
        entries = C.load_registry_entries(exclude={C.HERO_PATH, C.PREVIEW_PATH})
        for label, fp in (("hero", hero), ("preview", preview)):
            ok, min_dist, problems = C.check_uniqueness(fp, entries)
            self.assertTrue(ok, f"{label} uniqueness failed: {problems}")
            self.assertGreater(min_dist, C.DHASH_MIN_DISTANCE)
        self.assertGreater(C.dhash_distance(hero["dhash"], preview["dhash"]), C.DHASH_MIN_DISTANCE)

    def test_manifest_and_config_match_committed_artwork(self):
        manifest = json.loads(C.MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["productId"], C.PRODUCT_ID)
        self.assertEqual(manifest["slug"], C.SLUG)
        self.assertEqual(manifest["listingUrl"], C.LISTING_URL)
        for label, path in (("hero", C.HERO_PATH), ("preview", C.PREVIEW_PATH)):
            fp = C.compute_fingerprint(path)
            entry = manifest[label]
            self.assertEqual(entry["path"], str(path.relative_to(ROOT)))
            self.assertEqual(entry["sha256"], fp["sha256"])
            self.assertEqual(entry["dhash"], fp["dhash"])
            self.assertEqual((entry["width"], entry["height"]), (C.COVER_SIZE, C.COVER_SIZE))
        cfg = json.loads(C.CONFIG_PATH.read_text(encoding="utf-8"))
        self.assertEqual(cfg["coverAssetUrls"], [C.HERO_PUBLIC_URL, C.PREVIEW_PUBLIC_URL])
        roles = {asset["role"]: asset for asset in cfg["coverAssets"]}
        self.assertEqual(roles["hero"]["path"], str(C.HERO_PATH.relative_to(ROOT)))
        self.assertEqual(roles["preview"]["path"], str(C.PREVIEW_PATH.relative_to(ROOT)))
        self.assertEqual(roles["hero"]["sha256"], C.compute_fingerprint(C.HERO_PATH)["sha256"])
        self.assertEqual(roles["preview"]["sha256"], C.compute_fingerprint(C.PREVIEW_PATH)["sha256"])

    def test_artwork_copy_carries_only_v2_domain_facts(self):
        required = (
            C.PRODUCT_TITLE,
            "repost",
            "closed_role",
            "new_role",
            "unchanged job_id",
            "posted_date",
            "APEC-999",
            "APEC-998",
            "APEC-103",
            "FR-",
            "6 files",
            *C.V2_NODE_NAMES,
            *C.V2_CSV_COLUMNS,
            *C.V2_MANIFEST_FILES,
        )
        for label, html_text in (("hero", C.render_hero_html()), ("preview", C.render_preview_html())):
            text = normalized(html_text)
            lowered = text.lower()
            for needle in required:
                self.assertIn(needle, text, f"{label} artwork is missing {needle!r}")
            for forbidden in C.FORBIDDEN_ARTWORK_TEXT:
                self.assertNotIn(forbidden, lowered, f"{label} artwork contains stale claim {forbidden!r}")
            self.assertIsNone(re.search(r"\bapi\b", lowered), f"{label} artwork mentions API")
            self.assertIsNone(re.search(r">\s*0[1-4]\s*<", html_text), f"{label} has decorative 01-04 numbering")

    def test_no_v1_node_names_or_guarantee_leak_into_html(self):
        for html_text in (C.render_hero_html(), C.render_preview_html()):
            lowered = normalized(html_text).lower()
            for stale in (
                "flag material changes",
                "sample observations",
                "apec-jobs-ops_workflow.json",
                "60-day",
                "guarantee",
                "scheduled",
                "cron",
                "synced table rows",
                "verified csv rows",
            ):
                self.assertNotIn(stale, lowered)

    def test_verify_cli_passes(self):
        self.assertEqual(C.main(["--verify"]), 0)


if __name__ == "__main__":
    unittest.main()
