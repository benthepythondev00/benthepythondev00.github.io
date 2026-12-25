import json
import re
import unittest

from scripts.tiktok_profile_mcp_pack_ai_search import (
    HUB_URL,
    NEW_DESCRIPTION,
    NEW_TITLE,
    PIXELSTAFF_URL,
    PORTER_URL,
    SECTION_ID,
    STRIPE_CTA_URL,
    TARGET_URL,
    transform_html,
)

BASELINE_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TikTok Profile MCP &amp; Automation Starter Pack</title>
  <meta name="description" content="Agency SEO Ops · Working JSON-RPC 2.0 MCP Server, Typed Schemas &amp; Notion Blueprint">
  <link rel="canonical" href="https://getfeedrail.com/store/packs/tiktok-profile-mcp-pack">
  <link rel="sitemap" type="application/xml" href="/store/sitemap.xml">
  <link rel="alternate" type="text/plain" title="llms.txt" href="/store/llms.txt">
  <meta property="og:title" content="TikTok Profile MCP &amp; Automation Starter Pack">
  <meta property="og:description" content="Agency SEO Ops · Working JSON-RPC 2.0 MCP Server, Typed Schemas &amp; Notion Blueprint">
  <meta property="og:url" content="https://getfeedrail.com/store/packs/tiktok-profile-mcp-pack">
  <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({"gtm.start":new Date().getTime(),event:"gtm.js"});})(window,document,"script","dataLayer","GTM-PQG7BMFT");</script>
  <script type="application/ld+json">{"@context": "https://schema.org", "@type": "Product", "name": "TikTok Profile MCP & Automation Starter Pack"}</script>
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
      <h1>TikTok Profile MCP &amp; Automation Starter Pack</h1>
      <p class="sub">Agency SEO Ops · Working JSON-RPC 2.0 MCP Server, Typed Schemas &amp; Notion Blueprint</p>
      <div class="price">$39 one-time</div>
      <a class="btn-primary" href="https://buy.stripe.com/6oU28tctSgIF6GycaI9AA29" rel="noopener">Buy Now ($39 one-time) via Direct Stripe</a>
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


class TestTikTokProfileMcpPackAiSearch(unittest.TestCase):
    def test_transform_is_idempotent_and_preserves_host_chrome(self):
        once = transform_html(BASELINE_HTML)
        twice = transform_html(once)
        self.assertEqual(once, twice)
        self.assertIn("GTM-PQG7BMFT", once)
        self.assertIn("ie_attribution_v1", once)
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

    def test_facts_citations_examples_and_headings(self):
        html = transform_html(BASELINE_HTML)
        # Exact sourced facts and URLs
        self.assertIn("$39 one-time", html)
        self.assertIn("fetch_tiktok_profile", html)
        self.assertIn("normalize_records", html)
        self.assertIn("export_csv_diff", html)
        self.assertIn(PIXELSTAFF_URL, html)
        self.assertIn("sends videos as drafts", html)
        self.assertIn("Paid plans", html)
        self.assertIn(PORTER_URL, html)
        self.assertIn("Claude, ChatGPT, Cursor, and VS Code", html)
        # Tested example + units + edge case
        self.assertIn("@northstar_coffee", html)
        self.assertIn("60700.0", html)
        self.assertIn("1105000.0", html)
        self.assertIn("182.0", html)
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
