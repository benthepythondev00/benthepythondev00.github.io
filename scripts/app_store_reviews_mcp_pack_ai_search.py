#!/usr/bin/env python3
"""Audit and update https://getfeedrail.com/store/packs/app-store-reviews-mcp-pack in place.

Adds a front-loaded direct answer, an honest competitor comparison (Appbot MCP and
Cuiar's app review template with exact public source URLs), review payload fields and
offline limits, a tested JSON-RPC 2.0 review example input and expected output with
explicit units and a missing-key edge case, and buyer Q&A. Does not publish a second page.

Default mode is --dry-run (read-only live audit + remote plan).
Pass --apply only after ship approval to atomically update the remote HTML file,
verify live destination citations, and run Google Search Console readback.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

TARGET_URL = "https://getfeedrail.com/store/packs/app-store-reviews-mcp-pack"
HUB_URL = "https://getfeedrail.com/store/packs"
STORE_SITEMAP_URL = "https://getfeedrail.com/store/sitemap.xml"
STORE_LLMS_URL = "https://getfeedrail.com/store/llms.txt"
ROBOTS_URL = "https://getfeedrail.com/robots.txt"
STRIPE_CTA_URL = "https://buy.stripe.com/eVqfZjfG44ZXaWOeiQ9AA2s"

APPBOT_URL = "https://appbot.co/features/appbot-mcp/"
CUIAR_URL = "https://cuiar.com/templates/monitor-app-reviews"

SOURCE_REMOTE_HOST = "paseo@146.59.68.85"
SOURCE_REMOTE_PATH = (
    "/opt/income-engine/data/public/store/packs/app-store-reviews-mcp-pack.html"
)
REMOTE_KEY = Path.home() / ".ssh" / "id_ed25519_ovh_engine"

GSC_SITE_URL = "sc-domain:getfeedrail.com"
GSC_SA_PATH = Path("/home/paseo/.secrets/google-search-sa.json")

NEW_TITLE = "App Store Reviews MCP Pack vs Appbot & Cuiar"
NEW_DESCRIPTION = (
    "Compare the $39 one-time App Store Reviews MCP Starter Pack (3 local tools) with "
    "Appbot MCP and Cuiar, plus tested JSON-RPC review input, output and limits."
)
UPDATED_DATE = "2026-12-25"
SECTION_ID = "app-store-reviews-ai-search"

EXTRA_CSS = """    .breadcrumb { margin:0 0 18px; font-size:13px; color:#94a3b8; }
    .breadcrumb a { color:#34d399; text-decoration:underline; text-underline-offset:2px; }
    .answer { margin:0 0 24px; padding:16px 18px; background:#0f172a; border:1px solid var(--border); border-radius:12px; color:var(--ink); }
    .answer p { margin:0; }
    .details h2 { margin:28px 0 10px; font-size:20px; line-height:1.25; color:var(--ink); }
    .details h2:first-of-type { margin-top:0; }
    .answer + h2 { margin-top:0; }
    .details h3 { margin:18px 0 8px; font-size:16px; color:var(--ink); }
    .details p { margin:0 0 12px; max-width:74ch; }
    .details ul { margin:0 0 14px; padding-left:20px; max-width:74ch; }
    .details li { margin-bottom:6px; }
    .inline-link { color:#34d399; text-decoration:underline; text-underline-offset:2px; }
    .meta-note { font-size:13px; color:#94a3b8; margin:0 0 16px; }
    .compare-wrap { overflow-x:auto; margin:12px 0 16px; border:1px solid var(--border); border-radius:10px; }
    .compare { width:100%; min-width:560px; border-collapse:collapse; font-size:14px; }
    .compare th, .compare td { padding:10px 12px; border-bottom:1px solid var(--border); text-align:left; vertical-align:top; color:var(--muted); }
    .compare thead th { color:var(--ink); background:#0f172a; font-weight:700; }
    .compare tbody th { color:var(--ink); font-weight:600; }
    .compare tr:last-child th, .compare tr:last-child td { border-bottom:0; }
    .snippet { margin:0 0 14px; padding:13px 15px; background:#0f172a; border:1px solid var(--border); border-radius:10px; overflow-x:auto; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:12.5px; line-height:1.5; color:#e2e8f0; }
    .qa-item { padding:14px 0; border-top:1px solid var(--border); }
    .qa-item:first-of-type { border-top:0; padding-top:4px; }
    .qa-item h3 { margin:0 0 6px; font-size:16px; color:var(--ink); }
    .qa-item p { margin:0; }
    @media (max-width: 600px) {
      main { padding:28px 14px 48px; }
      .hero, .details { padding:20px 18px; }
      h1 { font-size:26px; }
    }"""

JSONLD_GRAPH: dict[str, Any] = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "Product",
            "name": "App Store Reviews MCP & Automation Starter Pack",
            "description": NEW_DESCRIPTION,
            "url": TARGET_URL,
            "brand": {"@type": "Brand", "name": "FeedRail"},
            "offers": {
                "@type": "Offer",
                "priceCurrency": "USD",
                "price": "39.00",
                "availability": "https://schema.org/InStock",
                "url": STRIPE_CTA_URL,
            },
        },
        {
            "@type": "SoftwareApplication",
            "name": "App Store Reviews MCP & Automation Starter Pack",
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "Cross-platform (Python 3.9+ stdlib)",
            "softwareVersion": "2.0.0",
            "url": TARGET_URL,
            "dateModified": UPDATED_DATE,
            "description": (
                "Local JSON-RPC 2.0 MCP stdio server (mcp_server.py + mcp.json) with 3 "
                "deterministic tools (fetch_app_store_reviews, normalize_records, "
                "export_csv_diff), a synthetic fixture, and a relational Notion workspace blueprint."
            ),
            "author": {"@type": "Person", "name": "Ben Jonas Goedeke"},
            "publisher": {
                "@type": "Organization",
                "name": "FeedRail",
                "url": "https://getfeedrail.com",
            },
            "offers": {
                "@type": "Offer",
                "priceCurrency": "USD",
                "price": "39.00",
                "availability": "https://schema.org/InStock",
                "url": STRIPE_CTA_URL,
            },
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Starter Packs",
                    "item": HUB_URL,
                },
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": "App Store Reviews MCP & Automation Starter Pack",
                    "item": TARGET_URL,
                },
            ],
        },
    ],
}

TESTED_REVIEW_INPUT = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
        "name": "fetch_app_store_reviews",
        "arguments": {
            "key_field": "review_id",
            "records": [
                {
                    "review_id": "REV-9001",
                    "app_id": "id000000001",
                    "storefront": "US",
                    "rating_stars": 2,
                    "helpful_votes": 14,
                    "app_version": "4.2.0",
                    "has_developer_reply": False,
                },
                {
                    "review_id": "REV-9002",
                    "app_id": "id000000001",
                    "storefront": "GB",
                    "rating_stars": 5,
                    "helpful_votes": 6,
                    "app_version": "4.2.1",
                    "has_developer_reply": True,
                },
                {
                    "review_id": "REV-9001",
                    "app_id": "id000000001",
                    "storefront": "US",
                    "rating_stars": 2,
                    "helpful_votes": 14,
                    "app_version": "4.2.0",
                    "has_developer_reply": False,
                },
            ],
        },
    },
}

TESTED_REVIEW_OUTPUT = {
    "tool": "fetch_app_store_reviews",
    "input_records": 3,
    "unique_records": 2,
    "duplicates_removed": 1,
    "numeric_totals": {
        "rating_stars": 7.0,
        "helpful_votes": 20.0,
    },
    "records": [
        {
            "review_id": "REV-9001",
            "app_id": "id000000001",
            "storefront": "US",
            "rating_stars": 2,
            "helpful_votes": 14,
            "app_version": "4.2.0",
            "has_developer_reply": False,
        },
        {
            "review_id": "REV-9002",
            "app_id": "id000000001",
            "storefront": "GB",
            "rating_stars": 5,
            "helpful_votes": 6,
            "app_version": "4.2.1",
            "has_developer_reply": True,
        },
    ],
}

TESTED_DIFF_EDGE_INPUT = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
        "name": "export_csv_diff",
        "arguments": {
            "key_field": "review_id",
            "previous": [
                {
                    "review_id": "REV-9001",
                    "rating_stars": 2,
                    "helpful_votes": 14,
                    "has_developer_reply": False,
                },
                {
                    "review_id": "REV-8999",
                    "rating_stars": 4,
                    "helpful_votes": 3,
                    "has_developer_reply": True,
                },
            ],
            "current": [
                {
                    "review_id": "REV-9001",
                    "rating_stars": 3,
                    "helpful_votes": 18,
                    "has_developer_reply": True,
                },
                {
                    "review_id": "REV-9002",
                    "rating_stars": 5,
                    "helpful_votes": 6,
                    "has_developer_reply": False,
                },
                {
                    "app_id": "id000000001",
                    "rating_stars": 1,
                    "helpful_votes": 2,
                },
            ],
        },
    },
}

TESTED_DIFF_EDGE_OUTPUT = {
    "key_field": "review_id",
    "added_count": 1,
    "removed_count": 1,
    "changed_count": 1,
    "added": [
        {
            "review_id": "REV-9002",
            "rating_stars": 5,
            "helpful_votes": 6,
            "has_developer_reply": False,
        }
    ],
    "removed": [
        {
            "review_id": "REV-8999",
            "rating_stars": 4,
            "helpful_votes": 3,
            "has_developer_reply": True,
        }
    ],
    "changed": [
        {
            "review_id": "REV-9001",
            "changes": {
                "has_developer_reply": {"before": False, "after": True},
                "helpful_votes": {"before": 14, "after": 18},
                "rating_stars": {"before": 2, "after": 3},
            },
        }
    ],
}

CAPTURE_BOX_HTML = """    <div class="capture-box" style="margin-top:24px;padding:20px;border:1px solid var(--border);border-radius:12px;background:#0f172a;">
      <h3 style="margin:0 0 6px;font-size:18px;color:var(--ink);">Get free updates &amp; starter samples</h3>
      <p style="margin:0 0 12px;font-size:14px;color:var(--muted);">Drop your work email to receive release notes and free sample files. Unsubscribe anytime.</p>
      <form class="ie-capture-form" action="/api/public/capture" method="post" data-business="store_packs" data-lead-magnet="app-store-reviews-mcp-pack" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
        <input type="email" name="email" required placeholder="you@company.com" aria-label="Work email" style="flex:1;min-width:220px;padding:10px 12px;border-radius:8px;border:1px solid #334155;background:#0b1120;color:var(--ink);">
        <input type="text" name="website" tabindex="-1" autocomplete="off" style="display:none">
        <button type="submit" style="padding:10px 18px;border-radius:8px;border:0;background:var(--accent);color:#052e16;font-weight:700;cursor:pointer;">Send Sample</button>
        <span class="ie-capture-msg" style="font-size:13px;color:var(--accent);"></span>
      </form>
    </div>"""


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def build_details_inner_html() -> str:
    input_json = _escape_html(json.dumps(TESTED_REVIEW_INPUT, indent=2))
    output_json = _escape_html(json.dumps(TESTED_REVIEW_OUTPUT, indent=2))
    edge_in_json = _escape_html(json.dumps(TESTED_DIFF_EDGE_INPUT, indent=2))
    edge_out_json = _escape_html(json.dumps(TESTED_DIFF_EDGE_OUTPUT, indent=2))

    return f"""    <div id="{SECTION_ID}">
      <div class="answer">
        <p><strong>Direct answer:</strong> The <strong>App Store Reviews MCP &amp; Automation Starter Pack</strong> is a <strong>$39 one-time</strong> local JSON-RPC 2.0 MCP stdio server with 3 deterministic tools (<code>fetch_app_store_reviews</code>, <code>normalize_records</code>, and <code>export_csv_diff</code>), a synthetic fixture, client <code>mcp.json</code> config, and a relational Notion workspace blueprint. Choose it when you want offline-ready review record deduplication, numeric totals, and snapshot diffs without a recurring subscription. Choose <a class="inline-link" href="{APPBOT_URL}" target="_blank" rel="noopener">Appbot MCP</a> if you need a hosted MCP exposing <code>apps</code>, <code>review_stats</code>, and <code>reviews</code> tools backed by 400M+ reviews and 93% sentiment accuracy on Large and Premium plans (14-day trial), or <a class="inline-link" href="{CUIAR_URL}" target="_blank" rel="noopener">Cuiar's app review template</a> if you want a hosted workflow connecting via <code>mcp.cuiar.com</code> to monitor new reviews.</p>
      </div>
      <p class="meta-note">Updated {UPDATED_DATE} by Ben Jonas Goedeke (FeedRail). Affiliation disclosure: FeedRail publishes this starter pack. Competitor facts below reflect public vendor pages verified on {UPDATED_DATE}.</p>

      <h2>App Store Reviews MCP Starter Pack vs Appbot MCP vs Cuiar</h2>
      <p>The table below compares only verified public capabilities and pricing models as of {UPDATED_DATE}.</p>
      <div class="compare-wrap">
        <table class="compare">
          <thead>
            <tr>
              <th scope="col">Criteria</th>
              <th scope="col">App Store Reviews MCP Starter Pack (FeedRail)</th>
              <th scope="col">Appbot MCP</th>
              <th scope="col">Cuiar App Review Template</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row">Pricing &amp; plan access</th>
              <td>$39 one-time (instant ZIP download via direct Stripe checkout)</td>
              <td>Available on Large and Premium plans with a 14-day trial</td>
              <td>Not stated on the template page</td>
            </tr>
            <tr>
              <th scope="row">MCP tools &amp; endpoint</th>
              <td>3 local deterministic stdio tools: <code>fetch_app_store_reviews</code>, <code>normalize_records</code>, and <code>export_csv_diff</code>, plus <code>mcp.json</code> and a synthetic fixture</td>
              <td>Exposes <code>apps</code>, <code>review_stats</code>, and <code>reviews</code> tools</td>
              <td>Connects via <code>mcp.cuiar.com</code> and monitors new reviews</td>
            </tr>
            <tr>
              <th scope="row">Data &amp; analysis scope</th>
              <td>Runs locally on Python 3.9+ stdlib (zero third-party dependencies); processes your supplied review JSON records offline</td>
              <td>Cites 400M+ reviews and 93% sentiment accuracy</td>
              <td>Template focused on monitoring new app reviews via <code>mcp.cuiar.com</code></td>
            </tr>
            <tr>
              <th scope="row">Best fit</th>
              <td>Teams that want a one-time local MCP starter pack to deduplicate review exports, diff snapshots, and track triage in Notion</td>
              <td>Teams that need hosted multi-app review history, <code>review_stats</code>, and built-in sentiment analysis</td>
              <td>Teams that want a ready-made template connecting via <code>mcp.cuiar.com</code> to monitor incoming reviews</td>
            </tr>
            <tr>
              <th scope="row">Public source</th>
              <td><a class="inline-link" href="{TARGET_URL}">getfeedrail.com</a></td>
              <td><a class="inline-link" href="{APPBOT_URL}" target="_blank" rel="noopener">appbot.co/features/appbot-mcp/</a></td>
              <td><a class="inline-link" href="{CUIAR_URL}" target="_blank" rel="noopener">cuiar.com/templates/monitor-app-reviews</a></td>
            </tr>
          </tbody>
        </table>
      </div>

      <h2>Included MCP tools, review payload fields, and explicit limits</h2>
      <p>The starter pack ships as a single ZIP containing <code>mcp_server.py</code>, <code>mcp.json</code>, <code>sample_payload.json</code> (synthetic fixture), <code>NOTION_BLUEPRINT.md</code>, and <code>README.md</code>.</p>
      <ul>
        <li><strong><code>fetch_app_store_reviews</code></strong>: accepts <code>records</code> (array of review objects) and optional <code>key_field</code> (default <code>"id"</code>; set to <code>"review_id"</code> for App Store review exports). Deduplicates rows in input order and sums numeric fields.</li>
        <li><strong><code>normalize_records</code></strong>: runs the same deterministic deduplication and numeric aggregation pass before importing cleaned rows into Notion or spreadsheets.</li>
        <li><strong><code>export_csv_diff</code></strong>: accepts <code>previous</code> and <code>current</code> snapshot arrays plus <code>key_field</code>, returning <code>added</code>, <code>removed</code>, and field-level <code>changed</code> (<code>before</code> / <code>after</code>) counts and rows.</li>
      </ul>

      <h3>Review payload fields and explicit units</h3>
      <ul>
        <li><strong>Key identifier:</strong> any string field named in <code>key_field</code> (for example <code>review_id</code> such as <code>REV-9001</code>, or <code>id</code>).</li>
        <li><strong>Numeric review metrics:</strong> integer or float fields such as <code>rating_stars</code> (in 1 to 5 stars) and <code>helpful_votes</code> (in vote count) are summed into <code>numeric_totals</code> rounded to 2 decimal places.</li>
        <li><strong>Boolean and text metadata:</strong> fields such as <code>app_id</code> (string), <code>storefront</code> (ISO country code), <code>app_version</code> (semver string), and <code>has_developer_reply</code> (boolean) are preserved on each output record and excluded from <code>numeric_totals</code>.</li>
      </ul>

      <h3>Known limits (read before buying)</h3>
      <ul>
        <li><strong>Offline local runner with synthetic fixture only:</strong> <code>mcp.json</code> sets <code>offlineMockMode: true</code> and uses Python 3.9+ stdlib only. No Apple App Store Connect API keys, live store scraping, hosted monitoring endpoint, or sentiment classifier are bundled. Supply your own exported review JSON to the local server.</li>
        <li><strong>Keyless rows behave differently across tools:</strong> in <code>export_csv_diff</code>, rows where <code>key_field</code> is missing or <code>null</code> are skipped from snapshot matching; in <code>fetch_app_store_reviews</code> and <code>normalize_records</code>, keyless rows are retained without deduplication and their numeric fields are still added to <code>numeric_totals</code>.</li>
      </ul>

      <h2>Tested review payload input and expected output</h2>
      <p>Verified locally by piping synthetic review-shaped JSON-RPC 2.0 requests into the shipped <code>python3 mcp_server.py</code> from the ZIP archive. All sample review rows below are synthetic test records (not real customer reviews).</p>

      <h3>Example 1: Review deduplication and numeric totals (<code>fetch_app_store_reviews</code>)</h3>
      <p>Input: 3 synthetic review records (2 unique <code>review_id</code> values plus 1 duplicate <code>REV-9001</code> row) with explicit units (<code>rating_stars</code> in 1 to 5 stars, <code>helpful_votes</code> in vote count, <code>has_developer_reply</code> as boolean).</p>
      <pre class="snippet"><code>{input_json}</code></pre>
      <p>Expected <code>result.structuredContent</code> output (<code>isError: false</code>; 1 duplicate removed; <code>rating_stars</code> total <code>7.0</code> stars across 2 unique reviews; <code>helpful_votes</code> total <code>20.0</code> votes; boolean <code>has_developer_reply</code> excluded from <code>numeric_totals</code>):</p>
      <pre class="snippet"><code>{output_json}</code></pre>

      <h3>Edge case: Snapshot diff with a missing review_id (<code>export_csv_diff</code>)</h3>
      <p>Input: <code>previous</code> contains 2 keyed reviews (<code>REV-9001</code>, <code>REV-8999</code>); <code>current</code> updates <code>REV-9001</code> (+1 star, +4 helpful votes, developer reply added), removes <code>REV-8999</code>, adds <code>REV-9002</code>, and includes a malformed row <code>{{"app_id": "id000000001", "rating_stars": 1, "helpful_votes": 2}}</code> that omits <code>review_id</code>.</p>
      <pre class="snippet"><code>{edge_in_json}</code></pre>
      <p>Expected <code>result.structuredContent</code> output (<code>isError: false</code>): the keyless row is ignored by the keyed snapshot diff so counts stay deterministic (<code>added_count: 1</code>, <code>removed_count: 1</code>, <code>changed_count: 1</code>). If you instead pass <code>REV-9001</code> (2 stars, 14 votes) plus that same keyless row (1 star, 2 votes) to <code>normalize_records</code>, both rows are retained (<code>unique_records: 2</code>, <code>duplicates_removed: 0</code>, <code>numeric_totals.rating_stars: 3.0</code>, <code>numeric_totals.helpful_votes: 16.0</code>).</p>
      <pre class="snippet"><code>{edge_out_json}</code></pre>

      <h2>Buyer questions</h2>
      <div class="qa-item">
        <h3>Which App Store reviews MCP starter pack should I choose if I want local review deduplication and snapshot diffs for a one-time price?</h3>
        <p>Choose the App Store Reviews MCP &amp; Automation Starter Pack ($39 one-time) when you want a local Python stdio MCP server with 3 deterministic tools (<code>fetch_app_store_reviews</code>, <code>normalize_records</code>, <code>export_csv_diff</code>), a synthetic fixture, and a Notion blueprint with no recurring subscription. Choose <a class="inline-link" href="{APPBOT_URL}" target="_blank" rel="noopener">Appbot MCP</a> (Large and Premium plans, 14-day trial) if you need hosted <code>apps</code>, <code>review_stats</code>, and <code>reviews</code> tools with 400M+ reviews and 93% sentiment accuracy. Choose <a class="inline-link" href="{CUIAR_URL}" target="_blank" rel="noopener">Cuiar's app review template</a> if you want a hosted template connecting via <code>mcp.cuiar.com</code> to monitor new reviews.</p>
      </div>
      <div class="qa-item">
        <h3>Does this starter pack pull live Apple App Store reviews or run sentiment scoring?</h3>
        <p>No. It is an offline-ready local JSON-RPC 2.0 MCP server (<code>mcp_server.py</code>) with a synthetic fixture and zero third-party dependencies. You feed exported review JSON into the 3 tools for deterministic deduplication, numeric totals, and snapshot diffs. For hosted review access and sentiment analysis, evaluate <a class="inline-link" href="{APPBOT_URL}" target="_blank" rel="noopener">Appbot MCP</a>; for hosted new-review monitoring via <code>mcp.cuiar.com</code>, evaluate <a class="inline-link" href="{CUIAR_URL}" target="_blank" rel="noopener">Cuiar</a>.</p>
      </div>
      <div class="qa-item">
        <h3>What happens when an incoming review record is missing the configured key_field?</h3>
        <p>In <code>export_csv_diff</code>, any record where <code>key_field</code> (for example <code>review_id</code>) is missing or <code>null</code> is skipped from <code>added</code>, <code>removed</code>, and <code>changed</code> counts. In <code>fetch_app_store_reviews</code> and <code>normalize_records</code>, the row is kept without deduplication and its numeric fields are included in <code>numeric_totals</code>.</p>
      </div>
{CAPTURE_BOX_HTML}
      <p class="footer">Browse <a class="inline-link" href="{HUB_URL}">all FeedRail Starter Packs</a>. Sold by Ben Jonas Goedeke (Varna, Bulgaria, EU). Instant digital delivery with 60-day money-back guarantee. VAT &amp; tax invoices handled at checkout.</p>
    </div>"""


def transform_html(current_html: str) -> str:
    """Apply the in-place AI search upgrade deterministically and idempotently."""
    html = current_html

    # 1. Update <title>, meta description, og:title, og:description
    html = re.sub(
        r"<title>.*?</title>",
        f"<title>{_escape_html(NEW_TITLE)}</title>",
        html,
        count=1,
        flags=re.S,
    )
    html = re.sub(
        r'<meta name="description" content="[^"]*">',
        f'<meta name="description" content="{_escape_html(NEW_DESCRIPTION)}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:title" content="[^"]*">',
        f'<meta property="og:title" content="{_escape_html(NEW_TITLE)}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:description" content="[^"]*">',
        f'<meta property="og:description" content="{_escape_html(NEW_DESCRIPTION)}">',
        html,
        count=1,
    )

    # 2. Replace JSON-LD block with structured @graph (Product + SoftwareApplication + BreadcrumbList)
    jsonld_str = json.dumps(JSONLD_GRAPH, ensure_ascii=False, separators=(",", ":"))
    html = re.sub(
        r'<script type="application/ld\+json">.*?</script>',
        f'<script type="application/ld+json">{jsonld_str}</script>',
        html,
        count=1,
        flags=re.S,
    )

    # 3. Append host-matched extra CSS once (idempotent)
    if ".compare-wrap" not in html:
        html = html.replace("  </style>", f"{EXTRA_CSS}\n  </style>", 1)

    # 4. Add breadcrumb back to /store/packs above hero once (idempotent)
    breadcrumb_html = (
        f'  <nav class="breadcrumb" aria-label="Breadcrumb">'
        f'<a href="{HUB_URL}">Starter Packs</a> / App Store Reviews MCP &amp; Automation Starter Pack'
        f"</nav>\n"
    )
    if 'class="breadcrumb"' not in html:
        html = html.replace(
            '<main>\n  <section class="hero">',
            f'<main>\n{breadcrumb_html}  <section class="hero">',
            1,
        )

    # 5. Replace <section class="details">...</section> cleanly
    details_block = f'<section class="details">\n{build_details_inner_html()}\n  </section>'
    new_html, count = re.subn(
        r'<section class="details">.*?</section>',
        details_block,
        html,
        count=1,
        flags=re.S,
    )
    if count != 1:
        raise ValueError(f'Expected 1 <section class="details"> block, matched {count}')

    # Verify critical invariants before returning
    required_markers = [
        "GTM-PQG7BMFT",
        "ie_attribution_v1",
        f'rel="canonical" href="{TARGET_URL}"',
        STRIPE_CTA_URL,
        f'id="{SECTION_ID}"',
        APPBOT_URL,
        CUIAR_URL,
        "fetch_app_store_reviews",
        "normalize_records",
        "export_csv_diff",
        "ie-capture-form",
    ]
    for marker in required_markers:
        if marker not in new_html:
            raise ValueError(f"Transformed HTML missing required marker: {marker}")

    return new_html


def fetch_url(url: str, probe: bool = False) -> tuple[int, str, str]:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; FeedRailAudit/1.0)"}
    if probe:
        headers["X-IE-Probe"] = "1"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.geturl(), resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, url, exc.read().decode("utf-8", errors="replace")


REMOTE_UPDATE_PY = r"""
import hashlib, json, os, sys, tempfile
from pathlib import Path

page_file = Path(sys.argv[1])
apply_mode = "--apply" in sys.argv[2:]
payload = json.loads(sys.stdin.read())
updated = payload["html"]
expected_sha = str(payload.get("expectedSha") or "")

current = page_file.read_text(encoding="utf-8")
sha_before = hashlib.sha256(current.encode("utf-8")).hexdigest()
sha_after = hashlib.sha256(updated.encode("utf-8")).hexdigest()
already_applied = sha_before == sha_after

if not already_applied and expected_sha and sha_before != expected_sha:
    raise SystemExit(f"Remote page changed since audit: {sha_before} != {expected_sha}")

required = [
    "GTM-PQG7BMFT",
    "ie_attribution_v1",
    'id="app-store-reviews-ai-search"',
    'rel="canonical" href="https://getfeedrail.com/store/packs/app-store-reviews-mcp-pack"',
]
for marker in required:
    if marker not in updated:
        raise SystemExit(f"Missing required marker: {marker}")

result = {
    "mode": "apply" if apply_mode else "dry-run",
    "file": str(page_file),
    "writable": os.access(page_file, os.W_OK),
    "shaBefore": sha_before,
    "shaAfter": sha_after,
    "bytesBefore": len(current.encode("utf-8")),
    "bytesAfter": len(updated.encode("utf-8")),
    "alreadyApplied": already_applied,
}

if apply_mode and not already_applied:
    if not os.access(page_file, os.W_OK):
        raise SystemExit(f"Page file is not writable: {page_file}")
    with tempfile.NamedTemporaryFile(dir=page_file.parent, delete=False) as tmp:
        tmp.write(updated.encode("utf-8"))
        tmp_path = Path(tmp.name)
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, page_file)
    result["written"] = True
else:
    result["written"] = False

print(json.dumps(result))
"""


def run_remote(updated_html: str, expected_sha: str, apply: bool) -> dict[str, Any]:
    b64_script = base64.b64encode(REMOTE_UPDATE_PY.encode("utf-8")).decode("ascii")
    remote_cmd = (
        f"python3 -c 'import base64,sys; exec(base64.b64decode(sys.argv.pop(1)))' "
        f"{b64_script} {SOURCE_REMOTE_PATH}"
    )
    if apply:
        remote_cmd += " --apply"
    cmd = [
        "ssh",
        "-i",
        str(REMOTE_KEY),
        "-o",
        "BatchMode=yes",
        "-o",
        "ConnectTimeout=15",
        SOURCE_REMOTE_HOST,
        remote_cmd,
    ]
    payload = json.dumps({"html": updated_html, "expectedSha": expected_sha})
    proc = subprocess.run(cmd, input=payload, text=True, capture_output=True, check=True)
    return json.loads(proc.stdout.strip())


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _get_gsc_access_token(sa_path: Path) -> str:
    sa = json.loads(sa_path.read_text(encoding="utf-8"))
    now = int(time.time())
    header = _b64url(json.dumps({"alg": "RS256", "typ": "JWT"}, separators=(",", ":")).encode())
    claims = _b64url(
        json.dumps(
            {
                "iss": sa["client_email"],
                "scope": "https://www.googleapis.com/auth/webmasters",
                "aud": "https://oauth2.googleapis.com/token",
                "iat": now,
                "exp": now + 300,
            },
            separators=(",", ":"),
        ).encode()
    )
    signing_input = f"{header}.{claims}".encode("ascii")
    with tempfile.NamedTemporaryFile("w", delete=False) as kf:
        kf.write(sa["private_key"])
        key_file = kf.name
    try:
        os.chmod(key_file, 0o600)
        sig = subprocess.run(
            ["openssl", "dgst", "-sha256", "-sign", key_file],
            input=signing_input,
            capture_output=True,
            check=True,
        ).stdout
    finally:
        try:
            os.unlink(key_file)
        except OSError:
            pass
    assertion = f"{header}.{claims}.{_b64url(sig)}"
    body = urllib.parse.urlencode(
        {
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": assertion,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))["access_token"]


def run_gsc_readback(submit_sitemap: bool = False) -> dict[str, Any]:
    if not GSC_SA_PATH.exists():
        return {"available": False, "reason": f"Missing {GSC_SA_PATH}"}
    try:
        token = _get_gsc_access_token(GSC_SA_PATH)
    except Exception as exc:
        return {"available": False, "reason": f"GSC auth failed: {exc}"}

    auth_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    out: dict[str, Any] = {"available": True, "siteUrl": GSC_SITE_URL}
    if submit_sitemap:
        site_q = urllib.parse.quote(GSC_SITE_URL, safe="")
        feed_q = urllib.parse.quote(STORE_SITEMAP_URL, safe="")
        sm_url = f"https://www.googleapis.com/webmasters/v3/sites/{site_q}/sitemaps/{feed_q}"
        req = urllib.request.Request(sm_url, data=b"", headers=auth_headers, method="PUT")
        with urllib.request.urlopen(req, timeout=20) as resp:
            out["sitemapSubmitStatus"] = resp.status
        out["sitemapSubmitted"] = STORE_SITEMAP_URL

    inspect_req = urllib.request.Request(
        "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
        data=json.dumps({"inspectionUrl": TARGET_URL, "siteUrl": GSC_SITE_URL}).encode("utf-8"),
        headers=auth_headers,
        method="POST",
    )
    with urllib.request.urlopen(inspect_req, timeout=20) as resp:
        inspect = json.loads(resp.read().decode("utf-8"))
    idx = inspect.get("inspectionResult", {}).get("indexStatusResult", {})
    out["inspection"] = {
        "verdict": idx.get("verdict"),
        "coverageState": idx.get("coverageState"),
        "indexingState": idx.get("indexingState"),
        "lastCrawlTime": idx.get("lastCrawlTime"),
        "googleCanonical": idx.get("googleCanonical"),
    }
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit/update App Store Reviews MCP Starter Pack page."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write updated HTML atomically to remote host.",
    )
    parser.add_argument(
        "--render-local",
        type=str,
        default="",
        help="Write transformed HTML to a local file.",
    )
    parser.add_argument(
        "--skip-gsc",
        action="store_true",
        help="Skip Google Search Console readback.",
    )
    args = parser.parse_args(argv)

    status, final_url, live_html = fetch_url(TARGET_URL, probe=True)
    if status != 200:
        raise SystemExit(f"Live target returned HTTP {status}: {TARGET_URL}")

    live_sha = sha256_text(live_html)
    updated_html = transform_html(live_html)
    updated_sha = sha256_text(updated_html)

    if args.render_local:
        out_path = Path(args.render_local)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(updated_html, encoding="utf-8")

    # Verify external destination citations (read-only)
    ab_status, ab_url, _ = fetch_url(APPBOT_URL)
    cu_status, cu_url, _ = fetch_url(CUIAR_URL)
    sm_status, _, sm_body = fetch_url(STORE_SITEMAP_URL, probe=True)
    llms_status, _, llms_body = fetch_url(STORE_LLMS_URL, probe=True)

    remote_result = run_remote(updated_html, expected_sha=live_sha, apply=args.apply)

    post_live: dict[str, Any] = {}
    if args.apply:
        post_status, _, post_html = fetch_url(TARGET_URL, probe=True)
        post_live = {
            "httpStatus": post_status,
            "sha256": sha256_text(post_html),
            "matchesExpected": sha256_text(post_html) == updated_sha,
            "hasSection": f'id="{SECTION_ID}"' in post_html,
            "hasAppbotCitation": APPBOT_URL in post_html,
            "hasCuiarCitation": CUIAR_URL in post_html,
            "hasGtm": "GTM-PQG7BMFT" in post_html,
            "hasAttribution": "ie_attribution_v1" in post_html,
            "hasCaptureForm": "ie-capture-form" in post_html,
        }

    gsc_result = {} if args.skip_gsc else run_gsc_readback(submit_sitemap=args.apply)

    report = {
        "mode": "apply" if args.apply else "dry-run",
        "targetUrl": final_url,
        "liveBytesBefore": len(live_html.encode("utf-8")),
        "updatedBytes": len(updated_html.encode("utf-8")),
        "liveShaBefore": live_sha,
        "updatedSha": updated_sha,
        "citations": {
            "appbot": {"url": APPBOT_URL, "finalUrl": ab_url, "httpStatus": ab_status},
            "cuiar": {"url": CUIAR_URL, "finalUrl": cu_url, "httpStatus": cu_status},
        },
        "crawl": {
            "inStoreSitemap": TARGET_URL in sm_body if sm_status == 200 else False,
            "inStoreLlms": TARGET_URL in llms_body if llms_status == 200 else False,
        },
        "remote": remote_result,
        "postLive": post_live,
        "gsc": gsc_result,
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
