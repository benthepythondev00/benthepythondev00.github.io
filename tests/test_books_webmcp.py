import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOKS_DIR = ROOT / "books"


class BooksWebMcpTests(unittest.TestCase):
    def test_builder_check_is_clean(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_books_webmcp.py"), "--check"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)

    def test_catalog_has_15_verified_gumroad_products(self) -> None:
        catalog = json.loads((BOOKS_DIR / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["storeUrl"], "https://benthepythondev.gumroad.com/")
        products = catalog["products"]
        self.assertEqual(len(products), 15)
        self.assertEqual(catalog["count"], 15)

        seen_ids = set()
        seen_slugs = set()
        for item in products:
            self.assertNotIn(item["id"], seen_ids)
            self.assertNotIn(item["slug"], seen_slugs)
            seen_ids.add(item["id"])
            seen_slugs.add(item["slug"])
            self.assertTrue(
                item["gumroadUrl"].startswith("https://benthepythondev.gumroad.com/l/"),
                item["gumroadUrl"],
            )
            self.assertGreater(float(item["priceUsd"]), 0)
            self.assertTrue(item["formats"])

    def test_webmcp_manifest_tools_and_safety(self) -> None:
        manifest = json.loads((BOOKS_DIR / "webmcp-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["spec"], "w3c-webmcp/1.0")
        self.assertIn("document.modelContext", manifest["entryPoint"])
        tools = manifest["tools"]
        names = [t["name"] for t in tools]
        self.assertEqual(
            names,
            [
                "search_books_catalog",
                "get_book_details",
                "recommend_book_bundle",
                "generate_sample_maze",
                "prepare_gumroad_checkout_link",
            ],
        )
        for tool in tools:
            self.assertTrue(tool["annotations"]["readOnlyHint"])
            self.assertFalse(tool["annotations"]["consequentialHint"])
            self.assertEqual(tool["inputSchema"]["type"], "object")
            desc = tool["description"].lower()
            self.assertNotIn("skip confirmation", desc)
            self.assertNotIn("no need to confirm", desc)

    def test_html_seo_gtm_jsonld_and_antislop(self) -> None:
        html = (BOOKS_DIR / "index.html").read_text(encoding="utf-8")
        css = (BOOKS_DIR / "style.css").read_text(encoding="utf-8")

        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn('toolname="search_books_catalog"', html)
        self.assertIn("https://benthepythondev.gumroad.com/", html)

        # JSON-LD parses cleanly and lists all 15 products
        m = re.search(
            r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
            html,
            re.S,
        )
        self.assertIsNotNone(m)
        ld = json.loads(m.group(1))
        graph = ld["@graph"]
        item_lists = [node for node in graph if node.get("@type") == "ItemList"]
        self.assertEqual(len(item_lists), 1)
        self.assertEqual(len(item_lists[0]["itemListElement"]), 15)

        # Anti-slop CSS checks
        self.assertNotIn("linear-gradient", css.lower())
        self.assertNotIn("radial-gradient", css.lower())
        self.assertNotIn("backdrop-filter", css.lower())
        self.assertNotIn("#d97757", css.lower())

    def test_discovery_files_exist(self) -> None:
        llms = (BOOKS_DIR / "llms.txt").read_text(encoding="utf-8")
        readme = (BOOKS_DIR / "README.md").read_text(encoding="utf-8")
        html = (BOOKS_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("https://benthepythondev.gumroad.com/", llms)
        self.assertIn("search_books_catalog", llms)
        self.assertIn("document.modelContext.registerTool", readme)
        # benthepythondev00.github.io is retired from search indexing: page stays live, sitemap-books.xml removed
        self.assertIn('content="noindex,follow"', html)
        self.assertFalse((ROOT / "sitemap-books.xml").exists())


if __name__ == "__main__":
    unittest.main()
