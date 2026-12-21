#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, ungated 12-row sample CSV mirror, Markdown twin, and Pinterest
Catalog feeds (CSV, RSS/XML, JSON) for Threads User Posts Ops Pack
(Gumroad /l/fcdxen).

Also stages cover_hero.png and workflow_preview.png in products/threads-user-posts-ops-pack/.
Generates under packs/threads-user-posts-ops-pack/:
  - index.html                                    (Owned-domain Product Rich Pin landing page)
  - guide/index.html                              (Owned-domain Article Rich Pin setup guide)
  - sample_observations.csv                       (Ungated 12-row synthetic CSV mirror)
  - pinterest-catalog.csv                         (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                   (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                        (Structured catalog manifest + SHA256 + dHashes)
  - pin-threads-change-spine-2x3.png/.webp        (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-threads-n8n-flow-2x3.png/.webp
  - pin-threads-year1-cost-2x3.png/.webp
And Markdown twin:
  - packs/threads-user-posts-ops-pack.md

Usage:
  python3 scripts/build_threads_user_posts_pinterest_assets.py --dry-run
  python3 scripts/build_threads_user_posts_pinterest_assets.py --write
  python3 scripts/build_threads_user_posts_pinterest_assets.py --verify
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SLUG = "threads-user-posts-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
SAMPLE_FILENAME = "sample_observations.csv"
SAMPLE_URL = f"{CANONICAL}{SAMPLE_FILENAME}"
STARTER_REPO_URL = "https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter"
POSTMAN_WORKSPACE_URL = "https://www.postman.com/benthepythondev0/threads-user-posts-ops-pack-starter/overview"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/threads-user-posts-scraper"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
CONFIG = json.loads((ROOT / "config" / f"{SLUG}.json").read_text())
GUMROAD_URL = CONFIG["checkoutUrl"]
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-21"
PUBLISHED_ISO = "2026-12-18T00:00:00Z"

BRAND = "benthepythondev"
PRODUCT_NAME = CONFIG["name"]
PRICE_USD = CONFIG["priceUsd"]
PRICE_STR = f"{PRICE_USD:.2f}"
ARCHIVE = CONFIG["refreshArchive"]
ZIP_SIZE = f"{ARCHIVE['bytes']:,} bytes"
CSV_ROWS = CONFIG["datasetRows"]

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing Gumroad cover and all 30 sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "gumroad-threads-cover": "417915337a7a7a19",
    "cellwork-all-three-pin-01": "8684b2989a9a8a88",
    "cellwork-all-three-pin-02": "6b7f1d0d3d3e0e61",
    "cellwork-all-three-pin-03": "8880a783c29a5ac5",
    "cellwork-debt-pin-01": "9aa0b427a38c8ca2",
    "cellwork-debt-pin-02": "373f5f5d4f3f7761",
    "cellwork-debt-pin-03": "a6e08390d8da198a",
    "cellwork-trade-pin-01": "737a925fd9aeae8a",
    "cellwork-trade-pin-02": "333b4b3b661b4b47",
    "cellwork-trade-pin-03": "86808684a25b5939",
    "chrome-mv3-pin-01": "8cc4a6c0c8d8889a",
    "chrome-mv3-pin-02": "736f1f0f1f1d5961",
    "chrome-mv3-pin-03": "5d5e028282989884",
    "douyin-pin-01": "46c29809091a5ac4",
    "douyin-pin-02": "357d795937634b2d",
    "douyin-pin-03": "b6d68585b2b64d82",
    "ecom-pricing-pin-01": "991e65acaaa0a6ba",
    "ecom-pricing-pin-02": "52900923094c3543",
    "ecom-pricing-pin-03": "948474724fda66e2",
    "wholesaler-ops-pin-01": "92b0a4ea48888086",
    "wholesaler-ops-pin-02": "6b1f4e4f4f4b2d79",
    "wholesaler-ops-pin-03": "696f82929898b606",
    "snapchat-stories-pin-01": "8682b89d919a1a83",
    "snapchat-stories-pin-02": "616d715977638c29",
    "snapchat-stories-pin-03": "86a28784849a9a03",
    "tech-stack-pin-01": "5567f2964b96b459",
    "tech-stack-pin-02": "737f1d0d1f4b4b24",
    "tech-stack-pin-03": "998a8282305b6766",
    "yahoo-finance-pin-01": "4659455ddcdc0d05",
    "yahoo-finance-pin-02": "8cb282a4a090c984",
    "yahoo-finance-pin-03": "59194c78796565cc",
}

# Render the reviewed files, including the actual n8n code, without a second
# implementation of the comparison rules or a hand-written sample dataset.
archive_path = ROOT / "products" / SLUG / "files" / ARCHIVE["name"]
if hashlib.sha256(archive_path.read_bytes()).hexdigest() != ARCHIVE["sha256"]:
    raise ValueError("V2 archive differs from the reviewed release")
with zipfile.ZipFile(archive_path) as bundle:
    FILES = {name: bundle.read(name).decode() for name in ARCHIVE["files"]}

WORKFLOW_JSON_TEXT = FILES[CONFIG["workflowFilename"]]
NODES = {node["name"]: node for node in json.loads(WORKFLOW_JSON_TEXT)["nodes"]}
PROCESS_CODE = NODES[CONFIG["processNodeName"]]["parameters"]["jsCode"]
SAMPLE_CODE = NODES[CONFIG["sampleNodeName"]]["parameters"]["jsCode"]
CSV_TEXT = FILES[f"{SLUG}_sample_{CSV_ROWS}.csv"]
SAMPLE_CSV_ROWS = list(csv.DictReader(CSV_TEXT.splitlines()))[:12]
OUTPUT_TEXT = FILES[f"{SLUG}_expected_output.json"]
CALCULATOR_TEXT = FILES[f"{SLUG}_calculator.csv"]
NOTION_BLUEPRINT_TEXT = FILES["NOTION_TEMPLATE.md"]
PLAYBOOK_TEXT = FILES["PLAYBOOK.md"]
DESCRIPTION = (
    "Compare two Threads exports offline in n8n. Find new and edited posts, "
    "skip duplicate snapshots and remove author handles from the report."
)
GUIDE_TITLE = "How to compare Threads post snapshots in n8n"
FAQ = [
    ("Does this workflow collect posts from Threads?",
     "No. Run the synthetic example offline, then supply two dated exports you have permission to use."),
    ("What if a post appears twice on one day?",
     "The workflow counts exact repeats once. If the version or edit time differs for the same post and date, "
     "it stops so you can resolve the conflict."),
    ("Where do author handles go?",
     "The source CSV still contains handles. The report omits them and keeps the post IDs, versions and edit times. "
     "Review those fields before sharing the report."),
    ("Which ZIP should I open?",
     f"Start with {ARCHIVE['name']} ({ZIP_SIZE}). The original archive is kept separately for reference."),
]

# Verified Dec 18, 2026 live pricing from sproutsocial.com/pricing/ and brand24.com/pricing/
COMPETITORS: list[dict[str, str]] = [
    {
        "tool": "Threads User Posts Ops Pack",
        "billing": f"${PRICE_USD} one-time ZIP",
        "year1": f"${PRICE_USD}",
        "limits": "Offline 3-node n8n JSON, 400-row 5-col CSV, Notion views, ROI sheet; bring your own export or collector",
    },
    {
        "tool": "Brand24 Individual",
        "billing": "$199/mo billed annually",
        "year1": "$2,388",
        "limits": "3 keywords, 2K mentions/mo, 1 user, 12h update cadence (verified Dec 18, 2026 at brand24.com/pricing/)",
    },
    {
        "tool": "Sprout Social Standard",
        "billing": "$199/seat/mo billed annually",
        "year1": "$2,388",
        "limits": "5 social profiles, 1 seat; no API or spike alerts (verified Dec 18, 2026 at sproutsocial.com/pricing/)",
    },
    {
        "tool": "Sprout Social Professional",
        "billing": "$299/seat/mo billed annually",
        "year1": "$3,588",
        "limits": "Unlimited profiles, competitor insights; still per-seat annual contract",
    },
    {
        "tool": "Brand24 Pro / Sprout Advanced",
        "billing": "$399/mo billed annually",
        "year1": "$4,788",
        "limits": "Brand24 Pro (12 keywords, 40K mentions) or Sprout Advanced ($399/seat with Sprout API + Spike Alerts)",
    },
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "threads-posts-ops-pin-01-change-spine",
        "stem": "pin-threads-change-spine-2x3",
        "rich_pin_type": "product",
        "title": "Review Threads post edits without sharing handles",
        "pinTitle": "Review Threads post edits without sharing handles",
        "description": f"Compare two dated snapshots in n8n. The ${PRICE_USD} V2 pack includes 400 synthetic rows and a two-post reference report.",
        "alt": "POST-101 changes from v1 to v2 and POST-102 appears for the first time. One duplicate is suppressed.",
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_threads_change_spine",
        "custom_label_0": "threads_posts_ops",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "threads-posts-ops-pin-02-n8n-flow",
        "stem": "pin-threads-n8n-flow-2x3",
        "rich_pin_type": "article",
        "title": "How to compare Threads post snapshots in n8n",
        "pinTitle": "How to compare Threads post snapshots in n8n",
        "description": "Run the offline sample and check the new and edited posts against the included JSON. No API credentials required.",
        "alt": "Three n8n nodes run the sample, load four snapshots and produce two results without author handles.",
        "link": f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_threads_n8n_flow",
        "custom_label_0": "n8n_setup_guide",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "threads-posts-ops-pin-03-year1-cost",
        "stem": "pin-threads-year1-cost-2x3",
        "rich_pin_type": "product",
        "title": "What does offline Threads review cost?",
        "pinTitle": "What does offline Threads review cost?",
        "description": f"Compare the one-time ${PRICE_USD} pack with hosted monitoring. Use measured time savings to estimate costs.",
        "alt": "First-year cost comparison and a worked example using 600 rows and one minute saved per row.",
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_threads_year1_cost#compare",
        "custom_label_0": "year1_cost_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]


def dhash(image_path: Path) -> str:
    """Compute 64-bit horizontal gradient dHash as 16-char lowercase hex."""
    with Image.open(image_path) as im:
        g = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(g.get_flattened_data()) if hasattr(g, "get_flattened_data") else list(g.getdata())
    bits = []
    for y in range(8):
        for x in range(8):
            bits.append("1" if px[y * 9 + x] > px[y * 9 + x + 1] else "0")
    return f"{int(''.join(bits), 2):016x}"


def hamming(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_sample_csv_text() -> str:
    return "\n".join(CSV_TEXT.splitlines()[:13]) + "\n"


def compute_playbook_roi(
    monthly_records: float = 400.0,
    hourly_rate: float = 65.0,
    minutes_saved: float = 0.0,
    monthly_cost: float = 0.0,
    pack_price: float = float(PRICE_USD),
) -> dict[str, float]:
    """Mirror threads-user-posts-ops-pack_calculator.csv and threads_ops.py payback."""
    hours_saved = round((monthly_records * minutes_saved) / 60.0, 2)
    labor_savings = round(hours_saved * hourly_rate, 2)
    net_monthly = round(labor_savings - monthly_cost, 2)
    payback_days = round((pack_price / net_monthly) * 30.0, 2) if net_monthly > 0 else 0.0
    year1_net = round((net_monthly * 12.0) - pack_price, 2)
    return {
        "hours_saved_per_month": hours_saved,
        "labor_savings_per_month_usd": labor_savings,
        "net_monthly_savings_usd": net_monthly,
        "payback_days": payback_days,
        "year1_net_after_pack_usd": year1_net,
    }


def _pinterest_save_url(pin: dict[str, Any]) -> str:
    params = urllib.parse.urlencode(
        {
            "url": pin["link"],
            "media": f"{CANONICAL}{pin['stem']}.png",
            "description": f"{pin['pinTitle']} | {pin['description']}",
        }
    )
    return f"https://www.pinterest.com/pin/create/button/?{params}"


def _font_links() -> str:
    return (
        '  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        'family=Archivo:wght@600;700;800&family=IBM+Plex+Mono:wght@400;500;600;700&'
        'family=Source+Sans+3:wght@400;500;600;700&display=swap">'
    )


def _pin_1_html() -> str:
    """Pin 1 (1400x2100): Crisp white newsprint + deep cobalt vertical Thread-Spine Spec Sheet."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
{_font_links()}
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 1400px; height: 2100px; overflow: hidden;
      background: #FFFFFF; color: #11161F;
      font-family: 'Source Sans 3', system-ui, sans-serif;
      display: flex; flex-direction: column;
    }}
    .top-bar {{
      background: #174BE6; color: #FFFFFF;
      padding: 40px 76px;
      display: flex; justify-content: space-between; align-items: center;
    }}
    .brand {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 32px;
      letter-spacing: -0.02em;
    }}
    .price-pill {{
      background: #FFFFFF; color: #11161F;
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 36px;
      padding: 12px 28px;
    }}
    .canvas {{
      flex: 1; padding: 62px 76px 52px;
      display: flex; flex-direction: column; justify-content: space-between;
    }}
    h1 {{
      font-family: 'Archivo', sans-serif; font-weight: 800;
      font-size: 86px; line-height: 0.98; letter-spacing: -0.035em;
      color: #11161F; max-width: 17ch;
    }}
    .lead {{
      margin-top: 24px; font-size: 32px; line-height: 1.38; color: #3E4858;
      max-width: 38ch; font-weight: 500;
    }}
    .thread-log {{
      margin-top: 44px; background: #F3F5F8; padding: 40px 44px;
    }}
    .log-title {{
      font-family: 'Archivo', sans-serif; font-weight: 700; font-size: 27px;
      color: #11161F; margin-bottom: 28px;
      display: flex; justify-content: space-between; align-items: baseline;
    }}
    .log-title span {{
      font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #174BE6;
    }}
    .spine-rows {{
      position: relative; padding-left: 64px;
      display: flex; flex-direction: column; gap: 22px;
    }}
    .spine-rows::before {{
      content: ""; position: absolute; left: 20px; top: 34px; bottom: 34px;
      width: 5px; background: #11161F;
    }}
    .event-row {{
      position: relative; background: #FFFFFF;
      display: grid; grid-template-columns: 230px 1fr 180px 180px;
      align-items: center; gap: 18px;
      padding: 26px 28px;
      font-size: 24px;
    }}
    .event-row::before {{
      content: ""; position: absolute; left: -60px; top: 50%; transform: translateY(-50%);
      width: 34px; height: 34px; border-radius: 50%;
      background: #FFFFFF; border: 5px solid #11161F; z-index: 2;
    }}
    .event-row.is-up::before {{ background: #0B6E4F; border-color: #0B6E4F; }}
    .event-row.is-new::before {{ background: #174BE6; border-color: #174BE6; }}
    .mono {{ font-family: 'IBM Plex Mono', monospace; font-variant-numeric: tabular-nums; }}
    .ts {{ color: #3E4858; font-size: 20px; }}
    .val {{ font-weight: 700; font-size: 32px; text-align: right; color: #11161F; }}
    .delta {{
      text-align: center; font-weight: 700; font-size: 23px;
      padding: 10px 14px; color: #FFFFFF;
    }}
    .delta.base {{ background: #3E4858; }}
    .delta.up {{ background: #0B6E4F; }}
    .delta.down {{ background: #B42318; }}
    .manifest {{
      margin-top: 40px;
      display: grid; grid-template-columns: 1fr 1fr; gap: 24px;
    }}
    .file-block {{
      background: #0E131B; color: #FFFFFF; padding: 32px 34px;
    }}
    .file-block.light {{
      background: #F3F5F8; color: #11161F;
    }}
    .file-name {{
      font-family: 'IBM Plex Mono', monospace; font-size: 23px; font-weight: 600;
      margin-bottom: 10px;
    }}
    .file-block.light .file-name {{ color: #174BE6; }}
    .file-desc {{ font-size: 24px; line-height: 1.38; opacity: 0.92; }}
    .trust-strip {{
      margin-top: 34px; padding: 26px 32px;
      background: #EDF3FF; color: #11161F;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'Archivo', sans-serif; font-weight: 700; font-size: 24px;
    }}
    .trust-strip span {{ color: #174BE6; font-family: 'IBM Plex Mono', monospace; font-size: 21px; }}
    .footer {{
      background: #0E131B; color: #FFFFFF;
      padding: 36px 76px;
      display: flex; justify-content: space-between; align-items: center;
    }}
    .foot-url {{
      font-family: 'IBM Plex Mono', monospace; font-size: 23px; font-weight: 600;
    }}
    .foot-note {{ font-size: 23px; color: #9DB8FF; font-weight: 600; }}
  </style>
</head>
<body>
  <div class="top-bar">
    <div class="brand">Listingrail Packs / Threads User Posts Ops Pack</div>
    <div class="price-pill">${PRICE_USD} ONCE</div>
  </div>
  <div class="canvas">
    <div>
      <h1>What changed in your Threads posts?</h1>
      <p class="lead">
        Compare two exports in n8n. Find edits and new posts, count duplicates
        and leave author handles out of the report.
      </p>

      <div class="thread-log">
        <div class="log-title">
          Post history
          <span>One duplicate skipped</span>
        </div>
        <div class="spine-rows">
          <div class="event-row">
            <div class="mono ts">Dec 18, 08:00 UTC</div>
            <div>First snapshot</div>
            <div class="mono val">POST-101</div>
            <div class="mono delta base">v1</div>
          </div>
          <div class="event-row is-up">
            <div class="mono ts">Dec 19, 07:30 UTC</div>
            <div>One repeat skipped</div>
            <div class="mono val">POST-101</div>
            <div class="mono delta up">v2 edit</div>
          </div>
          <div class="event-row is-new">
            <div class="mono ts">Dec 19, 09:00 UTC</div>
            <div>First appearance</div>
            <div class="mono val">POST-102</div>
            <div class="mono delta up">v1 new</div>
          </div>
        </div>
      </div>

      <div class="manifest">
        <div class="file-block">
          <div class="file-name">V2 n8n workflow</div>
          <div class="file-desc">Run manually and compare both results with the reference JSON.</div>
        </div>
        <div class="file-block light">
          <div class="file-name">400 synthetic rows</div>
          <div class="file-desc">Practice with post IDs, handles, edit times, versions and dates.</div>
        </div>
        <div class="file-block light">
          <div class="file-name">Notion blueprint</div>
          <div class="file-desc">Review new posts, edits and suppressed duplicates separately.</div>
        </div>
        <div class="file-block">
          <div class="file-name">Calculator and playbook</div>
          <div class="file-desc">Estimate costs with your own measured time per row.</div>
        </div>
      </div>
    </div>

    <div class="trust-strip">
      <div>No Meta credentials required</div>
      <span>6 files in the V2 ZIP</span>
    </div>
  </div>
  <div class="footer">
    <div class="foot-url">listingrail.com/packs/threads-user-posts-ops-pack/</div>
    <div class="foot-note">Free 12-row CSV online</div>
  </div>
</body>
</html>
"""


def _pin_2_html() -> str:
    """Pin 2 (1400x2100): Deep carbon-slate technical 3-node n8n + MIT CLI architecture poster."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
{_font_links()}
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 1400px; height: 2100px; overflow: hidden;
      background: #0E131B; color: #F5F7FA;
      font-family: 'Source Sans 3', system-ui, sans-serif;
      display: flex; flex-direction: column;
      padding: 72px 80px;
    }}
    .head-row {{
      display: flex; justify-content: space-between; align-items: baseline;
      padding-bottom: 32px; border-bottom: 3px solid #243044;
    }}
    .head-title {{
      font-family: 'Archivo', sans-serif; font-weight: 700; font-size: 28px; color: #9DB8FF;
    }}
    .head-right {{
      font-family: 'IBM Plex Mono', monospace; font-size: 24px; color: #C5D0E0;
    }}
    h1 {{
      margin-top: 42px;
      font-family: 'Archivo', sans-serif; font-weight: 800;
      font-size: 74px; line-height: 1.02; letter-spacing: -0.03em;
      color: #FFFFFF; max-width: 22ch;
    }}
    .sub {{
      margin-top: 20px; font-size: 29px; line-height: 1.4; color: #C5D0E0;
      max-width: 42ch;
    }}
    .pipeline {{
      margin-top: 46px; display: flex; flex-direction: column; gap: 22px;
    }}
    .node {{
      background: #172030; padding: 34px 40px;
      display: grid; grid-template-columns: 110px 1fr; gap: 28px; align-items: start;
    }}
    .node.focus {{
      background: #174BE6; color: #FFFFFF;
    }}
    .node-num {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 56px;
      line-height: 1; color: #7EA5FF;
    }}
    .node.focus .node-num {{ color: #FFFFFF; }}
    .node h2 {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 34px;
      margin-bottom: 10px; color: #FFFFFF;
    }}
    .node p {{ font-size: 24px; line-height: 1.4; color: #D7E0EE; }}
    .node.focus p {{ color: #FFFFFF; }}
    .code-strip {{
      margin-top: 16px; background: #0A0E14; padding: 16px 22px;
      font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #9DB8FF;
    }}
    .connector {{
      margin-left: 52px; width: 4px; height: 24px; background: #4C7AF7;
    }}
    .bottom-grid {{
      margin-top: 42px; display: grid; grid-template-columns: 1fr 1fr; gap: 28px;
    }}
    .comp-box {{
      background: #151C28; padding: 34px 36px;
    }}
    .comp-box h3 {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 28px;
      color: #FFFFFF; margin-bottom: 12px;
    }}
    .comp-box p {{
      font-size: 23px; line-height: 1.42; color: #C5D0E0;
    }}
    .comp-box code {{
      display: block; margin-top: 16px;
      font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #7EA5FF;
    }}
    .verify-bar {{
      margin-top: 32px; background: #1B2538; padding: 26px 34px;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'IBM Plex Mono', monospace; font-size: 21px; color: #FFFFFF;
    }}
    .verify-bar span {{ color: #7EA5FF; }}
    .foot {{
      margin-top: auto; padding-top: 32px; border-top: 3px solid #243044;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #9DB8FF;
    }}
  </style>
</head>
<body>
  <div class="head-row">
    <div class="head-title">Offline n8n Setup Blueprint</div>
    <div class="head-right">Zero API Keys Needed</div>
  </div>

  <h1>Compare Threads posts in n8n.</h1>
  <p class="sub">
    Run four snapshots through the workflow. Verify two results with no author handles.
  </p>

  <div class="pipeline">
    <div class="node">
      <div class="node-num">N1</div>
      <div>
        <h2>Run example (Manual Trigger)</h2>
        <p>Leave the workflow inactive. Start the example manually without credentials.</p>
      </div>
    </div>
    <div class="connector"></div>
    <div class="node">
      <div class="node-num">N2</div>
      <div>
        <h2>Sample post snapshots</h2>
        <p>Two dates, two post IDs and one repeated row.</p>
        <div class="code-strip">POST-101 v1, POST-101 v2 (twice), POST-102 v1</div>
      </div>
    </div>
    <div class="connector"></div>
    <div class="node focus">
      <div class="node-num">N3</div>
      <div>
        <h2>Diff posts, suppress duplicates &amp; redact authors</h2>
        <p>POST-101 changed from v1 to v2. POST-102 is new. Neither result contains an author handle.</p>
      </div>
    </div>
  </div>

  <div class="bottom-grid">
    <div class="comp-box">
      <h3>Notion views</h3>
      <p>Use the blueprint to build New Posts, Edited Posts and Duplicate Suppression.</p>
      <code>Manual review</code>
    </div>
    <div class="comp-box">
      <h3>Reference output</h3>
      <p>Compare the two results with the expected output JSON in the V2 ZIP.</p>
      <code>author_redacted: true</code>
    </div>
  </div>

  <div class="verify-bar">
    <div>4 snapshots in, 2 changes out</div>
    <span>OFFLINE DRY RUN</span>
  </div>

  <div class="foot">
    <span>listingrail.com/packs/threads-user-posts-ops-pack/guide/</span>
    <span>${PRICE_USD} one-time ZIP</span>
  </div>
</body>
</html>
"""


def _pin_3_html() -> str:
    """Pin 3 (1400x2100): Split High-Contrast Year-1 Software Cost Benchmark Poster."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
{_font_links()}
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 1400px; height: 2100px; overflow: hidden;
      background: #F3F5F8; color: #11161F;
      font-family: 'Source Sans 3', system-ui, sans-serif;
      display: flex; flex-direction: column;
    }}
    .hero-slab {{
      background: #11161F; color: #FFFFFF;
      padding: 68px 80px 64px;
    }}
    .slab-meta {{
      font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #9DB8FF;
      margin-bottom: 24px;
    }}
    h1 {{
      font-family: 'Archivo', sans-serif; font-weight: 800;
      font-size: 76px; line-height: 1.0; letter-spacing: -0.035em;
      max-width: 22ch;
    }}
    .big-compare {{
      margin-top: 34px; display: flex; gap: 48px; align-items: baseline;
    }}
    .ours-num {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 108px;
      color: #7EA5FF; line-height: 1;
    }}
    .vs-text {{
      font-size: 32px; color: #D7E0EE; max-width: 24ch; line-height: 1.3;
    }}
    .chart-wrap {{
      padding: 64px 80px 44px; flex: 1;
      display: flex; flex-direction: column; justify-content: space-between;
    }}
    .chart-title {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 34px;
      margin-bottom: 34px; color: #11161F;
    }}
    .bar-list {{ display: flex; flex-direction: column; gap: 30px; }}
    .bar-item {{ display: flex; flex-direction: column; gap: 10px; }}
    .bar-top {{
      display: flex; justify-content: space-between; align-items: baseline;
      font-size: 27px; font-weight: 700;
    }}
    .bar-sub {{ font-size: 21px; color: #3E4858; font-weight: 500; }}
    .bar-price {{
      font-family: 'IBM Plex Mono', monospace; font-weight: 700; font-size: 30px;
      font-variant-numeric: tabular-nums;
    }}
    .track {{
      width: 100%; height: 42px; background: #DCE3EE; position: relative;
    }}
    .fill {{ height: 100%; background: #3E4858; }}
    .fill.ours {{ background: #174BE6; min-width: 28px; }}
    .fill.high {{ background: #11161F; }}
    .roi-band {{
      margin-top: 44px; background: #FFFFFF; padding: 40px 44px;
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px;
    }}
    .roi-metric strong {{
      display: block; font-family: 'Archivo', sans-serif; font-weight: 800;
      font-size: 54px; color: #174BE6; line-height: 1.05;
    }}
    .roi-metric span {{
      display: block; margin-top: 10px; font-size: 22px; color: #3E4858; line-height: 1.3;
    }}
    .foot {{
      background: #174BE6; color: #FFFFFF;
      padding: 36px 80px;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'IBM Plex Mono', monospace; font-size: 22px; font-weight: 600;
    }}
  </style>
</head>
<body>
  <div class="hero-slab">
    <div class="slab-meta">Verified Dec 18, 2026 Annual Software Spend Benchmark</div>
    <h1>${PRICE_USD} once vs $2,388 to $4,788/yr social suites.</h1>
    <div class="big-compare">
      <div class="ours-num">${PRICE_USD}</div>
      <div class="vs-text">One-time Threads User Posts Ops Pack ZIP on Gumroad. No per-seat renewal.</div>
    </div>
  </div>

  <div class="chart-wrap">
    <div>
      <div class="chart-title">Year-1 cash spend comparison (USD)</div>
      <div class="bar-list">
        <div class="bar-item">
          <div class="bar-top">
            <span>Threads User Posts Ops Pack <span class="bar-sub">(one-time ZIP, self-owned n8n + CSV)</span></span>
            <span class="bar-price" style="color:#174BE6;">${PRICE_USD}</span>
          </div>
          <div class="track"><div class="fill ours" style="width: 2.4%;"></div></div>
        </div>

        <div class="bar-item">
          <div class="bar-top">
            <span>Brand24 Individual <span class="bar-sub">($199/mo billed annually, 3 keywords)</span></span>
            <span class="bar-price">$2,388/yr</span>
          </div>
          <div class="track"><div class="fill" style="width: 50%;"></div></div>
        </div>

        <div class="bar-item">
          <div class="bar-top">
            <span>Sprout Social Standard <span class="bar-sub">($199/seat/mo billed annually, 5 profiles)</span></span>
            <span class="bar-price">$2,388/yr</span>
          </div>
          <div class="track"><div class="fill" style="width: 50%;"></div></div>
        </div>

        <div class="bar-item">
          <div class="bar-top">
            <span>Sprout Social Professional <span class="bar-sub">($299/seat/mo billed annually)</span></span>
            <span class="bar-price">$3,588/yr</span>
          </div>
          <div class="track"><div class="fill" style="width: 75%;"></div></div>
        </div>

        <div class="bar-item">
          <div class="bar-top">
            <span>Brand24 Pro / Sprout Advanced <span class="bar-sub">($399/mo billed annually)</span></span>
            <span class="bar-price">$4,788/yr</span>
          </div>
          <div class="track"><div class="fill high" style="width: 100%;"></div></div>
        </div>
      </div>
    </div>

    <div class="roi-band">
      <div class="roi-metric">
        <strong>10.0 hrs</strong>
        <span>Example only. 600 rows at 1 minute saved per row</span>
      </div>
      <div class="roi-metric">
        <strong>2.95 days</strong>
        <span>Model payback period at $65/hr rate and $50/mo tool spend</span>
      </div>
      <div class="roi-metric">
        <strong>$7,141</strong>
        <span>Modeled Year-1 net savings after the ${PRICE_USD} one-time ZIP</span>
      </div>
    </div>
  </div>

  <div class="foot">
    <span>listingrail.com/packs/threads-user-posts-ops-pack/#compare</span>
    <span>Enter your own time and costs</span>
  </div>
</body>
</html>
"""


def _cover_html(preview: bool) -> str:
    """Square Gumroad artwork for release review. Rendering never updates a listing."""
    if preview:
        heading = "From four snapshots<br>to two changes"
        note = "Compare the two latest dates. Resolve conflicting versions before you continue."
        rows = [
            ("01", "Run example", "Manual trigger"),
            ("02", "Sample post snapshots", "4 rows"),
            ("03", "Compare posts and redact authors", "2 results"),
        ]
        foot = "New Posts, Edited Posts and Duplicate Suppression"
        caption = "Notion review views"
    else:
        heading = "Threads User Posts<br>Ops Pack"
        note = "Compare two exports offline in n8n. Review new and edited posts without sharing author handles."
        rows = [
            (r["post_id"], "Edited post" if r["event_type"] == "edited_post" else "New post",
             f'{r["previous_version"]} → {r["current_version"]}' if r["previous_version"] else r["current_version"])
            for r in json.loads(OUTPUT_TEXT)
        ]
        foot = f"{CSV_ROWS} synthetic rows, workflow, reference report, Notion blueprint, calculator and guide"
        caption = "Inside the V2 ZIP"
    report = "".join(f"<tr><th>{key}</th><td>{label}</td><td>{value}</td></tr>" for key, label, value in rows)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
{_font_links()}
<style>
  * {{ box-sizing:border-box }}
  body {{ margin:0; background:#0b211c; color:white; padding:118px; height:2000px;
         display:flex; flex-direction:column; justify-content:space-between;
         font: 68px/1.28 'Source Sans 3', sans-serif }}
  header {{ display:flex; justify-content:space-between; color:#7decc0; font-weight:600; font-size:54px }}
  h1 {{ font:800 158px/1.04 Archivo, sans-serif; letter-spacing:-5px; margin:0 0 48px }}
  p {{ margin:0; max-width:42ch }}
  table {{ width:100%; border-collapse:collapse; font-size:58px; background:#f4faf7; color:#0b211c }}
  td,th {{ text-align:left; padding:46px; border-bottom:3px solid #0b211c }}
  th {{ background:#38d39c; font:600 52px 'IBM Plex Mono', monospace }}
  td:last-child {{ text-align:right; white-space:nowrap; font-weight:700 }}
  footer {{ font-size:58px }}
  strong {{ display:block; font-size:48px; color:#7decc0; margin-bottom:14px }}
</style></head>
<body><header><span>{'Threads User Posts Ops Pack' if preview else 'Offline n8n workflow'}</span>
<span>${PRICE_USD} once</span></header>
<main><h1>{heading}</h1><p>{note}</p></main>
<table>{report}</table>
<footer><strong>{caption}</strong>{foot}</footer></body></html>"""


def _render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render the three pins and two square covers in one browser session."""
    posters = {
        PIN_SPECS[0]["stem"]: _pin_1_html(),
        PIN_SPECS[1]["stem"]: _pin_2_html(),
        PIN_SPECS[2]["stem"]: _pin_3_html(),
        "cover_hero": _cover_html(False),
        "workflow_preview": _cover_html(True),
    }
    render_script = """
const fs = require('fs');
const path = require('path');
let pw;
for (const p of ['playwright', '/home/paseo/.pw/node_modules/playwright', '/home/paseo/.pw/node_modules/playwright-core']) {
  try { pw = require(p); break; } catch {}
}
if (!pw) { console.error('Playwright not found'); process.exit(1); }
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
(async () => {
  const browser = await pw.chromium.launch({ headless: true, executablePath: process.env.PW_CHROME, args: ['--disable-dev-shm-usage'] });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1400, height: 2100 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    for (const job of jobs) {
      await page.setViewportSize(job.viewport);
      await page.goto('file://' + job.htmlPath, { waitUntil: 'networkidle', timeout: 30000 });
      await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
      if (job.square && await page.evaluate(() => document.body.scrollHeight > innerHeight || document.body.scrollWidth > innerWidth)) {
        throw new Error('Artwork exceeds square canvas: ' + job.stem);
      }
      await page.screenshot({ path: job.pngPath, fullPage: false });
    }
    await ctx.close();
  } finally {
    await browser.close();
  }
})();
"""
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        jobs = []
        for stem, markup in posters.items():
            html_path = tmp / f"{stem}.html"
            html_path.write_text(markup, encoding="utf-8")
            square = stem in ("cover_hero", "workflow_preview")
            destination = archive_path.parent.parent if square else out_dir
            width, height = (2000, 2000) if square else PNG_SIZE
            jobs.append({"stem": stem, "htmlPath": str(html_path), "square": square,
                         "viewport": {"width": width, "height": height},
                         "pngPath": str(destination / f"{stem}.png")})
        manifest_path = tmp / "jobs.json"
        manifest_path.write_text(json.dumps(jobs), encoding="utf-8")
        script_path = tmp / "render.js"
        script_path.write_text(render_script, encoding="utf-8")
        subprocess.run(["node", str(script_path), str(manifest_path)], check=True)

    meta: dict[str, dict[str, Any]] = {}
    for spec in PIN_SPECS:
        stem = spec["stem"]
        png_path = out_dir / f"{stem}.png"
        webp_path = out_dir / f"{stem}.webp"
        with Image.open(png_path) as im:
            rgb = im.convert("RGB")
            if rgb.size != PNG_SIZE:
                rgb = rgb.resize(PNG_SIZE, Image.Resampling.LANCZOS)
                rgb.save(png_path, format="PNG", optimize=True)
            small = rgb.resize(WEBP_SIZE, Image.Resampling.LANCZOS)
            quality = 82
            while quality >= 60:
                small.save(webp_path, format="WEBP", quality=quality, method=6)
                if webp_path.stat().st_size <= MAX_WEBP_BYTES:
                    break
                quality -= 6
        meta[stem] = {
            "pngBytes": png_path.stat().st_size,
            "webpBytes": webp_path.stat().st_size,
            "pngSha256": sha256_file(png_path),
            "webpSha256": sha256_file(webp_path),
            "dhash": dhash(png_path),
        }
    return meta


def _product_jsonld() -> str:
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "sku": SLUG,
                "description": DESCRIPTION,
                "brand": {"@type": "Brand", "name": BRAND},
                "category": "Software > Business & Productivity Software",
                "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
                "url": CANONICAL,
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": PRICE_STR,
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#software",
                "name": f"{PRODUCT_NAME} (V2 n8n workflow)",
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Cross-platform (n8n, Python 3.9+, Excel, Google Sheets, Notion)",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "offers": {
                    "@type": "Offer",
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "TechArticle",
                "@id": f"{CANONICAL}#article",
                "headline": "Threads User Posts Ops Pack: Offline 3-Node n8n Change-Review Kit and 400-Row CSV Schema",
                "description": (
                    "Technical reference, live 3-node n8n change simulator, ungated 12-row CSV mirror, and "
                    f"verified Year-1 cost comparison for the ${PRICE_USD} Threads User Posts Ops Pack."
                ),
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "datePublished": PUBLISHED_ISO,
                "dateModified": TODAY,
                "mainEntityOfPage": CANONICAL,
                "image": f"{CANONICAL}{PIN_SPECS[0]['stem']}.png",
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{CANONICAL}#breadcrumbs",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                ],
            },
            {
                "@type": "FAQPage",
                "@id": f"{CANONICAL}#faq",
                "mainEntity": [
                    {"@type": "Question", "name": question,
                     "acceptedAnswer": {"@type": "Answer", "text": answer}}
                    for question, answer in FAQ
                ],
            },
            *[
                {
                    "@type": "ImageObject",
                    "@id": f"{CANONICAL}#{p['id']}",
                    "name": p["title"],
                    "description": p["alt"],
                    "contentUrl": f"{CANONICAL}{p['stem']}.png",
                    "url": p["link"],
                    "width": PNG_SIZE[0],
                    "height": PNG_SIZE[1],
                    "encodingFormat": "image/png",
                    "creator": {"@type": "Person", "name": "Ben (benthepythondev)"},
                }
                for p in PIN_SPECS
            ],
        ],
    }
    return json.dumps(graph, indent=2)


def _guide_jsonld() -> str:
    pin2 = PIN_SPECS[1]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": GUIDE_TITLE,
                "description": PIN_SPECS[1]["description"],
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "datePublished": PUBLISHED_ISO,
                "dateModified": TODAY,
                "mainEntityOfPage": GUIDE_CANONICAL,
                "image": f"{CANONICAL}{pin2['stem']}.png",
            },
            {
                "@type": "TechArticle",
                "@id": f"{GUIDE_CANONICAL}#tech",
                "headline": "Threads post comparison and author redaction in n8n",
                "proficiencyLevel": "Intermediate",
                "dependencies": "n8n (self-hosted or cloud), optional Python 3.9+ for threads_ops.py CLI",
                "author": {"@type": "Person", "name": "Ben (benthepythondev)"},
                "datePublished": PUBLISHED_ISO,
                "dateModified": TODAY,
                "mainEntityOfPage": GUIDE_CANONICAL,
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{GUIDE_CANONICAL}#breadcrumbs",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                    {"@type": "ListItem", "position": 4, "name": "n8n Setup Guide", "item": GUIDE_CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "@id": f"{GUIDE_CANONICAL}#pin",
                "name": pin2["title"],
                "description": pin2["alt"],
                "contentUrl": f"{CANONICAL}{pin2['stem']}.png",
                "url": pin2["link"],
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            },
        ],
    }
    return json.dumps(graph, indent=2)


def build_product_html() -> str:
    """Build owned-domain Product Rich Pin landing page with Thread-Spine editorial design."""
    pin1 = PIN_SPECS[0]
    sample_csv_escaped = html.escape(build_sample_csv_text())
    workflow_escaped = html.escape(WORKFLOW_JSON_TEXT)
    notion_escaped = html.escape(NOTION_BLUEPRINT_TEXT).replace("—", "&mdash;")
    playbook_escaped = html.escape(PLAYBOOK_TEXT).replace("—", "&mdash;")
    calc_csv_escaped = html.escape(CALCULATOR_TEXT.replace("\r\n", "\n"))
    answers = "".join(
        f'<div class="faq-item"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>'
        for q, a in FAQ
    )

    pin_cards_html: list[str] = []
    for idx, pin in enumerate(PIN_SPECS):
        save_url = html.escape(_pinterest_save_url(pin))
        link_esc = html.escape(pin["link"])
        alt_esc = html.escape(pin["alt"])
        title_esc = html.escape(pin["title"])
        desc_esc = html.escape(pin["description"])
        loading_attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy" decoding="async"'
        kind_label = "Product Rich Pin (2:3)" if pin["rich_pin_type"] == "product" else "Article Rich Pin (2:3)"
        pin_cards_html.append(
            f"""        <article class="pin-item">
          <a class="pin-frame" href="{link_esc}">
            <picture>
              <source srcset="{pin['stem']}.webp" type="image/webp">
              <img src="{pin['stem']}.png" alt="{alt_esc}" width="1000" height="1500" {loading_attr}>
            </picture>
          </a>
          <div class="pin-body">
            <div class="pin-kind">{kind_label}</div>
            <h3>{title_esc}</h3>
            <p>{desc_esc}</p>
            <div class="pin-actions">
              <a class="btn-outline" href="{save_url}" target="_blank" rel="noopener">Save on Pinterest</a>
              <a class="text-link" href="{pin['stem']}.png">1400x2100 PNG</a>
              <a class="text-link" href="{pin['stem']}.webp">WebP</a>
            </div>
          </div>
        </article>"""
        )

    comp_rows_html = []
    for i, c in enumerate(COMPETITORS):
        cls = ' class="is-ours"' if i == 0 else ""
        comp_rows_html.append(
            f"            <tr{cls}><td><strong>{html.escape(c['tool'])}</strong></td>"
            f"<td>{html.escape(c['billing'])}</td>"
            f"<td class=\"num\">{html.escape(c['year1'])}</td>"
            f"<td>{html.escape(c['limits'])}</td></tr>"
        )

    sample_json = json.dumps(SAMPLE_CSV_ROWS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Threads User Posts Ops Pack (${PRICE_USD}): n8n Flow &amp; 400-Row CSV</title>
  <meta name="description" content="{DESCRIPTION}">
  <link rel="canonical" href="{CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">

  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="Threads User Posts Ops Pack (${PRICE_USD} once): 3-Node n8n Workflow &amp; 400-Row CSV">
  <meta property="og:description" content="{DESCRIPTION}">
  <meta property="og:image" content="{CANONICAL}{pin1['stem']}.png">
  <meta property="og:image:secure_url" content="{CANONICAL}{pin1['stem']}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1400">
  <meta property="og:image:height" content="2100">
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="{BRAND}">
  <meta property="product:retailer_item_id" content="{SLUG}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Threads User Posts Ops Pack (${PRICE_USD} once): n8n Workflow &amp; 400-Row CSV">
  <meta name="twitter:description" content="{DESCRIPTION}">
  <meta name="twitter:image" content="{CANONICAL}{pin1['stem']}.png">

  <link rel="icon" href="/favicon.ico">
{_font_links()}
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <script type="application/ld+json">
{_product_jsonld()}
  </script>
  <style>
    :root {{
      --ground: #FFFFFF;
      --surface: #F3F5F8;
      --deep: #0E131B;
      --deep-panel: #161E2C;
      --ink: #11161F;
      --ink-muted: #3E4858;
      --accent: #174BE6;
      --accent-hover: #1039B8;
      --pos: #0B6E4F;
      --neg: #B42318;
      --line: #D6DEE9;
      --font-display: 'Archivo', system-ui, sans-serif;
      --font-body: 'Source Sans 3', system-ui, sans-serif;
      --font-mono: 'IBM Plex Mono', ui-monospace, monospace;
      --max: 1240px;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--ground);
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 17px;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}
    ::selection {{ background: var(--accent); color: #FFFFFF; }}
    a {{ color: var(--accent); text-underline-offset: 3px; }}
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible {{
      outline: 3px solid var(--accent);
      outline-offset: 2px;
    }}
    .skip-link {{
      position: absolute; left: -9999px; top: 0;
      background: var(--deep); color: #FFFFFF; padding: 12px 18px; z-index: 100;
    }}
    .skip-link:focus {{ left: 16px; top: 16px; }}

    .wrap {{
      max-width: var(--max);
      margin: 0 auto;
      padding: 0 28px;
    }}

    /* Top navigation bar: flat, unblurred, zero pills */
    .site-nav {{
      border-bottom: 1px solid var(--line);
      background: var(--ground);
    }}
    .nav-inner {{
      max-width: var(--max);
      margin: 0 auto;
      padding: 18px 28px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      flex-wrap: wrap;
    }}
    .wordmark {{
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 19px;
      letter-spacing: -0.02em;
      color: var(--ink);
      text-decoration: none;
    }}
    .nav-links {{
      display: flex;
      align-items: center;
      gap: 24px;
      flex-wrap: wrap;
    }}
    .nav-links a {{
      color: var(--ink-muted);
      text-decoration: none;
      font-weight: 600;
      font-size: 15px;
    }}
    .nav-links a:hover {{ color: var(--ink); }}
    .nav-links a.btn-primary,
    .nav-links a.btn-primary:hover {{
      color: #FFFFFF;
    }}

    .btn-primary {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 46px;
      padding: 0 24px;
      background: var(--accent);
      color: #FFFFFF;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 16px;
      text-decoration: none;
      border: 0;
      cursor: pointer;
      transition: background-color 160ms ease, transform 120ms ease;
    }}
    .btn-primary:hover {{ background: var(--accent-hover); }}
    .btn-primary:active {{ transform: translateY(1px); }}

    .btn-secondary {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 46px;
      padding: 0 22px;
      background: var(--surface);
      color: var(--ink);
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 15px;
      text-decoration: none;
      border: 1px solid var(--line);
      cursor: pointer;
      transition: background-color 160ms ease;
    }}
    .btn-secondary:hover {{ background: #E5EBF3; }}

    .btn-outline {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 44px;
      padding: 0 16px;
      background: var(--ground);
      color: var(--ink);
      font-weight: 600;
      font-size: 14px;
      text-decoration: none;
      border: 1px solid var(--ink);
    }}
    .btn-outline:hover {{ background: var(--ink); color: #FFFFFF; }}

    /* Hero: Asymmetric editorial thesis + interactive Thread-Spine fragment */
    .hero {{
      padding: 64px 0 76px;
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
      gap: 56px;
      align-items: start;
    }}
    h1 {{
      margin: 0;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: clamp(34px, 4.1vw, 52px);
      line-height: 1.04;
      letter-spacing: -0.032em;
      color: var(--ink);
      text-wrap: balance;
      max-width: 22ch;
    }}
    .hero-lead {{
      margin: 22px 0 0;
      font-size: 19px;
      line-height: 1.5;
      color: var(--ink-muted);
      max-width: 54ch;
    }}
    .hero-actions {{
      margin-top: 28px;
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      align-items: center;
    }}
    .hero-specs {{
      margin-top: 32px;
      padding-top: 22px;
      border-top: 1px solid var(--line);
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 18px;
    }}
    .spec-val {{
      display: block;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 22px;
      color: var(--ink);
      font-variant-numeric: tabular-nums;
    }}
    .spec-label {{
      display: block;
      font-size: 14px;
      color: var(--ink-muted);
      margin-top: 2px;
    }}

    /* Bespoke visual motif: Interactive Vertical Thread Metric Spine */
    .spine-box {{
      background: var(--surface);
      padding: 28px 30px;
    }}
    .spine-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 22px;
    }}
    .spine-title {{
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 16px;
      color: var(--ink);
    }}
    .spine-toggles {{
      display: inline-flex;
      gap: 6px;
    }}
    .spine-btn:hover {{ border-color: var(--accent); }}
    .spine-btn {{
      min-height: 44px;
      padding: 0 12px;
      border: 1px solid var(--line);
      background: var(--ground);
      color: var(--ink);
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
    }}
    .spine-btn[aria-pressed="true"] {{
      background: var(--ink);
      color: #FFFFFF;
      border-color: var(--ink);
    }}
    .spine-node[hidden] {{ display: none; }}
    .spine-track {{
      position: relative;
      padding-left: 34px;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }}
    .spine-track::before {{
      content: "";
      position: absolute;
      left: 10px;
      top: 12px;
      bottom: 12px;
      width: 2px;
      background: var(--ink);
    }}
    .spine-node {{
      position: relative;
      background: var(--ground);
      padding: 16px 18px;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 8px 14px;
      align-items: center;
    }}
    .spine-node::before {{
      content: "";
      position: absolute;
      left: -30px;
      top: 22px;
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: var(--ground);
      border: 3px solid var(--ink);
    }}
    .spine-node[data-state="edited"]::before {{
      background: var(--pos);
      border-color: var(--pos);
    }}
    .spine-node[data-state="new"]::before {{
      background: var(--accent);
      border-color: var(--accent);
    }}
    .spine-node-ts {{
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-muted);
    }}
    .spine-node-val {{
      font-family: var(--font-mono);
      font-weight: 700;
      font-size: 20px;
      font-variant-numeric: tabular-nums;
      text-align: right;
    }}
    .spine-node-note {{
      font-size: 14px;
      color: var(--ink-muted);
    }}
    .spine-status {{
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 700;
      padding: 4px 8px;
      text-align: right;
    }}
    .spine-status.up {{ background: #E3F5EE; color: var(--pos); }}
    .spine-status.quiet {{ background: #EAEFF6; color: var(--ink-muted); }}
    .spine-foot {{
      margin-top: 18px;
      font-size: 14px;
      color: var(--ink-muted);
      display: flex;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}

    /* Sections: strong rhythm, alternating tonal bands */
    section {{ padding: 80px 0; }}
    .band-surface {{ background: var(--surface); }}
    .band-deep {{ background: var(--deep); color: #F2F5FA; }}
    .band-deep h2, .band-deep h3 {{ color: #FFFFFF; }}
    .band-deep p, .band-deep li {{ color: #C5D0E0; }}
    .band-deep a {{ color: #9DB8FF; }}

    h2 {{
      margin: 0 0 14px;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: clamp(26px, 3vw, 38px);
      line-height: 1.1;
      letter-spacing: -0.025em;
      max-width: 26ch;
      text-wrap: balance;
    }}
    .section-intro {{
      margin: 0 0 36px;
      max-width: 66ch;
      color: var(--ink-muted);
      font-size: 18px;
    }}
    .band-deep .section-intro {{ color: #C5D0E0; }}

    /* Simulator workbench */
    .sim-layout {{
      display: grid;
      grid-template-columns: 330px minmax(0, 1fr);
      gap: 32px;
      align-items: start;
    }}
    .sim-controls {{
      background: var(--ground);
      padding: 24px;
    }}
    .field {{ margin-bottom: 18px; }}
    .field:last-child {{ margin-bottom: 0; }}
    .field label {{
      display: block;
      font-weight: 600;
      font-size: 14px;
      margin-bottom: 6px;
      color: var(--ink);
    }}
    .field select, .field input {{
      width: 100%;
      min-height: 44px;
      padding: 8px 12px;
      font-family: var(--font-mono);
      font-size: 14px;
      color: var(--ink);
      background: var(--ground);
      border: 1px solid var(--line);
    }}
    .sim-output {{
      background: var(--ground);
      padding: 24px;
      overflow-x: auto;
    }}
    .sim-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 16px;
    }}
    .sim-summary {{
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 600;
      color: var(--ink);
    }}
    .sim-error {{
      background: #FCE8E6;
      color: var(--neg);
      padding: 14px 16px;
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 600;
      margin-bottom: 12px;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 15px;
    }}
    th, td {{
      text-align: left;
      padding: 12px 14px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    th {{
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 13px;
      color: var(--ink-muted);
    }}
    .num {{
      text-align: right;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }}

    /* Visual Pin Catalog */
    .pin-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 28px;
      align-items: start;
    }}
    .pin-item {{
      background: var(--surface);
      display: flex;
      flex-direction: column;
    }}
    .pin-frame {{
      display: block;
      background: #E6ECF4;
      overflow: hidden;
    }}
    .pin-frame img {{
      display: block;
      width: 100%;
      height: auto;
      aspect-ratio: 2 / 3;
    }}
    .pin-body {{
      padding: 22px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .pin-kind {{
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
      color: var(--accent);
    }}
    .pin-body h3 {{
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 19px;
      line-height: 1.25;
      color: var(--ink);
    }}
    .pin-body p {{
      margin: 0;
      font-size: 15px;
      color: var(--ink-muted);
      line-height: 1.5;
    }}
    .pin-actions {{
      margin-top: 8px;
      display: flex;
      align-items: center;
      gap: 14px;
      flex-wrap: wrap;
    }}
    .text-link {{
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 600;
    }}
    .feed-strip {{
      margin-top: 28px;
      padding: 18px 22px;
      background: var(--surface);
      display: flex;
      flex-wrap: wrap;
      gap: 18px;
      align-items: center;
      font-size: 15px;
    }}
    .feed-strip strong {{ font-family: var(--font-display); }}

    /* ZIP Artifact Inspector */
    .inspector-tabs {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
    }}
    .inspector-tabs [role="tab"] {{
      min-height: 44px;
      padding: 0 18px;
      background: var(--deep-panel);
      color: #C5D0E0;
      border: 1px solid #2A3548;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 14px;
      cursor: pointer;
    }}
    .inspector-tabs [role="tab"][aria-selected="true"] {{
      background: var(--accent);
      color: #FFFFFF;
      border-color: var(--accent);
    }}
    .inspector-panel {{
      background: var(--deep-panel);
      padding: 24px;
    }}
    .panel-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 14px;
      font-family: var(--font-mono);
      font-size: 13px;
      color: #9DB8FF;
    }}
    .copy-btn {{
      min-height: 44px;
      padding: 0 14px;
      background: #243044;
      color: #FFFFFF;
      border: 0;
      font-family: var(--font-mono);
      font-size: 13px;
      cursor: pointer;
    }}
    .copy-btn:hover {{ background: var(--accent); }}
    pre {{
      margin: 0;
      overflow-x: auto;
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.55;
      color: #E7EEF8;
      max-height: 420px;
    }}

    /* ROI & Cost Comparison */
    .compare-grid {{
      display: grid;
      grid-template-columns: 380px minmax(0, 1fr);
      gap: 36px;
      align-items: start;
    }}
    .roi-box {{
      background: var(--surface);
      padding: 26px;
    }}
    .roi-inputs {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
    }}
    .roi-results {{
      margin-top: 22px;
      padding-top: 18px;
      border-top: 1px solid var(--line);
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }}
    .roi-kpi strong {{
      display: block;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 26px;
      color: var(--accent);
      font-variant-numeric: tabular-nums;
    }}
    .roi-kpi span {{
      display: block;
      font-size: 13px;
      color: var(--ink-muted);
    }}
    .table-wrap {{ overflow-x: auto; }}
    tr.is-ours {{ background: #EDF3FF; }}

    /* Scope & FAQ */
    .two-col {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 44px;
      align-items: start;
    }}
    .scope-list {{
      margin: 0;
      padding-left: 20px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .faq-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 32px 44px;
    }}
    .faq-item h3 {{
      margin: 0 0 8px;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 19px;
      line-height: 1.3;
    }}
    .faq-item p {{
      margin: 0;
      color: var(--ink-muted);
      font-size: 16px;
    }}

    /* Footer */
    footer {{
      background: var(--deep);
      color: #C5D0E0;
      padding: 56px 0 48px;
    }}
    .foot-grid {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 32px;
      flex-wrap: wrap;
    }}
    .foot-brand {{
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 24px;
      color: #FFFFFF;
      margin-bottom: 10px;
    }}
    .foot-links {{
      display: flex;
      gap: 20px;
      flex-wrap: wrap;
      font-size: 15px;
    }}
    .foot-links a {{ color: #9DB8FF; text-decoration: none; }}
    .foot-links a:hover {{ text-decoration: underline; }}

    @media (max-width: 980px) {{
      .hero-grid, .sim-layout, .compare-grid, .two-col, .faq-grid {{
        grid-template-columns: 1fr;
      }}
      .pin-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap, .nav-inner {{ padding-left: 18px; padding-right: 18px; }}
      section {{ padding: 52px 0; }}
      .nav-inner {{ gap: 8px; padding-block: 12px; }}
      .nav-links {{ width: 100%; justify-content: space-between; gap: 8px; }}
      .nav-links a {{ display: inline-flex; align-items: center; min-height: 44px; }}
      .nav-links .btn-primary {{ padding-inline: 14px; }}
      .hero {{ padding: 32px 0 48px; }}
      .hero-actions > a {{ width: 100%; text-align: center; }}
      .hero-actions .text-link {{ line-height: 44px; }}
      .spine-box, .sim-controls, .sim-output {{ padding: 16px; }}
      .spine-node {{ padding: 12px; }}
      .sim-output thead {{ position: absolute; clip-path: inset(50%); width: 1px; height: 1px; overflow: hidden; }}
      .sim-output :is(table:not([hidden]), tbody) {{ display: block; }}
      .sim-output tr {{
        display: grid;
        grid-template-columns: 1fr auto auto;
        gap: 4px 12px;
        padding: 12px 0;
        border-top: 1px solid var(--line);
      }}
      .sim-output td {{ padding: 0; border: 0; }}
      .sim-output td:first-child {{ font-weight: 700; }}
      .sim-output td:nth-child(4) {{ grid-column: span 2; }}
      .sim-output td:nth-child(4)::before {{ content: "Duplicates skipped: "; }}
      .sim-output td:last-child::before {{ content: "Author: "; }}
      .sim-output td:nth-last-child(-n+2) {{ font-size: 14px; color: var(--ink-muted); }}
      .hero-specs {{ grid-template-columns: 1fr; gap: 12px; }}
      .roi-inputs {{ grid-template-columns: 1fr; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      html {{ scroll-behavior: auto; }}
      * {{ transition: none !important; }}
    }}
  </style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main">Skip to main content</a>

  <header class="site-nav">
    <div class="nav-inner">
      <a class="wordmark" href="/packs/">Listingrail Packs</a>
      <nav class="nav-links" aria-label="Primary">
        <a href="#simulator">Simulator</a>
        <a href="#visual-catalog">Posters</a>
        <a href="#compare">Costs</a>
        <a href="guide/">Guide</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get pack ${PRICE_USD}</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>See what changed in your Threads posts.</h1>
          <p class="hero-lead">
            Compare two dated exports offline in n8n. The Threads User Posts Ops Pack
            finds new posts and edits, skips duplicate rows and removes author handles
            from the report. Try the sample without a Meta account.
          </p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Threads Ops Pack (${PRICE_USD} once)</a>
            <a class="btn-secondary" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download free 12-row CSV</a>
            <a class="text-link" href="guide/">Read the n8n setup guide</a>
          </div>
          <div class="hero-specs">
            <div>
              <span class="spec-val">${PRICE_USD} once</span>
              <span class="spec-label">V2 ZIP and original archive</span>
            </div>
            <div>
              <span class="spec-val">400 rows</span>
              <span class="spec-label">Synthetic post snapshots</span>
            </div>
            <div>
              <span class="spec-val">3 n8n nodes</span>
              <span class="spec-label">Manual run, no API keys</span>
            </div>
          </div>
        </div>

        <aside class="spine-box" data-ui aria-label="Sample post history">
          <div class="spine-head">
            <div class="spine-title">Post history</div>
            <div class="spine-toggles" role="group" aria-label="Preview mode">
              <button class="spine-btn" data-mode="input" aria-pressed="true">Snapshots</button>
              <button class="spine-btn" data-mode="output" aria-pressed="false">Report</button>
            </div>
          </div>
          <div id="hero-spine" class="spine-track">
            <div class="spine-node" id="baseline">
              <div><div class="spine-node-ts">18 Dec, 08:00 UTC</div>POST-101</div>
              <div><div class="spine-node-val">v1</div><div class="spine-status quiet">Original</div></div>
            </div>
            <div class="spine-node" data-state="edited">
              <div><div class="spine-node-ts">19 Dec, 07:30 UTC</div>POST-101
                <div class="spine-node-note">1 duplicate skipped</div></div>
              <div><div class="spine-node-val">v1 → v2</div><div class="spine-status up">Edited</div></div>
            </div>
            <div class="spine-node" data-state="new">
              <div><div class="spine-node-ts">19 Dec, 09:00 UTC</div>POST-102</div>
              <div><div class="spine-node-val">v1</div><div class="spine-status quiet">New</div></div>
            </div>
          </div>
          <div class="spine-foot">
            <span id="hero-spine-summary" aria-live="polite">4 rows across 2 dates</span>
            <a href="#simulator">Try the sample</a>
          </div>
        </aside>
      </div>
    </section>

    <section id="simulator" class="band-surface">
      <div class="wrap">
        <h2>Check the redacted post report</h2>
        <p class="section-intro">
          This demo runs the V2 comparison code in your browser. Try a conflicting
          edit to see when the workflow stops, or compare the first 12 rows of the sample CSV.
        </p>
        <div class="sim-layout">
          <div class="sim-controls">
            <div class="field">
              <label for="sim-preset">Post snapshots</label>
              <select id="sim-preset">
                <option value="demo">Built-in example (4 rows)</option>
                <option value="sample12">Free CSV (12 rows)</option>
                <option value="unchanged">No changes</option>
                <option value="single">Only one date</option>
                <option value="conflict">Conflicting versions</option>
                <option value="invalid">Invalid edit time</option>
              </select>
            </div>
            <p>Each post can have one version per date. Identical repeats count once.</p>
          </div>
          <div class="sim-output" aria-live="polite">
            <div class="sim-bar">
              <div class="sim-summary" id="sim-summary"></div>
              <a class="text-link" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download 12 rows</a>
            </div>
            <div class="sim-error" id="sim-error" hidden></div>
            <div class="table-wrap">
              <table>
                <thead><tr>
                  <th>Post ID</th><th>Change</th><th>Version</th><th>Duplicates skipped</th><th>Author</th>
                </tr></thead>
                <tbody id="sim-rows"></tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="visual-catalog">
      <div class="wrap">
        <h2>Workflow reference sheets</h2>
        <p class="section-intro">Save the sample report, setup steps or cost comparison for later.</p>
        <div class="pin-grid">
{chr(10).join(pin_cards_html)}
        </div>
        <div class="feed-strip">
          <strong>Machine-readable feeds:</strong>
          <a href="pinterest-catalog.csv">pinterest-catalog.csv</a>
          <a href="catalog.xml">catalog.xml (RSS 2.0)</a>
          <a href="pinterest-catalog.json">pinterest-catalog.json</a>
          <a href="../{SLUG}.md">Markdown twin (.md)</a>
        </div>
      </div>
    </section>

    <section id="artifacts" class="band-deep">
      <div class="wrap">
        <h2>Inside the V2 ZIP</h2>
        <p class="section-intro">
          Open the V2 archive first ({ZIP_SIZE}, six files). Keep the original ZIP for reference.
          Preview the workflow, a 12-row excerpt and the two expected results below.
        </p>
        <div data-inspector>
          <div class="inspector-tabs" role="tablist" aria-label="ZIP artifacts">
            <button id="tab-workflow" role="tab" aria-selected="true" aria-controls="panel-workflow">3-Node n8n JSON</button>
            <button id="tab-csv" role="tab" aria-selected="false" aria-controls="panel-csv">Sample CSV</button>
            <button id="tab-output" role="tab" aria-selected="false" aria-controls="panel-output">Expected report</button>
            <button id="tab-notion" role="tab" aria-selected="false" aria-controls="panel-notion">Notion Blueprint</button>
            <button id="tab-roi" role="tab" aria-selected="false" aria-controls="panel-roi">ROI CSV Formulas</button>
            <button id="tab-playbook" role="tab" aria-selected="false" aria-controls="panel-playbook">Setup Playbook</button>
          </div>

          <div id="panel-workflow" role="tabpanel" class="inspector-panel">
            <div class="panel-bar">
              <span>Offline n8n workflow ({CONFIG["workflowKind"]} v{CONFIG["workflowVersion"]})</span>
              <button type="button" class="copy-btn" data-copy-target="code-workflow">Copy JSON</button>
            </div>
            <pre id="code-workflow">{workflow_escaped}</pre>
          </div>

          <div id="panel-csv" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>sample_observations.csv (12-row mirror of the 400-row 5-column schema)</span>
              <button type="button" class="copy-btn" data-copy-target="code-csv">Copy CSV</button>
            </div>
            <pre id="code-csv">{sample_csv_escaped}</pre>
          </div>
          <div id="panel-output" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>Two redacted results from the built-in example</span>
              <button type="button" class="copy-btn" data-copy-target="code-output">Copy JSON</button>
            </div>
            <pre id="code-output">{html.escape(OUTPUT_TEXT)}</pre>
          </div>

          <div id="panel-notion" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>New Posts, Edited Posts and Duplicate Suppression</span>
              <button type="button" class="copy-btn" data-copy-target="code-notion">Copy Markdown</button>
            </div>
            <pre id="code-notion">{notion_escaped}</pre>
          </div>

          <div id="panel-roi" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>threads-user-posts-ops-pack_calculator.csv (C6 = C2*C4/60, C7 = C6*C3-C5)</span>
              <button type="button" class="copy-btn" data-copy-target="code-roi">Copy CSV</button>
            </div>
            <pre id="code-roi">{calc_csv_escaped}</pre>
          </div>

          <div id="panel-playbook" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>Five steps to run the example and use your own exports</span>
              <button type="button" class="copy-btn" data-copy-target="code-playbook">Copy Playbook</button>
            </div>
            <pre id="code-playbook">{playbook_escaped}</pre>
          </div>
        </div>
      </div>
    </section>

    <section id="compare">
      <div class="wrap">
        <h2>Estimate your review costs</h2>
        <p class="section-intro">
          The spreadsheet assumes no time savings until you enter them. Use your measured
          minutes per row and monthly costs to estimate payback and first-year savings.
        </p>
        <div class="compare-grid">
          <div class="roi-box">
            <h3 style="margin:0 0 16px; font-family:var(--font-display); font-size:20px;">Spreadsheet formula workbench</h3>
            <div class="roi-inputs">
              <div class="field">
                <label for="roi-c2">Monthly rows</label>
                <input id="roi-c2" type="number" min="0" step="any" value="400">
              </div>
              <div class="field">
                <label for="roi-c3">Hourly rate ($)</label>
                <input id="roi-c3" type="number" min="0" step="any" value="65">
              </div>
              <div class="field">
                <label for="roi-c4">Minutes saved per row</label>
                <input id="roi-c4" type="number" min="0" step="any" value="0">
              </div>
              <div class="field">
                <label for="roi-c5">Monthly cost ($)</label>
                <input id="roi-c5" type="number" min="0" step="any" value="0">
              </div>
            </div>
            <div class="roi-results">
              <div class="roi-kpi">
                <strong id="roi-out-hours">0.0</strong>
                <span>Hours saved / month (C6)</span>
              </div>
              <div class="roi-kpi">
                <strong id="roi-out-net">$0</strong>
                <span>Net monthly savings (C7)</span>
              </div>
              <div class="roi-kpi">
                <strong id="roi-out-payback">N/A</strong>
                <span>Payback on ${PRICE_USD} ZIP</span>
              </div>
              <div class="roi-kpi">
                <strong id="roi-out-yr1">-${PRICE_USD}</strong>
                <span>Modeled Year-1 net</span>
              </div>
            </div>
          </div>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Option</th>
                  <th>Billing structure</th>
                  <th class="num">Year-1 Spend</th>
                  <th>Verified scope and limits</th>
                </tr>
              </thead>
              <tbody>
{chr(10).join(comp_rows_html)}
              </tbody>
            </table>
            <p style="margin-top:16px; font-size:14px; color:var(--ink-muted);">
              Competitor prices verified directly on December 18, 2026 from live pricing pages (brand24.com/pricing/ and sproutsocial.com/pricing/).
              Hosted SaaS plans include live social data collection and web UIs; this ${PRICE_USD} ZIP is a self-owned offline workflow kit where you supply your own CSV exports or collector.
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="band-surface">
      <div class="wrap two-col">
        <div>
          <h2>Free MIT companion CLI and API kit</h2>
          <p>
            The free Python starter analyzes engagement in raw exports. It uses a different schema.
            Map your data to the five V2 fields before running the n8n workflow.
          </p>
          <ul class="scope-list">
            <li>Source repo: <a href="{STARTER_REPO_URL}" target="_blank" rel="noopener">threads-user-posts-ops-pack-starter (MIT)</a></li>
            <li>Public Postman Collection v2.1: <a href="{POSTMAN_WORKSPACE_URL}" target="_blank" rel="noopener">benthepythondev0 Postman workspace</a></li>
            <li>Optional live collector (separate product): <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Apify Threads User Posts Scraper</a></li>
          </ul>
        </div>
        <div>
          <h2>Data and access</h2>
          <ul class="scope-list">
            <li>All 400 sample rows use synthetic posts and handles.</li>
            <li>No live Threads scraping, Meta API tokens, cookies, or third-party data licenses are included in the ZIP.</li>
            <li>Created independently with AI assistance and verified in code. No affiliation with Meta or Threads.</li>
            <li>Gumroad shows the current purchase terms at checkout.</li>
          </ul>
        </div>
      </div>
    </section>

    <section id="faq">
      <div class="wrap">
        <h2>Before you buy</h2>
        <div class="faq-grid">{answers}</div>
        <div style="margin-top:40px; display:flex; gap:16px; flex-wrap:wrap; align-items:center;">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Threads User Posts Ops Pack (${PRICE_USD} once)</a>
          <a class="btn-secondary" href="guide/">Open 3-node n8n setup guide</a>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap foot-grid">
      <div>
        <div class="foot-brand">Listingrail Ops Packs</div>
        <p style="margin:0; max-width:52ch; font-size:15px;">
          Built and maintained by Ben (benthepythondev). Verified {TODAY}. Support: benthepythondev0@gmail.com.
        </p>
      </div>
      <div class="foot-links">
        <a href="/packs/">All ops packs</a>
        <a href="guide/">Guide</a>
        <a href="../{SLUG}.md">Markdown twin</a>
        <a href="pinterest-catalog.csv">Catalog CSV</a>
        <a href="catalog.xml">Catalog XML</a>
        <a href="{GUMROAD_STOREFRONT}" target="_blank" rel="noopener">Gumroad store</a>
      </div>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script src="/api/public/capture/widget.js" defer></script>
  <script>
    (function () {{
      'use strict';
      const buttons = document.querySelectorAll('[data-mode]');
      buttons.forEach(button => button.addEventListener('click', () => {{
        const report = button.dataset.mode === 'output';
        buttons.forEach(b => b.setAttribute('aria-pressed', String(b === button)));
        document.getElementById('baseline').hidden = report;
        document.getElementById('hero-spine-summary').textContent = report
          ? '2 changes, author handles removed' : '4 rows across 2 dates';
      }}));

      // Embed only the reviewed ZIP's code. No evaluation of user-provided scripts.
      function sample() {{
        {SAMPLE_CODE}
      }}
      function compare($input) {{
        {PROCESS_CODE}
      }}
      const demo = sample().map(item => item.json);
      const presets = {{
        demo, sample12: {sample_json},
        unchanged: [demo[0], {{...demo[0], snapshot_date: demo[1].snapshot_date}}],
        single: demo.slice(0, 1),
        conflict: [...demo, {{...demo[1], text_version: 'v3'}}],
        invalid: [{{...demo[0], edit_timestamp: 'unknown'}}, demo[1]]
      }};
      const preset = document.getElementById('sim-preset');
      const rows = document.getElementById('sim-rows');
      const summary = document.getElementById('sim-summary');
      const error = document.getElementById('sim-error');
      function runSim() {{
        rows.replaceChildren();
        error.hidden = true;
        try {{
          const input = presets[preset.value];
          const report = compare({{all: () => input.map(json => ({{json}}))}});
          summary.textContent = report.length
            ? report.length + ' changes from ' + input.length + ' rows'
            : 'No new or edited posts';
          for (const {{json: item}} of report) {{
            const tr = rows.insertRow();
            const versions = item.previous_version
              ? item.previous_version + ' → ' + item.current_version : item.current_version;
            for (const value of [item.post_id, item.event_type === 'edited_post' ? 'Edited' : 'New',
                                 versions, item.duplicates_suppressed, item.author_redacted ? 'Redacted' : 'Visible']) {{
              tr.insertCell().textContent = value;
            }}
          }}
        }} catch (e) {{
          summary.textContent = 'Check the input';
          error.textContent = e.message;
          error.hidden = false;
        }}
        rows.closest('table').hidden = !rows.children.length;
      }}
      preset.addEventListener('change', runSim);
      runSim();

      // Raw-grid ROI formula workbench (C6 = C2*C4/60, C7 = C6*C3-C5)
      var c2 = document.getElementById('roi-c2');
      var c3 = document.getElementById('roi-c3');
      var c4 = document.getElementById('roi-c4');
      var c5 = document.getElementById('roi-c5');
      var outHrs = document.getElementById('roi-out-hours');
      var outNet = document.getElementById('roi-out-net');
      var outPay = document.getElementById('roi-out-payback');
      var outYr1 = document.getElementById('roi-out-yr1');

      function runRoi() {{
        var rec = Math.max(0, Number(c2.value) || 0);
        var rate = Math.max(0, Number(c3.value) || 0);
        var mins = Math.max(0, Number(c4.value) || 0);
        var cost = Math.max(0, Number(c5.value) || 0);
        var hours = (rec * mins) / 60;
        var net = (hours * rate) - cost;
        var yr1 = (net * 12) - {PRICE_USD};
        outHrs.textContent = hours.toFixed(1);
        outNet.textContent = (net < 0 ? '-$' : '$') + Math.round(Math.abs(net)).toLocaleString('en-US');
        outPay.textContent = net > 0 ? (({PRICE_USD} / net) * 30).toFixed(2) + ' days' : 'N/A';
        outYr1.textContent = (yr1 < 0 ? '-$' : '$') + Math.round(Math.abs(yr1)).toLocaleString('en-US');
      }}
      [c2, c3, c4, c5].forEach(function (inp) {{ inp.addEventListener('input', runRoi); }});
      runRoi();
    }})();
  </script>
</body>
</html>
"""


def build_guide_html() -> str:
    """Build owned-domain Article Rich Pin setup guide (/guide/)."""
    pin2 = PIN_SPECS[1]
    save_url = html.escape(_pinterest_save_url(pin2))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{GUIDE_TITLE}</title>
  <meta name="description" content="{DESCRIPTION}">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">

  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="{GUIDE_TITLE}">
  <meta property="og:description" content="{DESCRIPTION}">
  <meta property="og:image" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:secure_url" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1400">
  <meta property="og:image:height" content="2100">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Social &amp; Dev-Data Ops">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{TODAY}">
  <meta property="article:tag" content="n8n workflow">
  <meta property="article:tag" content="Threads post analytics">
  <meta property="article:tag" content="CSV change detection">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{GUIDE_TITLE}">
  <meta name="twitter:description" content="{DESCRIPTION}">
  <meta name="twitter:image" content="{CANONICAL}{pin2['stem']}.png">

  <link rel="icon" href="/favicon.ico">
{_font_links()}
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <script type="application/ld+json">
{_guide_jsonld()}
  </script>
  <style>
    :root {{
      --ground: #FFFFFF;
      --surface: #F3F5F8;
      --deep: #0E131B;
      --ink: #11161F;
      --ink-muted: #3E4858;
      --accent: #174BE6;
      --accent-hover: #1039B8;
      --line: #D6DEE9;
      --font-display: 'Archivo', system-ui, sans-serif;
      --font-body: 'Source Sans 3', system-ui, sans-serif;
      --font-mono: 'IBM Plex Mono', ui-monospace, monospace;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--ground);
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 17px;
      line-height: 1.62;
    }}
    a {{ color: var(--accent); text-underline-offset: 3px; }}
    .wrap {{ max-width: 1080px; margin: 0 auto; padding: 0 24px; }}
    .top-nav {{
      border-bottom: 1px solid var(--line);
      padding: 18px 0;
    }}
    .top-nav-inner {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
    }}
    .brand {{
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 18px;
      color: var(--ink);
      text-decoration: none;
    }}
    .nav-right {{
      display: flex;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
    }}
    .nav-right a {{ font-weight: 600; font-size: 15px; text-decoration: none; }}
    .btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 44px; padding: 0 20px;
      background: var(--accent); color: #FFFFFF;
      font-family: var(--font-display); font-weight: 700; font-size: 15px;
      text-decoration: none;
    }}
    .btn-primary:hover {{ background: var(--accent-hover); }}

    .article-grid {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 320px;
      gap: 48px;
      padding-block: 52px 72px;
      align-items: start;
    }}
    .article-grid > * {{ min-width: 0; }}
    h1 {{
      margin: 0 0 16px;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: clamp(30px, 4vw, 48px);
      line-height: 1.06;
      letter-spacing: -0.03em;
      max-width: 22ch;
    }}
    .meta-line {{
      font-family: var(--font-mono);
      font-size: 13px;
      color: var(--ink-muted);
      margin-bottom: 24px;
      overflow-wrap: anywhere;
    }}
    h2 {{
      margin: 40px 0 12px;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 26px;
      line-height: 1.18;
    }}
    p {{ max-width: 66ch; margin: 0 0 16px; overflow-wrap: break-word; }}
    ol, ul {{ max-width: 66ch; padding-left: 22px; overflow-wrap: break-word; }}
    li {{ margin-bottom: 10px; }}
    pre {{
      background: var(--deep);
      color: #E7EEF8;
      padding: 20px;
      overflow-x: auto;
      max-width: 100%;
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.55;
      margin: 18px 0 24px;
    }}
    code {{
      font-family: var(--font-mono);
      font-size: 0.9em;
      overflow-wrap: anywhere;
    }}
    .aside-card {{
      background: var(--surface);
      padding: 20px;
      position: sticky;
      top: 24px;
    }}
    .aside-card img {{
      display: block;
      width: 100%;
      height: auto;
      aspect-ratio: 2 / 3;
      margin-bottom: 16px;
    }}
    .aside-actions {{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .btn-outline {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 44px; padding: 0 16px;
      border: 1px solid var(--ink); color: var(--ink);
      font-weight: 700; font-size: 14px; text-decoration: none;
    }}
    .btn-outline:hover {{ background: var(--ink); color: #FFFFFF; }}
    footer {{
      background: var(--deep);
      color: #C5D0E0;
      padding: 40px 0;
      font-size: 15px;
    }}
    footer a {{ color: #9DB8FF; }}
    @media (max-width: 860px) {{
      .article-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .aside-card {{ position: static; }}
      .wrap {{ padding-inline: 18px; }}
      .article-grid {{ padding-block: 32px 48px; }}
      .nav-right {{ gap: 6px 14px; }}
      .nav-right a {{ display: inline-flex; align-items: center; min-height: 44px; }}
      .nav-right .btn-primary {{ padding-inline: 12px; }}
      .top-nav-inner {{ gap: 6px; }}
    }}
  </style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>

  <header class="top-nav">
    <div class="wrap top-nav-inner">
      <a class="brand" href="../">Threads User Posts Ops Pack</a>
      <div class="nav-right">
        <a href="../#simulator">Simulator</a>
        <a href="../#visual-catalog">Posters</a>
        <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Free CSV</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get pack ${PRICE_USD}</a>
      </div>
    </div>
  </header>

  <main class="wrap article-grid">
    <article>
      <h1>{GUIDE_TITLE}</h1>
      <div class="meta-line">By Ben | Updated <time datetime="{TODAY}">21 Dec 2026</time></div>
      <p>Run the V2 workflow manually to find new and edited posts. Start with the four built-in rows.
        You can verify the report without API keys or a live Threads account.</p>

      <h2>1. Open the V2 archive</h2>
      <p>Unzip <code>{ARCHIVE["name"]}</code> ({ZIP_SIZE}, six files). Keep the original ZIP for reference.
        In n8n, use <strong>Import from File</strong> to open <code>{CONFIG["workflowFilename"]}</code>.
        Leave the workflow inactive.</p>
      <h2>2. Check both results</h2>
      <p>Start <strong>Run example</strong>. The <strong>{CONFIG["sampleNodeName"]}</strong> node passes four rows
        to <strong>{html.escape(CONFIG["processNodeName"])}</strong>.</p>
      <ul>
        <li><strong>POST-101</strong> changed from v1 to v2. One duplicate was suppressed.</li>
        <li><strong>POST-102</strong> is new at v1. No duplicates were suppressed.</li>
      </ul>
      <p>Compare the output with <code>{SLUG}_expected_output.json</code>. Both results should have
        <code>author_redacted: true</code> and omit <code>author_handle</code>.
        <a href="../#simulator">Try the same example in your browser</a>.</p>

      <h2>3. Compare two dates</h2>
      <p>Replace the sample node with a CSV reader that sends one item per row.
        Start with the <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">12-row excerpt</a>
        or the full 400-row synthetic CSV, then use an authorized export.</p>
      <ul>
        <li><code>post_id</code> identifies the same post across dates.</li>
        <li><code>author_handle</code> stays in your input. Protect the original CSV.</li>
        <li><code>edit_timestamp</code> records the edit time in ISO 8601 format.</li>
        <li><code>text_version</code> identifies the revision, such as v2.</li>
        <li><code>snapshot_date</code> is the observation day in YYYY-MM-DD format.</li>
      </ul>
      <p>The workflow compares the two latest snapshot dates. A change to either the version or edit
        time counts as an edit. Identical rows on one day count once. Resolve different versions or edit
        times for the same post on the same day before retrying. Unchanged and missing posts are omitted.</p>
      <h2>4. Review the report</h2>
      <p>Use the Notion blueprint to set up New Posts, Edited Posts and Duplicate Suppression.
        Import the calculator CSV with formulas enabled. Replace cells C2 through C5 with your own
        volumes, rates, time savings and costs. No live feed or automatic Notion sync is included.</p>
      <p>The separate <a href="{STARTER_REPO_URL}">MIT starter</a> and
        <a href="{POSTMAN_WORKSPACE_URL}">Postman collection</a> analyze engagement.
        Their input format differs from the V2 workflow.</p>
    </article>

    <aside class="aside-card">
      <picture>
        <source srcset="../{pin2['stem']}.webp" type="image/webp">
        <img src="../{pin2['stem']}.png" alt="{html.escape(pin2['alt'])}" width="1000" height="1500" fetchpriority="high">
      </picture>
      <div class="aside-actions">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Threads Ops Pack (${PRICE_USD})</a>
        <a class="btn-outline" href="{save_url}" target="_blank" rel="noopener">Save blueprint on Pinterest</a>
        <a class="btn-outline" href="../">Back to the pack</a>
      </div>
    </aside>
  </main>

  <footer>
    <div class="wrap" style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:16px;">
      <span>Threads User Posts Ops Pack Setup Guide | Listingrail ({TODAY})</span>
      <span><a href="../">Product page</a> | <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Sample CSV</a> | <a href="/packs/">All packs</a></span>
    </div>
  </footer>

  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    return f"""# {PRODUCT_NAME}

{DESCRIPTION}

[Product and simulator]({CANONICAL}) | [n8n guide]({GUIDE_CANONICAL}) | [12-row CSV]({SAMPLE_URL})
[Gumroad, ${PRICE_USD} once]({GUMROAD_URL})

Open `{ARCHIVE["name"]}` ({ZIP_SIZE}, six files). Keep the original ZIP for reference.

{PLAYBOOK_TEXT.rstrip()}
"""



def build_catalog_files(out_dir: Path, pin_meta: dict[str, dict[str, Any]]) -> None:
    """Write pinterest-catalog.csv, catalog.xml, and pinterest-catalog.json."""
    csv_path = out_dir / "pinterest-catalog.csv"
    fieldnames = [
        "id",
        "title",
        "description",
        "link",
        "image_link",
        "price",
        "availability",
        "condition",
        "brand",
        "google_product_category",
        "product_type",
        "custom_label_0",
        "custom_label_1",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for pin in PIN_SPECS:
            writer.writerow(
                {
                    "id": pin["id"],
                    "title": pin["title"],
                    "description": pin["description"],
                    "link": pin["link"],
                    "image_link": f"{CANONICAL}{pin['stem']}.png",
                    "price": f"{PRICE_STR} USD",
                    "availability": "in stock",
                    "condition": "new",
                    "brand": BRAND,
                    "google_product_category": "Software > Business & Productivity Software",
                    "product_type": "Digital Workflow Kits > Social & Dev-Data Ops",
                    "custom_label_0": pin["custom_label_0"],
                    "custom_label_1": pin["custom_label_1"],
                }
            )

    g_ns = "http://base.google.com/ns/1.0"
    ET.register_namespace("g", g_ns)
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{PRODUCT_NAME} - Pinterest Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        f"Owned-domain Pinterest Product and Article Rich Pin catalog for {PRODUCT_NAME} (${PRICE_USD} once)."
    )
    for pin in PIN_SPECS:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, f"{{{g_ns}}}id").text = pin["id"]
        ET.SubElement(item, "title").text = pin["title"]
        ET.SubElement(item, "description").text = pin["description"]
        ET.SubElement(item, "link").text = pin["link"]
        ET.SubElement(item, f"{{{g_ns}}}image_link").text = f"{CANONICAL}{pin['stem']}.png"
        ET.SubElement(item, f"{{{g_ns}}}price").text = f"{PRICE_STR} USD"
        ET.SubElement(item, f"{{{g_ns}}}availability").text = "in stock"
        ET.SubElement(item, f"{{{g_ns}}}condition").text = "new"
        ET.SubElement(item, f"{{{g_ns}}}brand").text = BRAND
        ET.SubElement(item, f"{{{g_ns}}}custom_label_0").text = pin["custom_label_0"]
        ET.SubElement(item, f"{{{g_ns}}}custom_label_1").text = pin["custom_label_1"]
    xml_tree = ET.ElementTree(rss)
    ET.indent(xml_tree, space="  ")
    xml_tree.write(out_dir / "catalog.xml", encoding="utf-8", xml_declaration=True)

    manifest = {
        "slug": SLUG,
        "productName": PRODUCT_NAME,
        "brand": BRAND,
        "priceUsd": PRICE_USD,
        "priceFormatted": f"${PRICE_USD}",
        "canonicalUrl": CANONICAL,
        "guideUrl": GUIDE_CANONICAL,
        "markdownTwinUrl": MD_URL,
        "sampleCsvUrl": SAMPLE_URL,
        "gumroadUrl": GUMROAD_URL,
        "starterRepoUrl": STARTER_REPO_URL,
        "postmanWorkspaceUrl": POSTMAN_WORKSPACE_URL,
        "apifyActorUrl": APIFY_ACTOR_URL,
        "generatedDate": TODAY,
        "zipSize": ZIP_SIZE,
        "pins": [
            {
                "id": pin["id"],
                "stem": pin["stem"],
                "richPinType": pin["rich_pin_type"],
                "title": pin["title"],
                "pinTitle": pin["pinTitle"],
                "description": pin["description"],
                "alt": pin["alt"],
                "link": pin["link"],
                "imageUrl": f"{CANONICAL}{pin['stem']}.png",
                "webpUrl": f"{CANONICAL}{pin['stem']}.webp",
                "pngSize": list(PNG_SIZE),
                "webpSize": list(WEBP_SIZE),
                **pin_meta[pin["stem"]],
            }
            for pin in PIN_SPECS
        ],
    }
    (out_dir / "pinterest-catalog.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def verify_artifacts(out_dir: Path) -> list[str]:
    """Verify all generated HTML, 2:3 PNG/WebP pins, dHash uniqueness, CSV/XML/JSON feeds, and MD twin."""
    errors: list[str] = []
    required = [
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
        out_dir / SAMPLE_FILENAME,
        out_dir / "pinterest-catalog.csv",
        out_dir / "catalog.xml",
        out_dir / "pinterest-catalog.json",
        MD_TWIN,
    ]
    for p in required:
        if not p.is_file():
            errors.append(f"Missing required artifact: {p}")
    if errors:
        return errors

    for stem in ("cover_hero", "workflow_preview"):
        artwork = archive_path.parent.parent / f"{stem}.png"
        if not artwork.is_file():
            errors.append(f"Missing cover: {artwork}")
        else:
            with Image.open(artwork) as image:
                if image.size != (2000, 2000):
                    errors.append(f"Wrong cover size: {artwork}")

    hashes: list[tuple[str, str]] = []
    for spec in PIN_SPECS:
        png = out_dir / f"{spec['stem']}.png"
        webp = out_dir / f"{spec['stem']}.webp"
        if not png.is_file():
            errors.append(f"Missing PNG: {png}")
            continue
        if not webp.is_file():
            errors.append(f"Missing WebP: {webp}")
            continue
        if webp.stat().st_size > MAX_WEBP_BYTES:
            errors.append(f"WebP exceeds {MAX_WEBP_BYTES} B: {webp.name} ({webp.stat().st_size} B)")
        with Image.open(png) as im:
            if im.size != PNG_SIZE:
                errors.append(f"PNG wrong size: {png.name} {im.size} != {PNG_SIZE}")
        with Image.open(webp) as im:
            if im.size != WEBP_SIZE:
                errors.append(f"WebP wrong size: {webp.name} {im.size} != {WEBP_SIZE}")
        dh = dhash(png)
        for ref_name, ref_dh in EXISTING_COVER_DHASHES.items():
            dist = hamming(dh, ref_dh)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"dHash collision ({dist} < {DHASH_MIN_DISTANCE}): {png.name} vs {ref_name}")
        for prev_name, prev_dh in hashes:
            dist = hamming(dh, prev_dh)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"dHash collision ({dist} < {DHASH_MIN_DISTANCE}): {png.name} vs {prev_name}")
        hashes.append((png.name, dh))

    for html_path in (out_dir / "index.html", out_dir / "guide" / "index.html"):
        txt = html_path.read_text(encoding="utf-8")
        if "benthepythondev00.github.io" in txt:
            errors.append(f"Forbidden github.io host in {html_path}")
        if GTM_ID not in txt:
            errors.append(f"Missing GTM {GTM_ID} in {html_path}")
        if GUMROAD_URL not in txt:
            errors.append(f"Missing Gumroad URL in {html_path}")
        if "\u2014" in txt or "\u2013" in txt:
            errors.append(f"Em/en dash found in {html_path}")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Preview generated files and math without writing")
    parser.add_argument("--write", action="store_true", help="Build and write all Rich Pin assets and catalog feeds")
    parser.add_argument("--verify", action="store_true", help="Verify already-built assets under packs/")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.dry_run:
        example = json.loads(OUTPUT_TEXT)
        roi = compute_playbook_roi()
        print(f"[DRY-RUN] Target pack: {PRODUCT_NAME} (${PRICE_USD}, {GUMROAD_URL})")
        print(f"[DRY-RUN] Output dir: {OUT_DIR}")
        print(f"[DRY-RUN] Canonical: {CANONICAL}")
        print(f"[DRY-RUN] Guide: {GUIDE_CANONICAL}")
        print(f"[DRY-RUN] Markdown twin: {MD_TWIN}")
        print(f"[DRY-RUN] Expected sample output: {len(example)} redacted changes")
        print(f"[DRY-RUN] Playbook ROI example: {json.dumps(roi)}")
        print(f"[DRY-RUN] 2:3 Pins to render (1400x2100 PNG + 1000x1500 WebP): {[p['stem'] for p in PIN_SPECS]}")
        return

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        pin_meta = _render_pins(OUT_DIR)
        (OUT_DIR / SAMPLE_FILENAME).write_text(build_sample_csv_text(), encoding="utf-8")
        (OUT_DIR / "index.html").write_text(build_product_html(), encoding="utf-8")
        (GUIDE_DIR / "index.html").write_text(build_guide_html(), encoding="utf-8")
        MD_TWIN.write_text(build_markdown_twin(), encoding="utf-8")
        build_catalog_files(OUT_DIR, pin_meta)
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print(f"WROTE & VERIFIED {SLUG} Rich Pins, 3x 2:3 PNG/WebP pins, sample CSV, feeds, and MD twin.")
        for stem, info in pin_meta.items():
            print(f"  {stem}: png={info['pngBytes']} B webp={info['webpBytes']} B dhash={info['dhash']}")
        return

    if args.verify:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print(f"VERIFY OK: {SLUG} artifacts clean.")


if __name__ == "__main__":
    main()
