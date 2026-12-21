"""Tests for Arbeitsagentur Jobs Ops Pack multi-language localization (de, es, fr, pt-BR, ja, ko)
and OSS funnel specs (serve local JSON API, OpenAPI 3.1, Postman v2.1, APIs.json, Context7, SKILL.md).
"""
from __future__ import annotations

import json
import re
import sys
import threading
import unittest
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "oss" / "arbeitsagentur-jobs-ops-pack"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(STARTER))
import build_arbeitsagentur_jobs_i18n as B  # noqa: E402
import job_ops  # noqa: E402

EXPECTED_I18N_CODES = ("de", "es", "fr", "pt-BR", "ja", "ko")


class ArbeitsagenturI18nBuildTest(unittest.TestCase):
    def test_committed_files_match_builder_and_pass_validation(self):
        outputs, locales = B.build_all()
        self.assertEqual(B.validate_outputs(outputs, locales), [])
        for path, expected in outputs.items():
            self.assertTrue(path.is_file(), f"missing generated file: {path}")
            self.assertEqual(path.read_text(encoding="utf-8"), expected, f"stale file: {path}")

    def test_full_bidirectional_hreflang_mesh_and_canonicals(self):
        locales = json.loads(B.LOCALES_PATH.read_text(encoding="utf-8"))
        for code in B.LOCALE_ORDER:
            loc = locales[code]
            page_dir = STARTER if not loc["dir"] else STARTER / loc["dir"]
            html_text = (page_dir / "index.html").read_text(encoding="utf-8")
            canonical = B.locale_url(loc)
            self.assertIn(f'<html lang="{loc["hreflang"]}">', html_text)
            self.assertIn(f'<link rel="canonical" href="{canonical}">', html_text)
            for alt_code in B.LOCALE_ORDER:
                alt = locales[alt_code]
                self.assertIn(
                    f'<link rel="alternate" hreflang="{alt["hreflang"]}" href="{B.locale_url(alt)}">',
                    html_text,
                )
            self.assertIn(f'<link rel="alternate" hreflang="x-default" href="{B.BASE_URL}">', html_text)
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
            self.assertEqual(len(blocks), 1)
            graph = json.loads(blocks[0])["@graph"]
            for node in graph:
                self.assertEqual(node["inLanguage"], loc["hreflang"])

    def test_hreflang_sitemap_has_all_seven_urls_with_full_alternates(self):
        sm = ET.fromstring((STARTER / "sitemap-i18n.xml").read_text(encoding="utf-8"))
        ns = {
            "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
            "xhtml": "http://www.w3.org/1999/xhtml",
        }
        urls = sm.findall("sm:url", ns)
        self.assertEqual(len(urls), 7)
        for url_el in urls:
            links = url_el.findall("xhtml:link", ns)
            langs = {el.attrib["hreflang"] for el in links}
            self.assertEqual(langs, {"en", "de", "es", "fr", "pt-BR", "ja", "ko", "x-default"})

    def test_relative_links_and_localized_assets_resolve(self):
        locales = json.loads(B.LOCALES_PATH.read_text(encoding="utf-8"))
        for code in EXPECTED_I18N_CODES:
            loc = locales[code]
            page_dir = STARTER / loc["dir"]
            html_text = (page_dir / "index.html").read_text(encoding="utf-8")
            self.assertIn("GTM-PQG7BMFT", html_text)
            self.assertIn('src="../attrib.js"', html_text)
            self.assertIn('src="../sample.js"', html_text)
            self.assertIn('data-sample-url="../examples/sample_run.json"', html_text)
            self.assertIn("window.JOB_OPS_I18N=", html_text)
            self.assertIn("white-space:pre;overflow-x:auto", html_text)
            for href in re.findall(r'href="([^"#:]+)"', html_text):
                if href.startswith("/"):
                    continue
                self.assertTrue((page_dir / href).exists(), f"{code}: missing {href}")
            llms_text = (page_dir / "llms.txt").read_text(encoding="utf-8")
            self.assertIn(B.locale_url(loc), llms_text)
            self.assertIn(B.PACK_URL, llms_text)
            self.assertNotIn("\u2014", llms_text)
            self.assertNotIn("\u2013", llms_text)

    def test_store_listings_bundle_covers_all_six_locales(self):
        bundle = json.loads((STARTER / "i18n" / "store-listings.json").read_text(encoding="utf-8"))
        self.assertEqual(set(bundle.keys()), set(EXPECTED_I18N_CODES))
        for code in EXPECTED_I18N_CODES:
            entry = bundle[code]
            self.assertEqual(entry["price_usd"], 99)
            self.assertIn(B.PACK_URL, entry["checkout_url"])
            self.assertGreaterEqual(len(entry["whats_inside"]), 5)
            self.assertGreaterEqual(len(entry["tags"]), 10)
            self.assertTrue(entry["honest_limits"])
            md_path = B.STORE_DIR / f"{code}.md"
            self.assertTrue(md_path.is_file())
            md_text = md_path.read_text(encoding="utf-8")
            self.assertIn(entry["product_title"], md_text)
            self.assertNotIn("\u2014", md_text)
            self.assertNotIn("\u2013", md_text)


class ArbeitsagenturOssFunnelSpecsTest(unittest.TestCase):
    def test_openapi_postman_apis_context7_and_skill_mirror(self):
        spec = json.loads((STARTER / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(
            set(spec["paths"].keys()),
            {"/health", "/schema", "/summary", "/jobs", "/jobs/{job_id}"},
        )
        collection = json.loads((STARTER / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        self.assertIn(B.PACK_URL, collection["info"]["description"])

        apis = json.loads((STARTER / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        props = {p["type"]: p["url"] for p in apis["apis"][0]["properties"]}
        self.assertEqual(
            set(props.keys()),
            {"OpenAPI", "Documentation", "GitHub", "Postman", "AI Skill"},
        )

        c7 = json.loads((STARTER / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(c7["$schema"], "https://context7.com/schema/context7.json")
        self.assertGreaterEqual(len(c7["rules"]), 5)

        root_skill = (STARTER / "SKILL.md").read_text(encoding="utf-8")
        mirror_skill = (STARTER / "skills" / "arbeitsagentur-jobs-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(root_skill, mirror_skill)

    def test_local_json_api_server_endpoints(self):
        server = job_ops.make_server(str(STARTER / "examples" / "sample_jobs.csv"), host="127.0.0.1", port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as r:
                self.assertEqual(r.status, 200)
                self.assertEqual(json.loads(r.read().decode())["status"], "ok")
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/jobs?city=Berlin&remote=true", timeout=5) as r:
                data = json.loads(r.read().decode())
                self.assertEqual(data["total"], 19)
                self.assertEqual(data["count"], 4)
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/jobs?min_salary=bad", timeout=5)
            self.assertEqual(ctx.exception.code, 400)
            ctx.exception.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
