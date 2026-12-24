"""Unit tests for the V2 EU & US District Rental Yield Ops Pack cover and preview artwork."""

from __future__ import annotations

import html
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_eu_us_district_rental_yield_ops_pack_cover as C  # noqa: E402


def normalized(html_text: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_text)).strip())


class DistrictRentalYieldV2ArtworkTests(unittest.TestCase):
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
            "annual_rent",
            "gross_yield_pct",
            "Included",
            "Excluded",
            "invalid_or_zero_purchase_price",
            "incomparable_currency",
            "missing_or_unsupported_rent_interval",
            "monthly",
            "annual",
            "5%",
            "SYN-A",
            "SYN-B",
            "SYN-C",
            "SYN-D",
            "SYN-E",
            "District-01",
            "EUR",
            "USD",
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
                "eu-us-district_workflow.json",
                "eu-us-district_sample.csv",
                "eu-us-district_calc.csv",
                "60-day",
                "guarantee",
                "scheduled",
                "cron",
                "n8n comps sync",
                "notion deal hub",
                "synced table rows",
                "verified csv rows",
                "automation pipeline",
            ):
                self.assertNotIn(stale, lowered)

    def test_every_used_class_has_a_css_rule_and_note_is_styled(self):
        for label, html_text in (("hero", C.render_hero_html()), ("preview", C.render_preview_html())):
            used, _defined, missing = C.css_class_coverage(html_text)
            self.assertTrue(used, f"{label} artwork has no classes")
            self.assertEqual(missing, [], f"{label} artwork uses unstyled classes: {missing}")
            style = re.search(r"<style>(.*?)</style>", html_text, re.S).group(1)
            note_rule = re.search(r"\.note\s*\{([^}]*)\}", style)
            self.assertIsNotNone(note_rule, f"{label} artwork is missing a .note CSS rule")
            body = note_rule.group(1)
            size = re.search(r"font-size:\s*([0-9.]+)px", body)
            self.assertIsNotNone(size, f"{label} .note rule has no font-size")
            self.assertLessEqual(float(size.group(1)), 10.0, f"{label} .note text is too large")
            self.assertIn("color: var(--muted)", body, f"{label} .note text is not muted")

    def test_workflow_nodes_are_joined_with_arrows(self):
        for label, html_text in (("hero", C.render_hero_html()), ("preview", C.render_preview_html())):
            self.assertEqual(html_text.count('class="node"'), 3, f"{label} should have three node cards")
            self.assertEqual(html_text.count('class="arrow"'), 2, f"{label} should have two arrows")
            self.assertEqual(html_text.count('</div><div class="arrow"></div><div class="node">'), 2)

    def test_no_slop_chrome_or_raw_snake_case_status_pills(self):
        for label, html_text in (("hero", C.render_hero_html()), ("preview", C.render_preview_html())):
            text = normalized(html_text)
            self.assertNotIn("·", text, f"{label} uses middle-dot meta chrome")
            self.assertNotIn("linear-gradient", html_text, f"{label} uses graph-paper or gradient chrome")
            self.assertNotIn('class="crop', html_text, f"{label} uses corner crop marks")
            for raw in (
                "included",
                "invalid_or_zero_purchase_price",
                "incomparable_currency",
                "missing_or_unsupported_rent_interval",
            ):
                self.assertNotRegex(html_text, rf'<span class="status [^"]*">{re.escape(raw)}</span>')
            for human in ("Included", "Excluded"):
                self.assertRegex(html_text, rf'<span class="status [^"]*">{human}</span>')

    def test_public_cover_urls_are_stable_github_pages_urls(self):
        self.assertEqual(C.HERO_PUBLIC_URL, "https://benthepythondev00.github.io/covers/eu-us-district-rental-yield-ops-pack.png")
        self.assertEqual(
            C.PREVIEW_PUBLIC_URL,
            "https://benthepythondev00.github.io/covers/eu-us-district-rental-yield-ops-pack-preview.png",
        )
        cfg = json.loads(C.CONFIG_PATH.read_text(encoding="utf-8"))
        manifest = json.loads(C.MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(cfg["coverAssetUrls"], [C.HERO_PUBLIC_URL, C.PREVIEW_PUBLIC_URL])
        self.assertEqual([a["url"] for a in cfg["coverAssets"]], cfg["coverAssetUrls"])
        self.assertEqual(manifest["hero"]["publicUrl"], C.HERO_PUBLIC_URL)
        self.assertEqual(manifest["preview"]["publicUrl"], C.PREVIEW_PUBLIC_URL)
        for value in (C.HERO_PUBLIC_URL, C.PREVIEW_PUBLIC_URL):
            self.assertNotIn("raw.githubusercontent.com", value)
            self.assertIsNone(re.search(r"\b[0-9a-f]{40}\b", value))

    def test_verify_cli_passes(self):
        self.assertEqual(C.main(["--verify"]), 0)


if __name__ == "__main__":
    unittest.main()
