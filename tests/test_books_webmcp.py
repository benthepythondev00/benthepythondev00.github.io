import json
import re
import subprocess
import sys
import unittest
from itertools import combinations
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
            self.assertTrue(
                item["markdownUrl"].startswith("https://benthepythondev00.github.io/books/"),
                item["markdownUrl"],
            )
            twin = BOOKS_DIR / item["markdownUrl"].rsplit("/", 1)[-1]
            self.assertTrue(twin.is_file(), f"missing Markdown twin {twin}")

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
        self.assertIn('rel="alternate" type="text/markdown"', html)
        self.assertIn("https://benthepythondev00.github.io/books/index.md", html)

    def test_markdown_twins_cover_every_product_with_attribution(self) -> None:
        catalog = json.loads((BOOKS_DIR / "catalog.json").read_text(encoding="utf-8"))
        llms = (BOOKS_DIR / "llms.txt").read_text(encoding="utf-8")
        index_md = (BOOKS_DIR / "index.md").read_text(encoding="utf-8")
        self.assertIn("https://benthepythondev00.github.io/books/index.md", llms)
        for item in catalog["products"]:
            twin_name = item["markdownUrl"].rsplit("/", 1)[-1]
            twin = (BOOKS_DIR / twin_name).read_text(encoding="utf-8")
            self.assertIn(item["title"], twin)
            self.assertIn(f"${item['priceUsd']:.2f}", twin)
            self.assertIn(
                item["gumroadUrl"] + "?utm_source=llms_txt",
                twin,
                f"{twin_name} lacks attributed checkout link",
            )
            self.assertIn("How to set it up and use it", twin)
            self.assertIn("## FAQ", twin)
            self.assertIn(f"https://benthepythondev00.github.io/books/{twin_name}", llms)
            self.assertIn(item["title"], index_md)
        # The six maze volumes share one series twin, not six near-duplicate files.
        maze_twins = {
            item["markdownUrl"].rsplit("/", 1)[-1]
            for item in catalog["products"]
            if item["id"].startswith("big-mazes-kids-4-8-vol-")
        }
        self.assertEqual(maze_twins, {"big-mazes-kids-4-8.md"})
        self.assertFalse((BOOKS_DIR / "big-mazes-kids-4-8-vol-2.md").exists())

    def test_markdown_twins_are_not_near_duplicates(self) -> None:
        twins = [p for p in BOOKS_DIR.glob("*.md") if p.name != "README.md"]
        self.assertGreaterEqual(len(twins), 11)
        words = {
            p.name: set(re.findall(r"[a-z0-9]+", p.read_text(encoding="utf-8").lower()))
            for p in twins
        }
        for (a, wa), (b, wb) in combinations(words.items(), 2):
            similarity = len(wa & wb) / len(wa | wb)
            self.assertLess(similarity, 0.8, f"{a} and {b} are too similar ({similarity:.2f})")

    def test_markdown_relative_links_resolve(self) -> None:
        twins = [p for p in BOOKS_DIR.glob("*.md") if p.name != "README.md"]
        for path in twins:
            text = path.read_text(encoding="utf-8")
            for target in re.findall(r"\((\./[^)]+)\)", text):
                self.assertTrue((BOOKS_DIR / target[2:]).exists(), f"{path.name} -> {target}")


if __name__ == "__main__":
    unittest.main()
