"""Tests for the Local GBP Review Velocity & Rating Drift Ops Pack buyer-answer
page, threshold/sample facts, discovery links and config record."""
from __future__ import annotations

import html
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_local_gbp_review_velocity_rating_drift_ops_pack_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LEGACY_PAGE = ROOT / "packs" / B.LEGACY_SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
STATS = ROOT / "config" / "local-gbp-review-velocity-ops-pack.json"


class LocalGbpReviewVelocityRatingDriftOpsPackPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])
        self.assertEqual(
            B.SLUG,
            "best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-tem",
        )
        self.assertEqual(
            B.CANONICAL,
            "https://listingrail.com/packs/best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-tem/",
        )
        self.assertEqual(
            LEGACY_PAGE.read_text(encoding="utf-8"),
            B.render_legacy_redirect(),
        )
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', LEGACY_PAGE.read_text(encoding="utf-8"))
        self.assertIn(f'url=../{B.SLUG}/', LEGACY_PAGE.read_text(encoding="utf-8"))

    def test_required_facts_sources_and_thresholds(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            "Local GBP Review Velocity & Rating Drift Ops Pack",
            "best local gbp review velocity rating drift ops n8n workflow template",
            "HTTP 200",
            "Googlebot, OAI-SearchBot, Claude-SearchBot and PerplexityBot are allowed on /l/*",
            "$79",
            "4.69 KB",
            "4,805 bytes",
            "3-node offline n8n workflow",
            "500 synthetic rows",
            "500-row",
            "location_id",
            "business_name",
            "avg_rating",
            "prior_rating",
            "new_reviews_30d",
            "rating_delta = avg_rating - prior_rating",
            "rating_delta <= -0.2",
            "avg_rating < 4.2",
            "new_reviews_30d < 5",
            "rating_drop_alert",
            "low_review_velocity",
            "healthy_growth",
            "LOC-301",
            "LOC-302",
            "LOC-303",
            "Summit Dental Austin",
            "Oakridge HVAC Denver",
            "Harbor Ortho Raleigh",
            "-0.4",
            "0.1",
            "250",
            "125",
            "-0.20",
            "4.2 exactly",
            "4.19",
            "Empty numeric strings coerce to 0",
            "avg_rating 6",
            "Require location_id, business_name, numeric avg_rating, prior_rating, and non-negative new_reviews_30d",
            "local-gbp-review-velocity-ops-pack_workflow.json",
            "local-gbp-review-velocity-ops-pack_sample_500.csv",
            "local-gbp-review-velocity-ops-pack_expected_output.json",
            "local-gbp-review-velocity-ops-pack_calculator.csv",
            "NOTION_TEMPLATE.md",
            "Rating Drop Alerts",
            "Low Velocity Locations",
            "Client GBP Scorecards",
            "PLAYBOOK.md",
            "no live Google Business Profile API connection, credentials, feed, scraper, review-request SMS sender or vendor integration is included.",
            "no live data or vendor integration is included",
            "Run example",
            "Sample local business review snapshots",
            "Flag rating drops & low-velocity locations",
            "run_n8n_code_node.mjs",
            "First successful use and path to payment",
            "Limits: what the listing does not include or claim",
            B.GUMROAD_URL,
            B.GUMROAD_ROBOTS_URL,
            B.LOCAL_SEO_GUIDE_URL,
            "Runs weekly review tracking across the Google local pack and appends star rating and review count to Google Sheets.",
            "Polls GBP every 15 minutes for new reviews, drafts replies with Claude, auto-posts 4-5 star replies, and sends 1-3 star reviews to Slack approval.",
            "Pulls GBP reviews, classifies them with Claude, stores them in Supabase, and emails a monthly owner digest.",
            "https://n8n.io/workflows/17596-track-competitor-google-review-ratings-and-counts-with-apify-and-google-sheets",
            "https://automationflows.io/workflow/wf-rev-04-ai-auto-response-gbp-claude",
            "https://n8n.io/workflows/17406-summarize-google-reviews-into-monthly-owner-digests-with-claude-and-supabase",
        ):
            self.assertIn(needle, plain, f"missing: {needle}")
        for name, url, price, _covers, _diff in B.COMPETITORS:
            self.assertIn(name, plain)
            self.assertIn(url, text)
            self.assertIn(price, plain)
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertIn("data-gumroad-checkout", text)
        self.assertIn(f'data-pack-slug="{B.PACK_SLUG}"', text)
        self.assertIn(f'data-pack-price="{B.PACK_PRICE_USD}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn("benthepythondev00.github.io", text)

    def test_direct_answer_sections_and_design_components(self):
        text = PAGE.read_text(encoding="utf-8")
        for marker in (
            'id="buyer-answer"',
            "Direct buyer answer",
            'id="visibility"',
            'id="facts"',
            'id="explain-gbp"',
            'id="tested-example"',
            'id="sample-preview"',
            'id="compare"',
            'id="first-use"',
            'id="limits"',
            'id="related"',
            'id="faq-h"',
            "Related local SEO and review tools checked on 2026-12-23",
            "Frequently asked questions",
        ):
            self.assertIn(marker, text)
        words = len(B.DIRECT_ANSWER.split())
        self.assertTrue(130 <= words <= 170, f"direct answer has {words} words")

    def test_gtm_canonical_jsonld_and_clean_schema(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(B.GTM_ID, text)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', text)
        self.assertIn('href="../packs.css"', text)
        self.assertIn('src="../packs.js"', text)
        self.assertIn(f"<h1>{html.escape(B.PRODUCT_NAME)}</h1>", text)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        self.assertTrue(blocks)
        nodes = []
        for raw in blocks:
            obj = json.loads(raw)
            nodes.extend(obj.get("@graph", [obj]))
        types = {n.get("@type") for n in nodes}
        for expected in ("SoftwareApplication", "FAQPage", "BreadcrumbList"):
            self.assertIn(expected, types)
        self.assertNotIn("Product", types)
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        self.assertEqual(software["keywords"], ", ".join(B.KEYWORDS))
        self.assertEqual(software["downloadUrl"], B.GUMROAD_URL)
        self.assertEqual(software["offers"]["price"], "79.00")
        self.assertEqual(software["offers"]["priceCurrency"], "USD")
        self.assertEqual(software["offers"]["url"], B.GUMROAD_URL)
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(
            [item["name"] for item in faq["mainEntity"]],
            [q for q, _ in B.FAQS],
        )

    def test_product_stats_and_config_record(self):
        stats = json.loads(STATS.read_text(encoding="utf-8"))
        self.assertEqual(stats["slug"], "local-gbp-review-velocity-ops-pack")
        self.assertEqual(stats["name"], B.PRODUCT_NAME)
        self.assertEqual(stats["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(stats["buyerGuideUrl"], B.CANONICAL)
        self.assertEqual(stats["priceUsd"], B.PACK_PRICE_USD)
        self.assertEqual(stats["keywords"], B.KEYWORDS)
        self.assertEqual(stats["seo_audit"]["signals"], B.KEYWORDS)
        self.assertEqual(stats["buyerGuideStatus"], "pending_live_deploy")
        self.assertEqual(stats["ownedGuideStatus"], "pending_live_deploy")
        self.assertEqual(stats["seo_audit"]["buyer_guide_status"], "pending_live_deploy")
        self.assertEqual(stats["seo_audit"]["owned_guide_status"], "pending_live_deploy")
        self.assertIn("Reported to AEO only", stats["seo_audit"]["earned_link_gaps"])
        self.assertIn("job_2db647c679944184", stats["seo_audit"]["earned_link_gaps"])

    def test_llms_sitemap_and_deploy_include_page(self):
        llms = LLMS.read_text(encoding="utf-8")
        self.assertIn(B.CANONICAL, llms)
        self.assertNotIn(f"{D.SITE_ORIGIN}/packs/{B.LEGACY_SLUG}/", llms)
        self.assertIn(B.GUMROAD_URL, llms)
        for keyword in B.KEYWORDS:
            self.assertIn(keyword, llms)
        root = ET.fromstring(SITEMAP.read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = {el.text for el in root.findall("sm:url/sm:loc", ns)}
        self.assertIn(B.CANONICAL, locs)
        self.assertNotIn(f"{D.SITE_ORIGIN}/packs/{B.LEGACY_SLUG}/", locs)
        self.assertIn(B.SLUG, D.PACK_SLUGS)
        self.assertIn(B.CANONICAL, D.LLMS_BLOCK)
        self.assertIn(B.CANONICAL, D.expected_live_urls())

    def test_deploy_verifies_root_llms_and_sitemap_links(self):
        llms = D.merge_llms_txt(
            "# Listingrail\n\n## Optional\n- [Compare](https://listingrail.com/compare/)\n"
        )
        sitemap = D.merge_sitemap_index(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            "  <sitemap><loc>https://listingrail.com/sitemap-pages.xml</loc></sitemap>\n"
            "</sitemapindex>\n"
        )
        packs_sitemap = SITEMAP.read_text(encoding="utf-8")
        self.assertEqual(D.discovery_link_failures(llms, sitemap, packs_sitemap), [])
        legacy = f"{D.SITE_ORIGIN}/packs/{B.LEGACY_SLUG}/"
        old_llms = (
            f"# Listingrail\n\n{D.LLMS_SECTION_START}\n\n"
            f"- [Old]({legacy}): old\n"
            "- [Sibling](https://listingrail.com/packs/sibling/): keep\n\n"
            "## Optional\n- [Compare](https://listingrail.com/compare/)\n"
        )
        merged_llms = D.merge_llms_txt(old_llms)
        self.assertNotIn(legacy, merged_llms)
        self.assertIn("https://listingrail.com/packs/sibling/", merged_llms)
        remote_packs = packs_sitemap.replace(
            "</urlset>",
            f'  <url><loc>{legacy}</loc><lastmod>2026-12-23</lastmod></url>\n</urlset>',
        )
        self.assertNotIn(legacy, D.merge_sitemap_packs(packs_sitemap, remote_packs))
        self.assertTrue(D.discovery_link_failures("# Listingrail\n", sitemap, packs_sitemap))
        self.assertTrue(D.discovery_link_failures(llms, "<sitemapindex/>", packs_sitemap))
        self.assertTrue(D.discovery_link_failures(llms, sitemap, "<urlset/>"))

    def test_no_em_or_en_dashes_in_page_and_config(self):
        for path in (PAGE, STATS):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
