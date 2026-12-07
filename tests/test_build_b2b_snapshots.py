import json
import re
import unittest
from pathlib import Path

from scripts import build_b2b_snapshots as B

ROOT = Path(__file__).resolve().parent.parent


class InterleaveTest(unittest.TestCase):
    def test_round_robin_spans_groups_before_repeating(self):
        rows = [
            {"store": "a", "n": 1}, {"store": "a", "n": 2}, {"store": "a", "n": 3},
            {"store": "b", "n": 4}, {"store": "b", "n": 5},
            {"store": "c", "n": 6},
        ]
        out = B.interleave(rows, "store")
        self.assertEqual([r["n"] for r in out], [1, 4, 6, 2, 5, 3])

    def test_keeps_every_row(self):
        rows = [{"k": str(i % 3), "n": i} for i in range(30)]
        self.assertEqual(len(B.interleave(rows, "k")), 30)

    def test_missing_group_key_becomes_one_group(self):
        rows = [{"n": 1}, {"n": 2}]
        self.assertEqual([r["n"] for r in B.interleave(rows, "store")], [1, 2])


class FillTest(unittest.TestCase):
    def test_numbers_come_from_the_facts(self):
        self.assertEqual(B.fill("{rows} prices from {stores} stores", {"rows": "1,191", "stores": 15}),
                         "1,191 prices from 15 stores")

    def test_unknown_placeholders_are_left_alone(self):
        self.assertEqual(B.fill("Plain {not a placeholder", {}), "Plain {not a placeholder")

    def test_thousands_separator_form(self):
        self.assertEqual(B.fill("{rows:} prices", {"rows": 1191}), "1,191 prices")


class PackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specs = {spec["slug"]: spec for spec in B.dataset_specs()}

    def test_three_datasets_with_unique_slugs_and_repos(self):
        self.assertEqual(len(self.specs), 3)
        self.assertEqual(len({s["hf_repo"] for s in self.specs.values()}), 3)
        self.assertEqual(len({s["slug"] for s in self.specs.values()}), 3)

    def test_kaggle_limits(self):
        for slug, spec in self.specs.items():
            self.assertLessEqual(len(spec["kaggle_title"]), 50, slug)
            self.assertLessEqual(len(spec["kaggle_subtitle"]), 80, slug)

    def test_every_declared_column_is_in_the_csv(self):
        for slug, spec in self.specs.items():
            path = ROOT / "datasets" / slug / f"{slug}.csv"
            header = path.read_text(encoding="utf-8").splitlines()[0].split(",")
            self.assertEqual(header, [name for name, _, _ in spec["columns"]], slug)

    def test_csv_has_the_rows_the_page_claims(self):
        for slug in self.specs:
            csv_path = ROOT / "datasets" / slug / f"{slug}.csv"
            page = (ROOT / "snapshots" / slug / "index.html").read_text(encoding="utf-8")
            rows = len(csv_path.read_text(encoding="utf-8").splitlines()) - 1
            self.assertGreater(rows, 200, slug)
            self.assertIn(f"{rows:,} rows", page, slug)
            self.assertIn(f"/datasets/{slug}/{slug}.csv", page, slug)

    def test_kaggle_metadata_is_valid(self):
        for slug, spec in self.specs.items():
            meta = json.loads((ROOT / "datasets" / slug / "dataset-metadata.json").read_text())
            self.assertEqual(meta["id"], f"benthepythondev00/{slug}")
            self.assertEqual([licence["name"] for licence in meta["licenses"]], ["CC-BY-4.0"])
            self.assertGreater(len(meta["description"]), 200)
            self.assertIn(f"/snapshots/{slug}/", meta["description"])
            self.assertIn("listingrail.com/pricing", meta["description"])

    def test_hf_card_declares_licence_and_config(self):
        for slug in self.specs:
            card = (ROOT / "datasets" / slug / "README.md").read_text()
            self.assertTrue(card.startswith("---\n"), slug)
            front = card.split("---\n", 2)[1]
            self.assertIn("license: cc-by-4.0", front, slug)
            self.assertIn(f"path: {slug}.csv", front, slug)

    def test_no_page_points_at_a_listing_that_does_not_exist(self):
        published = ROOT / "data" / "snapshots" / "published.json"
        live = json.loads(published.read_text()) if published.exists() else {}
        for slug in self.specs:
            page = (ROOT / "snapshots" / slug / "index.html").read_text()
            for platform in ("hf", "kaggle"):
                url = (live.get(slug) or {}).get(platform)
                if url:
                    self.assertIn(url, page)
                else:
                    self.assertNotIn("huggingface.co/datasets", page, slug)
                    self.assertNotIn("kaggle.com/datasets", page, slug)


class PageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {
            slug: (ROOT / "snapshots" / slug / "index.html").read_text(encoding="utf-8")
            for slug in ("tech-job-postings", "dtc-product-prices", "saas-app-reviews")
        }
        cls.hub = (ROOT / "snapshots" / "index.html").read_text(encoding="utf-8")

    def test_indexable_and_self_canonical(self):
        for slug, page in self.pages.items():
            self.assertIn('<meta name="robots" content="index,follow" />', page, slug)
            self.assertIn(f'<link rel="canonical" href="https://benthepythondev00.github.io/snapshots/{slug}/"', page)

    def test_schema_blocks_parse_and_carry_the_right_types(self):
        for slug, page in self.pages.items():
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
            types = set()
            for block in blocks:
                node = json.loads(block)
                types.add(node.get("@type"))
                self.assertIn("@context", node)
            self.assertEqual(types, {"Dataset", "FAQPage", "BreadcrumbList"}, slug)

    def test_dataset_markup_points_at_the_real_csv(self):
        for slug, page in self.pages.items():
            blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]
            dataset = next(node for node in blocks if node["@type"] == "Dataset")
            self.assertEqual(dataset["license"], B.LICENSE_URL)
            self.assertTrue(dataset["isAccessibleForFree"])
            content_url = dataset["distribution"]["contentUrl"]
            self.assertTrue(content_url.endswith(f"/datasets/{slug}/{slug}.csv"))
            local = ROOT / content_url.split("benthepythondev00.github.io/")[1]
            self.assertTrue(local.exists(), content_url)
            self.assertEqual(dataset["distribution"]["encodingFormat"], "text/csv")

    def test_tracking_and_attribution_are_wired(self):
        for slug, page in self.pages.items():
            self.assertIn("GTM-PQG7BMFT", page, slug)
            for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
                self.assertIn(key, page, slug)
            self.assertIn("localStorage.setItem('snapshot_attrib'", page, slug)

    def test_each_page_has_one_h1_and_a_heading_per_section(self):
        for slug, page in self.pages.items():
            self.assertEqual(page.count("<h1>"), 1, slug)
            sections = re.findall(r"<section[^>]*>(.*?)</section>", page, re.S)
            self.assertGreaterEqual(len(sections), 5, slug)
            for section in sections:
                self.assertIn("<h2", section, slug)

    def test_the_preview_shows_real_rows_without_a_login(self):
        for slug, page in self.pages.items():
            self.assertIn("data-preview", page, slug)
            body = page.split("data-preview", 1)[1]
            self.assertGreaterEqual(body.count("<tr>"), 20, slug)

    def test_hub_links_every_page_and_the_missing_real_estate_package(self):
        for slug in self.pages:
            self.assertIn(f'href="/snapshots/{slug}/"', self.hub, slug)
        self.assertIn('href="/rent-drops/"', self.hub)
        self.assertIn("rent-drops-monthly.csv", self.hub)
        self.assertIn('<meta name="robots" content="index,follow" />', self.hub)

    def test_hub_is_linked_from_the_site_root_and_the_sitemap(self):
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="./snapshots/"', home)
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        for slug in ("", "tech-job-postings/", "dtc-product-prices/", "saas-app-reviews/"):
            self.assertIn(f"<loc>{B.HUB}{slug}</loc>", sitemap)

    def test_llms_txt_lists_the_samples(self):
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("## Free B2B data samples", llms)
        for slug in self.pages:
            self.assertIn(f"{B.HUB}{slug}/", llms)

    def test_no_em_dashes_or_en_dashes_in_the_copy(self):
        for slug, page in self.pages.items():
            visible = re.sub(r"<script.*?</script>", " ", page, flags=re.S)
            self.assertNotIn("\u2014", visible, slug)
            self.assertNotIn("\u2013", visible, slug)


if __name__ == "__main__":
    unittest.main()
