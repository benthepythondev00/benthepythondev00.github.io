#!/usr/bin/env python3
"""Build, verify, and upload the unique Gumroad cover for LeadSnap Pro — Lifetime License.

Product: LeadSnap Pro — Lifetime License (Chrome Extension: No-Account Lead Capture & Local CRM)
Gumroad ID: EQxlRVee3anyO1QBnCsCQg==
Live URL:   https://benthepythondev.gumroad.com/l/qvbpox

Commands:
  python3 scripts/build_leadsnap_pro_cover.py --render   # render 1280x720 PNG + check uniqueness
  python3 scripts/build_leadsnap_pro_cover.py --verify   # verify PNG exists and passes SHA-256 / dHash checks
  python3 scripts/build_leadsnap_pro_cover.py --check    # read-only check of live Gumroad og:image
  python3 scripts/build_leadsnap_pro_cover.py --upload --cover-url https://...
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
COVER_PATH = REPO_ROOT / "covers" / "leadsnap-pro-lifetime.png"
MANIFEST_PATH = REPO_ROOT / "data" / "gumroad-covers" / "leadsnap-pro-lifetime.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "EQxlRVee3anyO1QBnCsCQg=="
EXTERNAL_ID = f"gumroad:{PRODUCT_ID}"
LISTING_URL = "https://benthepythondev.gumroad.com/l/qvbpox"
PRODUCT_TITLE = (
    "LeadSnap Pro — Lifetime License "
    "(Chrome Extension: No-Account Lead Capture & Local CRM)"
)
PUBLIC_COVER_URL = "https://benthepythondev00.github.io/covers/leadsnap-pro-lifetime.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 720
DHASH_MIN_DISTANCE = 10
PLACEHOLDER_RE = re.compile(r"assets\.gumroad\.com/images/opengraph_image\.png", re.IGNORECASE)

# Offline snapshot of all known covers across factory_cover_registry and books_cover_registry
# so CI / unit tests strictly enforce dHash distance > 10 even without engine DB access.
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
    """Return self-contained 1280x720 HTML/CSS for the LeadSnap Pro Gumroad cover."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1280, initial-scale=1" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet" />
<style>
  :root {
    --navy-deep: #0C1A33;
    --navy-panel: #142647;
    --navy-line: #243C68;
    --navy-muted: #9CB2D4;
    --cobalt: #2255DF;
    --cobalt-bright: #3B7BFF;
    --cobalt-soft: #E9F0FF;
    --cobalt-sel: #BBD7FE;
    --coral: #FF5A3C;
    --coral-ink: #C9371D;
    --coral-soft: #FFF0EC;
    --paper: #EEF2F7;
    --paper-card: #FFFFFF;
    --paper-sub: #F6F8FB;
    --ink: #0F172A;
    --ink-mid: #334155;
    --ink-soft: #64748B;
    --border: #D5DFEC;
    --border-soft: #E4EAF2;
    --amber: #D98A00;
    --teal: #0D9488;
    --green: #15803D;
    --green-soft: #EBF9F0;
    --slate-bar: #CBD5E1;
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
    background: var(--paper);
    font-family: 'DM Sans', 'Liberation Sans', sans-serif;
    color: var(--ink);
    -webkit-font-smoothing: antialiased;
  }

  .canvas {
    width: 1280px;
    height: 720px;
    display: grid;
    grid-template-rows: 222px 498px;
  }

  /* ==================== TOP IDENTITY & OFFER BAND ==================== */
  .top-band {
    background: var(--navy-deep);
    padding: 20px 40px 20px 40px;
    display: grid;
    grid-template-columns: 756px 444px;
    align-items: center;
    column-gap: 0;
    border-bottom: 4px solid var(--cobalt);
  }

  .brand-col {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding-right: 32px;
  }

  .brand-row {
    display: flex;
    align-items: center;
    gap: 11px;
  }

  .logo-box {
    width: 34px;
    height: 34px;
    border-radius: 8px;
    background: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .brand-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 20px;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.02em;
  }

  .brand-meta {
    font-size: 13.5px;
    font-weight: 500;
    color: var(--navy-muted);
    padding-left: 11px;
    border-left: 1px solid var(--navy-line);
  }

  .headline {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 42px;
    font-weight: 800;
    line-height: 1.04;
    letter-spacing: -0.03em;
    color: #FFFFFF;
  }

  .subhead {
    font-size: 15px;
    line-height: 1.38;
    color: #C7D7EE;
    max-width: 660px;
  }

  /* Right Offer Ledger Block */
  .offer-card {
    background: var(--navy-panel);
    border: 1px solid var(--navy-line);
    border-left: 5px solid var(--coral);
    border-radius: 10px;
    padding: 15px 20px 14px 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .offer-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }

  .price-wrap {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .price-num {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 52px;
    font-weight: 800;
    line-height: 0.95;
    letter-spacing: -0.04em;
    color: #FFFFFF;
    font-variant-numeric: tabular-nums;
  }

  .price-meta {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .price-label {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 18px;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.1;
  }

  .price-note {
    font-size: 12.5px;
    color: var(--navy-muted);
    line-height: 1.3;
  }

  .offer-specs {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    padding-top: 10px;
    border-top: 1px solid var(--navy-line);
  }

  .spec-item {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .spec-val {
    font-size: 13.5px;
    font-weight: 700;
    color: #FFFFFF;
  }

  .spec-sub {
    font-size: 11px;
    color: var(--navy-muted);
  }

  /* ==================== BOTTOM PRODUCT STAGE ==================== */
  .stage {
    background-color: var(--paper);
    background-image: radial-gradient(#C7D2E2 1px, transparent 1px);
    background-size: 18px 18px;
    padding: 18px 40px 18px 40px;
    display: grid;
    grid-template-columns: 544px 34px 622px;
    align-items: stretch;
  }

  /* ---------- Left Column: Real Browser Right-Click Capture ---------- */
  .left-col {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
    height: 462px;
  }

  .browser-win {
    background: var(--paper-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    flex: 1;
    box-shadow: 0 12px 28px rgba(12, 26, 51, 0.08);
  }

  .chrome-tabs {
    background: #DFE6F0;
    padding: 9px 12px 0 12px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    height: 36px;
  }

  .tab-group {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .dots {
    display: flex;
    gap: 5px;
    margin-bottom: 8px;
  }

  .dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #B7C4D6;
  }

  .chrome-tab {
    background: #FFFFFF;
    border-radius: 8px 8px 0 0;
    padding: 5px 14px;
    font-size: 12px;
    font-weight: 600;
    color: var(--ink);
  }

  .chrome-bar {
    background: #FFFFFF;
    padding: 8px 12px;
    border-bottom: 1px solid var(--border-soft);
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .addr-pill {
    flex: 1;
    background: #F1F5F9;
    border-radius: 16px;
    padding: 5px 13px;
    font-size: 12.5px;
    color: var(--ink-mid);
    font-weight: 500;
  }

  .ext-btn {
    position: relative;
    width: 28px;
    height: 28px;
    border-radius: 6px;
    background: #EFF4FF;
    border: 1px solid #C8DAFF;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .ext-badge {
    position: absolute;
    right: -4px;
    bottom: -4px;
    background: var(--coral);
    color: #FFFFFF;
    font-size: 9.5px;
    font-weight: 700;
    min-width: 15px;
    height: 15px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 3px;
    border: 1.5px solid #FFFFFF;
  }

  .webpage {
    position: relative;
    padding: 16px 22px 14px 22px;
    flex: 1;
    background: #FFFFFF;
  }

  .site-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--border-soft);
    margin-bottom: 12px;
  }

  .site-logo {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 14.5px;
    font-weight: 700;
    color: var(--ink);
  }

  .site-links {
    display: flex;
    gap: 14px;
    font-size: 12px;
    color: var(--ink-soft);
  }

  .page-h2 {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 20px;
    font-weight: 700;
    color: var(--ink);
    margin-bottom: 11px;
    letter-spacing: -0.02em;
  }

  .contact-block {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 3px;
  }

  .sel-line {
    background: var(--cobalt-sel);
    color: #0B192C;
    padding: 2px 6px;
    font-size: 14px;
    line-height: 1.32;
    border-radius: 2px;
  }

  .sel-line.name {
    font-weight: 700;
    font-size: 15.5px;
  }

  .bio-faded {
    margin-top: 12px;
    font-size: 12.5px;
    color: #64748B;
    line-height: 1.42;
    max-width: 242px;
  }

  /* Native Chrome right-click context menu */
  .context-menu {
    position: absolute;
    right: 18px;
    bottom: 14px;
    width: 232px;
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 4px 0;
    box-shadow: 0 12px 26px rgba(12, 26, 51, 0.16);
  }

  .ctx-item {
    padding: 5.5px 13px;
    font-size: 12px;
    color: #334155;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .ctx-sep {
    height: 1px;
    background: #E2E8F0;
    margin: 3.5px 0;
  }

  .ctx-item.active {
    background: #E2EBFF;
    color: #163EA8;
    font-weight: 700;
  }

  /* Bottom Pro Unlocks Spec Bar */
  .unlock-bar {
    background: var(--paper-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 11px 14px;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }

  .unlock-cell {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .unlock-cell + .unlock-cell {
    border-left: 1px solid var(--border-soft);
    padding-left: 10px;
  }

  .unlock-title {
    font-size: 12.5px;
    font-weight: 700;
    color: var(--ink);
  }

  .unlock-desc {
    font-size: 11px;
    color: var(--ink-soft);
    line-height: 1.28;
  }

  /* ---------- Center Flow Arrow ---------- */
  .flow-col {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .flow-arrow {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: var(--cobalt);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  /* ---------- Right Column: Real LeadSnap Popup + Pro Toolkit ---------- */
  .right-col {
    display: grid;
    grid-template-columns: 356px 252px;
    gap: 14px;
    align-items: stretch;
    height: 462px;
  }

  .popup-card {
    background: var(--paper-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    height: 462px;
    box-shadow: 0 12px 28px rgba(12, 26, 51, 0.10);
  }

  .popup-hdr {
    background: var(--cobalt);
    padding: 10px 13px 10px 13px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .popup-hdr-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .popup-brand {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .popup-icon-sm {
    width: 24px;
    height: 24px;
    border-radius: 6px;
    background: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .popup-name {
    font-size: 15px;
    font-weight: 700;
    color: #FFFFFF;
  }

  .popup-count {
    font-size: 12px;
    color: #C7DBFF;
    font-weight: 500;
  }

  .popup-icons {
    display: flex;
    gap: 10px;
    color: #E2ECFF;
  }

  .save-box {
    background: #FFFFFF;
    border-radius: 8px;
    padding: 8px 10px;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .save-plus {
    width: 26px;
    height: 26px;
    border-radius: 6px;
    background: var(--cobalt);
    color: #FFFFFF;
    font-size: 18px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .save-text-main {
    font-size: 12.5px;
    font-weight: 700;
    color: var(--ink);
    line-height: 1.2;
  }

  .save-text-sub {
    font-size: 10.5px;
    color: var(--ink-soft);
    line-height: 1.25;
  }

  .popup-body {
    padding: 9px 12px 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    flex: 1;
  }

  .popup-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .tabs-sm {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .tab-sm {
    font-size: 11.5px;
    font-weight: 600;
    padding: 3.5px 9px;
    border-radius: 6px;
    color: var(--ink-soft);
  }

  .tab-sm.active {
    background: #0F172A;
    color: #FFFFFF;
  }

  .search-sm {
    flex: 1;
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 3.5px 9px;
    font-size: 11px;
    color: var(--ink-soft);
    background: #FFFFFF;
  }

  .stage-list {
    border: 1px solid var(--border-soft);
    border-radius: 8px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    flex: 1;
  }

  .stage-row {
    padding: 7px 10px;
    display: grid;
    grid-template-columns: 74px 1fr 22px;
    align-items: center;
    gap: 10px;
    border-bottom: 1px solid var(--border-soft);
    background: #FFFFFF;
  }

  .stage-row:last-child {
    border-bottom: none;
  }

  .stage-name {
    font-size: 11.5px;
    font-weight: 700;
    color: var(--ink);
  }

  .stage-track {
    height: 6.5px;
    border-radius: 4px;
    background: #EEF2F7;
    overflow: hidden;
  }

  .stage-fill {
    height: 100%;
    border-radius: 4px;
  }

  .stage-num {
    font-size: 11.5px;
    font-weight: 700;
    color: var(--ink);
    text-align: right;
    font-variant-numeric: tabular-nums;
  }

  .stage-expanded {
    background: #F8FAFC;
    padding: 5px 9px 6px 9px;
    display: flex;
    flex-direction: column;
    gap: 5px;
    border-bottom: 1px solid var(--border-soft);
  }

  .lead-row {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 6px 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }

  .lead-info {
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  .lead-name {
    font-size: 11.5px;
    font-weight: 700;
    color: var(--ink);
  }

  .lead-co {
    font-size: 10.5px;
    color: var(--ink-soft);
  }

  .lead-right {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 1px;
    flex-shrink: 0;
  }

  .lead-due {
    font-size: 10.5px;
    font-weight: 700;
    color: var(--coral-ink);
  }

  .lead-date {
    font-size: 10.5px;
    font-weight: 600;
    color: var(--ink-soft);
  }

  .lead-deal {
    font-size: 10.5px;
    font-weight: 600;
    color: var(--green);
    font-variant-numeric: tabular-nums;
  }

  .popup-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 1px;
    font-size: 10.5px;
    color: var(--ink-soft);
  }

  .mono-inline {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    color: var(--ink-mid);
  }

  /* ---------- Far-Right Pro Toolkit Stack ---------- */
  .pro-stack {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 10px;
    height: 462px;
  }

  .tool-card {
    background: var(--paper-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 11px 13px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 7px;
    flex: 1;
  }

  .tool-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }

  .tool-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 14px;
    font-weight: 700;
    color: var(--ink);
    white-space: nowrap;
  }

  .tool-tag {
    font-size: 10.5px;
    font-weight: 700;
    color: var(--cobalt);
    background: var(--cobalt-soft);
    padding: 2px 6px;
    border-radius: 4px;
    white-space: nowrap;
  }

  .tool-tag.coral {
    color: var(--coral-ink);
    background: var(--coral-soft);
  }

  .tool-tag.green {
    color: var(--green);
    background: var(--green-soft);
  }

  .merge-pair {
    background: var(--paper-sub);
    border: 1px solid var(--border-soft);
    border-radius: 6px;
    padding: 7px 9px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }

  .merge-name {
    font-size: 12px;
    font-weight: 700;
    color: var(--ink);
  }

  .merge-sub {
    font-size: 10.5px;
    color: var(--ink-soft);
  }

  .merge-btn {
    background: var(--cobalt);
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 700;
    padding: 4px 9px;
    border-radius: 5px;
    flex-shrink: 0;
  }

  .tpl-box {
    background: var(--paper-sub);
    border: 1px solid var(--border-soft);
    border-radius: 6px;
    padding: 8px 10px;
    font-size: 11.5px;
    line-height: 1.45;
    color: var(--ink-mid);
  }

  .tpl-var {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    font-weight: 600;
    color: var(--cobalt);
    background: var(--cobalt-soft);
    padding: 1px 4px;
    border-radius: 3px;
  }

  .webhook-box {
    background: #0F172A;
    border-radius: 6px;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .webhook-line {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    color: #E2E8F0;
    line-height: 1.35;
  }

  .webhook-ok {
    color: #4ADE80;
    font-weight: 600;
  }

  .tool-foot {
    font-size: 11px;
    color: var(--ink-soft);
    line-height: 1.35;
  }
</style>
</head>
<body>
  <div class="canvas">
    <!-- ==================== TOP IDENTITY & OFFER BAND ==================== -->
    <header class="top-band">
      <div class="brand-col">
        <div class="brand-row">
          <div class="logo-box" aria-hidden="true">
            <svg width="28" height="28" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">
              <circle cx="436" cy="352" r="168" fill="#3B7BFF"/>
              <path d="M148 880c0-184 129-306 288-306s288 122 288 306z" fill="#3B7BFF"/>
              <g transform="rotate(-45 716 704)">
                <path d="M716 520L836 610V880H596V610Z" fill="#FF5A3C" stroke="#fff" stroke-width="40" stroke-linejoin="round"/>
                <circle cx="716" cy="640" r="34" fill="#fff"/>
              </g>
            </svg>
          </div>
          <span class="brand-title">LeadSnap Pro</span>
          <span class="brand-meta">Chrome Extension &middot; Manifest V3</span>
        </div>

        <h1 class="headline">Right-click lead capture<br/>&amp; local Chrome CRM.</h1>
        <p class="subhead">Highlight contact details on any webpage, save directly to Chrome local storage, and track a 5-stage pipeline without a cloud CRM account.</p>
      </div>

      <aside class="offer-card">
        <div class="offer-top">
          <div class="price-wrap">
            <span class="price-num">$29</span>
            <div class="price-meta">
              <span class="price-label">Lifetime Pro License</span>
              <span class="price-note">Pay once &middot; Gumroad VAT invoice<br/>No monthly SaaS subscription</span>
            </div>
          </div>
        </div>
        <div class="offer-specs">
          <div class="spec-item">
            <span class="spec-val">Unlimited</span>
            <span class="spec-sub">Saved leads</span>
          </div>
          <div class="spec-item">
            <span class="spec-val">100% Local</span>
            <span class="spec-sub">Zero cloud account</span>
          </div>
          <div class="spec-item">
            <span class="spec-val">CSV &amp; JSON</span>
            <span class="spec-sub">Activation PDF incl.</span>
          </div>
        </div>
      </aside>
    </header>

    <!-- ==================== BOTTOM LIVE PRODUCT STAGE ==================== -->
    <main class="stage">
      <!-- Left: Webpage Selection + Native Right-Click Capture -->
      <section class="left-col">
        <div class="browser-win">
          <div class="chrome-tabs">
            <div class="tab-group">
              <div class="dots">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
              </div>
              <div class="chrome-tab">Northwind Studio &mdash; Team</div>
            </div>
          </div>
          <div class="chrome-bar">
            <div class="addr-pill">northwind-studio.com/team</div>
            <div class="ext-btn" aria-hidden="true">
              <svg width="17" height="17" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">
                <circle cx="436" cy="352" r="168" fill="#3B7BFF"/>
                <path d="M148 880c0-184 129-306 288-306s288 122 288 306z" fill="#3B7BFF"/>
                <g transform="rotate(-45 716 704)">
                  <path d="M716 520L836 610V880H596V610Z" fill="#FF5A3C" stroke="#fff" stroke-width="40" stroke-linejoin="round"/>
                  <circle cx="716" cy="640" r="34" fill="#fff"/>
                </g>
              </svg>
              <span class="ext-badge">2</span>
            </div>
          </div>

          <div class="webpage">
            <div class="site-nav">
              <span class="site-logo">Northwind Studio</span>
              <div class="site-links">
                <span>Work</span>
                <span>Services</span>
                <span style="color:#0F172A;font-weight:600;">Team</span>
              </div>
            </div>

            <div class="page-h2">Meet the team</div>
            <div class="contact-block">
              <span class="sel-line name">Priya Raman</span>
              <span class="sel-line">Head of Marketing, Northwind Studio</span>
              <span class="sel-line">priya@northwind-studio.com</span>
              <span class="sel-line">+1 (415) 555-0142</span>
            </div>
            <p class="bio-faded">Parses only the text you highlight on any page. Zero background scraping.</p>

            <div class="context-menu">
              <div class="ctx-item">Copy</div>
              <div class="ctx-item">Search Google for &ldquo;Priya Raman&hellip;&rdquo;</div>
              <div class="ctx-sep"></div>
              <div class="ctx-item active">
                <svg width="15" height="15" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">
                  <circle cx="436" cy="352" r="168" fill="#3B7BFF"/>
                  <path d="M148 880c0-184 129-306 288-306s288 122 288 306z" fill="#3B7BFF"/>
                  <g transform="rotate(-45 716 704)">
                    <path d="M716 520L836 610V880H596V610Z" fill="#FF5A3C" stroke="#fff" stroke-width="40" stroke-linejoin="round"/>
                    <circle cx="716" cy="640" r="34" fill="#fff"/>
                  </g>
                </svg>
                Add to LeadSnap
              </div>
              <div class="ctx-sep"></div>
              <div class="ctx-item">Inspect</div>
            </div>
          </div>
        </div>

        <div class="unlock-bar">
          <div class="unlock-cell">
            <span class="unlock-title">Follow-Up Reminders</span>
            <span class="unlock-desc">Toolbar due badge &amp; Chrome alerts</span>
          </div>
          <div class="unlock-cell">
            <span class="unlock-title">Deal Value &amp; Address</span>
            <span class="unlock-desc">Track pipeline value + UTF-8 CSV</span>
          </div>
          <div class="unlock-cell">
            <span class="unlock-title">7-Day Free Trial</span>
            <span class="unlock-desc">Free up to 25 leads; Pro unlimited</span>
          </div>
        </div>
      </section>

      <!-- Center Connector -->
      <div class="flow-col" aria-hidden="true">
        <div class="flow-arrow">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
            <path d="M5 12h14"/>
            <path d="m13 6 6 6-6 6"/>
          </svg>
        </div>
      </div>

      <!-- Right: Authentic LeadSnap Chrome Popup + Pro Features Stack -->
      <section class="right-col">
        <article class="popup-card">
          <div class="popup-hdr">
            <div class="popup-hdr-top">
              <div class="popup-brand">
                <div class="popup-icon-sm">
                  <svg width="16" height="16" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="436" cy="352" r="168" fill="#3B7BFF"/>
                    <path d="M148 880c0-184 129-306 288-306s288 122 288 306z" fill="#3B7BFF"/>
                    <g transform="rotate(-45 716 704)">
                      <path d="M716 520L836 610V880H596V610Z" fill="#FF5A3C" stroke="#fff" stroke-width="40" stroke-linejoin="round"/>
                      <circle cx="716" cy="640" r="34" fill="#fff"/>
                    </g>
                  </svg>
                </div>
                <span class="popup-name">LeadSnap</span>
                <span class="popup-count">48 saved</span>
              </div>
              <div class="popup-icons" aria-hidden="true">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.01a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.01a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
              </div>
            </div>

            <div class="save-box">
              <div class="save-plus">+</div>
              <div>
                <div class="save-text-main">Save a lead</div>
                <div class="save-text-sub">Or right-click selected text &rarr; Add to LeadSnap</div>
              </div>
            </div>
          </div>

          <div class="popup-body">
            <div class="popup-toolbar">
              <div class="tabs-sm">
                <span class="tab-sm">Recent</span>
                <span class="tab-sm active">Stages</span>
              </div>
              <div class="search-sm">Search leads&hellip;</div>
            </div>

            <div class="stage-list">
              <div class="stage-row">
                <span class="stage-name">New</span>
                <div class="stage-track"><div class="stage-fill" style="width: 72%; background: var(--cobalt-bright);"></div></div>
                <span class="stage-num">14</span>
              </div>
              <div class="stage-row" style="border-bottom-color: #E2E8F0;">
                <span class="stage-name">Contacted</span>
                <div class="stage-track"><div class="stage-fill" style="width: 84%; background: var(--amber);"></div></div>
                <span class="stage-num">16</span>
              </div>
              <div class="stage-expanded">
                <div class="lead-row">
                  <div class="lead-info">
                    <span class="lead-name">Priya Raman</span>
                    <span class="lead-co">Northwind Studio</span>
                  </div>
                  <div class="lead-right">
                    <span class="lead-due">Due now</span>
                    <span class="lead-deal">$5,000</span>
                  </div>
                </div>
                <div class="lead-row">
                  <div class="lead-info">
                    <span class="lead-name">Michael Chen</span>
                    <span class="lead-co">Innovate.io</span>
                  </div>
                  <div class="lead-right">
                    <span class="lead-date">Tomorrow</span>
                    <span class="lead-deal">$3,200</span>
                  </div>
                </div>
              </div>
              <div class="stage-row">
                <span class="stage-name">Proposal</span>
                <div class="stage-track"><div class="stage-fill" style="width: 48%; background: var(--teal);"></div></div>
                <span class="stage-num">9</span>
              </div>
              <div class="stage-row">
                <span class="stage-name">Won</span>
                <div class="stage-track"><div class="stage-fill" style="width: 38%; background: var(--green);"></div></div>
                <span class="stage-num">7</span>
              </div>
              <div class="stage-row">
                <span class="stage-name">Lost</span>
                <div class="stage-track"><div class="stage-fill" style="width: 12%; background: var(--slate-bar);"></div></div>
                <span class="stage-num">2</span>
              </div>
            </div>

            <div class="popup-foot">
              <span class="mono-inline">chrome.storage.local</span>
              <span>5-stage local pipeline</span>
            </div>
          </div>
        </article>

        <div class="pro-stack">
          <article class="tool-card">
            <div class="tool-head">
              <span class="tool-title">Duplicate Finder</span>
              <span class="tool-tag coral">1-Click Merge</span>
            </div>
            <div class="merge-pair">
              <div>
                <div class="merge-name">Priya Raman</div>
                <div class="merge-sub">Matched by email &amp; URL</div>
              </div>
              <span class="merge-btn">Merge</span>
            </div>
            <div class="tool-foot">Matches by email, profile URL, or name + company.</div>
          </article>

          <article class="tool-card">
            <div class="tool-head">
              <span class="tool-title">Email Templates</span>
              <span class="tool-tag">Pro</span>
            </div>
            <div class="tpl-box">
              Hi <span class="tpl-var">{{first_name}}</span>, saw <span class="tpl-var">{{company}}</span> via <span class="tpl-var">{{source}}</span> and wanted to share a quick idea.
            </div>
            <div class="tool-foot">Opens directly in Gmail or your default mail client.</div>
          </article>

          <article class="tool-card">
            <div class="tool-head">
              <span class="tool-title">Webhook</span>
              <span class="tool-tag green">Zapier &middot; Make &middot; n8n</span>
            </div>
            <div class="webhook-box">
              <div class="webhook-line">POST /hooks/leadsnap</div>
              <div class="webhook-line"><span class="webhook-ok">200 OK</span> &middot; 1 lead JSON sent</div>
            </div>
            <div class="tool-foot">One-click JSON push only when you press Send.</div>
          </article>
        </div>
      </section>
    </main>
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
    tmp_dir = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "leadsnap_pro_cover_build"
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
    ap.add_argument("--cover-url", default=PUBLIC_COVER_URL, help="Public HTTPS URL for --upload")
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
