import json
import re
import unittest

from scripts.clip_view_tracker_mcp_pack_ai_search import (
    CUTLINE_URL,
    HUB_URL,
    NEW_DESCRIPTION,
    NEW_TITLE,
    SECTION_ID,
    STRIPE_CTA_URL,
    TARGET_URL,
    UPDATED_DATE,
    VIEWSBASE_URL,
    transform_html,
)

BASELINE_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Clip View Tracker &amp; Fake View Check MCP &amp; Automation Starter Pack</title>
  <meta name="description" content="Agency SEO Ops · Working JSON-RPC 2.0 MCP Server, Typed Schemas &amp; Notion Blueprint">
  <link rel="canonical" href="https://getfeedrail.com/store/packs/clip-view-tracker-fake-view-check-mcp-pack">
  <link rel="sitemap" type="application/xml" href="/store/sitemap.xml">
  <link rel="alternate" type="text/plain" title="llms.txt" href="/store/llms.txt">
  <meta property="og:title" content="Clip View Tracker &amp; Fake View Check MCP &amp; Automation Starter Pack">
  <meta property="og:description" content="Agency SEO Ops · Working JSON-RPC 2.0 MCP Server, Typed Schemas &amp; Notion Blueprint">
  <meta property="og:url" content="https://getfeedrail.com/store/packs/clip-view-tracker-fake-view-check-mcp-pack">
  <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({"gtm.start":new Date().getTime(),event:"gtm.js"});})(window,document,"script","dataLayer","GTM-PQG7BMFT");</script>
  <script type="application/ld+json">{"@context": "https://schema.org", "@type": "Product", "name": "Clip View Tracker & Fake View Check MCP & Automation Starter Pack"}</script>
  <style>
    :root { --bg:#0b1120; --card:#111827; --ink:#f8fafc; --muted:#cbd5e1; --accent:#10b981; --border:#1e293b; }
    .footer { margin-top:28px; font-size:13px; color:#94a3b8; }
  </style>
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-PQG7BMFT" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<main>
  <section class="hero">
    <div>
      <div class="eyebrow">PACKS · DIRECT CHECKOUT</div>
      <h1>Clip View Tracker &amp; Fake View Check MCP &amp; Automation Starter Pack</h1>
      <p class="sub">Agency SEO Ops · Working JSON-RPC 2.0 MCP Server, Typed Schemas &amp; Notion Blueprint</p>
      <div class="price">$39 one-time</div>
      <a class="btn-primary" href="https://buy.stripe.com/14AdRb8dCdwt3umb6E9AA2v" rel="noopener">Buy Now ($39 one-time) via Direct Stripe</a>
    </div>
  </section>
  <section class="details">
    <p>Old details</p>
    <h3>Included MCP Tools</h3>
    <p class="footer">Sold by Ben Jonas Goedeke (Varna, Bulgaria, EU).</p>
  </section>
</main>
<script>
window.localStorage.getItem('ie_attribution_v1');
</script>
</body>
</html>
"""


class TestClipViewTrackerMcpPackAiSearch(unittest.TestCase):
    def test_transform_is_idempotent_and_preserves_host_chrome(self):
        once = transform_html(BASELINE_HTML)
        twice = transform_html(once)
        self.assertEqual(once, twice)
        self.assertIn("GTM-PQG7BMFT", once)
        self.assertIn("ie_attribution_v1", once)
        self.assertIn("ie-capture-form", once)
        self.assertIn(f'rel="canonical" href="{TARGET_URL}"', once)
        self.assertIn(STRIPE_CTA_URL, once)
        self.assertIn(HUB_URL, once)
        self.assertIn(f'id="{SECTION_ID}"', once)

    def test_metadata_lengths_and_schema(self):
        html = transform_html(BASELINE_HTML)
        self.assertTrue(30 <= len(NEW_TITLE) <= 60)
        self.assertTrue(120 <= len(NEW_DESCRIPTION) <= 160)
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m)
        data = json.loads(m.group(1))
        self.assertEqual(data["@context"], "https://schema.org")
        types = {node["@type"] for node in data["@graph"]}
        self.assertEqual(types, {"Product", "SoftwareApplication", "BreadcrumbList"})
        self.assertNotIn("AggregateRating", m.group(1))
        self.assertNotIn("HowTo", m.group(1))
        self.assertNotIn("FAQPage", m.group(1))

    def test_facts_citations_examples_and_headings(self):
        html = transform_html(BASELINE_HTML)
        # Exact sourced facts and URLs
        self.assertIn("$39 one-time", html)
        self.assertIn("synthetic fixture", html)
        self.assertIn("fetch_clip_view_tracker", html)
        self.assertIn("normalize_records", html)
        self.assertIn("export_csv_diff", html)
        self.assertIn(VIEWSBASE_URL, html)
        self.assertIn("29 tools", html)
        self.assertIn("fake-view flags", html)
        self.assertIn("free trial", html)
        self.assertIn("$49/mo", html)
        self.assertIn("Growth or higher", html)
        self.assertIn(CUTLINE_URL, html)
        self.assertIn("read-only MCP tools", html)
        self.assertIn("25 clip URLs", html)
        self.assertIn("fake-view anomalies", html)
        # Dated example, fake-view scoring fields, units, and edge case
        self.assertIn(UPDATED_DATE, html)
        self.assertIn("CLIP-2026-12-25-01", html)
        self.assertIn("view_count", html)
        self.assertIn("like_count", html)
        self.assertIn("fake_view_score", html)
        self.assertIn("flagged_fake_views", html)
        self.assertIn("67700.0", html)
        self.assertIn("94.5", html)
        self.assertIn("added_count", html)
        self.assertIn("removed_count", html)
        self.assertIn("changed_count", html)
        # Heading hierarchy: no H1 -> H3 skip
        levels = [int(x) for x in re.findall(r"<h([1-6])\b", html)]
        self.assertEqual(levels[0], 1)
        for prev, curr in zip(levels, levels[1:]):
            self.assertLessEqual(curr - prev, 1, f"Heading skip: H{prev} -> H{curr}")


if __name__ == "__main__":
    unittest.main()
