import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDON_DIR = ROOT / "products" / "douyin-video-downloader-ops-pack" / "sheets-addon"
PUBLIC_DIR = ROOT / "sheets-addons" / "douyin-video-downloader-ops-pack"


class TestDouyinSheetsAddon(unittest.TestCase):
    def test_build_script_verify_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_douyin_sheets_addon.py"), "--verify"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(data["dataset_counts"]["total"], 400)
        self.assertEqual(data["assets"]["icon-32.png"], "32x32")
        self.assertEqual(data["assets"]["icon-128.png"], "128x128")
        self.assertEqual(data["assets"]["banner-220x140.png"], "220x140")
        self.assertEqual(data["assets"]["screenshot-1280x800.png"], "1280x800")

    def test_node_apps_script_suite_passes(self) -> None:
        proc = subprocess.run(
            ["node", str(ROOT / "tests" / "test_douyin_sheets_addon.mjs")],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("ALL_DOUYIN_SHEETS_ADDON_JS_TESTS_PASSED", proc.stdout)

    def test_public_page_seo_gtm_and_offer_link(self) -> None:
        html = (PUBLIC_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn("https://benthepythondev.gumroad.com/l/uandnc", html)
        self.assertIn("./douyin-sheets-addon.zip", html)
        self.assertIn("./privacy.html", html)
        self.assertIn("./terms.html", html)
        self.assertIn("./support.html", html)
        self.assertIn("no video downloader, bypass, or scraper", html.lower())

        ld_match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(ld_match, "Missing JSON-LD script block")
        ld = json.loads(ld_match.group(1))
        self.assertEqual(ld["@context"], "https://schema.org")
        types = {node["@type"] for node in ld["@graph"]}
        self.assertTrue({"Organization", "Person", "BreadcrumbList", "SoftwareApplication", "WebPage"}.issubset(types))
        self.assertNotIn("HowTo", types)
        self.assertNotIn("FAQPage", types)

    def test_legal_pages_and_listing_metadata(self) -> None:
        for name in ("privacy.html", "terms.html", "support.html", "llms.txt"):
            self.assertTrue((PUBLIC_DIR / name).exists(), f"Missing {name}")
        privacy = (PUBLIC_DIR / "privacy.html").read_text(encoding="utf-8")
        self.assertIn("spreadsheets.currentonly", privacy)
        self.assertIn("Google API Services User Data Policy", privacy)

        listing = json.loads((ADDON_DIR / "listing.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["productId"], "prd_c8607ed9c1ed4aa8")
        self.assertEqual(listing["pricing"], "FREE")
        self.assertEqual(len(listing["oauthScopes"]), 2)


if __name__ == "__main__":
    unittest.main()
