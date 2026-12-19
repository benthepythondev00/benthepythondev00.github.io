"""Unit tests for the agent-skills catalog (offline: fixtures plus the committed files).

The build itself reads the live Apify API; these tests cover the parts that decide what a
generated SKILL.md says (price, inputs, output fields, description) and check that the
committed catalog, discovery index and hub page agree with each other.
"""
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_agent_skills as B  # noqa: E402

CATALOG = json.loads((ROOT / "skills" / "index.json").read_text(encoding="utf-8"))
NAMES = [s["name"] for s in CATALOG["skills"]]


def actor(events=None, per_item=None):
    if per_item is not None:
        return {"pricingInfos": [{"pricingModel": "PRICE_PER_DATASET_ITEM", "pricePerUnitUsd": per_item}]}
    return {"pricingInfos": [{"pricingModel": "PAY_PER_EVENT",
                              "pricingPerEvent": {"actorChargeEvents": events or {}}}]}


def build(schema=None, readme=""):
    return {"inputSchema": json.dumps(schema or {}), "readme": readme, "buildNumber": "1.0.7",
            "actVersion": {"versionNumber": "1.0"}}


class PriceTest(unittest.TestCase):
    def test_per_item_price_and_example(self):
        a = actor(per_item=0.0025)
        self.assertEqual(B.price_line(a), "$0.0025 per dataset row")
        self.assertIn("$2.50", B.price_example(a))

    def test_event_prices_list_start_and_result(self):
        a = actor(events={"apify-actor-start": {"eventPriceUsd": 0.00005},
                          "apify-default-dataset-item": {"eventPriceUsd": 0.001}})
        line = B.price_line(a)
        self.assertIn("$0.00005 per Actor start", line)
        self.assertIn("$0.001 per result", line)
        self.assertIn("$1.00005", B.price_example(a))

    def test_unpriced_events_are_not_invented(self):
        a = actor(events={"video": {"eventTitle": "Post with video", "eventPriceUsd": None}})
        self.assertIn("Pricing tab", B.price_line(a))
        self.assertEqual(B.price_example(a), "")

    def test_tiered_event_prices_read_the_free_tier(self):
        a = {"pricingInfos": [{"pricingModel": "PAY_PER_EVENT", "startedAt": "2026-10-01T00:00:00Z",
                               "pricingPerEvent": {"actorChargeEvents": {
                                   "apify-actor-start": {"eventTieredPricingUsd": {"FREE": {"tieredEventPriceUsd": 0.005}}},
                                   "apify-default-dataset-item": {"eventTieredPricingUsd": {"FREE": {"tieredEventPriceUsd": 0.004}}}}}}]}
        self.assertEqual(B.price_line(a), "$0.005 per Actor start + $0.004 per result")

    def test_latest_started_pricing_entry_wins_over_future_and_old(self):
        a = {"pricingInfos": [
            {"pricingModel": "PAY_PER_EVENT", "startedAt": "2026-10-01T00:00:00Z",
             "pricingPerEvent": {"actorChargeEvents": {"apify-default-dataset-item": {"eventPriceUsd": 0.002}}}},
            {"pricingModel": "PAY_PER_EVENT", "startedAt": "2026-11-09T00:00:00Z",
             "pricingPerEvent": {"actorChargeEvents": {"apify-default-dataset-item": {"eventPriceUsd": 0.003}}}},
            {"pricingModel": "PAY_PER_EVENT", "startedAt": "2999-01-01T00:00:00Z",
             "pricingPerEvent": {"actorChargeEvents": {"apify-default-dataset-item": {"eventPriceUsd": 0.009}}}},
        ]}
        self.assertEqual(B.price_line(a), "$0.003 per result")

    def test_money_keeps_significant_digits(self):
        self.assertEqual(B.money(0.00005), "$0.00005")
        self.assertEqual(B.money(0.015), "$0.015")
        self.assertEqual(B.money(2), "$2.00")


class SchemaTest(unittest.TestCase):
    schema = {"required": ["url"], "properties": {
        "url": {"type": "string", "description": "Page to read"},
        "maxItems": {"type": "integer", "default": 20, "minimum": 0, "maximum": 2000,
                     "unit": "rows", "description": "Rows to return"},
        "mode": {"type": "string", "enum": ["fast", "full"], "description": "How to read"},
        "undocumented": {"type": "string"},
    }}

    def test_only_documented_inputs_with_a_default_or_required(self):
        rows, rest = B.schema_fields(build(self.schema))
        self.assertEqual([r["key"] for r in rows], ["url", "maxItems", "mode"])
        self.assertEqual(rest, 1)

    def test_default_and_range_are_rendered(self):
        rows, _ = B.schema_fields(build(self.schema))
        by_key = {r["key"]: B.render_default(r["spec"]) for r in rows}
        self.assertIn("default `20`", by_key["maxItems"])
        self.assertIn("range 0-2000", by_key["maxItems"])
        self.assertIn("one of `fast`, `full`", by_key["mode"])
        self.assertEqual(by_key["url"], "")

    def test_limit_caps_rows_but_not_the_count_of_the_rest(self):
        rows, rest = B.schema_fields(build(self.schema), limit=2)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rest, 2)


class OutputFieldsTest(unittest.TestCase):
    def test_json_output_example_wins(self):
        readme = "## Output\n\n```json\n{\"title\": \"a\", \"price\": 1}\n```\n"
        self.assertEqual(B.output_fields(build(readme=readme)), ["title", "price"])

    def test_bulleted_field_names_are_read(self):
        readme = "## Output\n\nCommon fields include:\n\n- `reference`, `url`\n- `title`, `price`\n"
        self.assertEqual(B.output_fields(build(readme=readme)), ["reference", "url", "title", "price"])

    def test_a_sample_row_section_counts_as_output(self):
        readme = "### Sample row\n\n```json\n{\"a\": 1, \"b\": 2, \"c\": 3, \"d\": 4}\n```\n"
        self.assertEqual(B.output_fields(build(readme=readme)), ["a", "b", "c", "d"])

    def test_no_output_section_yields_no_fields(self):
        self.assertEqual(B.output_fields(build(readme="## Input\n\n```json\n{\"a\": 1}\n```\n")), [])

    def test_input_fields_heading_is_not_an_output_section(self):
        readme = ("### Input fields\n\n- `url`, `limit`, `mode`, `maxItems`\n\n"
                  "## Output\n\n```json\n{\"title\": \"a\", \"price\": 1}\n```\n")
        self.assertEqual(B.output_fields(build(readme=readme)), ["title", "price"])


class DescriptionTest(unittest.TestCase):
    def test_use_clause_is_lowercased_and_punctuated(self):
        text = B.short_desc("Scrape things.", "You need rows.", "benthepythondev", "x", "$1 per row")
        self.assertIn("Use when you need rows.", text)
        self.assertTrue(text.endswith("$1 per row."))
        self.assertLess(len(text), 400)

    def test_long_parts_are_trimmed(self):
        text = B.short_desc("a " * 200, "b " * 200, "o", "x", "$1")
        self.assertLess(len(text), 400)


class CommittedCatalogTest(unittest.TestCase):
    def test_skills_have_unique_names(self):
        self.assertEqual(len(NAMES), 24)
        self.assertEqual(len(set(NAMES)), 24)

    def test_every_skill_file_matches_its_catalog_entry(self):
        for skill in CATALOG["skills"]:
            path = ROOT / "skills" / skill["name"] / "SKILL.md"
            with self.subTest(skill=skill["name"]):
                self.assertTrue(path.exists(), path)
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\nname: " + skill["name"] + "\n"), "frontmatter name")
                self.assertRegex(text, r"\ndescription: .{40,}")
                self.assertIn(skill["actor"], text)
                self.assertIn(skill["price"], text)
                self.assertIn("## When to use", text)
                self.assertIn("## Inputs", text)
                self.assertIn("## Cost", text)
                self.assertIn("utm_source=agent-skill", text)
                self.assertIn("benthepythondev00.github.io/skills/", text)
                self.assertNotRegex(text, r"\{\w+\}|\bundefined\b|\bNaN\b")

    def test_frontmatter_description_is_a_quoted_scalar(self):
        """A colon in an unquoted YAML value makes the whole frontmatter unparseable, so `skills add`
        silently drops the skill. Quote the description and prove it decodes."""
        for skill in CATALOG["skills"]:
            text = (ROOT / "skills" / skill["name"] / "SKILL.md").read_text(encoding="utf-8")
            front = text.split("---\n")[1]
            line = next(l for l in front.splitlines() if l.startswith("description: "))
            value = line[len("description: "):]
            with self.subTest(skill=skill["name"]):
                self.assertTrue(value.startswith('"') and value.endswith('"'), "description must be a quoted scalar")
                self.assertIsInstance(json.loads(value), str)
                self.assertIsInstance(json.loads(line[len("description: "):]), str)

    def test_discovery_index_digests_match_the_files(self):
        index = json.loads((ROOT / ".well-known" / "agent-skills" / "index.json").read_text(encoding="utf-8"))
        self.assertEqual([e["name"] for e in index["skills"]], NAMES)
        for entry in index["skills"]:
            body = (ROOT / entry["url"].lstrip("/")).read_text(encoding="utf-8")
            with self.subTest(skill=entry["name"]):
                self.assertEqual(entry["digest"], "sha256:" + hashlib.sha256(body.encode()).hexdigest())
                self.assertEqual(entry["type"], "skill-md")

    def test_json_ld_lists_every_skill(self):
        page = (ROOT / "skills" / "index.html").read_text(encoding="utf-8")
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        data = json.loads(match.group(1))
        items = data["mainEntity"]["itemListElement"]
        self.assertEqual(data["mainEntity"]["numberOfItems"], len(NAMES))
        self.assertEqual([item["item"]["name"] for item in items], NAMES)

    def test_hub_page_lists_every_skill_once(self):
        page = (ROOT / "skills" / "index.html").read_text(encoding="utf-8")
        for name in NAMES:
            with self.subTest(skill=name):
                self.assertEqual(page.count(f'id="{name}"'), 1)
        self.assertEqual(page.count(B.ROWS_START), 1)
        self.assertEqual(page.count(B.STATS_START), 1)
        self.assertEqual(page.count("GTM-PQG7BMFT"), 2)
        self.assertIn(
            'href="https://benthepythondev.gumroad.com/l/ncfbzg" target="_blank" rel="noopener" data-qa-skip',
            page,
        )
        self.assertIn(
            'href="https://benthepythondev.gumroad.com/l/rdpjif" target="_blank" rel="noopener" data-qa-skip',
            page,
        )
        self.assertNotRegex(page, r"\{\w+\}|\bundefined\b|\bNaN\b")

    def test_markdown_index_and_llms_txt_list_every_skill(self):
        for rel in ("skills/index.md", "skills/llms.txt"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            for name in NAMES:
                with self.subTest(file=rel, skill=name):
                    self.assertIn(name, text)

    def test_root_llms_points_at_the_catalog_and_sitemap_excludes_dead_host(self):
        self.assertIn("https://benthepythondev00.github.io/skills/", (ROOT / "llms.txt").read_text(encoding="utf-8"))
        self.assertIn('content="noindex,follow"', (ROOT / "skills" / "index.html").read_text(encoding="utf-8"))
        self.assertNotIn("<loc>https://benthepythondev00.github.io/skills/</loc>",
                         (ROOT / "sitemap.xml").read_text(encoding="utf-8"))

    def test_hub_html_escapes_actor_text(self):
        row = B.render_row({"name": "x", "actor": "o/a<b>", "what": "a & b", "price": "$1",
                            "use": "u", "notFor": "n", "repo": "r/r", "outputFields": ["f"],
                            "install": "i"})
        self.assertIn("o/a&lt;b&gt;", row)
        self.assertIn("a &amp; b", row)


if __name__ == "__main__":
    unittest.main()
