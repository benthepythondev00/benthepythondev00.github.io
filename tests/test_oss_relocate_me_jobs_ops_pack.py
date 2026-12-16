"""Truth checks for the free relocate-ops OSS starter, its docs page and site wiring."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "oss" / "relocate-me-jobs-ops-pack"
CLI = STARTER / "relocate_ops.py"
PAGE = STARTER / "index.html"
README = STARTER / "README.md"
SKILL = STARTER / "SKILL.md"
LLMS = STARTER / "llms.txt"
ATTRIB = STARTER / "attrib.js"
SAMPLE_JS = STARTER / "sample.js"
PACK_URL = "https://benthepythondev.gumroad.com/l/pnjpnt"
PAGE_URL = "https://benthepythondev00.github.io/oss/relocate-me-jobs-ops-pack/"


class OssStarterTest(unittest.TestCase):
    def test_starter_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(STARTER / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_page_metadata_schema_and_links(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertNotIn("aggregateRating", html)
        self.assertNotIn('"ratingValue"', html)
        self.assertNotIn('"@type": "Product"', html)
        self.assertIn(f'<link rel="canonical" href="{PAGE_URL}">', html)
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertIn(f'<meta property="og:image" content="{PAGE_URL}og.png">', html)
        self.assertIn('href="https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/relocate-me-jobs-ops-pack"', html)
        self.assertIn("https://benthepythondev.gumroad.com/l/pnjpnt?utm_source=github_oss&amp;utm_medium=docs_page&amp;utm_campaign=factory_bundles", html)
        self.assertIn("$79", html)
        self.assertEqual(html.count("<details>"), 5)
        self.assertEqual(html.count("<h1"), 1)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        nodes = {node["@type"]: node for node in data["@graph"]}
        self.assertEqual(set(nodes), {"WebPage", "SoftwareApplication", "HowTo", "FAQPage"})
        self.assertEqual(nodes["SoftwareApplication"]["offers"]["price"], "0")
        self.assertEqual(nodes["SoftwareApplication"]["license"], "https://opensource.org/license/mit")
        self.assertEqual(len(nodes["HowTo"]["step"]), 3)
        self.assertEqual(len(nodes["FAQPage"]["mainEntity"]), 5)
        for href in re.findall(r'href="([^"#:]+)"', html):
            if href.startswith("/"):
                continue
            self.assertTrue((STARTER / href).exists(), href)
        for name in ("og.png", "llms.txt", "SKILL.md", "LICENSE", "pyproject.toml"):
            self.assertTrue((STARTER / name).is_file(), name)
        for font in ("space-grotesk-var.woff2", "ibm-plex-sans-var.woff2", "jetbrains-mono-var.woff2"):
            self.assertGreater((STARTER / "fonts" / font).stat().st_size, 10000)

    def test_every_external_link_is_safe_for_the_crawler(self):
        html = PAGE.read_text(encoding="utf-8")
        for match in re.finditer(r'<a\b[^>]*href="https?://[^"]+"[^>]*>', html):
            tag = match.group(0)
            self.assertIn('target="_blank"', tag, tag)
            self.assertIn('rel="noopener"', tag, tag)
            self.assertIn("data-qa-skip", tag, tag)

    def test_page_has_self_hosted_type_dark_mode_and_interactive_preview(self):
        html = PAGE.read_text(encoding="utf-8")
        for needle in (
            '@font-face{font-family:"Space Grotesk"',
            '@font-face{font-family:"IBM Plex Sans"',
            '@font-face{font-family:"JetBrains Mono"',
            "fonts/space-grotesk-var.woff2",
            "fonts/ibm-plex-sans-var.woff2",
            "fonts/jetbrains-mono-var.woff2",
            "@media (prefers-color-scheme: dark)",
            'id="sample-list"',
            'id="sample-search"',
            'id="inspector-detail"',
            '<script src="sample.js" defer></script>',
            ".num{white-space:nowrap}",
            "overflow-wrap:anywhere",
        ):
            self.assertIn(needle, html)
        self.assertNotIn("system-ui", html)
        self.assertNotIn('class="tags"', html)
        self.assertNotIn("min-width:620px", html)
        self.assertNotIn("No analytics or tracking on this page", html)
        self.assertGreaterEqual(html.count("data-attrib"), 1)
        self.assertGreaterEqual(html.count("data-gumroad"), 3)

    def test_page_has_gtm_and_first_party_attribution(self):
        html = PAGE.read_text(encoding="utf-8")
        attrib = ATTRIB.read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn("googletagmanager.com/gtm.js", html)
        self.assertIn("googletagmanager.com/ns.html", html)
        self.assertIn('<script src="attrib.js" defer></script>', html)
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(f'"{key}"', attrib)
        for needle in (
            "localStorage",
            "document.cookie",
            "URLSearchParams",
            "decodeURIComponent",
            "pricing_view",
            "checkout_start",
            "session_id",
            "data-attrib",
            "data-gumroad",
            "dataLayer",
            "relocate-me-jobs-ops-pack",
            "price: 79",
        ):
            self.assertIn(needle, attrib)

    def test_sample_inspector_script_fetches_the_committed_review(self):
        script = SAMPLE_JS.read_text(encoding="utf-8")
        for needle in (
            "examples/sample_review.json",
            "sample-list",
            "sample-search",
            "inspector-detail",
            "aria-pressed",
            "changed_fields",
            "change_type",
        ):
            self.assertIn(needle, script)

    def test_readme_skill_llms_state_commands_and_attribution(self):
        readme = README.read_text(encoding="utf-8")
        skill = SKILL.read_text(encoding="utf-8")
        llms = LLMS.read_text(encoding="utf-8")
        for needle in (
            "python3 relocate_ops.py audit examples/sample_jobs.csv",
            "python3 relocate_ops.py review examples/sample_jobs.csv examples/sample_jobs_next.csv --out out",
            '{"added": 2, "changed": 2, "closed": 2, "out": "out", "rows_new": 19, "rows_old": 20, "unchanged": 15, "warnings_count": 10}',
            "python3 relocate_ops.py shortlist examples/sample_jobs.csv --country DE --visa-only --min-salary 70000 --currency EUR",
            "$975.00",
            "2.43 days",
            "$11,621.00",
            PACK_URL,
            "$79 one-time",
            "utm_source=github_oss",
            PAGE_URL,
        ):
            self.assertIn(needle, readme)
        self.assertTrue(skill.startswith("---\nname: relocate-me-jobs-ops\n"))
        for needle in ("## When to use", "## Input schema", "## Change review rules", PAGE_URL, PACK_URL, "$79 one-time", "utm_source=github_oss"):
            self.assertIn(needle, skill)
        for needle in (PAGE_URL, PACK_URL, "$79 one-time", "MIT", "utm_source=github_oss"):
            self.assertIn(needle, llms)

    def test_site_wiring_hub_readme_llms_and_routes(self):
        hub = (ROOT / "oss" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="relocate-me-jobs-ops-pack/"', hub)
        self.assertIn("relocate-ops", hub)
        self.assertIn(PACK_URL, hub)
        root_readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("oss/relocate-me-jobs-ops-pack/", root_readme)
        root_llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(PAGE_URL, root_llms)
        routes = json.loads((ROOT / "e2e" / "routes.json").read_text(encoding="utf-8"))
        self.assertIn("/oss/relocate-me-jobs-ops-pack/", routes)
        retire = (ROOT / "scripts" / "retire_stale_copies.py").read_text(encoding="utf-8")
        self.assertIn('"/oss/relocate-me-jobs-ops-pack/"', retire)

    def test_generated_python_artifacts_are_not_tracked(self):
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("__pycache__/", ignore)
        self.assertIn("build/", ignore)
        self.assertIn("*.egg-info/", ignore)
        tracked = subprocess.run(
            ["git", "ls-files", "oss/relocate-me-jobs-ops-pack"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
        self.assertFalse([p for p in tracked if "/build/" in p or ".egg-info/" in p or "__pycache__" in p])
        self.assertFalse((STARTER / "build").exists())
        self.assertFalse(list(STARTER.glob("*.egg-info")))

    def test_retired_host_guard_passes(self):
        result = subprocess.run(
            [sys.executable, "scripts/retire_stale_copies.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_no_em_or_en_dashes_in_starter_files(self):
        for path in (README, SKILL, LLMS, PAGE, ATTRIB, SAMPLE_JS, CLI):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, path.name)
            self.assertNotIn("\u2013", text, path.name)


if __name__ == "__main__":
    unittest.main()
