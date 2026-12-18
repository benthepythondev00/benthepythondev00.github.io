import importlib.util
import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch

source = Path(__file__).resolve().parents[1] / "tools/apec-jobs-ops-pack/build.py"
spec = importlib.util.spec_from_file_location("apec_capacity", source)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class CapacityPage(unittest.TestCase):
    def setUp(self):
        self.payload = builder.build()
        self.html = self.payload["custom_html"]
        self.clean = dict(storefront_robots="", removed=0, missing=[], preview_sha256="reviewed")

    def test_artifact(self):
        self.assertEqual(self.html.count('href="' + builder.OFFER + '"'), 2)
        self.assertNotIn("github.io", self.html)
        self.assertIn("GTM-PQG7BMFT", self.html)
        self.assertIn("/api/public/capture/widget.js", self.html)
        self.assertIn("data:font/woff2", self.html)
        schema = json.loads(re.search(r'application/ld\+json">(.+?)</script>', self.html)[1])
        self.assertEqual(schema["url"], builder.URL)
        self.assertEqual(schema["offers"]["price"], "0")

    @patch.object(builder, "api")
    def test_block_before_writing(self, api):
        for bad in [dict(storefront_robots="NOINDEX"), dict(removed=1),
                    dict(missing=["GTM-PQG7BMFT"]), dict(preview_sha256="changed")]:
            with self.assertRaisesRegex(ValueError, "Release held"):
                builder.create_page(self.payload, self.html, {**self.clean, **bad}, "reviewed")
        api.assert_not_called()

    @patch.object(builder, "api")
    def test_no_overwrite(self, api):
        product = dict(name="APEC Jobs Ops Pack", published=True, short_url=builder.OFFER,
                       currency="usd", price=7900)
        api.side_effect = [{"product": product}, {"profile_url": builder.STORE},
                           {"pages": [{"slug": builder.SLUG, "title": "Already here"}]}]
        with self.assertRaisesRegex(ValueError, "Existing page"):
            builder.dry_run(self.payload)
        self.assertEqual(api.call_count, 3)

    @patch.object(builder, "api")
    def test_create_and_verify_readback(self, api):
        created = {"page": {**self.payload, "url": builder.URL}}
        api.side_effect = [created, created, created, {"page": {**self.payload, "seo_title": "different"}}]
        self.assertEqual(builder.create_page(self.payload, self.html, self.clean, "reviewed"), builder.URL)
        self.assertEqual(api.call_args_list[0].args, ("pages", self.payload))
        self.assertEqual(api.call_args_list[1].args, ("pages/" + builder.SLUG + "?source_only=true",))
        with self.assertRaisesRegex(ValueError, "readback differs"):
            builder.create_page(self.payload, self.html, self.clean, "reviewed")
