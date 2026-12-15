"""Tests for the Factory Bundles NLWeb + Schema.org MCP endpoints."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NLWEB = ROOT / "nlweb"
SITE = NLWEB / "site"
FUNCTIONS = NLWEB / "functions"
ORIGIN = "https://factory-bundles-nlweb.netlify.app"


class NLWebEndpointTests(unittest.TestCase):
    def test_builder_check_is_clean(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_nlweb_endpoints.py"), "--check"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)

    def test_node_suite_passes(self) -> None:
        proc = subprocess.run(
            ["node", "--test", str(NLWEB / "tests" / "core.test.mjs")],
            capture_output=True, text=True, check=False, cwd=ROOT,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_deploy_dry_run_is_clean(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "deploy_nlweb_netlify.py"), "--dry-run"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertIn("Target site: factory-bundles-nlweb", proc.stdout)
        self.assertIn("Function ask", proc.stdout)
        self.assertIn("Function mcp", proc.stdout)

    def test_catalog_has_13_verified_packs_and_attributed_checkout(self) -> None:
        catalog = json.loads((NLWEB / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["count"], 13)
        self.assertEqual(len(catalog["packs"]), 13)
        self.assertEqual(catalog["origin"], ORIGIN)
        self.assertEqual(catalog["storeUrl"], "https://benthepythondev.gumroad.com/")
        slugs = set()
        for pack in catalog["packs"]:
            self.assertNotIn(pack["slug"], slugs)
            slugs.add(pack["slug"])
            self.assertTrue(pack["gumroad_url"].startswith("https://benthepythondev.gumroad.com/l/"))
            self.assertIn("utm_source=nlweb", pack["checkout_url"])
            self.assertIn("utm_medium=agent_discovery", pack["checkout_url"])
            self.assertIn("utm_campaign=factory_bundles", pack["checkout_url"])
            self.assertTrue(pack["buyer_guide_url"].startswith("https://listingrail.com/packs/"))
            self.assertNotIn("benthepythondev00.github.io", json.dumps(pack))
            self.assertGreater(pack["price_usd"], 0)

    def test_landing_page_seo_aeo_gtm_jsonld_and_no_github_pages_host(self) -> None:
        html = (SITE / "index.html").read_text(encoding="utf-8")
        css = (SITE / "style.css").read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn(f'<link rel="canonical" href="{ORIGIN}/">', html)
        self.assertIn('property="og:title"', html)
        self.assertIn('name="description"', html)
        self.assertIn("benthepythondev.gumroad.com", html)
        self.assertNotIn("benthepythondev00.github.io", html)
        self.assertIn("gclid", (SITE / "app.js").read_text(encoding="utf-8"))
        self.assertIn("data-checkout", html)
        self.assertIn("POST /ask", html)
        self.assertIn("POST /mcp", html)
        # The landing page must not use a bare Product schema.
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertTrue(blocks)
        graph = json.loads(blocks[0])["@graph"]
        types = {node.get("@type") for node in graph}
        self.assertIn("WebAPI", types)
        self.assertIn("FAQPage", types)
        self.assertIn("ItemList", types)
        self.assertNotIn("Product", types)
        self.assertIn("prefers-reduced-motion", css)

    def test_llms_agents_robots_sitemap_and_server_card(self) -> None:
        llms = (SITE / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(f"POST {ORIGIN}/ask", llms)
        self.assertIn(f"POST {ORIGIN}/mcp", llms)
        self.assertIn("curl -s", llms)
        self.assertIn("benthepythondev.gumroad.com", llms)
        for pack in json.loads((NLWEB / "catalog.json").read_text(encoding="utf-8"))["packs"]:
            self.assertIn(pack["name"], llms)

        agents = (SITE / "agents.md").read_text(encoding="utf-8")
        self.assertIn("claude mcp add --transport http factory-bundles", agents)
        self.assertIn("search_packs", agents)

        robots = (SITE / "robots.txt").read_text(encoding="utf-8")
        for bot in ("OAI-SearchBot", "Claude-SearchBot", "PerplexityBot", "Googlebot"):
            self.assertIn(bot, robots)
        self.assertIn(f"Sitemap: {ORIGIN}/sitemap.xml", robots)

        sitemap = (SITE / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn(f"<loc>{ORIGIN}/</loc>", sitemap)

        card = json.loads((SITE / ".well-known" / "mcp" / "server-card.json").read_text(encoding="utf-8"))
        self.assertEqual(card["transport"]["endpoint"], f"{ORIGIN}/mcp")
        self.assertFalse(card["authentication"]["required"])
        self.assertEqual([t["name"] for t in card["tools"]], ["search_packs", "get_pack", "list_packs", "recommend_pack"])

        redirects = (SITE / "_redirects").read_text(encoding="utf-8")
        self.assertIn("/ask  /.netlify/functions/ask  200", redirects)
        self.assertIn("/mcp  /.netlify/functions/mcp  200", redirects)

    def test_no_em_dashes_in_hand_written_copy(self) -> None:
        for rel in ("site/index.html", "site/llms.txt", "site/agents.md", "README.md"):
            text = (NLWEB / rel).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"em dash in {rel}")
            self.assertNotIn("\u2013", text, f"en dash in {rel}")


if __name__ == "__main__":
    unittest.main()
