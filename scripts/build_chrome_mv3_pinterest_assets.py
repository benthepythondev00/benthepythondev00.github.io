#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, Markdown twin, and Pinterest Catalog feeds (CSV, RSS/XML, JSON)
for the Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit
($39 Solo / $119 Team one-time, Gumroad /l/hwrbbv).

Generates under packs/chrome-extension-mv3-starter-kit/:
  - index.html                                (Owned-domain Product Rich Pin landing page)
  - guide/index.html                          (Owned-domain Article Rich Pin setup guide)
  - pinterest-catalog.csv                     (Pinterest Visual Catalog CSV feed)
  - catalog.xml                               (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                    (Structured catalog manifest + SHA256 + dHashes)
  - pin-mv3-stripe-architecture-2x3.png/.webp (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-cws-v2-ci-pipeline-2x3.png/.webp
  - pin-zero-cut-cost-benchmark-2x3.png/.webp
And Markdown twin:
  - packs/chrome-extension-mv3-starter-kit.md

Usage:
  python3 scripts/build_chrome_mv3_pinterest_assets.py --dry-run
  python3 scripts/build_chrome_mv3_pinterest_assets.py --write
  python3 scripts/build_chrome_mv3_pinterest_assets.py --verify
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
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SLUG = "chrome-extension-mv3-starter-kit"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
SAMPLE_REPO_URL = "https://github.com/benthepythondev00/mv3-stripe-license-lite"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/hwrbbv"
GUMROAD_PRODUCT_ID = "gumroad:QhckQjqR5V_BgZQpcIhHAA=="
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-17"
PUBLISHED_ISO = "2026-12-17T00:00:00Z"

PRODUCT_NAME = "Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit"
SHORT_NAME = "Chrome MV3 Direct Stripe & CWS v2 Starter Kit"
PRICE_USD = 39
PRICE_STR = "39.00"
TEAM_PRICE_USD = 119
ZIP_SIZE = "38.2 KB"
ZIP_FILENAME = "chrome-mv3-stripe-cws-starter-kit-v1.0.0.zip"

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing cover/preview and sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "bundle-snapchat-stories-ops-pack-hero": "6d4c79691e59613c",
    "bundle-snapchat-stories-ops-pack-preview": "2135b63736d23636",
    "ecom-pin-sku-audit-sheet": "991e65acaaa0a6ba",
    "ecom-pin-n8n-shopify-pipeline": "52900923094c3543",
    "ecom-pin-saas-cost-benchmark": "948474724fda66e2",
    "wholesaler-pin-deal-pipeline": "92b0a4ea48888086",
    "wholesaler-pin-workflow-architecture": "6b1f4e4f4f4b2d79",
    "wholesaler-pin-roi-comparison": "696f82929898b606",
    "yahoo-pin-ledger-schema": "4659455ddcdc0d05",
    "yahoo-pin-n8n-sync-architecture": "8cb282a4a090c984",
    "yahoo-pin-year1-cost-benchmark": "59194c78796565cc",
    "snapchat-pin-story-schema": "8682b89d919a1a83",
    "snapchat-pin-n8n-flow": "616d715977638c29",
    "snapchat-pin-year1-benchmark": "86a28784849a9a03",
}

# Verbatim MIT sample from products/chrome-extension-mv3-starter-kit/whop/sample/license-client-sample.ts
LICENSE_CLIENT_SAMPLE_TS = """// MIT License (extracted from benthepythondev00/mv3-stripe-license-lite)
// MV3 install-key generation, Stripe Payment Link tagging, and direct verification.

const KEY_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-";

export interface LiteVerifyResult {
  active: boolean;
  plan?: "monthly" | "lifetime";
  checkedAt: number;
}

export function createInstallKey(length = 32): string {
  const bytes = new Uint8Array(length);
  globalThis.crypto.getRandomValues(bytes);
  let out = "";
  for (let i = 0; i < length; i++) {
    out += KEY_ALPHABET[bytes[i] % KEY_ALPHABET.length];
  }
  return out;
}

export function buildStripePaymentLink(paymentLinkUrl: string, installKey: string): string {
  const url = new URL(paymentLinkUrl);
  url.searchParams.set("client_reference_id", installKey);
  return url.toString();
}

export async function checkInstallLicense(
  serverBaseUrl: string,
  productKey: string,
  installKey: string,
  fetchFn: typeof fetch = globalThis.fetch
): Promise<LiteVerifyResult> {
  const base = serverBaseUrl.replace(/\\/+$/, "");
  const endpoint = `${base}/licenses/verify?product=${encodeURIComponent(
    productKey
  )}&key=${encodeURIComponent(installKey)}`;
  const res = await fetchFn(endpoint, { headers: { Accept: "application/json" } });
  if (!res.ok) {
    throw new Error(`License check failed with HTTP ${res.status}`);
  }
  const body = (await res.json()) as { active?: boolean; plan?: "monthly" | "lifetime" };
  return {
    active: Boolean(body.active),
    plan: body.plan,
    checkedAt: Date.now(),
  };
}"""

WEBHOOK_SERVER_SNIPPET_TS = """// Node 22+ zero-dependency Stripe HMAC-SHA256 webhook verification (starter-kit/server)
import crypto from "node:crypto";

const REPLAY_WINDOW_SECONDS = 300; // 5-minute replay guard

export function verifyStripeSignature(rawBody: Buffer, sigHeader: string, webhookSecret: string): boolean {
  const parts = Object.fromEntries(sigHeader.split(",").map((kv) => kv.split("=")));
  const timestamp = Number(parts.t);
  const v1 = parts.v1;
  if (!Number.isFinite(timestamp) || !v1) return false;
  if (Math.abs(Math.floor(Date.now() / 1000) - timestamp) > REPLAY_WINDOW_SECONDS) return false;

  const expected = crypto
    .createHmac("sha256", webhookSecret)
    .update(`${timestamp}.${rawBody.toString("utf8")}`)
    .digest("hex");

  const a = Buffer.from(expected, "hex");
  const b = Buffer.from(v1, "hex");
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

// Buyer emails and install keys are stored only as peppered HMAC-SHA256 digests.
// Canceled subscriptions upgrading to lifetime keep active=true cleanly."""

CWS_V2_CLI_SNIPPET = """# Chrome Web Store API v2 publish flow (starter-kit/cws)
# Zero deprecated API v1 endpoints; runs locally or via GitHub Actions.

1. OAuth2 refresh-token exchange -> short-lived access token
2. Permission-diff guard compares candidate manifest.json against previous release
3. POST https://chromewebstore.googleapis.com/upload/v2/publishers/{pubId}/items/{itemId}:upload
4. Poll GET https://chromewebstore.googleapis.com/v2/publishers/{pubId}/items/{itemId}:fetchStatus
   until uploadState === "SUCCEEDED"
5. POST https://chromewebstore.googleapis.com/v2/publishers/{pubId}/items/{itemId}:publish"""

RELEASE_CWS_YML_SNIPPET = """# .github/workflows/release-cws.yml (included in starter kit)
name: Release Chrome Extension (CWS API v2)
on:
  push:
    tags:
      - "v*.*.*"

jobs:
  verify-and-publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "22"
      - run: npm ci
      - run: npm run typecheck
      - run: npm run test          # Vitest unit + HTTP webhook contract suite
      - run: npm run test:e2e      # Playwright unpacked MV3 extension E2E
      - run: npm run build:zip
      - run: node cws/permission-diff.mjs --prev manifest.prev.json --next dist/manifest.json
      - run: node cws/publish-v2.mjs --zip dist/extension.zip"""

COMPETITOR_ROWS: list[dict[str, str]] = [
    {
        "name": "Chrome MV3 Direct Stripe & CWS v2 Kit (Solo)",
        "price": "$39 once",
        "cut": "0% ongoing cut",
        "cws_v2": "Included CLI + GitHub Actions + permission-diff guard",
        "tests": "Vitest unit/HTTP + Playwright unpacked MV3 E2E",
        "highlight": "yes",
    },
    {
        "name": "Chrome MV3 Direct Stripe & CWS v2 Kit (Team)",
        "price": "$119 once (up to 10 devs)",
        "cut": "0% ongoing cut",
        "cws_v2": "Included CLI + GitHub Actions + permission-diff guard",
        "tests": "Vitest unit/HTTP + Playwright unpacked MV3 E2E",
        "highlight": "yes",
    },
    {
        "name": "ExtensionPay (ExtPay.js)",
        "price": "$0 upfront",
        "cut": "5% forever on top of Stripe",
        "cws_v2": "Not included (manual zip upload)",
        "tests": "None included",
        "highlight": "no",
    },
    {
        "name": "Shipped (SaaS + Extension Boilerplate)",
        "price": "$207 once",
        "cut": "Lemon Squeezy MoR fees",
        "cws_v2": "Not included",
        "tests": "Basic app starter only",
        "highlight": "no",
    },
    {
        "name": "TurboStarter (Multi-Platform Kit)",
        "price": "$244 to $524 promo ($349 to $749 list)",
        "cut": "Direct provider fees",
        "cws_v2": "Not included",
        "tests": "Multi-platform web/mobile focus",
        "highlight": "no",
    },
    {
        "name": "WXT Framework (Open Source)",
        "price": "$0 (MIT)",
        "cut": "No billing layer",
        "cws_v2": "Build tooling only (no Stripe server)",
        "tests": "Framework unit helpers only",
        "highlight": "no",
    },
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "chrome-mv3-pin-01-stripe-architecture",
        "stem": "pin-mv3-stripe-architecture-2x3",
        "rich_pin_type": "product",
        "title": "Chrome Extension MV3 + Direct Stripe Licensing Starter Kit ($39 Once)",
        "pin_title": "Chrome Extension MV3 + Direct Stripe Licensing Starter Kit ($39)",
        "description": (
            "Ship a paid Manifest V3 Chrome extension straight to your own Stripe account with 0% middleware fees. "
            "Includes TypeScript MV3 popup/service worker with 7-day offline grace cache, zero-dependency Node 22+ "
            "HMAC-SHA256 webhook server, CWS API v2 CI, and Vitest + Playwright E2E tests. $39 Solo / $119 Team ZIP."
        ),
        "alt": (
            "Vertical 2:3 engineering architecture blueprint for the Chrome Extension MV3 + Direct Stripe Licensing "
            "Starter Kit showing the 4-stage installKey to Stripe Payment Link to HMAC-SHA256 webhook to 7-day offline "
            "grace cache flow, 38.2 KB ZIP contents, and $39 Solo / $119 Team pricing."
        ),
        "utm_content": "pin_01_mv3_stripe_architecture",
        "link": (
            f"{CANONICAL}?utm_source=pinterest&utm_medium=rich_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_01_mv3_stripe_architecture"
        ),
        "custom_label_0": "mv3_stripe_architecture",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "chrome-mv3-pin-02-cws-v2-ci-pipeline",
        "stem": "pin-cws-v2-ci-pipeline-2x3",
        "rich_pin_type": "article",
        "title": "Chrome Web Store API v2 GitHub Actions Release Pipeline & Permission Guard",
        "pin_title": "Chrome Web Store API v2 GitHub Actions CI & Permission-Diff Guide",
        "description": (
            "Replace deprecated Chrome Web Store API v1 release scripts with an automated API v2 pipeline: "
            "tag-triggered GitHub Actions runs Vitest, Playwright unpacked Chrome E2E, manifest permission-diff "
            "checks, async upload/v2 polling, and :publish. Inspect the free MIT mv3-stripe-license-lite sample first."
        ),
        "alt": (
            "Vertical 2:3 dark slate Chromium CI/CD blueprint diagram showing the 4-stage Chrome Web Store API v2 "
            "release workflow from git tag through Vitest and Playwright MV3 E2E, manifest permission-diff guard, "
            "upload/v2 async polling, and :publish submission."
        ),
        "utm_content": "pin_02_cws_v2_ci_pipeline",
        "link": (
            f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=rich_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_02_cws_v2_ci_pipeline"
        ),
        "custom_label_0": "cws_v2_ci_pipeline",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "chrome-mv3-pin-03-zero-cut-cost-benchmark",
        "stem": "pin-zero-cut-cost-benchmark-2x3",
        "rich_pin_type": "product",
        "title": "$39 One-Time Direct Stripe Kit vs 5% ExtensionPay Cut & $207-$524 Kits",
        "pin_title": "$39 Direct Stripe MV3 Kit vs 5% Middleware & $207-$524 Boilerplates",
        "description": (
            "Verified Dec 2026 cost comparison for Chrome extension monetization: $39 Solo / $119 Team one-time kit "
            "with 0% ongoing middleware fee versus ExtensionPay's 5% forever cut ($1,200/yr at $2k MRR; $3,000/yr at "
            "$5k MRR), Shipped ($207), and TurboStarter ($244-$524 promo). Breaks even after $780 in sales."
        ),
        "alt": (
            "Vertical 2:3 cost benchmark bar chart comparing the $39 Solo and $119 Team Chrome MV3 Direct Stripe "
            "Starter Kit against Shipped ($207), TurboStarter ($349 list), and ExtensionPay's 5% recurring fee "
            "at $2,000/mo ($1,200/yr) and $5,000/mo ($3,000/yr), highlighting the $780 break-even point."
        ),
        "utm_content": "pin_03_zero_cut_cost_benchmark",
        "link": (
            f"{CANONICAL}?utm_source=pinterest&utm_medium=rich_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_03_zero_cut_cost_benchmark#compare"
        ),
        "custom_label_0": "zero_cut_cost_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]

FAQS: list[tuple[str, str]] = [
    (
        "Does this starter kit require ExtensionPay or another 5% middleware?",
        "No. Payments go straight to your own Stripe account via Stripe Payment Links tagged with "
        "?client_reference_id=<installKey> and verified by your self-hosted Node 22+ HMAC-SHA256 webhook server, "
        "with 0% ongoing third-party middleware fees.",
    ),
    (
        "Does it work after the Chrome Web Store API v1 retirement?",
        "Yes. Every upload, status check, and publish command targets chromewebstore.googleapis.com/upload/v2 "
        "and /v2/:publish with OAuth2 refresh-token exchange, async upload polling, and a manifest permission-diff guard.",
    ),
    (
        "How does it handle canceled subscriptions upgrading to a lifetime plan?",
        "The self-hosted server tracks entitlement transitions cleanly per peppered email and install key digest, "
        "so buyers who cancel a monthly subscription and purchase lifetime access stay unlocked and can restore on "
        "multiple browsers using their billing email.",
    ),
    (
        "What runtime and dependencies are required?",
        "Node 22 or newer for the TypeScript esbuild extension build, Vitest unit and HTTP contract tests, "
        "Playwright unpacked extension E2E suite, and the zero-dependency licensing server (Dockerfile included).",
    ),
    (
        "What is the difference between the $39 Solo and $119 Team licenses?",
        "Solo ($39 one-time) covers 1 developer for unlimited personal and commercial Chrome or Chromium extensions. "
        "Team / Agency ($119 one-time) covers up to 10 developers for unlimited internal and client extensions.",
    ),
    (
        "Can I inspect the MV3 install-key licensing code before buying?",
        "Yes. The open-source MIT sample package mv3-stripe-license-lite is public on GitHub and embedded verbatim "
        "in the code inspector on this page so you can verify createInstallKey, Payment Link tagging, and license checks first.",
    ),
]


def dhash(image_path: Path, hash_size: int = 8) -> str:
    """Compute 64-bit difference hash (16 hex chars) matching repo sibling pin audits."""
    with Image.open(image_path) as im:
        gray = im.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
        pixels = list(gray.get_flattened_data()) if hasattr(gray, "get_flattened_data") else list(gray.getdata())
    bits = 0
    for row in range(hash_size):
        offset = row * (hash_size + 1)
        for col in range(hash_size):
            bits = (bits << 1) | (1 if pixels[offset + col] > pixels[offset + col + 1] else 0)
    return f"{bits:016x}"


def hamming(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinterest_save_url(pin: dict[str, Any]) -> str:
    img_url = f"{CANONICAL}{pin['stem']}.png"
    desc = f"{pin['pin_title']} | {pin['description']}"
    return "https://www.pinterest.com/pin/create/button/?" + urllib.parse.urlencode(
        {"url": pin["link"], "media": img_url, "description": desc}
    )


def _pin_1_html() -> str:
    """Pin 1 (1400x2100): Cool technical drafting blueprint of MV3 -> Stripe -> HMAC -> Offline Grace."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Space+Grotesk:wght@700&display=swap">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #F4F7FC; color: #0F172A;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }
  .canvas {
    width: 1400px; height: 2100px; padding: 76px 80px 72px;
    display: flex; flex-direction: column; justify-content: space-between;
    background: #F4F7FC;
  }
  .top-band {
    display: flex; justify-content: space-between; align-items: flex-end;
    padding-bottom: 34px; border-bottom: 4px solid #0F172A;
  }
  .brand-mark {
    font-family: 'Space Grotesk', sans-serif; font-size: 32px; font-weight: 700;
    color: #0B57D0; letter-spacing: -0.02em;
  }
  .price-block {
    background: #0B57D0; color: #FFFFFF; padding: 16px 32px;
    font-family: 'Space Grotesk', sans-serif; font-size: 36px; font-weight: 700;
    letter-spacing: -0.02em;
  }
  .hero { padding: 38px 0 32px; }
  h1 {
    font-family: 'Space Grotesk', sans-serif; font-size: 86px; line-height: 1.01;
    letter-spacing: -0.035em; color: #0F172A; max-width: 1200px; margin-bottom: 24px;
  }
  .sub {
    font-size: 33px; line-height: 1.38; color: #334155; max-width: 1120px; font-weight: 500;
  }
  .flow-sheet {
    background: #FFFFFF; border: 3px solid #0F172A; padding: 42px 44px;
    display: flex; flex-direction: column; gap: 24px;
  }
  .flow-header {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 20px; border-bottom: 2px solid #CBD5E1;
  }
  .flow-title {
    font-family: 'Space Grotesk', sans-serif; font-size: 34px; font-weight: 700; color: #0F172A;
  }
  .zero-cut {
    background: #CCFBF1; color: #0F766E; padding: 10px 22px;
    font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700;
  }
  .stage {
    display: grid; grid-template-columns: 96px 1fr; gap: 26px; align-items: start;
    padding: 24px 26px; background: #F8FAFC; border: 2px solid #CBD5E1;
  }
  .stage-num {
    width: 84px; height: 84px; background: #0F172A; color: #FFFFFF;
    display: flex; align-items: center; justify-content: center;
    font-family: 'JetBrains Mono', monospace; font-size: 34px; font-weight: 700;
  }
  .stage-num.blue { background: #0B57D0; }
  .stage-num.teal { background: #0F766E; }
  .stage h2 {
    font-family: 'Space Grotesk', sans-serif; font-size: 32px; color: #0F172A; margin-bottom: 8px;
  }
  .stage p {
    font-size: 24px; line-height: 1.38; color: #334155; margin-bottom: 10px;
  }
  .code-line {
    font-family: 'JetBrains Mono', monospace; font-size: 21px;
    background: #0F172A; color: #E2E8F0; padding: 12px 18px; display: block;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .code-line .hi { color: #38BDF8; font-weight: 700; }
  .code-line .ok { color: #34D399; font-weight: 700; }
  .manifest-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 28px;
  }
  .manifest-box {
    background: #FFFFFF; border: 3px solid #0F172A; padding: 28px 32px;
  }
  .manifest-box h3 {
    font-family: 'Space Grotesk', sans-serif; font-size: 28px; color: #0F172A; margin-bottom: 14px;
  }
  .manifest-box ul { list-style: none; display: flex; flex-direction: column; gap: 10px; }
  .manifest-box li {
    font-size: 23px; color: #1E293B; line-height: 1.35;
    padding-left: 22px; position: relative;
  }
  .manifest-box li::before {
    content: ""; width: 10px; height: 10px; background: #0B57D0;
    position: absolute; left: 0; top: 11px;
  }
  .footer {
    display: flex; justify-content: space-between; align-items: center; gap: 20px;
    padding-top: 28px; border-top: 4px solid #0F172A;
    font-size: 24px; font-weight: 700; color: #0F172A;
  }
  .footer .url {
    font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #0B57D0; white-space: nowrap;
  }
</style>
</head>
<body>
<div class="canvas">
  <div>
    <div class="top-band">
      <div class="brand-mark">Listingrail Developer Kits</div>
      <div class="price-block">$39 Solo / $119 Team</div>
    </div>
    <div class="hero">
      <h1>Chrome MV3 + Direct Stripe Licensing Kit</h1>
      <p class="sub">Sell Chrome extensions through your own Stripe account with zero 5% middleware fees and automated CWS API v2 CI.</p>
    </div>

    <div class="flow-sheet">
      <div class="flow-header">
        <div class="flow-title">End-to-End Licensing Architecture</div>
        <div class="zero-cut">0% MIDDLEWARE FEE</div>
      </div>

      <div class="stage">
        <div class="stage-num blue">1</div>
        <div>
          <h2>MV3 Extension (TypeScript + esbuild)</h2>
          <p>Generates 32-char installKey in chrome.storage.local and tags Stripe Payment Links.</p>
          <span class="code-line">pay.stripe.com/link?<span class="hi">client_reference_id</span>=installKey_32ch</span>
        </div>
      </div>

      <div class="stage">
        <div class="stage-num">2</div>
        <div>
          <h2>Node 22+ Direct Stripe Server (0 Dependencies)</h2>
          <p>Raw-body HMAC-SHA256 webhook check, 5-min replay guard, peppered email/key digests.</p>
          <span class="code-line">crypto.<span class="ok">timingSafeEqual</span>(expectedHmac, sigV1) // zero raw PII</span>
        </div>
      </div>

      <div class="stage">
        <div class="stage-num teal">3</div>
        <div>
          <h2>Ephemeral Service Worker + 7-Day Offline Grace</h2>
          <p>chrome.alarms refreshes entitlement, syncs badge state, and restores Pro by billing email.</p>
          <span class="code-line">GET /licenses/verify -&gt; <span class="ok">{"active":true,"plan":"lifetime"}</span></span>
        </div>
      </div>
    </div>

    <div class="manifest-grid">
      <div class="manifest-box">
        <h3>Included in 38.2 KB ZIP</h3>
        <ul>
          <li>MV3 popup, options, content &amp; worker</li>
          <li>Node 22+ server, Dockerfile &amp; setup-stripe.mjs</li>
          <li>CWS API v2 CLI + release-cws.yml workflow</li>
        </ul>
      </div>
      <div class="manifest-box">
        <h3>Verified Test Suites</h3>
        <ul>
          <li>Vitest unit &amp; HTTP webhook contract tests</li>
          <li>Playwright unpacked MV3 Chrome E2E suite</li>
          <li>Free MIT mv3-stripe-license-lite preview</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="footer">
    <span>Instant ZIP Download on Gumroad</span>
    <span class="url">listingrail.com/packs/chrome-extension-mv3-starter-kit/</span>
  </div>
</div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Pin 2 (1400x2100): Dark Chromium DevTools slate blueprint of the CWS API v2 GitHub Actions pipeline."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Space+Grotesk:wght@700&display=swap">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #0D1522; color: #F1F5F9;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }
  .canvas {
    width: 1400px; height: 2100px; padding: 76px 80px 72px;
    display: flex; flex-direction: column; justify-content: space-between;
    background: #0D1522;
  }
  .top-row {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 30px; border-bottom: 3px solid #334155;
  }
  .doc-tag {
    font-family: 'JetBrains Mono', monospace; font-size: 25px; font-weight: 700;
    color: #38BDF8;
  }
  .node-tag {
    background: #1E293B; border: 2px solid #38BDF8; color: #E0F2FE;
    padding: 12px 24px; font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700;
  }
  .hero { padding: 38px 0 36px; }
  h1 {
    font-family: 'Space Grotesk', sans-serif; font-size: 84px; line-height: 1.02;
    letter-spacing: -0.035em; color: #FFFFFF; margin-bottom: 22px;
  }
  .lead {
    font-size: 32px; line-height: 1.4; color: #CBD5E1; max-width: 1120px;
  }
  .pipeline {
    display: flex; flex-direction: column; gap: 22px;
  }
  .step {
    background: #152236; border: 2px solid #334155; padding: 30px 34px;
    display: grid; grid-template-columns: 190px 1fr; gap: 28px; align-items: start;
  }
  .step.guard { border-color: #38BDF8; background: #132842; }
  .step.publish { border-color: #34D399; background: #102B2B; }
  .phase {
    font-family: 'JetBrains Mono', monospace; font-size: 22px; font-weight: 700;
    color: #38BDF8; padding-top: 6px;
  }
  .step.publish .phase { color: #34D399; }
  .step h2 {
    font-family: 'Space Grotesk', sans-serif; font-size: 34px; color: #FFFFFF; margin-bottom: 10px;
  }
  .step p {
    font-size: 24px; line-height: 1.4; color: #CBD5E1; margin-bottom: 14px;
  }
  .cmd {
    font-family: 'JetBrains Mono', monospace; font-size: 20px; line-height: 1.45;
    background: #090F1A; color: #E2E8F0; padding: 14px 18px;
    border: 1px solid #334155; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .cmd .em { color: #34D399; font-weight: 700; }
  .cmd .cy { color: #38BDF8; font-weight: 700; }
  .bottom-strip {
    background: #1E293B; border: 2px solid #475569; padding: 28px 34px;
    display: flex; justify-content: space-between; align-items: center; gap: 24px;
    margin-top: 24px;
  }
  .bottom-strip h3 {
    font-family: 'Space Grotesk', sans-serif; font-size: 30px; color: #FFFFFF; margin-bottom: 6px;
  }
  .bottom-strip p { font-size: 23px; color: #CBD5E1; }
  .mit-box {
    background: #34D399; color: #052E16; padding: 16px 26px;
    font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700;
    white-space: nowrap;
  }
  .footer {
    display: flex; justify-content: space-between; align-items: center; gap: 20px;
    padding-top: 28px; border-top: 3px solid #334155;
    font-size: 23px; font-weight: 600; color: #E2E8F0;
  }
  .footer .url {
    font-family: 'JetBrains Mono', monospace; font-size: 19px; color: #38BDF8; white-space: nowrap;
  }
</style>
</head>
<body>
<div class="canvas">
  <div>
    <div class="top-row">
      <div class="doc-tag">release-cws.yml // CWS API v2</div>
      <div class="node-tag">Node 22+ TypeScript</div>
    </div>

    <div class="hero">
      <h1>Chrome Web Store API v2 CI Pipeline</h1>
      <p class="lead">Replace retired CWS API v1 scripts with tag-triggered GitHub Actions, permission-diff checks, and async upload polling.</p>
    </div>

    <div class="pipeline">
      <div class="step">
        <div class="phase">STAGE 01<br>TAG &amp; TEST</div>
        <div>
          <h2>Typecheck, Vitest Contract &amp; Playwright MV3 E2E</h2>
          <p>Verifies HMAC-SHA256 webhooks, replay protection, offline grace, and unpacked Chrome behavior before packaging.</p>
          <div class="cmd"><span class="em">$</span> npm run typecheck &amp;&amp; npm run test &amp;&amp; npm run test:e2e</div>
        </div>
      </div>

      <div class="step guard">
        <div class="phase">STAGE 02<br>GUARD</div>
        <div>
          <h2>Manifest Permission-Diff Guard</h2>
          <p>Compares candidate manifest.json permissions against the last shipped build so surprise scopes never stall store review.</p>
          <div class="cmd"><span class="cy">guard:</span> permissions unchanged [storage, alarms, contextMenus] <span class="em">PASS</span></div>
        </div>
      </div>

      <div class="step">
        <div class="phase">STAGE 03<br>UPLOAD V2</div>
        <div>
          <h2>OAuth2 Refresh + Async Upload Polling</h2>
          <p>Exchanges refresh token and uploads the built extension ZIP to the current Chrome Web Store v2 upload endpoint.</p>
          <div class="cmd"><span class="cy">POST</span> chromewebstore.googleapis.com/upload/v2/.../:upload -&gt; <span class="em">SUCCEEDED</span></div>
        </div>
      </div>

      <div class="step publish">
        <div class="phase">STAGE 04<br>PUBLISH V2</div>
        <div>
          <h2>Automated Store Submission</h2>
          <p>Triggers API v2 :publish once async polling confirms the uploaded package passed validation.</p>
          <div class="cmd"><span class="cy">POST</span> chromewebstore.googleapis.com/v2/.../:publish -&gt; <span class="em">PENDING_REVIEW</span></div>
        </div>
      </div>
    </div>

    <div class="bottom-strip">
      <div>
        <h3>Inspect Free MIT Sample Before Buying</h3>
        <p>github.com/benthepythondev00/mv3-stripe-license-lite</p>
      </div>
      <div class="mit-box">Solo $39 / Team $119</div>
    </div>
  </div>

  <div class="footer">
    <span>Full Setup Guide &amp; CLI Reference</span>
    <span class="url">listingrail.com/packs/chrome-extension-mv3-starter-kit/guide/</span>
  </div>
</div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Pin 3 (1400x2100): High-contrast editorial bar chart comparing $39/$119 one-time vs 5% middleware & $207-$524 kits."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Space+Grotesk:wght@700&display=swap">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #FFFFFF; color: #0F172A;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }
  .canvas {
    width: 1400px; height: 2100px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .header-slab {
    background: #0F172A; color: #FFFFFF; padding: 72px 80px 64px;
  }
  .kicker-row {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 28px; font-family: 'JetBrains Mono', monospace; font-size: 24px;
  }
  .kicker-row .date { color: #94A3B8; }
  .kicker-row .tag { color: #38BDF8; font-weight: 700; }
  h1 {
    font-family: 'Space Grotesk', sans-serif; font-size: 82px; line-height: 1.02;
    letter-spacing: -0.035em; color: #FFFFFF; margin-bottom: 22px;
  }
  .header-slab p {
    font-size: 31px; line-height: 1.4; color: #CBD5E1; max-width: 1120px;
  }
  .body-pad {
    padding: 56px 80px 44px; flex: 1; display: flex; flex-direction: column; justify-content: space-between;
  }
  .chart { display: flex; flex-direction: column; gap: 26px; }
  .bar-row { display: flex; flex-direction: column; gap: 10px; }
  .bar-meta {
    display: flex; justify-content: space-between; align-items: baseline; gap: 20px;
  }
  .bar-name {
    font-family: 'Space Grotesk', sans-serif; font-size: 30px; font-weight: 700; color: #0F172A;
  }
  .bar-note { font-size: 22px; color: #475569; font-weight: 500; margin-left: 12px; }
  .bar-val {
    font-family: 'JetBrains Mono', monospace; font-size: 32px; font-weight: 700; white-space: nowrap;
  }
  .bar-val.ours { color: #0B57D0; }
  .bar-val.rival { color: #B91C1C; }
  .bar-val.mid { color: #475569; }
  .track {
    width: 100%; height: 48px; background: #EEF2F7; position: relative;
  }
  .fill { height: 48px; }
  .fill.ours { background: #0B57D0; }
  .fill.mid { background: #64748B; }
  .fill.rival { background: #D94626; }
  .breakeven {
    background: #EFF6FF; border: 3px solid #0B57D0; padding: 34px 40px;
    display: grid; grid-template-columns: 1fr 1fr; gap: 36px; margin-top: 24px;
  }
  .be-stat .big {
    font-family: 'Space Grotesk', sans-serif; font-size: 62px; font-weight: 700;
    color: #0B57D0; line-height: 1.0; margin-bottom: 10px;
  }
  .be-stat .cap {
    font-size: 24px; line-height: 1.38; color: #1E293B; font-weight: 600;
  }
  .footnotes {
    font-size: 21px; line-height: 1.45; color: #475569; padding-top: 18px;
  }
  .footer {
    background: #F1F5F9; padding: 34px 80px; border-top: 3px solid #0F172A;
    display: flex; justify-content: space-between; align-items: center; gap: 20px;
    font-size: 23px; font-weight: 700; color: #0F172A;
  }
  .footer .url {
    font-family: 'JetBrains Mono', monospace; font-size: 19px; color: #0B57D0; white-space: nowrap;
  }
</style>
</head>
<body>
<div class="canvas">
  <div class="header-slab">
    <div class="kicker-row">
      <span class="tag">Year-1 Cost Comparison</span>
      <span class="date">Verified Dec 2026</span>
    </div>
    <h1>$39 Direct Stripe vs 5% Middleware Fees</h1>
    <p>One-time starter kit cost versus ongoing 5% revenue cuts and multi-platform boilerplates (excluding standard Stripe card fees).</p>
  </div>

  <div class="body-pad">
    <div class="chart">
      <div class="bar-row">
        <div class="bar-meta">
          <div><span class="bar-name">MV3 Direct Stripe Kit (Solo)</span> <span class="bar-note">1 dev, unlimited extensions, 0% cut</span></div>
          <div class="bar-val ours">$39 once</div>
        </div>
        <div class="track"><div class="fill ours" style="width: 4%;"></div></div>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <div><span class="bar-name">MV3 Direct Stripe Kit (Team)</span> <span class="bar-note">up to 10 devs, client projects, 0% cut</span></div>
          <div class="bar-val ours">$119 once</div>
        </div>
        <div class="track"><div class="fill ours" style="width: 7%;"></div></div>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <div><span class="bar-name">Shipped (SaaS + Extension)</span> <span class="bar-note">Lemon Squeezy, no CWS API v2 CI</span></div>
          <div class="bar-val mid">$207 once</div>
        </div>
        <div class="track"><div class="fill mid" style="width: 11%;"></div></div>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <div><span class="bar-name">TurboStarter (List Price)</span> <span class="bar-note">Next.js + Expo + WXT bundle ($244+ promo)</span></div>
          <div class="bar-val mid">$349 to $749</div>
        </div>
        <div class="track"><div class="fill mid" style="width: 25%;"></div></div>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <div><span class="bar-name">ExtensionPay 5% Cut ($2k MRR)</span> <span class="bar-note">5% ongoing middleware fee, Year 1</span></div>
          <div class="bar-val rival">$1,200 / yr</div>
        </div>
        <div class="track"><div class="fill rival" style="width: 46%;"></div></div>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <div><span class="bar-name">ExtensionPay 5% Cut ($5k MRR)</span> <span class="bar-note">5% ongoing middleware fee, Year 1</span></div>
          <div class="bar-val rival">$3,000 / yr</div>
        </div>
        <div class="track"><div class="fill rival" style="width: 100%;"></div></div>
      </div>
    </div>

    <div class="breakeven">
      <div class="be-stat">
        <div class="big">$780</div>
        <div class="cap">Total extension sales where the $39 Solo kit breaks even against a 5% middleware cut.</div>
      </div>
      <div class="be-stat">
        <div class="big">$8,961</div>
        <div class="cap">3-year middleware savings at $5,000/mo revenue when running your own Node 22+ Stripe server.</div>
      </div>
    </div>

    <p class="footnotes">Standard Stripe processing fees apply directly to your Stripe account under all options. Competitor prices verified from public vendor pricing pages in Dec 2026.</p>
  </div>

  <div class="footer">
    <span>Interactive Fee Calculator + Free MIT Sample</span>
    <span class="url">listingrail.com/packs/chrome-extension-mv3-starter-kit/#compare</span>
  </div>
</div>
</body>
</html>"""


def render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render all three 2:3 vertical mockups via Playwright Chromium at 2x HiDPI."""
    out_dir.mkdir(parents=True, exist_ok=True)
    html_docs = {
        PIN_SPECS[0]["stem"]: _pin_1_html(),
        PIN_SPECS[1]["stem"]: _pin_2_html(),
        PIN_SPECS[2]["stem"]: _pin_3_html(),
    }

    with tempfile.TemporaryDirectory(prefix="mv3-pins-") as td:
        td_path = Path(td)
        jobs = []
        for stem, doc in html_docs.items():
            html_file = td_path / f"{stem}.html"
            raw_png = td_path / f"{stem}-raw.png"
            html_file.write_text(doc, encoding="utf-8")
            jobs.append({"stem": stem, "html": str(html_file), "raw": str(raw_png)})

        runner = td_path / "render.cjs"
        runner.write_text(
            f"""const {{ chromium }} = require('playwright');
const jobs = {json.dumps(jobs)};
(async () => {{
  const browser = await chromium.launch({{ headless: true }});
  const ctx = await browser.newContext({{ viewport: {{ width: 1400, height: 2100 }}, deviceScaleFactor: 2 }});
  for (const job of jobs) {{
    const page = await ctx.newPage();
    await page.goto('file://' + job.html, {{ waitUntil: 'networkidle' }});
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(350);
    await page.screenshot({{ path: job.raw, type: 'png' }});
    await page.close();
  }}
  await browser.close();
}})();
""",
            encoding="utf-8",
        )
        env = os.environ.copy()
        pw_mod = str(Path.home() / ".pw" / "node_modules")
        env["NODE_PATH"] = pw_mod + (":" + env["NODE_PATH"] if env.get("NODE_PATH") else "")
        subprocess.run(["node", str(runner)], check=True, env=env)

        results: dict[str, dict[str, Any]] = {}
        for job in jobs:
            stem = job["stem"]
            raw_path = Path(job["raw"])
            png_path = out_dir / f"{stem}.png"
            webp_path = out_dir / f"{stem}.webp"
            with Image.open(raw_path) as im:
                rgb = im.convert("RGB")
                hi = rgb.resize(PNG_SIZE, Image.Resampling.LANCZOS)
                hi.save(png_path, format="PNG", optimize=True)
                fast = rgb.resize(WEBP_SIZE, Image.Resampling.LANCZOS)
                fast.save(webp_path, format="WEBP", quality=86, method=6)
            results[stem] = {
                "png_path": png_path,
                "webp_path": webp_path,
                "png_bytes": png_path.stat().st_size,
                "webp_bytes": webp_path.stat().st_size,
                "sha256": sha256_file(png_path),
                "dhash": dhash(png_path),
            }
        return results


def build_product_jsonld() -> str:
    pin0 = PIN_SPECS[0]
    pin0_png = f"{CANONICAL}{pin0['stem']}.png"
    pin0_webp = f"{CANONICAL}{pin0['stem']}.webp"
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "description": (
                    "Production Manifest V3 Chrome extension starter kit in TypeScript with direct Stripe "
                    "Payment Link checkout, zero-dependency Node 22+ HMAC-SHA256 licensing server, 7-day offline "
                    "grace cache, Chrome Web Store API v2 publishing CLI and GitHub Actions CI, plus Vitest and "
                    "Playwright E2E tests."
                ),
                "sku": SLUG,
                "brand": {"@type": "Brand", "name": "benthepythondev"},
                "category": "Developer Tools > Browser Extensions",
                "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
                "url": CANONICAL,
                "offers": {
                    "@type": "Offer",
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "url": GUMROAD_URL,
                    "seller": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#software",
                "name": PRODUCT_NAME,
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Chrome, Chromium, Node.js 22+, Docker",
                "softwareVersion": "1.0.0",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "offers": {
                    "@type": "Offer",
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "TechArticle",
                "@id": f"{CANONICAL}#spec",
                "headline": "Chrome Extension MV3 Direct Stripe Licensing and CWS API v2 Specification",
                "description": pin0["description"],
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "image": pin0_png,
                "mainEntityOfPage": CANONICAL,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in FAQS
                ],
            },
            {
                "@type": "ImageObject",
                "name": pin0["title"],
                "description": pin0["alt"],
                "contentUrl": pin0_png,
                "thumbnailUrl": pin0_webp,
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            },
        ],
    }
    return json.dumps(graph, separators=(",", ":"), ensure_ascii=True)


def build_article_jsonld() -> str:
    pin1 = PIN_SPECS[1]
    pin1_png = f"{CANONICAL}{pin1['stem']}.png"
    pin1_webp = f"{CANONICAL}{pin1['stem']}.webp"
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": "Set up direct Stripe MV3 licensing and Chrome Web Store API v2 CI",
                "description": pin1["description"],
                "url": GUIDE_CANONICAL,
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "articleSection": "Chrome Extension Engineering",
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "image": pin1_png,
                "mainEntityOfPage": GUIDE_CANONICAL,
            },
            {
                "@type": "TechArticle",
                "@id": f"{GUIDE_CANONICAL}#tech",
                "headline": "Chrome Web Store API v2 GitHub Actions and Direct Stripe Webhook Walkthrough",
                "description": pin1["description"],
                "url": GUIDE_CANONICAL,
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "image": pin1_png,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
                    {"@type": "ListItem", "position": 4, "name": "Setup Guide", "item": GUIDE_CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "name": pin1["title"],
                "description": pin1["alt"],
                "contentUrl": pin1_png,
                "thumbnailUrl": pin1_webp,
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            },
        ],
    }
    return json.dumps(graph, separators=(",", ":"), ensure_ascii=True)


def render_product_page() -> str:
    pin0 = PIN_SPECS[0]
    pin0_png = f"{CANONICAL}{pin0['stem']}.png"

    comp_rows_html = []
    for row in COMPETITOR_ROWS:
        cls = ' class="row-ours"' if row["highlight"] == "yes" else ""
        comp_rows_html.append(
            f"<tr{cls}>"
            f"<td><strong>{html.escape(row['name'])}</strong></td>"
            f"<td class=\"mono\">{html.escape(row['price'])}</td>"
            f"<td>{html.escape(row['cut'])}</td>"
            f"<td>{html.escape(row['cws_v2'])}</td>"
            f"<td>{html.escape(row['tests'])}</td>"
            f"</tr>"
        )

    pin_cards_html = []
    for idx, pin in enumerate(PIN_SPECS, start=1):
        save_href = html.escape(pinterest_save_url(pin))
        pin_cards_html.append(
            f"""        <figure class="pin-item">
          <a href="{html.escape(pin['link'])}" class="pin-media-link">
            <picture>
              <source srcset="./{pin['stem']}.webp" type="image/webp">
              <img src="./{pin['stem']}.png" width="1000" height="1500" decoding="async" alt="{html.escape(pin['alt'])}">
            </picture>
          </a>
          <figcaption class="pin-cap">
            <h3>{html.escape(pin['pin_title'])}</h3>
            <p>{html.escape(pin['description'])}</p>
            <div class="pin-actions">
              <a class="btn-secondary" href="{save_href}" target="_blank" rel="noopener noreferrer">Save Pin {idx} on Pinterest</a>
              <a class="text-link" href="./{pin['stem']}.png" target="_blank" rel="noopener noreferrer">Full 1400x2100 PNG</a>
            </div>
          </figcaption>
        </figure>"""
        )

    faq_html = []
    for q, a in FAQS:
        faq_html.append(
            f"""        <details class="faq-item">
          <summary>{html.escape(q)}</summary>
          <p>{html.escape(a)}</p>
        </details>"""
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit ($39 Once)</title>
  <meta name="description" content="Production TypeScript Manifest V3 Chrome extension starter kit with direct Stripe Payment Links, zero-dependency Node 22+ HMAC-SHA256 webhook licensing, 7-day offline grace cache, and CWS API v2 CI. $39 Solo / $119 Team.">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Product Rich Pin & Visual Search Metadata -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="{html.escape(PRODUCT_NAME)} ($39 One-Time)">
  <meta property="og:description" content="{html.escape(pin0['description'])}">
  <meta property="og:image" content="{pin0_png}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin0['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="benthepythondev">
  <meta property="product:retailer_item_id" content="{SLUG}">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(PRODUCT_NAME)} ($39 One-Time)">
  <meta name="twitter:description" content="Ship paid Chrome MV3 extensions with direct Stripe HMAC-SHA256 licensing and Chrome Web Store API v2 CI. 0% ongoing middleware cut.">
  <meta name="twitter:image" content="{pin0_png}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    :root {{
      --ground: #F4F7FC;
      --surface: #FFFFFF;
      --surface-alt: #EAF0F8;
      --ink: #0F172A;
      --ink-muted: #475569;
      --rule: #0F172A;
      --rule-soft: #CBD5E1;
      --accent: #0B57D0;
      --accent-hover: #0842A0;
      --signal-ok: #0F766E;
      --signal-ok-bg: #CCFBF1;
      --signal-warn: #B91C1C;
      --signal-warn-bg: #FEE2E2;
      --code-bg: #0D1522;
      --code-ink: #E2E8F0;
      --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
      --font-body: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    ::selection {{ background: #DBEAFE; color: #0F172A; }}
    body {{ background: var(--ground); color: var(--ink); font-family: var(--font-body); }}
    h1, h2, h3 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }}
    code {{ overflow-wrap: anywhere; font-family: var(--font-mono); }}
    .mono {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--surface); }}
    .header-inner {{ padding-top: 14px; padding-bottom: 14px; }}
    .brand-link {{ font-family: var(--font-display); font-weight: 700; font-size: 1.18rem; color: var(--ink); text-decoration: none; }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 12px 20px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem; }}
    .top-nav a:hover {{ color: var(--accent); text-decoration: underline; text-underline-offset: 4px; }}

    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 24px; background: var(--accent); color: #FFFFFF;
      font-weight: 700; font-size: 0.97rem; text-decoration: none; border: 2px solid var(--accent);
      cursor: pointer; transition: background 180ms ease, transform 150ms ease;
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{ background: var(--accent-hover); border-color: var(--accent-hover); color: #FFFFFF; text-decoration: none; }}
    .btn-primary:active {{ transform: translateY(1px); }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 20px; background: var(--surface); color: var(--ink);
      font-weight: 600; font-size: 0.94rem; text-decoration: none; border: 2px solid var(--rule);
      cursor: pointer; transition: background 180ms ease;
    }}
    .btn-secondary:hover {{ background: var(--surface-alt); color: var(--ink); text-decoration: none; }}
    .text-link {{ color: var(--accent); font-weight: 600; font-size: 0.93rem; text-decoration: underline; text-underline-offset: 3px; }}
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible {{
      outline: 3px solid var(--accent); outline-offset: 2px;
    }}

    .hero-section {{ padding: 52px 0 48px; border-bottom: 2px solid var(--rule); }}
    .hero-grid {{ display: grid; grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.15fr); gap: 40px; align-items: start; }}
    .hero-copy, .workbench-panel, .calc-panel, .inspector-box, .pin-item {{ min-width: 0; max-width: 100%; }}
    .hero-copy h1 {{ font-size: clamp(2.05rem, 3.6vw, 3.15rem); line-height: 1.06; margin: 0 0 18px; max-width: 18ch; }}
    .hero-lead {{ font-size: 1.08rem; line-height: 1.58; color: var(--ink-muted); max-width: 52ch; margin: 0 0 24px; }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-bottom: 18px; }}
    .hero-terms {{ font-size: 0.92rem; color: var(--ink-muted); max-width: 54ch; margin: 0 0 20px; }}
    .answer-box {{
      padding: 16px 20px; background: var(--surface); border: 1px solid var(--rule-soft);
      max-width: 54ch; font-size: 0.94rem; line-height: 1.56;
    }}

    /* Interactive MV3 Install-Key & Stripe Link Workbench */
    .workbench-panel {{ background: var(--surface); border: 2px solid var(--rule); }}
    .wb-head {{
      background: var(--code-bg); color: #FFFFFF; padding: 14px 20px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    }}
    .wb-title {{ font-family: var(--font-mono); font-size: 0.86rem; font-weight: 700; color: #38BDF8; }}
    .wb-btn {{
      min-height: 36px; padding: 6px 14px; background: var(--accent); color: #FFFFFF;
      border: 1px solid #60A5FA; font-family: var(--font-mono); font-size: 0.8rem; font-weight: 700;
      cursor: pointer;
    }}
    .wb-btn:hover {{ background: var(--accent-hover); }}
    .wb-body {{ padding: 20px; display: flex; flex-direction: column; gap: 14px; }}
    .wb-field label {{ display: block; font-size: 0.86rem; font-weight: 700; color: var(--ink); margin-bottom: 6px; }}
    .wb-field input, .wb-field select {{
      width: 100%; min-height: 44px; padding: 10px 12px; font-family: var(--font-mono);
      font-size: 0.86rem; color: var(--ink); background: var(--ground); border: 1px solid var(--rule-soft);
    }}
    .wb-row {{ display: grid; grid-template-columns: 1fr 160px; gap: 12px; }}
    .wb-code {{
      background: var(--code-bg); color: var(--code-ink); padding: 14px 16px;
      font-family: var(--font-mono); font-size: 0.78rem; line-height: 1.55;
      overflow-x: auto; margin: 0;
    }}
    .wb-status {{
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
      padding: 12px 16px; background: var(--signal-ok-bg); color: var(--signal-ok);
      font-family: var(--font-mono); font-size: 0.82rem; font-weight: 700;
    }}

    .section-band {{ padding: 64px 0; border-bottom: 1px solid var(--rule-soft); }}
    .section-band.alt {{ background: var(--surface); }}
    .section-head {{ margin-bottom: 28px; }}
    .section-head h2 {{ font-size: clamp(1.7rem, 2.8vw, 2.35rem); line-height: 1.1; margin: 0 0 10px; max-width: 28ch; }}
    .section-head p {{ font-size: 1.02rem; line-height: 1.56; color: var(--ink-muted); max-width: 64ch; margin: 0; }}

    /* Architectural Module Spec List (not a 3-col icon card grid) */
    .spec-table-wrap {{ overflow-x: auto; background: var(--surface); border: 2px solid var(--rule); }}
    .spec-table {{ width: 100%; border-collapse: collapse; font-size: 0.94rem; }}
    .spec-table th {{
      text-align: left; padding: 14px 16px; background: var(--code-bg); color: #FFFFFF;
      font-family: var(--font-display); font-size: 0.9rem; font-weight: 700;
    }}
    .spec-table td {{ padding: 14px 16px; border-bottom: 1px solid var(--rule-soft); vertical-align: top; line-height: 1.5; }}
    .spec-table tr:last-child td {{ border-bottom: 0; }}
    .spec-table tr.row-ours td {{ background: #EFF6FF; }}

    /* Code Specimen Inspector */
    .inspector-box {{ background: var(--surface); border: 2px solid var(--rule); }}
    .tab-bar {{
      display: flex; flex-wrap: wrap; background: var(--surface-alt); border-bottom: 2px solid var(--rule);
    }}
    .tab-bar button[role="tab"] {{
      min-height: 48px; padding: 12px 18px; background: transparent; border: 0;
      border-right: 1px solid var(--rule-soft); font-family: var(--font-mono);
      font-size: 0.85rem; font-weight: 600; color: var(--ink); cursor: pointer;
    }}
    .tab-bar button[role="tab"][aria-selected="true"] {{
      background: var(--code-bg); color: #38BDF8;
    }}
    .tab-panel {{ padding: 20px; }}
    .panel-bar {{
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      flex-wrap: wrap; margin-bottom: 12px;
    }}
    .panel-bar span {{ font-size: 0.9rem; color: var(--ink-muted); }}
    .tab-panel pre {{
      background: var(--code-bg); color: var(--code-ink); padding: 16px 18px;
      font-family: var(--font-mono); font-size: 0.8rem; line-height: 1.55;
      overflow-x: auto; margin: 0;
    }}

    /* 5% Fee Savings Calculator + License Comparison */
    .calc-grid {{ display: grid; grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr); gap: 32px; align-items: start; }}
    .calc-panel {{ background: var(--surface); border: 2px solid var(--rule); padding: 24px; }}
    .calc-fields {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 20px; }}
    .calc-fields label {{ display: block; font-size: 0.88rem; font-weight: 700; margin-bottom: 6px; }}
    .calc-fields input, .calc-fields select {{
      width: 100%; min-height: 44px; padding: 10px 12px; font-family: var(--font-mono);
      font-size: 0.94rem; background: var(--ground); border: 1px solid var(--rule-soft); color: var(--ink);
    }}
    .calc-outputs {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }}
    .calc-cell {{ background: var(--surface-alt); padding: 14px 16px; }}
    .calc-cell .lbl {{ font-size: 0.82rem; color: var(--ink-muted); display: block; margin-bottom: 6px; }}
    .calc-cell .val {{ font-family: var(--font-display); font-size: 1.55rem; font-weight: 700; color: var(--ink); }}
    .calc-cell .val.accent {{ color: var(--accent); }}
    .calc-cell .val.ok {{ color: var(--signal-ok); }}
    .calc-summary {{ margin: 16px 0 0; font-size: 0.93rem; line-height: 1.55; color: var(--ink-muted); }}

    /* Visual 2:3 Pin Catalog Gallery */
    .pin-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px; align-items: start; }}
    .pin-item {{ margin: 0; background: var(--surface); border: 2px solid var(--rule); display: flex; flex-direction: column; }}
    .pin-media-link {{ display: block; border-bottom: 2px solid var(--rule); background: var(--surface-alt); }}
    .pin-item img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; }}
    .pin-cap {{ padding: 18px 20px 20px; display: flex; flex-direction: column; gap: 10px; }}
    .pin-cap h3 {{ font-size: 1.06rem; line-height: 1.28; margin: 0; }}
    .pin-cap p {{ font-size: 0.9rem; line-height: 1.5; color: var(--ink-muted); margin: 0; }}
    .pin-actions {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-top: 6px; }}
    .feed-links {{ display: flex; flex-wrap: wrap; gap: 18px; margin-top: 24px; font-size: 0.94rem; }}

    /* Licenses & FAQ */
    .license-split {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
    .license-box {{ background: var(--surface); border: 2px solid var(--rule); padding: 26px; }}
    .license-box.team {{ background: var(--code-bg); color: #FFFFFF; }}
    .license-box h3 {{ font-size: 1.35rem; margin: 0 0 8px; }}
    .license-price {{ font-family: var(--font-display); font-size: 2.2rem; font-weight: 700; margin: 0 0 14px; color: var(--accent); }}
    .license-box.team .license-price {{ color: #38BDF8; }}
    .license-box ul {{ margin: 0 0 20px; padding-left: 20px; line-height: 1.6; }}
    .license-box.team li {{ color: #CBD5E1; }}
    .faq-list {{ display: flex; flex-direction: column; gap: 12px; max-width: 78ch; }}
    .faq-item {{ background: var(--surface); border: 1px solid var(--rule-soft); padding: 16px 20px; }}
    .faq-item summary {{ font-family: var(--font-display); font-weight: 700; font-size: 1.04rem; cursor: pointer; }}
    .faq-item p {{ margin: 12px 0 0; font-size: 0.96rem; line-height: 1.58; color: var(--ink-muted); }}

    .site-footer {{ background: var(--surface); border-top: 2px solid var(--rule); padding: 28px 0 40px; font-size: 0.9rem; color: var(--ink-muted); }}
    .footer-inner {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 16px; }}
    .site-footer a {{ color: var(--ink); font-weight: 600; }}

    @media (max-width: 980px) {{
      .hero-grid, .calc-grid, .pin-grid, .license-split {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 16px; }}
      .wrap.header-inner {{ padding-top: 14px; padding-bottom: 16px; }}
      .hero-section {{ padding: 34px 0 36px; }}
      .wb-row, .calc-fields, .calc-outputs {{ grid-template-columns: 1fr; }}
    }}
  </style>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
  new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
  }})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
  <script type="application/ld+json">{build_product_jsonld()}</script>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand-link" href="../">Listingrail Packs</a>
      <nav class="top-nav" aria-label="Product navigation">
        <a href="#modules">Architecture</a>
        <a href="#code-inspector">Code Sample</a>
        <a href="#compare">5% Fee Math</a>
        <a href="#visual-catalog">2:3 Pins</a>
        <a href="./guide/">CWS v2 Guide</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Starter Kit ($39)</a>
      </nav>
    </div>
  </header>

  <main id="main-content">
    <section class="hero-section">
      <div class="wrap hero-grid">
        <div class="hero-copy">
          <h1>Direct Stripe for Chrome MV3</h1>
          <p class="hero-lead">Skip 5% payment wrappers and retired Chrome Web Store API v1 scripts. Download a tested TypeScript Manifest V3 extension, zero-dependency Node 22+ Stripe HMAC-SHA256 licensing server, and GitHub Actions CWS API v2 pipeline in one 38.2 KB ZIP.</p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Download Solo Kit ($39 Once)</a>
            <a class="btn-secondary" href="./guide/">Read CWS API v2 Setup Guide</a>
          </div>
          <p class="hero-terms">One-time payment via Gumroad Merchant of Record. Solo $39 (1 dev) or Team $119 (up to 10 devs). Inspect the free MIT <a class="text-link" href="{SAMPLE_REPO_URL}" target="_blank" rel="noopener noreferrer">mv3-stripe-license-lite</a> repo first.</p>
          <div class="answer-box">
            <strong>Direct answer:</strong> Every payment goes straight into your own Stripe account via Stripe Payment Links tagged with <code>client_reference_id</code>. Your Node 22+ server verifies raw-body HMAC-SHA256 webhooks with a 5-minute replay guard, hashes buyer emails with a peppered digest, and unlocks a 7-day offline grace cache in the MV3 service worker.
          </div>
        </div>

        <aside class="workbench-panel" aria-label="Interactive MV3 Install-Key and Stripe Payment Link Simulator">
          <div class="wb-head">
            <span class="wb-title">mv3-stripe-license-lite // live installKey simulator</span>
            <button type="button" class="wb-btn" id="mv3-regen-key">Generate installKey</button>
          </div>
          <div class="wb-body">
            <div class="wb-row">
              <div class="wb-field">
                <label for="mv3-paylink">Your Stripe Payment Link URL</label>
                <input id="mv3-paylink" type="url" value="https://buy.stripe.com/test_mv3_pro_monthly">
              </div>
              <div class="wb-field">
                <label for="mv3-plan">Entitlement plan</label>
                <select id="mv3-plan">
                  <option value="lifetime">lifetime</option>
                  <option value="monthly">monthly</option>
                </select>
              </div>
            </div>
            <div class="wb-field">
              <label for="mv3-install-key">32-char MV3 installKey (chrome.storage.local)</label>
              <input id="mv3-install-key" type="text" value="k9P4mX2qR8vL1nT6wB5zY0cD7fH3jS_A" readonly>
            </div>
            <pre class="wb-code" id="mv3-tagged-output"></pre>
            <div class="wb-status" id="mv3-verify-status">HMAC-SHA256 verified | 7-day offline grace cache armed | 0% middleware cut</div>
          </div>
        </aside>
      </div>
    </section>

    <section class="section-band alt" id="modules">
      <div class="wrap">
        <div class="section-head">
          <h2>Four production modules in one 38.2 KB TypeScript archive</h2>
          <p>Built from scratch for Node 22+ and Chromium Manifest V3. No third-party license SaaS, no raw buyer PII stored on disk, and no deprecated Chrome Web Store API v1 calls.</p>
        </div>
        <div class="spec-table-wrap">
          <table class="spec-table">
            <thead>
              <tr>
                <th>Module</th>
                <th>Included files &amp; behavior</th>
                <th>Verification included</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>1. Manifest V3 Extension</strong><br><span class="mono">starter-kit/extension/</span></td>
                <td>TypeScript + esbuild bundle: popup Free/Pro views, Stripe Payment Link checkout with <code>client_reference_id</code>, billing-email multi-device restore, <code>chrome.storage.sync</code> options page, ephemeral-safe service worker with <code>chrome.alarms</code> refresh, content script, and 7-day offline grace cache.</td>
                <td class="mono">extension/tests/license.test.ts + Playwright unpacked MV3 E2E</td>
              </tr>
              <tr>
                <td><strong>2. Direct Stripe Licensing Server</strong><br><span class="mono">starter-kit/server/</span></td>
                <td>Zero-dependency Node 22+ TypeScript HTTP server: raw-body HMAC-SHA256 webhook check via <code>crypto.timingSafeEqual</code>, 5-minute replay guard, event deduplication, peppered HMAC-SHA256 digests for emails/keys, clean canceled-sub-to-lifetime upgrade handling, per-IP rate limiter, <code>Dockerfile</code>, and <code>setup-stripe.mjs</code>.</td>
                <td class="mono">server/tests/server.test.ts (signatures, replay, upgrades, rate limits)</td>
              </tr>
              <tr>
                <td><strong>3. Chrome Web Store API v2 CI</strong><br><span class="mono">starter-kit/cws/</span></td>
                <td>OAuth2 refresh-token exchange, <code>chromewebstore.googleapis.com/upload/v2</code> uploader, async status polling, <code>/v2/:publish</code> submission, manifest permission-diff guard, and tag-triggered <code>release-cws.yml</code> GitHub Actions workflow.</td>
                <td class="mono">cws/tests/cws-v2.test.ts (polling, error handling, permission diff)</td>
              </tr>
              <tr>
                <td><strong>4. Automated Test Harness</strong><br><span class="mono">starter-kit/e2e/</span></td>
                <td>Deterministic Vitest unit and HTTP contract suite plus Playwright unpacked Chromium extension harness loading the built MV3 folder end to end.</td>
                <td class="mono">npm run check (typecheck + Vitest + Playwright E2E)</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section-band" id="code-inspector">
      <div class="wrap">
        <div class="section-head">
          <h2>Inspect the real TypeScript and CI pipeline code</h2>
          <p>Read the verbatim MIT license client sample, the Node 22+ raw-body HMAC webhook guard, and the Chrome Web Store API v2 GitHub Actions release script before downloading.</p>
        </div>
        <div class="inspector-box" data-inspector>
          <div class="tab-bar" role="tablist" aria-label="Starter kit source tabs">
            <button type="button" role="tab" id="tab-client" aria-controls="panel-client" aria-selected="true">license-client.ts (MIT)</button>
            <button type="button" role="tab" id="tab-webhook" aria-controls="panel-webhook" aria-selected="false">server/webhook.ts</button>
            <button type="button" role="tab" id="tab-cws" aria-controls="panel-cws" aria-selected="false">cws-v2-publish.mjs</button>
            <button type="button" role="tab" id="tab-ci" aria-controls="panel-ci" aria-selected="false">release-cws.yml</button>
          </div>
          <div class="tab-panel" role="tabpanel" id="panel-client" aria-labelledby="tab-client">
            <div class="panel-bar">
              <span>Verbatim MIT client from <code>benthepythondev00/mv3-stripe-license-lite</code>.</span>
              <button type="button" class="btn-secondary" data-copy-target="code-client">Copy TypeScript</button>
            </div>
            <pre id="code-client">{html.escape(LICENSE_CLIENT_SAMPLE_TS)}</pre>
          </div>
          <div class="tab-panel" role="tabpanel" id="panel-webhook" aria-labelledby="tab-webhook" hidden>
            <div class="panel-bar">
              <span>Zero-dependency Node 22+ HMAC-SHA256 verification and 5-minute replay window.</span>
              <button type="button" class="btn-secondary" data-copy-target="code-webhook">Copy Server Snippet</button>
            </div>
            <pre id="code-webhook">{html.escape(WEBHOOK_SERVER_SNIPPET_TS)}</pre>
          </div>
          <div class="tab-panel" role="tabpanel" id="panel-cws" aria-labelledby="tab-cws" hidden>
            <div class="panel-bar">
              <span>Chrome Web Store API v2 upload, status polling, permission diff, and publish flow.</span>
              <button type="button" class="btn-secondary" data-copy-target="code-cws">Copy CWS v2 Flow</button>
            </div>
            <pre id="code-cws">{html.escape(CWS_V2_CLI_SNIPPET)}</pre>
          </div>
          <div class="tab-panel" role="tabpanel" id="panel-ci" aria-labelledby="tab-ci" hidden>
            <div class="panel-bar">
              <span>Tag-triggered GitHub Actions workflow included in <code>.github/workflows/release-cws.yml</code>.</span>
              <button type="button" class="btn-secondary" data-copy-target="code-ci">Copy Workflow YAML</button>
            </div>
            <pre id="code-ci">{html.escape(RELEASE_CWS_YML_SNIPPET)}</pre>
          </div>
        </div>
      </div>
    </section>

    <section class="section-band alt" id="compare">
      <div class="wrap">
        <div class="section-head">
          <h2>Calculate your 5% middleware savings and compare alternatives</h2>
          <p>Hosted extension payment wrappers take 5% of gross revenue forever on top of Stripe card fees. Model your monthly extension revenue below against a one-time $39 Solo or $119 Team license.</p>
        </div>
        <div class="calc-grid">
          <div class="calc-panel">
            <div class="calc-fields">
              <div>
                <label for="mv3-mrr">Monthly extension revenue (USD)</label>
                <input id="mv3-mrr" type="number" min="100" max="500000" step="100" value="2000">
              </div>
              <div>
                <label for="mv3-tier">Starter kit license</label>
                <select id="mv3-tier">
                  <option value="39">Solo License ($39 once)</option>
                  <option value="119">Team / Agency ($119 once)</option>
                </select>
              </div>
            </div>
            <div class="calc-outputs">
              <div class="calc-cell">
                <span class="lbl">5% cut in Year 1</span>
                <span class="val" id="mv3-out-yr1">$1,200</span>
              </div>
              <div class="calc-cell">
                <span class="lbl">Break-even sales</span>
                <span class="val accent" id="mv3-out-be">$780</span>
              </div>
              <div class="calc-cell">
                <span class="lbl">3-year net savings</span>
                <span class="val ok" id="mv3-out-save">$3,561</span>
              </div>
            </div>
            <p class="calc-summary" id="mv3-calc-summary">At $2,000/mo revenue, a 5% middleware wrapper charges $1,200/yr ($3,600 over 3 years) on top of Stripe. The $39 Solo kit pays for itself after $780 in cumulative sales.</p>
          </div>

          <div class="spec-table-wrap">
            <table class="spec-table">
              <thead>
                <tr>
                  <th>Option</th>
                  <th>Price</th>
                  <th>Ongoing fee</th>
                  <th>CWS API v2 CI</th>
                  <th>Tests</th>
                </tr>
              </thead>
              <tbody>
                {"".join(comp_rows_html)}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="section-band" id="visual-catalog">
      <div class="wrap">
        <div class="section-head">
          <h2>2:3 visual engineering blueprints and Pinterest Rich Pin catalog</h2>
          <p>Save any 1400x2100 architecture sheet or cost benchmark directly to your developer engineering boards, or subscribe to the machine-readable Pinterest Catalog feeds below.</p>
        </div>
        <div class="pin-grid">
{chr(10).join(pin_cards_html)}
        </div>
        <div class="feed-links">
          <a class="text-link" href="./pinterest-catalog.csv">Pinterest Catalog CSV</a>
          <a class="text-link" href="./catalog.xml">Pinterest RSS / Merchant XML</a>
          <a class="text-link" href="./pinterest-catalog.json">Visual Catalog JSON Manifest</a>
          <a class="text-link" href="../{SLUG}.md">Markdown Spec Twin</a>
        </div>
      </div>
    </section>

    <section class="section-band alt" id="licenses">
      <div class="wrap">
        <div class="section-head">
          <h2>Simple one-time developer licenses</h2>
          <p>Zero subscriptions, zero seat renewals, and zero revenue share. Choose Solo for your own extensions or Team for studio and client projects.</p>
        </div>
        <div class="license-split">
          <div class="license-box">
            <h3>Solo License</h3>
            <p class="license-price">$39 once</p>
            <ul>
              <li>1 developer seat, unlimited personal and commercial Chrome/Chromium extensions</li>
              <li>Full TypeScript MV3 extension, Node 22+ Stripe server, and CWS API v2 CLI</li>
              <li>Vitest unit/contract tests + Playwright unpacked Chrome E2E suite</li>
            </ul>
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Buy Solo License ($39)</a>
          </div>
          <div class="license-box team">
            <h3>Team / Agency License</h3>
            <p class="license-price">$119 once</p>
            <ul>
              <li>Up to 10 developers on unlimited internal and client extension projects</li>
              <li>Same full source code, Dockerfile, setup-stripe.mjs, and CWS API v2 GitHub Actions</li>
              <li>Non-exclusive commercial usage rights (starter kit itself cannot be resold as a template)</li>
            </ul>
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{TEAM_PRICE_USD}">Buy Team License ($119)</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section-band" id="faq">
      <div class="wrap">
        <div class="section-head">
          <h2>Frequently asked questions</h2>
          <p>Technical answers about Stripe webhooks, Chrome Web Store API v2, Node 22+ requirements, and licensing terms.</p>
        </div>
        <div class="faq-list">
{chr(10).join(faq_html)}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-inner">
      <div>Independent developer starter kit by Ben (<a href="{GUMROAD_STOREFRONT}">benthepythondev.gumroad.com</a>). Not affiliated with Google LLC, Chrome Web Store, Stripe, Inc., or ExtensionPay.</div>
      <div><a href="../">All Ops Packs</a> &middot; <a href="./guide/">CWS API v2 Guide</a> &middot; <a href="../{SLUG}.md">Markdown</a> &middot; <a href="{SAMPLE_REPO_URL}" target="_blank" rel="noopener noreferrer">MIT Sample</a></div>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script>
    (function () {{
      var ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-";
      var keyInput = document.getElementById("mv3-install-key");
      var payInput = document.getElementById("mv3-paylink");
      var planSel = document.getElementById("mv3-plan");
      var outCode = document.getElementById("mv3-tagged-output");
      var regenBtn = document.getElementById("mv3-regen-key");

      function genKey(len) {{
        var buf = new Uint8Array(len);
        if (window.crypto && window.crypto.getRandomValues) {{
          window.crypto.getRandomValues(buf);
        }} else {{
          for (var i = 0; i < len; i++) buf[i] = Math.floor(Math.random() * 256);
        }}
        var s = "";
        for (var j = 0; j < len; j++) s += ALPHABET[buf[j] % ALPHABET.length];
        return s;
      }}

      function renderSim() {{
        var key = (keyInput.value || "").trim() || "k9P4mX2qR8vL1nT6wB5zY0cD7fH3jS_A";
        var base = (payInput.value || "").trim() || "https://buy.stripe.com/test_mv3_pro_monthly";
        var plan = planSel.value || "lifetime";
        var tagged = base;
        try {{
          var u = new URL(base);
          u.searchParams.set("client_reference_id", key);
          tagged = u.toString();
        }} catch (_) {{
          tagged = "https://buy.stripe.com/test_mv3_pro_monthly?client_reference_id=" + encodeURIComponent(key);
        }}
        outCode.textContent =
          "// 1. Popup opens tagged Stripe Payment Link\\n" +
          tagged + "\\n\\n" +
          "// 2. Service worker verifies via Node 22+ server\\n" +
          "GET /licenses/verify?product=my-ext&key=" + key + "\\n" +
          '=> 200 OK {{"active": true, "plan": "' + plan + '", "graceDays": 7}}';
      }}

      if (regenBtn) {{
        regenBtn.addEventListener("click", function () {{
          keyInput.value = genKey(32);
          renderSim();
        }});
      }}
      if (payInput) payInput.addEventListener("input", renderSim);
      if (planSel) planSel.addEventListener("change", renderSim);
      renderSim();

      var mrrInput = document.getElementById("mv3-mrr");
      var tierSel = document.getElementById("mv3-tier");
      var outYr1 = document.getElementById("mv3-out-yr1");
      var outBe = document.getElementById("mv3-out-be");
      var outSave = document.getElementById("mv3-out-save");
      var outSum = document.getElementById("mv3-calc-summary");

      function fmtUsd(n) {{
        return "$" + Math.round(n).toLocaleString("en-US");
      }}

      function recalcFees() {{
        var mrr = Math.max(0, Number(mrrInput.value) || 0);
        var kitPrice = Number(tierSel.value) || 39;
        var yr1Cut = mrr * 12 * 0.05;
        var yr3Cut = yr1Cut * 3;
        var breakEven = kitPrice / 0.05;
        var netSave = Math.max(0, yr3Cut - kitPrice);
        var tierLabel = kitPrice === 119 ? "$119 Team" : "$39 Solo";

        outYr1.textContent = fmtUsd(yr1Cut);
        outBe.textContent = fmtUsd(breakEven);
        outSave.textContent = fmtUsd(netSave);
        outSum.textContent =
          "At " + fmtUsd(mrr) + "/mo revenue, a 5% middleware wrapper charges " +
          fmtUsd(yr1Cut) + "/yr (" + fmtUsd(yr3Cut) + " over 3 years) on top of Stripe. " +
          "The " + tierLabel + " kit pays for itself after " + fmtUsd(breakEven) + " in cumulative sales.";
      }}

      if (mrrInput) mrrInput.addEventListener("input", recalcFees);
      if (tierSel) tierSel.addEventListener("change", recalcFees);
      recalcFees();
    }})();
  </script>
</body>
</html>
"""


def render_guide_page() -> str:
    pin1 = PIN_SPECS[1]
    pin1_png = f"{CANONICAL}{pin1['stem']}.png"
    pin1_save = html.escape(pinterest_save_url(pin1))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Direct Stripe MV3 Licensing &amp; Chrome Web Store API v2 Setup Guide</title>
  <meta name="description" content="{html.escape(pin1['description'])}">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Article Rich Pin Metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="Set up direct Stripe MV3 licensing and Chrome Web Store API v2 CI">
  <meta property="og:description" content="{html.escape(pin1['description'])}">
  <meta property="og:image" content="{pin1_png}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Chrome Extension Engineering">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Direct Stripe MV3 Licensing &amp; CWS API v2 CI Guide">
  <meta name="twitter:description" content="{html.escape(pin1['description'])}">
  <meta name="twitter:image" content="{pin1_png}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../../packs.css">
  <style>
    :root {{
      --ground: #F4F7FC;
      --surface: #FFFFFF;
      --surface-alt: #EAF0F8;
      --ink: #0F172A;
      --ink-muted: #475569;
      --rule: #0F172A;
      --rule-soft: #CBD5E1;
      --accent: #0B57D0;
      --accent-hover: #0842A0;
      --code-bg: #0D1522;
      --code-ink: #E2E8F0;
      --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
      --font-body: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    body {{ background: var(--ground); color: var(--ink); font-family: var(--font-body); }}
    h1, h2 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }}
    code {{ overflow-wrap: anywhere; font-family: var(--font-mono); }}
    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--surface); }}
    .header-inner {{ padding-top: 14px; padding-bottom: 14px; }}
    .brand-link {{ font-family: var(--font-display); font-weight: 700; font-size: 1.18rem; color: var(--ink); text-decoration: none; }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 12px 18px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem; }}
    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 22px; background: var(--accent); color: #FFFFFF;
      font-weight: 700; text-decoration: none; border: 2px solid var(--accent);
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{ background: var(--accent-hover); border-color: var(--accent-hover); color: #FFFFFF; text-decoration: none; }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 18px; background: var(--surface); color: var(--ink);
      font-weight: 600; text-decoration: none; border: 2px solid var(--rule);
    }}
    .btn-secondary:hover {{ background: var(--surface-alt); color: var(--ink); text-decoration: none; }}

    .guide-layout {{
      display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.75fr);
      gap: 44px; padding: 48px 0 64px; align-items: start;
    }}
    .guide-article, .pin-aside {{ min-width: 0; max-width: 100%; }}
    .guide-article h1 {{ font-size: clamp(1.75rem, 3.5vw, 2.9rem); line-height: 1.08; margin: 0 0 16px; }}
    .guide-meta {{ font-size: 0.92rem; color: var(--ink-muted); margin: 0 0 28px; }}
    .guide-article h2 {{ font-size: 1.55rem; margin: 36px 0 12px; }}
    .guide-article p, .guide-article li {{ font-size: 1.02rem; line-height: 1.62; color: var(--ink-muted); max-width: 66ch; }}
    .guide-article pre {{
      background: var(--code-bg); color: var(--code-ink); padding: 16px 18px;
      font-family: var(--font-mono); font-size: 0.79rem; line-height: 1.55; overflow-x: auto; margin: 16px 0;
    }}
    .pin-aside {{ background: var(--surface); border: 2px solid var(--rule); padding: 20px; }}
    .pin-aside img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; border: 1px solid var(--rule-soft); }}
    .pin-aside p {{ font-size: 0.92rem; color: var(--ink-muted); line-height: 1.52; margin: 14px 0 18px; }}
    .aside-actions {{ display: flex; flex-direction: column; gap: 10px; }}
    .site-footer {{ background: var(--surface); border-top: 2px solid var(--rule); padding: 26px 0; font-size: 0.9rem; color: var(--ink-muted); }}
    .site-footer a {{ color: var(--ink); font-weight: 600; }}

    @media (max-width: 900px) {{
      .guide-layout {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 16px; }}
      .wrap.header-inner {{ padding-top: 14px; padding-bottom: 16px; }}
      .guide-layout {{ padding: 32px 0 48px; }}
    }}
  </style>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
  new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
  }})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
  <script type="application/ld+json">{build_article_jsonld()}</script>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand-link" href="../../">Listingrail Packs</a>
      <nav class="top-nav" aria-label="Guide navigation">
        <a href="../">Starter Kit Overview</a>
        <a href="../#compare">5% Fee Math</a>
        <a href="{SAMPLE_REPO_URL}" target="_blank" rel="noopener noreferrer">MIT Sample</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Download Kit ($39)</a>
      </nav>
    </div>
  </header>

  <main id="main-content">
    <div class="wrap guide-layout">
      <article class="guide-article">
        <h1>Direct Stripe MV3 &amp; CWS API v2 setup</h1>
        <p class="guide-meta">By Ben (benthepythondev) &middot; Updated {TODAY} &middot; Node 22+ TypeScript &middot; 0% middleware fee</p>

        <p>This rollout guide walks through the four stages shipped inside the Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit: generating a stable install key inside the Manifest V3 service worker, provisioning your own Stripe Payment Links and webhooks, verifying entitlements with zero dependencies, and publishing updates through Chrome Web Store API v2.</p>

        <h2>1. Tag Stripe Payment Links with an MV3 install key</h2>
        <p>Inside the popup and ephemeral service worker, the starter kit generates a 32-character cryptographically random <code>installKey</code> persisted in <code>chrome.storage.local</code>. When a user clicks Upgrade, the extension opens your Stripe Payment Link with <code>?client_reference_id=&lt;installKey&gt;</code> so Stripe echoes the exact install identifier back to your webhook without requiring a separate login wall first.</p>
        <pre>{html.escape(LICENSE_CLIENT_SAMPLE_TS)}</pre>

        <h2>2. Provision Stripe Products, Prices, and HMAC-SHA256 Webhooks</h2>
        <p>Run the included <code>setup-stripe.mjs</code> script against your own Stripe test or live secret key to create monthly and lifetime Products, Prices, Payment Links, and the webhook endpoint. The Node 22+ server verifies the raw request body with <code>crypto.timingSafeEqual</code>, rejects timestamps older than 5 minutes, deduplicates Stripe event IDs, and stores only peppered HMAC-SHA256 digests of buyer emails and install keys.</p>
        <pre>{html.escape(WEBHOOK_SERVER_SNIPPET_TS)}</pre>

        <h2>3. Keep paid users unlocked offline with chrome.alarms</h2>
        <p>Manifest V3 service workers terminate after idle periods. Instead of keeping in-memory state, the starter kit schedules a <code>chrome.alarms</code> periodic check, caches the signed entitlement result for a 7-day offline grace window in extension storage, and supports billing-email restore when a buyer installs your extension on a second workstation.</p>

        <h2>4. Publish via Chrome Web Store API v2 and GitHub Actions</h2>
        <p>Because Chrome Web Store API v1 is retired, the kit ships a standalone v2 CLI and tag-triggered <code>release-cws.yml</code> workflow. Pushing a <code>v*.*.*</code> tag runs TypeScript checks, Vitest contract tests, Playwright unpacked Chrome E2E tests, a manifest permission-diff guard, async <code>upload/v2</code> polling, and <code>:publish</code> submission.</p>
        <pre>{html.escape(RELEASE_CWS_YML_SNIPPET)}</pre>

        <h2>Next step</h2>
        <p>Clone the free MIT sample <a href="{SAMPLE_REPO_URL}" target="_blank" rel="noopener noreferrer">mv3-stripe-license-lite</a> to test the client helpers locally, or download the complete 38.2 KB starter ZIP ($39 Solo / $119 Team) from Gumroad.</p>
      </article>

      <aside class="pin-aside" aria-label="CWS API v2 Pipeline Reference Pin">
        <picture>
          <source srcset="../{pin1['stem']}.webp" type="image/webp">
          <img src="../{pin1['stem']}.png" width="1000" height="1500" alt="{html.escape(pin1['alt'])}">
        </picture>
        <p>Save the 1400x2100 Chrome Web Store API v2 GitHub Actions blueprint to your developer engineering Pinterest board.</p>
        <div class="aside-actions">
          <a class="btn-secondary" href="{pin1_save}" target="_blank" rel="noopener noreferrer">Save Guide Pin on Pinterest</a>
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Full Starter Kit ($39)</a>
          <a class="btn-secondary" href="../">Back to Product Spec</a>
        </div>
      </aside>
    </div>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      Independent developer starter kit by Ben (<a href="{GUMROAD_STOREFRONT}">benthepythondev.gumroad.com</a>). Not affiliated with Google LLC, Chrome Web Store, Stripe, Inc., or ExtensionPay.
    </div>
  </footer>
  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def render_markdown_twin() -> str:
    faq_lines = []
    for q, a in FAQS:
        faq_lines.append(f"### {q}\n\n{a}\n")
    pin_lines = []
    for i, pin in enumerate(PIN_SPECS, start=1):
        pin_lines.append(
            f"- Pin {i} ({pin['rich_pin_type']}): {pin['pin_title']} | "
            f"PNG: {CANONICAL}{pin['stem']}.png | WebP: {CANONICAL}{pin['stem']}.webp"
        )
    return f"""# {PRODUCT_NAME}

> Production TypeScript Manifest V3 Chrome extension starter kit with direct Stripe Payment Links, zero-dependency Node 22+ HMAC-SHA256 licensing server, 7-day offline grace cache, and Chrome Web Store API v2 CI.

- Canonical product page: {CANONICAL}
- CWS API v2 setup guide: {GUIDE_CANONICAL}
- Direct Gumroad checkout: {GUMROAD_URL}
- Storefront: {GUMROAD_STOREFRONT}
- Free MIT client sample: {SAMPLE_REPO_URL}
- Price: $39.00 one-time (Solo, 1 developer) / $119.00 one-time (Team / Agency, up to 10 developers)
- Archive size: {ZIP_SIZE} ({ZIP_FILENAME})
- Verified: {TODAY}

## What is included

1. **Manifest V3 Extension (TypeScript + esbuild):** Popup UI with Free/Pro states, direct Stripe Payment Link checkout tagged with `?client_reference_id=<installKey>`, billing-email multi-device restore, `chrome.storage.sync` options page, ephemeral-safe background service worker with `chrome.alarms` license refresh, content script example, and a 7-day offline grace cache.
2. **Self-Hosted Direct Stripe Licensing Server (Node 22+ TypeScript, zero dependencies):** Raw-body HMAC-SHA256 webhook verification with `crypto.timingSafeEqual`, 5-minute replay window, event deduplication, peppered HMAC-SHA256 digests for buyer emails and install keys (no raw PII stored on disk), clean canceled-subscription-to-lifetime upgrade path, per-IP rate limiting, `Dockerfile`, and `setup-stripe.mjs`.
3. **Chrome Web Store API v2 CLI and GitHub Actions CI:** Targets `chromewebstore.googleapis.com/upload/v2` and `/v2/:publish` with OAuth2 refresh-token exchange, async upload polling, manifest permission-diff guard, and tag-triggered `release-cws.yml`.
4. **Tests Included:** Vitest unit and HTTP contract test suite plus a Playwright unpacked Chrome extension E2E test suite.

## Cost benchmark (verified Dec 2026)

- Solo License ($39 once): 0% ongoing middleware fee; breaks even vs a 5% wrapper after $780 in cumulative sales.
- Team License ($119 once): up to 10 developers, 0% ongoing middleware fee; breaks even vs a 5% wrapper after $2,380 in sales.
- ExtensionPay (ExtPay.js): $0 upfront + 5% forever on top of Stripe ($1,200/yr at $2,000/mo revenue; $3,000/yr at $5,000/mo revenue).
- Shipped (SaaS + Extension): $207 once (Lemon Squeezy setup, no CWS API v2 CI).
- TurboStarter: $244 to $524 promo ($349 to $749 list) multi-platform bundle.

## Pinterest Visual Catalog & Feeds

{chr(10).join(pin_lines)}
- Pinterest Catalog CSV: {CANONICAL}pinterest-catalog.csv
- Pinterest Catalog RSS/XML: {CANONICAL}catalog.xml
- Visual Catalog JSON Manifest: {CANONICAL}pinterest-catalog.json

## FAQ

{chr(10).join(faq_lines)}
Independent developer starter kit. Not affiliated with Google LLC, Chrome Web Store, Stripe, Inc., or ExtensionPay.
"""


def write_catalog_feeds(out_dir: Path, pin_meta: dict[str, dict[str, Any]]) -> None:
    # 1. CSV feed
    csv_path = out_dir / "pinterest-catalog.csv"
    fieldnames = [
        "id",
        "title",
        "description",
        "link",
        "image_link",
        "additional_image_link",
        "price",
        "availability",
        "condition",
        "brand",
        "google_product_category",
        "product_type",
        "custom_label_0",
        "custom_label_1",
    ]
    all_pngs = [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for idx, pin in enumerate(PIN_SPECS):
            img = all_pngs[idx]
            others = ",".join(u for i, u in enumerate(all_pngs) if i != idx)
            writer.writerow(
                {
                    "id": pin["id"],
                    "title": pin["title"],
                    "description": pin["description"],
                    "link": pin["link"],
                    "image_link": img,
                    "additional_image_link": others,
                    "price": f"{PRICE_STR} USD",
                    "availability": "in stock",
                    "condition": "new",
                    "brand": "benthepythondev",
                    "google_product_category": "Software > Computer Software > Compilers & Programming Tools",
                    "product_type": "Digital Downloads > Developer Starter Kits > Chrome Extensions",
                    "custom_label_0": pin["custom_label_0"],
                    "custom_label_1": pin["custom_label_1"],
                }
            )

    # 2. RSS 2.0 / Google Merchant XML feed
    ET.register_namespace("g", "http://base.google.com/ns/1.0")
    g_ns = "{http://base.google.com/ns/1.0}"
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{SHORT_NAME} - Pinterest Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        f"Pinterest Product & Article Rich Pin 2:3 visual search catalog for {PRODUCT_NAME} ($39 Solo / $119 Team)."
    )
    for idx, pin in enumerate(PIN_SPECS):
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, f"{g_ns}id").text = pin["id"]
        ET.SubElement(item, "title").text = pin["title"]
        ET.SubElement(item, "description").text = pin["description"]
        ET.SubElement(item, "link").text = pin["link"]
        ET.SubElement(item, f"{g_ns}image_link").text = all_pngs[idx]
        ET.SubElement(item, f"{g_ns}additional_image_link").text = ",".join(
            u for i, u in enumerate(all_pngs) if i != idx
        )
        ET.SubElement(item, f"{g_ns}price").text = f"{PRICE_STR} USD"
        ET.SubElement(item, f"{g_ns}availability").text = "in stock"
        ET.SubElement(item, f"{g_ns}condition").text = "new"
        ET.SubElement(item, f"{g_ns}brand").text = "benthepythondev"
        ET.SubElement(item, f"{g_ns}google_product_category").text = (
            "Software > Computer Software > Compilers & Programming Tools"
        )
        ET.SubElement(item, f"{g_ns}product_type").text = (
            "Digital Downloads > Developer Starter Kits > Chrome Extensions"
        )
    ET.indent(rss, space="  ")
    (out_dir / "catalog.xml").write_text(
        ET.tostring(rss, encoding="unicode", xml_declaration=True), encoding="utf-8"
    )

    # 3. Structured JSON manifest
    manifest = {
        "schemaVersion": "1.0",
        "generatedOn": TODAY,
        "slug": SLUG,
        "productId": GUMROAD_PRODUCT_ID,
        "productName": PRODUCT_NAME,
        "priceUsd": PRICE_USD,
        "teamPriceUsd": TEAM_PRICE_USD,
        "currency": "USD",
        "canonicalUrl": CANONICAL,
        "guideUrl": GUIDE_CANONICAL,
        "gumroadUrl": GUMROAD_URL,
        "storefrontUrl": GUMROAD_STOREFRONT,
        "sampleRepoUrl": SAMPLE_REPO_URL,
        "catalogCsvUrl": f"{CANONICAL}pinterest-catalog.csv",
        "catalogXmlUrl": f"{CANONICAL}catalog.xml",
        "markdownTwinUrl": MD_URL,
        "pins": [
            {
                "index": idx,
                "id": pin["id"],
                "stem": pin["stem"],
                "richPinType": pin["rich_pin_type"],
                "title": pin["title"],
                "pinTitle": pin["pin_title"],
                "description": pin["description"],
                "alt": pin["alt"],
                "link": pin["link"],
                "imageUrl": f"{CANONICAL}{pin['stem']}.png",
                "webpUrl": f"{CANONICAL}{pin['stem']}.webp",
                "saveButtonUrl": pinterest_save_url(pin),
                "pngDimensions": list(PNG_SIZE),
                "webpDimensions": list(WEBP_SIZE),
                "pngBytes": pin_meta[pin["stem"]]["png_bytes"],
                "webpBytes": pin_meta[pin["stem"]]["webp_bytes"],
                "sha256": pin_meta[pin["stem"]]["sha256"],
                "dhash": pin_meta[pin["stem"]]["dhash"],
            }
            for idx, pin in enumerate(PIN_SPECS)
        ],
    }
    (out_dir / "pinterest-catalog.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )


def verify_artifacts(out_dir: Path) -> list[str]:
    """Verify every generated file, image dimension, dHash uniqueness, and anti-slop guard."""
    errors: list[str] = []
    required = [
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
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

    for text_file in (
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
        out_dir / "pinterest-catalog.csv",
        out_dir / "catalog.xml",
        out_dir / "pinterest-catalog.json",
        MD_TWIN,
    ):
        txt = text_file.read_text(encoding="utf-8")
        if "benthepythondev00.github.io" in txt:
            errors.append(f"{text_file.name} references benthepythondev00.github.io")
        if "\u2014" in txt or "\u2013" in txt:
            errors.append(f"{text_file.name} contains em-dash or en-dash")

    hashes: list[tuple[str, str]] = []
    for pin in PIN_SPECS:
        png = out_dir / f"{pin['stem']}.png"
        webp = out_dir / f"{pin['stem']}.webp"
        if not png.is_file() or not webp.is_file():
            errors.append(f"Missing pin assets for {pin['stem']}")
            continue
        with Image.open(png) as im:
            if im.size != PNG_SIZE:
                errors.append(f"{png.name} size {im.size} != {PNG_SIZE}")
        with Image.open(webp) as im:
            if im.size != WEBP_SIZE:
                errors.append(f"{webp.name} size {im.size} != {WEBP_SIZE}")
        if webp.stat().st_size > MAX_WEBP_BYTES:
            errors.append(f"{webp.name} size {webp.stat().st_size} > {MAX_WEBP_BYTES}")
        h = dhash(png)
        hashes.append((pin["stem"], h))
        for sib_name, sib_hash in EXISTING_COVER_DHASHES.items():
            dist = hamming(h, sib_hash)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"{pin['stem']} dHash too close to {sib_name} (Hamming={dist})")

    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            dist = hamming(hashes[i][1], hashes[j][1])
            if dist < DHASH_MIN_DISTANCE:
                errors.append(
                    f"Pins {hashes[i][0]} and {hashes[j][0]} too similar (Hamming={dist})"
                )

    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Print build plan without writing files")
    parser.add_argument("--write", action="store_true", help="Render pins and write all Rich Pin assets")
    parser.add_argument("--verify", action="store_true", help="Verify generated assets on disk")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.dry_run:
        print(f"[DRY-RUN] Product: {PRODUCT_NAME} ({GUMROAD_PRODUCT_ID})")
        print(f"[DRY-RUN] Canonical Product Rich Pin: {CANONICAL}")
        print(f"[DRY-RUN] Canonical Article Rich Pin: {GUIDE_CANONICAL}")
        print(f"[DRY-RUN] Gumroad Checkout: {GUMROAD_URL} ($39 Solo / $119 Team)")
        print(f"[DRY-RUN] Output directory: {OUT_DIR}")
        print(f"[DRY-RUN] Pins to render ({len(PIN_SPECS)} at {PNG_SIZE} PNG + {WEBP_SIZE} WebP):")
        for pin in PIN_SPECS:
            print(f"  - {pin['stem']} ({pin['rich_pin_type']}): {pin['pin_title']}")
        return

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        pin_meta = render_pins(OUT_DIR)
        (OUT_DIR / "index.html").write_text(render_product_page(), encoding="utf-8")
        (GUIDE_DIR / "index.html").write_text(render_guide_page(), encoding="utf-8")
        MD_TWIN.write_text(render_markdown_twin(), encoding="utf-8")
        write_catalog_feeds(OUT_DIR, pin_meta)
        for stem, info in pin_meta.items():
            print(
                f"WROTE {stem}: PNG {info['png_bytes']} B, WebP {info['webp_bytes']} B, "
                f"dHash={info['dhash']}"
            )

    if args.verify or args.write:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print("VERIFY OK: All Rich Pin pages, 2:3 PNG/WebP pins, dHashes, and catalog feeds valid.")


if __name__ == "__main__":
    main()
