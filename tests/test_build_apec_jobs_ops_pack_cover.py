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
            "Repost",
            "Closed role",
            "New role",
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
            for raw in ("repost", "closed_role", "new_role"):
                self.assertNotRegex(html_text, rf'<span class="status [^"]*">{re.escape(raw)}</span>')
            for human in ("Repost", "Closed role", "New role"):
                self.assertRegex(html_text, rf'<span class="status [^"]*">{human}</span>')
            self.assertNotIn("PRIOR SNAPSHOT", text)
            self.assertNotIn("LATEST SNAPSHOT", text)

    def test_public_cover_urls_are_stable_github_pages_urls(self):
        self.assertEqual(C.HERO_PUBLIC_URL, "https://benthepythondev00.github.io/covers/apec-jobs-ops-pack.png")
        self.assertEqual(C.PREVIEW_PUBLIC_URL, "https://benthepythondev00.github.io/covers/apec-jobs-ops-pack-preview.png")
        cfg = json.loads(C.CONFIG_PATH.read_text(encoding="utf-8"))
        manifest = json.loads(C.MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(cfg["coverAssetUrls"], [C.HERO_PUBLIC_URL, C.PREVIEW_PUBLIC_URL])
        self.assertEqual([a["url"] for a in cfg["coverAssets"]], cfg["coverAssetUrls"])
        self.assertEqual(manifest["hero"]["publicUrl"], C.HERO_PUBLIC_URL)
        self.assertEqual(manifest["preview"]["publicUrl"], C.PREVIEW_PUBLIC_URL)
        for value in (C.HERO_PUBLIC_URL, C.PREVIEW_PUBLIC_URL):
            self.assertNotIn("raw.githubusercontent.com", value)
            self.assertIsNone(re.search(r"\b[0-9a-f]{40}\b", value))

    def test_design_review_evidence_cites_competitors_skills_and_viewports(self):
        doc = ROOT / "docs" / "packs" / "apec-jobs-ops-pack" / "design-review.md"
        self.assertTrue(doc.is_file(), "missing competitor-first design review evidence")
        text = doc.read_text(encoding="utf-8")
        skills = (
            "/home/paseo/.claude/skills/frontend-design/SKILL.md",
            "/home/paseo/.claude/skills/impeccable/SKILL.md",
            "/home/paseo/.claude/skills/design-taste-frontend/SKILL.md",
            "/home/paseo/.claude/skills/design-anti-slop/SKILL.md",
            "/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md",
            "/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md",
        )
        for skill in skills:
            self.assertIn(skill, text)
            self.assertTrue(Path(skill).is_file(), f"missing verified skill file {skill}")
        competitors = (
            "https://automatewithbishal.gumroad.com/l/tech-automation-agency-tools",
            "https://hoxy.gumroad.com/l/workflow-blueprints-library",
            "https://acquisitionai.gumroad.com/l/ypial",
            "https://n8n.io/workflows/22539-track-target-company-job-postings-with-apify-and-google-sheets/",
        )
        for url in competitors:
            self.assertIn(url, text)
        competitor_dir = ROOT / "docs" / "packs" / "apec-jobs-ops-pack" / "competitors"
        shots = list(competitor_dir.glob("*-1440.png")) + list(competitor_dir.glob("*-390.png"))
        self.assertGreaterEqual(len(shots), 8, "expected 1440 and 390 screenshots for 4+ competitors")
        for width in ("1440", "390"):
            self.assertIn(f"-{width}.png", text)
            self.assertIn("1440", text)
            self.assertIn("390", text)

    def test_verify_cli_passes(self):
        self.assertEqual(C.main(["--verify"]), 0)


if __name__ == "__main__":
    unittest.main()
