#!/usr/bin/env python3
"""Build, verify, and upload the unique Gumroad cover for QuickSave Pro — Lifetime License.

Product: QuickSave Pro — Lifetime License (Chrome Extension: Local Clipboard History & /Shortcut Snippets)
Gumroad ID: 2fTRR7r9pehr_MQhN1a-dQ==
Live URL:   https://benthepythondev.gumroad.com/l/ubzssp

Commands:
  python3 scripts/build_quicksave_pro_cover.py --render   # render 1280x720 PNG + check uniqueness
  python3 scripts/build_quicksave_pro_cover.py --verify   # verify PNG exists and passes SHA-256 / dHash checks
  python3 scripts/build_quicksave_pro_cover.py --check    # read-only check of live Gumroad og:image
  python3 scripts/build_quicksave_pro_cover.py --upload --cover-url https://...
"""

from __future__ import annotations

import argparse
import hashlib
import html as html_lib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
COVER_PATH = REPO_ROOT / "covers" / "quicksave-pro-lifetime.png"
MANIFEST_PATH = REPO_ROOT / "data" / "gumroad-covers" / "quicksave-pro-lifetime.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "2fTRR7r9pehr_MQhN1a-dQ=="
EXTERNAL_ID = f"gumroad:{PRODUCT_ID}"
LISTING_URL = "https://benthepythondev.gumroad.com/l/ubzssp"
PRODUCT_TITLE = (
    "QuickSave Pro — Lifetime License "
    "(Chrome Extension: Local Clipboard History & /Shortcut Snippets)"
)
PUBLIC_COVER_URL = "https://benthepythondev00.github.io/covers/quicksave-pro-lifetime.png"
RAW_COVER_URL = (
    "https://raw.githubusercontent.com/benthepythondev00/benthepythondev00.github.io"
    "/main/covers/quicksave-pro-lifetime.png"
)

COVER_WIDTH = 1280
COVER_HEIGHT = 720
DHASH_MIN_DISTANCE = 10
PLACEHOLDER_RE = re.compile(r"assets\.gumroad\.com/images/opengraph_image\.png", re.IGNORECASE)

# Offline snapshot of known covers across factory_cover_registry and books_cover_registry
# so CI / unit tests enforce dHash distance > 10 even without engine DB access.
KNOWN_REGISTRY_DHASHES: dict[str, str] = {
    "saas-airbnb-search-saas": "5181353704313168",
    "saas-aliexpress-product-saas": "5189343701313128",
    "saas-amazon-bestsellers-saas": "5181343701333138",
    "bundle-agency-client-reporting-pack-hero": "3d31001113714575",
    "bundle-b2b-lead-enrichment-ops-pack-hero": "494994d7d1912121",
    "bundle-ecom-catalog-pricing-pack-hero": "1ca2e6d2da0cd692",
    "bundle-proptech-deal-ops-pack-hero": "3d11003191317169",
    "bundle-proptech-deal-ops-pack-preview": "c2c8d191b9255151",
    "bundle-ecom-catalog-pricing-pack-preview": "535500415911786e",
    "bundle-b2b-lead-enrichment-ops-pack-preview": "8cc4843632a6a6a6",
    "bundle-agency-client-reporting-pack-preview": "58595859595a595b",
    "saas-managed-data-feed-saas": "5181353705213128",
    "saas-1688-image-search-saas": "5189343701313128",
    "saas-2gis-places-saas": "518d353704313168",
    "saas-7timer-astro-saas": "518d353704313168",
    "bundle-fmcsa-freight-broker-intake-pack-hero": "0ca2a6d2da8caaaa",
    "bundle-fmcsa-freight-broker-intake-pack-preview": "c288c85d119bd6a6",
    "bundle-sec-form-d-deal-flow-kit-hero": "a3a7a484a4868686",
    "bundle-sec-form-d-deal-flow-kit-preview": "d2b2b000a8951519",
    "bundle-federal-sled-grant-pipeline-pack-hero": "1ca2a6a6da8ae6a2",
    "bundle-federal-sled-grant-pipeline-pack-preview": "88889a924646c6ce",
    "bundle-shopify-plus-margin-sku-audit-kit-hero": "45a5a54545e52579",
    "bundle-shopify-plus-margin-sku-audit-kit-preview": "0123159d195167ee",
    "large-print-maze-books-for-seniors-8-5x1": "d4ea26d4b4ca9a29",
    "senior-book-1-easy-gumroad": "3b49612317192b4d",
    "large-print-maze-books-for-seniors-8-5x1--senior-book": "3b49612317192b4d",
    "large-print-maze-books-for-seniors-8-5x1--senior-medium": "1b1b195d35532bcc",
    "bold-easy-large-print-vector-mandala-col": "8ee0f0cce071c4c4",
    "gumroad:D68dp6QdXhRmq6cTPsKCIQ==": "9272721292a2d273",
    "large-print-maze-books-for-seniors-8-5x1--vol-02": "7992baa292b21131",
    "gumroad:iD8XIN9ug8vIvldmMtPgzg==": "6c9d9c9b9d9d9d6c",
}


def render_cover_html() -> str:
    """Return self-contained 1280x720 HTML/CSS for the QuickSave Pro Gumroad cover."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1280, initial-scale=1" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=IBM+Plex+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
  :root {
    --desk-bg: #17100D;
    --desk-surface: #211612;
    --desk-bar: #261A15;
    --desk-edge: #3A2922;
    --desk-ink: #F5ECE4;
    --desk-muted: #B8A498;
    --desk-faint: #8C766A;

    --parchment: #F6EFE6;
    --parchment-card: #ECE3D7;
    --parchment-deep: #E2D6C6;
    --paper: #FFFBF6;
    --paper-edge: #E8DDD0;

    --espresso: #2A1A14;
    --espresso-dark: #1E130F;
    --espresso-mid: #3C261D;
    --espresso-muted: #6C564B;
    --espresso-faint: #877166;

    --terra: #D4572C;
    --terra-deep: #A93F1B;
    --terra-bright: #EA764C;
    --terra-tint: #412116;
    --terra-light: #FCECE5;

    --gold: #D98A1A;
    --gold-soft: #FEF5E6;
    --sage: #2A8556;
    --sage-bg: #1D3326;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }

  html, body {
    width: 1280px;
    height: 720px;
    overflow: hidden;
    background: var(--desk-bg);
    font-family: 'Plus Jakarta Sans', 'Liberation Sans', sans-serif;
    color: var(--espresso);
    -webkit-font-smoothing: antialiased;
  }

  .canvas {
    width: 1280px;
    height: 720px;
    display: grid;
    grid-template-columns: 746px 534px;
  }

  /* ==================== LEFT PRODUCT STAGE (DARK ESPRESSO) ==================== */
  .stage {
    background: var(--desk-bg);
    padding: 26px 24px 22px 26px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
  }

  /* Subtle index-card top tab strip */
  .chrome-bar {
    height: 44px;
    background: var(--desk-bar);
    border: 1px solid var(--desk-edge);
    border-radius: 10px;
    padding: 0 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .chrome-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .chrome-dots {
    display: flex;
    gap: 6px;
  }

  .chrome-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #46342C;
  }

  .chrome-url {
    background: #17100D;
    border: 1px solid #35251E;
    border-radius: 6px;
    padding: 5px 12px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    font-weight: 500;
    color: #C7B4A8;
    letter-spacing: -0.01em;
  }

  .chrome-right {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .chrome-note {
    font-size: 11.5px;
    font-weight: 600;
    color: #B9A396;
  }

  .toolbar-badge {
    display: flex;
    align-items: center;
    gap: 6px;
    background: #33211A;
    border: 1px solid #4D3329;
    border-radius: 7px;
    padding: 4px 9px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    color: var(--terra-bright);
  }

  /* Dual real popup grid: Light Clipboard History + Dark /Shortcut Snippets */
  .popups-wrap {
    display: grid;
    grid-template-columns: 342px 342px;
    gap: 12px;
    align-items: start;
    margin-top: 14px;
    margin-bottom: 12px;
  }

  .popup {
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }

  .popup-light {
    background: var(--paper);
    border: 1px solid #423028;
    height: 562px;
  }

  .popup-dark {
    background: var(--espresso-dark);
    border: 1px solid #423028;
    height: 562px;
  }

  /* Authentic QuickSave header (matches full-ui-clipboard-light & full-ui-snippets-dark) */
  .qs-header {
    background: var(--espresso);
    padding: 12px 13px 11px 13px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .qs-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .qs-brand {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .qs-title {
    font-size: 14px;
    font-weight: 700;
    color: #FFF8F1;
    letter-spacing: -0.015em;
  }

  .qs-tabs {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .qs-tab {
    font-size: 11px;
    font-weight: 600;
    color: #C7B3A7;
    padding: 4px 7px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .qs-tab.active {
    background: #463027;
    color: #FFF8F1;
  }

  .qs-count {
    font-variant-numeric: tabular-nums;
    font-size: 10.5px;
    color: #D4B9AA;
  }

  .qs-tab.active .qs-count {
    color: #F3B399;
  }

  .qs-gear {
    width: 15px;
    height: 15px;
    color: #C7B3A7;
    flex-shrink: 0;
  }

  .qs-search {
    background: #3B261E;
    border-radius: 7px;
    height: 31px;
    padding: 0 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .qs-search-left {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 11.5px;
    color: #BFA99C;
  }

  .qs-starred-filter {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    font-weight: 600;
    color: #E7C995;
    font-variant-numeric: tabular-nums;
  }

  /* Light Popup Rows */
  .clip-list {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .clip-row {
    display: grid;
    grid-template-columns: 22px 1fr auto;
    align-items: center;
    gap: 10px;
    padding: 11px 13px;
    border-bottom: 1px solid var(--paper-edge);
  }

  .clip-row.highlight {
    background: #FAF2E8;
  }

  .clip-icon {
    width: 17px;
    height: 17px;
    color: #6B554A;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .clip-main {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .clip-text {
    font-size: 12.2px;
    font-weight: 600;
    color: #261812;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .clip-text.code {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    color: #2A1A14;
  }

  .clip-sub {
    font-size: 10.8px;
    font-weight: 500;
    color: #7D665A;
  }

  .clip-meta {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 10.5px;
    color: #8A7468;
    font-variant-numeric: tabular-nums;
  }

  .star-filled {
    color: var(--gold);
  }

  .star-empty {
    color: #C7B7AC;
  }

  /* 6-second Undo toast bar inside light popup */
  .undo-toast {
    margin: 10px 12px 10px 12px;
    background: var(--espresso);
    border-radius: 8px;
    padding: 9px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .undo-msg {
    font-size: 11.5px;
    font-weight: 500;
    color: #EFE3D9;
  }

  .undo-btn {
    font-size: 11.5px;
    font-weight: 700;
    color: #F38C63;
  }

  .qs-foot-light {
    border-top: 1px solid var(--paper-edge);
    background: #FBF5EE;
    padding: 11px 13px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .pro-meter {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 11.2px;
    font-weight: 600;
    color: #4D3930;
  }

  .meter-bar {
    width: 34px;
    height: 4px;
    border-radius: 99px;
    background: var(--terra);
  }

  .clear-btn {
    font-size: 11.2px;
    font-weight: 600;
    color: #6B554A;
  }

  /* Dark Popup — /Shortcut Snippets (matches full-ui-snippets-dark.png) */
  .snippet-list {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .snippet-row {
    display: grid;
    grid-template-columns: 64px 1fr;
    align-items: start;
    gap: 10px;
    padding: 13px 13px;
    border-bottom: 1px solid #2E2019;
  }

  .snippet-row.active-row {
    background: #271913;
  }

  .slash-badge {
    background: var(--terra-tint);
    border: 1px solid #633322;
    border-radius: 6px;
    padding: 4px 6px;
    text-align: center;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: #F2855C;
    letter-spacing: -0.02em;
  }

  .snippet-body {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .snippet-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }

  .snippet-name {
    font-size: 12.2px;
    font-weight: 600;
    color: #F8EFE7;
  }

  .snippet-uses {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px;
    font-weight: 500;
    color: #9A8174;
    font-variant-numeric: tabular-nums;
  }

  .snippet-preview {
    font-size: 11px;
    color: #B8A295;
    line-height: 1.35;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  /* JSON export + local privacy drawer preview inside dark popup */
  .local-strip {
    margin: auto 12px 12px 12px;
    background: #261A14;
    border: 1px solid #3A2820;
    border-radius: 8px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .local-strip-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .local-title {
    font-size: 11.5px;
    font-weight: 700;
    color: #F4EAE1;
  }

  .local-pill {
    background: var(--sage-bg);
    color: #7AD6A2;
    border-radius: 5px;
    padding: 2px 7px;
    font-size: 10px;
    font-weight: 700;
  }

  .local-desc {
    font-size: 10.8px;
    color: #B49F93;
    line-height: 1.38;
  }

  .qs-foot-dark {
    border-top: 1px solid #2E2019;
    background: #1B110D;
    padding: 10px 13px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .foot-dark-meta {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 11px;
    font-weight: 600;
    color: #BCA69A;
  }

  .new-snippet-btn {
    background: var(--terra);
    color: #FFF9F5;
    border-radius: 7px;
    padding: 7px 12px;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: -0.01em;
  }

  .stage-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 11.8px;
    color: var(--desk-muted);
    padding: 0 2px;
  }

  .stage-foot strong {
    color: #F2E7DD;
    font-weight: 600;
  }

  /* ==================== RIGHT EDITORIAL PANEL (WARM PARCHMENT) ==================== */
  .editorial {
    background: var(--parchment);
    display: grid;
    grid-template-columns: 1fr 42px;
    height: 720px;
  }

  .editorial-body {
    padding: 34px 34px 28px 36px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .brand-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .brand-lockup {
    display: flex;
    align-items: center;
    gap: 11px;
  }

  .brand-name {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--espresso-dark);
  }

  .brand-platform {
    font-size: 13px;
    font-weight: 600;
    color: var(--espresso-muted);
  }

  .hero-copy {
    display: flex;
    flex-direction: column;
    gap: 15px;
  }

  .headline {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 50px;
    font-weight: 800;
    line-height: 0.98;
    letter-spacing: -0.035em;
    color: var(--espresso-dark);
  }

  .subcopy {
    font-size: 16.5px;
    line-height: 1.48;
    font-weight: 500;
    color: #4D3B32;
    max-width: 400px;
  }

  /* Bold tactile $24 lifetime license stamp */
  .price-slab {
    background: var(--espresso);
    border-radius: 12px;
    padding: 18px 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .price-left {
    display: flex;
    align-items: baseline;
    gap: 14px;
  }

  .price-amount {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 46px;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.04em;
    color: #FFF8F1;
    font-variant-numeric: tabular-nums;
  }

  .price-detail {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .price-title {
    font-size: 15.5px;
    font-weight: 700;
    color: #FFF8F1;
  }

  .price-sub {
    font-size: 12.2px;
    font-weight: 500;
    color: #C7B2A6;
  }

  .price-accent {
    width: 6px;
    height: 44px;
    border-radius: 3px;
    background: var(--terra);
  }

  /* 2x2 Factual Spec Grid */
  .specs-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 11px;
  }

  .spec-cell {
    background: var(--parchment-card);
    border-radius: 10px;
    padding: 13px 15px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .spec-val {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 17px;
    font-weight: 700;
    color: var(--espresso-dark);
    letter-spacing: -0.02em;
  }

  .spec-desc {
    font-size: 12px;
    line-height: 1.35;
    font-weight: 500;
    color: #5C483E;
  }

  .editorial-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12.2px;
    font-weight: 600;
    color: var(--espresso-muted);
  }

  .editorial-foot strong {
    color: var(--espresso-dark);
    font-weight: 700;
  }

  /* Right-edge tactile /shortcut index tabs (subject-derived physical filing motif) */
  .index-rail {
    background: var(--parchment-deep);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    padding: 28px 0 26px 0;
  }

  .index-tab {
    writing-mode: vertical-rl;
    transform: rotate(180deg);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: #725B4F;
    letter-spacing: 0.02em;
    padding: 10px 6px;
    border-radius: 6px;
  }

  .index-tab.active {
    background: var(--terra);
    color: #FFF8F1;
  }
</style>
</head>
<body>
  <div class="canvas">
    <!-- LEFT: REAL QUICKSAVE EXTENSION UI STAGE (LIGHT HISTORY + DARK /SHORTCUT SNIPPETS) -->
    <main class="stage">
      <div class="chrome-bar">
        <div class="chrome-left">
          <div class="chrome-dots">
            <span class="chrome-dot"></span>
            <span class="chrome-dot"></span>
            <span class="chrome-dot"></span>
          </div>
          <div class="chrome-url">chrome-extension://quicksave/popup</div>
        </div>
        <div class="chrome-right">
          <span class="chrome-note">No content scripts</span>
          <div class="toolbar-badge">
            <svg width="14" height="14" viewBox="0 0 128 128" fill="none" aria-hidden="true">
              <rect x="46" y="22" width="60" height="68" rx="10" fill="#7a2614" transform="rotate(8 76 56)"/>
              <rect x="36" y="26" width="60" height="76" rx="10" fill="#d4572c"/>
              <rect x="18" y="38" width="62" height="74" rx="10" fill="#fff8f1" stroke="#2a1a14" stroke-width="6"/>
              <rect x="34" y="30" width="30" height="15" rx="5" fill="#2a1a14"/>
            </svg>
            <span>Local MV3</span>
          </div>
        </div>
      </div>

      <div class="popups-wrap">
        <!-- POPUP 1: CLIPBOARD HISTORY (LIGHT MODE) -->
        <section class="popup popup-light" aria-label="QuickSave Clipboard History Light Mode">
          <div class="qs-header">
            <div class="qs-top">
              <div class="qs-brand">
                <svg width="22" height="22" viewBox="0 0 128 128" fill="none" aria-hidden="true">
                  <rect x="46" y="22" width="60" height="68" rx="10" fill="#7a2614" transform="rotate(8 76 56)"/>
                  <rect x="36" y="26" width="60" height="76" rx="10" fill="#d4572c"/>
                  <rect x="18" y="38" width="62" height="74" rx="10" fill="#fff8f1" stroke="#2a1a14" stroke-width="6"/>
                  <rect x="34" y="30" width="30" height="15" rx="5" fill="#2a1a14"/>
                  <rect x="29" y="60" width="40" height="7" rx="3.5" fill="#d4572c"/>
                  <rect x="29" y="74" width="32" height="7" rx="3.5" fill="#2a1a14" fill-opacity=".55"/>
                  <rect x="29" y="88" width="22" height="7" rx="3.5" fill="#2a1a14" fill-opacity=".55"/>
                </svg>
                <span class="qs-title">QuickSave</span>
              </div>
              <div class="qs-tabs">
                <span class="qs-tab active">Clipboard <span class="qs-count">48</span></span>
                <span class="qs-tab">Snippets <span class="qs-count">19</span></span>
              </div>
              <svg class="qs-gear" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                <circle cx="12" cy="12" r="3"/>
                <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
              </svg>
            </div>
            <div class="qs-search">
              <div class="qs-search-left">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">
                  <circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>
                </svg>
                <span>Search clips and titles</span>
              </div>
              <div class="qs-starred-filter">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="#D98A1A" stroke="#D98A1A" stroke-width="2" aria-hidden="true">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                </svg>
                <span>Starred 6</span>
              </div>
            </div>
          </div>

          <div class="clip-list">
            <div class="clip-row highlight">
              <div class="clip-icon">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>
                </svg>
              </div>
              <div class="clip-main">
                <div class="clip-text">+1-415-829-3041</div>
                <div class="clip-sub">Phone</div>
              </div>
              <div class="clip-meta">
                <span>now</span>
                <svg class="star-filled" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                </svg>
              </div>
            </div>

            <div class="clip-row">
              <div class="clip-icon">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>
                </svg>
              </div>
              <div class="clip-main">
                <div class="clip-text code">const cfg = { theme: "dark" };</div>
                <div class="clip-sub">Code</div>
              </div>
              <div class="clip-meta">
                <span>2m</span>
                <svg class="star-empty" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                </svg>
              </div>
            </div>

            <div class="clip-row">
              <div class="clip-icon">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>
                </svg>
              </div>
              <div class="clip-main">
                <div class="clip-text">billing@northstar-ops.io</div>
                <div class="clip-sub">Email</div>
              </div>
              <div class="clip-meta">
                <span>9m</span>
                <svg class="star-filled" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                </svg>
              </div>
            </div>

            <div class="clip-row">
              <div class="clip-icon">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>
                  <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
                </svg>
              </div>
              <div class="clip-main">
                <div class="clip-text">https://github.com/northstar/cli</div>
                <div class="clip-sub">github.com</div>
              </div>
              <div class="clip-meta">
                <span>21m</span>
                <svg class="star-empty" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                </svg>
              </div>
            </div>

            <div class="clip-row">
              <div class="clip-icon">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="14" y2="17"/>
                </svg>
              </div>
              <div class="clip-main">
                <div class="clip-text">Shipping Friday 2pm ET, tracking sent</div>
                <div class="clip-sub">37 characters</div>
              </div>
              <div class="clip-meta">
                <span>1h</span>
                <svg class="star-empty" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                </svg>
              </div>
            </div>

            <div class="clip-row">
              <div class="clip-icon">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                  <polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>
                </svg>
              </div>
              <div class="clip-main">
                <div class="clip-text code">git rebase origin/main --autostash</div>
                <div class="clip-sub">Code</div>
              </div>
              <div class="clip-meta">
                <span>3h</span>
                <svg class="star-filled" width="13" height="13" viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
                </svg>
              </div>
            </div>
          </div>

          <div class="undo-toast">
            <span class="undo-msg">Cleared unstarred clips (6 starred kept)</span>
            <span class="undo-btn">Undo 6s</span>
          </div>

          <div class="qs-foot-light">
            <div class="pro-meter">
              <span class="meter-bar"></span>
              <span>Pro Unlimited clips</span>
            </div>
            <span class="clear-btn">Clear unstarred</span>
          </div>
        </section>

        <!-- POPUP 2: /SHORTCUT SNIPPETS (DARK MODE) -->
        <section class="popup popup-dark" aria-label="QuickSave Shortcut Snippets Dark Mode">
          <div class="qs-header">
            <div class="qs-top">
              <div class="qs-brand">
                <svg width="22" height="22" viewBox="0 0 128 128" fill="none" aria-hidden="true">
                  <rect x="46" y="22" width="60" height="68" rx="10" fill="#7a2614" transform="rotate(8 76 56)"/>
                  <rect x="36" y="26" width="60" height="76" rx="10" fill="#d4572c"/>
                  <rect x="18" y="38" width="62" height="74" rx="10" fill="#fff8f1" stroke="#2a1a14" stroke-width="6"/>
                  <rect x="34" y="30" width="30" height="15" rx="5" fill="#2a1a14"/>
                  <rect x="29" y="60" width="40" height="7" rx="3.5" fill="#d4572c"/>
                  <rect x="29" y="74" width="32" height="7" rx="3.5" fill="#2a1a14" fill-opacity=".55"/>
                  <rect x="29" y="88" width="22" height="7" rx="3.5" fill="#2a1a14" fill-opacity=".55"/>
                </svg>
                <span class="qs-title">QuickSave</span>
              </div>
              <div class="qs-tabs">
                <span class="qs-tab">Clipboard <span class="qs-count">48</span></span>
                <span class="qs-tab active">Snippets <span class="qs-count">19</span></span>
              </div>
              <svg class="qs-gear" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                <circle cx="12" cy="12" r="3"/>
                <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
              </svg>
            </div>
            <div class="qs-search">
              <div class="qs-search-left">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">
                  <circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>
                </svg>
                <span>Search snippets</span>
              </div>
              <span style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:#E88862;font-weight:600;">/shortcut</span>
            </div>
          </div>

          <div class="snippet-list">
            <div class="snippet-row active-row">
              <div class="slash-badge">/sig</div>
              <div class="snippet-body">
                <div class="snippet-head">
                  <span class="snippet-name">Email Signature</span>
                  <span class="snippet-uses">34 uses</span>
                </div>
                <div class="snippet-preview">Best regards, Maya Chen (Operations)</div>
              </div>
            </div>

            <div class="snippet-row">
              <div class="slash-badge">/meet</div>
              <div class="snippet-body">
                <div class="snippet-head">
                  <span class="snippet-name">Meeting Link</span>
                  <span class="snippet-uses">21 uses</span>
                </div>
                <div class="snippet-preview">https://cal.northstar-ops.io/maya/20m</div>
              </div>
            </div>

            <div class="snippet-row">
              <div class="slash-badge">/addr</div>
              <div class="snippet-body">
                <div class="snippet-head">
                  <span class="snippet-name">Office Address</span>
                  <span class="snippet-uses">12 uses</span>
                </div>
                <div class="snippet-preview">742 Congress Ave, Suite 400, Austin, TX</div>
              </div>
            </div>

            <div class="snippet-row">
              <div class="slash-badge">/reply</div>
              <div class="snippet-body">
                <div class="snippet-head">
                  <span class="snippet-name">Support Follow-Up</span>
                  <span class="snippet-uses">18 uses</span>
                </div>
                <div class="snippet-preview">Thanks for writing in, receipt attached.</div>
              </div>
            </div>

            <div class="snippet-row">
              <div class="slash-badge">/sql</div>
              <div class="snippet-body">
                <div class="snippet-head">
                  <span class="snippet-name">Order Lookup Query</span>
                  <span class="snippet-uses">9 uses</span>
                </div>
                <div class="snippet-preview">SELECT id, status FROM orders LIMIT 25</div>
              </div>
            </div>
          </div>

          <div class="local-strip">
            <div class="local-strip-head">
              <span class="local-title">JSON Backup Export</span>
              <span class="local-pill">100% Local</span>
            </div>
            <div class="local-desc">All clips and /shortcuts stay in Chrome storage on your device. Export plain JSON anytime.</div>
          </div>

          <div class="qs-foot-dark">
            <div class="foot-dark-meta">
              <span class="meter-bar"></span>
              <span>Unlimited Pro</span>
            </div>
            <div class="new-snippet-btn">+ New snippet</div>
          </div>
        </section>
      </div>

      <footer class="stage-foot">
        <span><strong>Reads clipboard only when opened</strong> (never monitors pages)</span>
        <span>Light &amp; Dark mode included</span>
      </footer>
    </main>

    <!-- RIGHT: WARM PARCHMENT EDITORIAL OFFER PANEL + /SHORTCUT INDEX RAIL -->
    <aside class="editorial">
      <div class="editorial-body">
        <header class="brand-header">
          <div class="brand-lockup">
            <svg width="34" height="34" viewBox="0 0 128 128" fill="none" aria-hidden="true">
              <rect x="46" y="22" width="60" height="68" rx="10" fill="#7a2614" transform="rotate(8 76 56)"/>
              <rect x="36" y="26" width="60" height="76" rx="10" fill="#d4572c"/>
              <rect x="18" y="38" width="62" height="74" rx="10" fill="#fff8f1" stroke="#2a1a14" stroke-width="6"/>
              <rect x="34" y="30" width="30" height="15" rx="5" fill="#2a1a14"/>
              <rect x="29" y="60" width="40" height="7" rx="3.5" fill="#d4572c"/>
              <rect x="29" y="74" width="32" height="7" rx="3.5" fill="#2a1a14" fill-opacity=".55"/>
              <rect x="29" y="88" width="22" height="7" rx="3.5" fill="#2a1a14" fill-opacity=".55"/>
            </svg>
            <span class="brand-name">QuickSave Pro</span>
          </div>
          <span class="brand-platform">Chrome Extension</span>
        </header>

        <div class="hero-copy">
          <h1 class="headline">Clipboard history.<br />Instant /snippets.</h1>
          <p class="subcopy">
            Search past copies and paste reusable replies in one click. 100% local Chrome storage with zero account and zero cloud upload.
          </p>
        </div>

        <div class="price-slab">
          <div class="price-left">
            <span class="price-amount">$24</span>
            <div class="price-detail">
              <span class="price-title">Lifetime Pro License</span>
              <span class="price-sub">Pay once, Gumroad VAT invoice</span>
            </div>
          </div>
          <span class="price-accent"></span>
        </div>

        <div class="specs-grid">
          <div class="spec-cell">
            <span class="spec-val">Unlimited Clips</span>
            <span class="spec-desc">Auto-labeled links, emails &amp; code</span>
          </div>
          <div class="spec-cell">
            <span class="spec-val">/Shortcut Snippets</span>
            <span class="spec-desc">Unlimited /sig, /meet &amp; /addr replies</span>
          </div>
          <div class="spec-cell">
            <span class="spec-val">Stars &amp; 6s Undo</span>
            <span class="spec-desc">Favorites kept safe on clear unstarred</span>
          </div>
          <div class="spec-cell">
            <span class="spec-val">100% Local</span>
            <span class="spec-desc">Zero tracking, one-click JSON export</span>
          </div>
        </div>

        <footer class="editorial-foot">
          <span><strong>Free tier:</strong> 10 clips, 5 snippets</span>
          <span>Activation PDF included</span>
        </footer>
      </div>

      <nav class="index-rail" aria-hidden="true">
        <span class="index-tab active">/sig</span>
        <span class="index-tab">/meet</span>
        <span class="index-tab">/addr</span>
        <span class="index-tab">/reply</span>
        <span class="index-tab">/code</span>
      </nav>
    </aside>
  </div>
</body>
</html>
"""


def compute_fingerprint(path: Path) -> dict:
    """Compute SHA-256, 64-bit dHash, and 16x16 RGB fingerprint matching books.py & factory_core.py."""
    raw = path.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    with Image.open(path) as im:
        width, height = im.size
        gray = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(gray.tobytes())
        bits = sum(
            (1 << (r * 8 + c))
            for r in range(8)
            for c in range(8)
            if px[r * 9 + c] > px[r * 9 + c + 1]
        )
        dhash = f"{bits:016x}"
        rgb = list(im.convert("RGB").resize((16, 16), Image.Resampling.LANCZOS).tobytes())
    return {
        "sha256": sha256,
        "dhash": dhash,
        "rgb": rgb,
        "width": width,
        "height": height,
        "bytes": len(raw),
    }


def dhash_distance(a: str, b: str) -> int:
    return (int(a, 16) ^ int(b, 16)).bit_count()


def load_registry_entries(db_path: Path = ENGINE_DB) -> dict[str, dict]:
    """Load existing entries from factory_cover_registry, books_cover_registry (read-only), sibling covers, and snapshot."""
    entries: dict[str, dict] = {
        k: {"dhash": v, "sha256": "", "source": "snapshot"}
        for k, v in KNOWN_REGISTRY_DHASHES.items()
    }
    covers_dir = REPO_ROOT / "covers"
    if covers_dir.is_dir():
        for png in sorted(covers_dir.glob("*.png")):
            if png.resolve() == COVER_PATH.resolve():
                continue
            fp = compute_fingerprint(png)
            entries[f"repo_cover:{png.name}"] = {
                "dhash": fp["dhash"],
                "sha256": fp["sha256"],
                "source": "repo_cover",
            }
    if db_path.is_file():
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            for reg_key in ("factory_cover_registry", "books_cover_registry"):
                row = con.execute("SELECT value FROM settings WHERE key=?", (reg_key,)).fetchone()
                if not row or not row[0]:
                    continue
                data = json.loads(row[0])
                if isinstance(data, dict):
                    for slug, meta in data.items():
                        if slug == EXTERNAL_ID or not isinstance(meta, dict):
                            continue
                        entries[f"{reg_key}:{slug}"] = {
                            "dhash": str(meta.get("dhash") or ""),
                            "sha256": str(meta.get("sha256") or ""),
                            "rgb": meta.get("rgb"),
                            "source": reg_key,
                        }
        finally:
            con.close()
    return entries


def check_uniqueness(fp: dict, entries: dict[str, dict] | None = None) -> tuple[bool, int, list[str]]:
    """Verify cover is distinct in SHA-256 and 64-bit dHash distance > 10 against all registry & sibling entries."""
    reg = entries if entries is not None else load_registry_entries()
    problems: list[str] = []
    min_dist = 64
    for key, other in reg.items():
        if other.get("sha256") and other["sha256"].lower() == fp["sha256"].lower():
            problems.append(f"exact sha256 match against {key}")
        other_dh = str(other.get("dhash") or "").strip()
        if other_dh:
            dist = dhash_distance(fp["dhash"], other_dh)
            if dist < min_dist:
                min_dist = dist
            if dist <= DHASH_MIN_DISTANCE:
                problems.append(f"dHash distance {dist} <= {DHASH_MIN_DISTANCE} against {key}")
    return (not problems), min_dist, problems


def render_cover(out_path: Path = COVER_PATH) -> dict:
    """Render the 1280x720 cover via Playwright (2x supersampled) and downsample to crisp 1280x720 PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "quicksave_pro_cover_build"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    html_file = tmp_dir / "cover.html"
    hi_png = tmp_dir / "cover_2x.png"
    html_file.write_text(render_cover_html(), encoding="utf-8")

    pw_modules = Path.home() / ".pw" / "node_modules"
    env = dict(os.environ)
    if pw_modules.is_dir():
        env["NODE_PATH"] = str(pw_modules)

    node_script = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const browser = await chromium.launch({{ headless: true }});
  try {{
    const ctx = await browser.newContext({{
      viewport: {{ width: {COVER_WIDTH}, height: {COVER_HEIGHT} }},
      deviceScaleFactor: 2
    }});
    const page = await ctx.newPage();
    await page.goto('file://{html_file.as_posix()}', {{ waitUntil: 'networkidle', timeout: 30000 }});
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(300);
    await page.screenshot({{ path: '{hi_png.as_posix()}', fullPage: false }});
    await ctx.close();
  }} finally {{
    await browser.close();
  }}
}})();
"""
    subprocess.run(["node", "-e", node_script], check=True, env=env)

    with Image.open(hi_png) as im:
        resized = im.convert("RGB").resize((COVER_WIDTH, COVER_HEIGHT), Image.Resampling.LANCZOS)
        resized.save(out_path, format="PNG", optimize=True)

    fp = compute_fingerprint(out_path)
    ok, min_dist, problems = check_uniqueness(fp)
    if not ok:
        raise RuntimeError("cover failed uniqueness check: " + "; ".join(problems))
    return {**fp, "min_dhash_distance": min_dist}


def token() -> str:
    tok = os.environ.get("GUMROAD_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.is_file():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    raise SystemExit(f"no Gumroad token at {TOKEN_FILE}")


def extract_og_image(html_text: str) -> str:
    m = re.search(
        r'<meta\s+[^>]*property=["\']og:image["\'][^>]*content=["\']([^"\']+)["\']',
        html_text,
        re.IGNORECASE,
    )
    if m:
        return html_lib.unescape(m.group(1).strip())
    m2 = re.search(
        r'<meta\s+[^>]*content=["\']([^"\']+)["\'][^>]*property=["\']og:image["\']',
        html_text,
        re.IGNORECASE,
    )
    return html_lib.unescape(m2.group(1).strip()) if m2 else ""


def is_placeholder_og_image(url: str) -> bool:
    return (not url) or bool(PLACEHOLDER_RE.search(url))


def check_live() -> dict:
    req = urllib.request.Request(LISTING_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        status = r.status
        body = r.read().decode("utf-8", "ignore")
    og = extract_og_image(body)
    ok = status == 200 and not is_placeholder_og_image(og)
    return {"url": LISTING_URL, "http_status": status, "og_image": og, "ok": ok}


def upload_cover_api(cover_url: str) -> dict:
    tok = token()
    data = urllib.parse.urlencode({"access_token": tok, "url": cover_url}).encode()
    req = urllib.request.Request(
        f"{API}/products/{urllib.parse.quote(PRODUCT_ID, safe='')}/covers",
        data=data,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def write_manifest(fp: dict, min_dist: int, live_og: str = "") -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "productId": PRODUCT_ID,
        "externalId": EXTERNAL_ID,
        "title": PRODUCT_TITLE,
        "listingUrl": LISTING_URL,
        "coverPath": str(COVER_PATH.relative_to(REPO_ROOT)),
        "publicUrl": PUBLIC_COVER_URL,
        "width": fp["width"],
        "height": fp["height"],
        "bytes": fp["bytes"],
        "sha256": fp["sha256"],
        "dhash": fp["dhash"],
        "minDhashDistance": min_dist,
        "liveOgImage": live_og,
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    MANIFEST_PATH.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--render", action="store_true", help="Render cover PNG and verify uniqueness")
    ap.add_argument("--verify", action="store_true", help="Verify existing cover PNG and uniqueness")
    ap.add_argument("--check", action="store_true", help="Verify live Gumroad listing serves non-placeholder og:image")
    ap.add_argument("--upload", action="store_true", help="Upload cover URL via Gumroad API")
    ap.add_argument("--cover-url", default=RAW_COVER_URL, help="Public HTTPS URL for --upload")
    args = ap.parse_args(argv)

    if args.render:
        info = render_cover()
        write_manifest(info, info["min_dhash_distance"])
        print(json.dumps({k: v for k, v in info.items() if k != "rgb"}, indent=2))
        return 0

    if args.verify:
        if not COVER_PATH.is_file():
            print(f"missing cover: {COVER_PATH}", file=sys.stderr)
            return 1
        fp = compute_fingerprint(COVER_PATH)
        ok, min_dist, problems = check_uniqueness(fp)
        print(json.dumps({
            "ok": ok,
            "width": fp["width"],
            "height": fp["height"],
            "sha256": fp["sha256"],
            "dhash": fp["dhash"],
            "min_dhash_distance": min_dist,
            "problems": problems,
        }, indent=2))
        return 0 if ok else 1

    if args.upload:
        res = upload_cover_api(args.cover_url)
        print(json.dumps(res, indent=2))
        return 0 if res.get("success") else 1

    if args.check:
        res = check_live()
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
