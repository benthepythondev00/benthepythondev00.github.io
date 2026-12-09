#!/usr/bin/env python3
"""Build, verify, and upload the unique Gumroad cover for TabVault Pro — Lifetime License.

Product: TabVault Pro — Lifetime License (Chrome Extension: Tab Session Manager & Daily Backup)
Gumroad ID: cZbnHOjGP6QosrMaiF8Jag==
Live URL:   https://benthepythondev.gumroad.com/l/jxujuh

Commands:
  python3 scripts/build_tabvault_pro_cover.py --render   # render 1280x720 PNG + check uniqueness
  python3 scripts/build_tabvault_pro_cover.py --verify   # verify PNG exists and passes SHA-256 / dHash checks
  python3 scripts/build_tabvault_pro_cover.py --check    # read-only check of live Gumroad og:image
  python3 scripts/build_tabvault_pro_cover.py --upload --cover-url https://...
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
COVER_PATH = REPO_ROOT / "covers" / "tabvault-pro-lifetime.png"
MANIFEST_PATH = REPO_ROOT / "data" / "gumroad-covers" / "tabvault-pro-lifetime.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "cZbnHOjGP6QosrMaiF8Jag=="
EXTERNAL_ID = f"gumroad:{PRODUCT_ID}"
LISTING_URL = "https://benthepythondev.gumroad.com/l/jxujuh"
PRODUCT_TITLE = (
    "TabVault Pro — Lifetime License "
    "(Chrome Extension: Tab Session Manager & Daily Backup)"
)
PUBLIC_COVER_URL = "https://benthepythondev00.github.io/covers/tabvault-pro-lifetime.png"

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
    "gumroad:O9DywgJVvQH1q8aaanp02A==": "b6b2b2b2b2fb2540",
    "gumroad:eBZ100VgyVHTjkLcBioP_w==": "533292d2d2525313",
    "gumroad:65w8VoIqle6-zyDntX0gGA==": "b4b4b1b5b4b4b477",
}


def render_cover_html() -> str:
    """Return self-contained 1280x720 HTML/CSS for the TabVault Pro Gumroad cover."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1280, initial-scale=1" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
  :root {
    --vault-deep: #091A1D;
    --vault-surface: #10282C;
    --vault-surface-hi: #16343A;
    --vault-edge: #1E4249;
    --vault-ink: #F2FAFA;
    --vault-muted: #A4C4C8;
    --vault-faint: #7DA3A8;
    --teal: #0D9488;
    --teal-bright: #14B8A6;
    --teal-pale: #E5F6F4;
    --teal-ink: #0B6A62;
    --stage-bg: #E5EFED;
    --stage-dot: rgba(11, 34, 38, 0.08);
    --paper: #FFFFFF;
    --paper-soft: #F4F8F7;
    --paper-chrome: #DEE9E7;
    --paper-edge: #C9DBD8;
    --ink-dark: #0D1F22;
    --ink-mid: #3B5559;
    --ink-soft: #637E82;
    --group-blue: #2563EB;
    --group-blue-bg: #E8F0FE;
    --group-amber: #C26B08;
    --group-amber-bg: #FEF3E2;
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
    background: var(--vault-deep);
    font-family: 'Plus Jakarta Sans', 'Liberation Sans', sans-serif;
    color: var(--vault-ink);
    -webkit-font-smoothing: antialiased;
  }

  .canvas {
    width: 1280px;
    height: 720px;
    display: grid;
    grid-template-columns: 516px 764px;
  }

  /* ==================== LEFT ARCHIVAL EDITORIAL PANEL (DARK) ==================== */
  .editorial {
    background: var(--vault-deep);
    padding: 36px 40px 30px 42px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
  }

  .brand-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .brand-lockup {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .brand-mark {
    width: 38px;
    height: 38px;
    flex-shrink: 0;
  }

  .brand-name {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 21px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--vault-ink);
  }

  .brand-meta {
    font-size: 13px;
    font-weight: 500;
    color: var(--vault-faint);
  }

  .hero-block {
    margin-top: 6px;
  }

  .hero-block h1 {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 48px;
    font-weight: 800;
    line-height: 0.98;
    letter-spacing: -0.035em;
    color: var(--vault-ink);
    margin-bottom: 18px;
  }

  .hero-lead {
    font-size: 16px;
    font-weight: 400;
    line-height: 1.5;
    color: var(--vault-muted);
    max-width: 422px;
  }

  /* Flat archival price ticket (high-contrast daylight paper on dark teal) */
  .license-strip {
    background: var(--paper-soft);
    color: var(--ink-dark);
    border-radius: 6px;
    display: grid;
    grid-template-columns: 110px 1fr 12px;
    align-items: stretch;
    overflow: hidden;
  }

  .license-price {
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 42px;
    font-weight: 800;
    letter-spacing: -0.04em;
    font-variant-numeric: tabular-nums;
    color: var(--ink-dark);
    border-right: 1px solid var(--paper-edge);
    padding: 14px 12px;
  }

  .license-copy {
    padding: 15px 18px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 3px;
  }

  .license-title {
    font-size: 15.5px;
    font-weight: 700;
    color: var(--ink-dark);
    letter-spacing: -0.01em;
  }

  .license-sub {
    font-size: 12.5px;
    font-weight: 500;
    color: var(--ink-mid);
  }

  .license-key {
    background: var(--teal);
  }

  /* 2x2 tonal specification matrix (pure tone step, zero icons/borders/shadows) */
  .spec-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .spec-cell {
    background: var(--vault-surface);
    border-radius: 5px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .spec-k {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 16px;
    font-weight: 700;
    color: var(--vault-ink);
    letter-spacing: -0.015em;
  }

  .spec-v {
    font-size: 12.5px;
    font-weight: 400;
    line-height: 1.35;
    color: var(--vault-muted);
  }

  .editorial-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 500;
    color: var(--vault-faint);
    padding-top: 4px;
  }

  .editorial-foot strong {
    color: var(--vault-ink);
    font-weight: 600;
  }

  /* ==================== RIGHT DAYLIGHT BROWSER + PRODUCT STAGE ==================== */
  .stage {
    background-color: var(--stage-bg);
    background-image: radial-gradient(var(--stage-dot) 1.2px, transparent 1.2px);
    background-size: 20px 20px;
    padding: 26px 26px 24px 26px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }

  /* Realistic Chrome window with balanced equal margins inside stage */
  .browser-frame {
    width: 100%;
    height: 622px;
    background: var(--paper);
    border: 1px solid var(--paper-edge);
    border-radius: 10px;
    box-shadow: 0 20px 44px -18px rgba(9, 26, 29, 0.22);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  /* Chrome Tab Strip with authentic Native Chrome Tab Groups */
  .chrome-tabs {
    background: var(--paper-chrome);
    height: 44px;
    padding: 8px 12px 0 12px;
    display: flex;
    align-items: flex-end;
    gap: 5px;
    overflow: hidden;
  }

  .win-dots {
    display: flex;
    align-items: center;
    gap: 5px;
    margin: 0 8px 12px 2px;
    flex-shrink: 0;
  }

  .win-dot {
    width: 9.5px;
    height: 9.5px;
    border-radius: 50%;
    background: #B4C8C5;
  }

  .pinned-tab {
    height: 32px;
    padding: 0 9px;
    background: #EEF5F4;
    border-radius: 7px 7px 0 0;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--ink-mid);
    flex-shrink: 0;
  }

  .tab-group {
    display: flex;
    align-items: flex-end;
    gap: 4px;
    padding-bottom: 0;
    position: relative;
    flex-shrink: 0;
  }

  .tab-group::after {
    content: '';
    position: absolute;
    left: 0;
    right: 0;
    top: -1px;
    height: 2.5px;
    border-radius: 2px;
  }

  .tab-group.g-teal::after {
    background: var(--teal);
  }

  .tab-group.g-blue::after {
    background: var(--group-blue);
  }

  .group-chip {
    height: 22px;
    padding: 0 8px;
    border-radius: 5px;
    font-size: 10.5px;
    font-weight: 700;
    color: #FFFFFF;
    display: inline-flex;
    align-items: center;
    margin-bottom: 6px;
    letter-spacing: -0.01em;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .group-chip.teal {
    background: var(--teal);
  }

  .group-chip.blue {
    background: var(--group-blue);
  }

  .ctab {
    height: 32px;
    padding: 0 10px;
    border-radius: 7px 7px 0 0;
    font-size: 11px;
    font-weight: 500;
    color: var(--ink-mid);
    display: inline-flex;
    align-items: center;
    gap: 5px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .ctab.active {
    background: var(--paper);
    color: var(--ink-dark);
    font-weight: 600;
  }

  .ctab.inactive {
    background: rgba(255, 255, 255, 0.52);
  }

  .ctab-dot {
    width: 7px;
    height: 7px;
    border-radius: 2px;
    flex-shrink: 0;
  }

  /* Chrome omnibox + toolbar */
  .chrome-bar {
    height: 40px;
    background: var(--paper);
    border-bottom: 1px solid var(--paper-edge);
    padding: 0 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .omnibox {
    flex: 1;
    height: 26px;
    background: var(--paper-soft);
    border: 1px solid #DCE7E5;
    border-radius: 13px;
    padding: 0 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: var(--ink-mid);
  }

  .omni-tag {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 10.5px;
    font-weight: 600;
    color: var(--teal-ink);
  }

  .ext-action {
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 3px 9px 3px 5px;
    background: var(--teal-pale);
    border: 1px solid #B5E4DF;
    border-radius: 6px;
  }

  .ext-action-label {
    font-size: 11px;
    font-weight: 700;
    color: var(--teal-ink);
    font-variant-numeric: tabular-nums;
  }

  /* Main interior workspace: Real TabVault Pro Popup + Right Recovery/Backup Column */
  .viewport-body {
    flex: 1;
    background: var(--paper-soft);
    padding: 16px;
    display: grid;
    grid-template-columns: 350px minmax(0, 1fr);
    gap: 14px;
    align-items: stretch;
  }

  /* Authentic TabVault Pro Extension Popup */
  .tv-popup {
    background: var(--paper);
    border: 1px solid var(--paper-edge);
    border-radius: 10px;
    box-shadow: 0 12px 26px -12px rgba(9, 26, 29, 0.14);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .tv-head {
    padding: 13px 15px 11px 15px;
    border-bottom: 1px solid #E6EFED;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .tv-head-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .tv-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: var(--ink-dark);
    line-height: 1.1;
  }

  .tv-sub {
    font-size: 11px;
    font-weight: 500;
    color: var(--ink-soft);
    margin-top: 2px;
  }

  .tv-pro-tag {
    font-size: 10.5px;
    font-weight: 700;
    color: var(--teal-ink);
    background: var(--teal-pale);
    padding: 4px 8px;
    border-radius: 4px;
  }

  /* Workspaces row (Pro feature) */
  .tv-workspaces {
    padding: 9px 15px 0 15px;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .ws-item {
    font-size: 11px;
    font-weight: 600;
    padding: 4px 9px;
    border-radius: 4px;
    color: var(--ink-mid);
    background: #EFF5F4;
  }

  .ws-item.active {
    background: var(--vault-deep);
    color: var(--vault-ink);
  }

  /* Segmented control matching real TabVault popup */
  .tv-seg {
    margin: 9px 15px 8px 15px;
    background: #EEF4F3;
    border-radius: 6px;
    padding: 3px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 3px;
  }

  .tv-seg-btn {
    text-align: center;
    padding: 5px 8px;
    border-radius: 4px;
    font-size: 11.5px;
    font-weight: 600;
    color: var(--ink-mid);
    font-variant-numeric: tabular-nums;
  }

  .tv-seg-btn.active {
    background: var(--paper);
    color: var(--ink-dark);
    box-shadow: 0 1px 2px rgba(9, 26, 29, 0.08);
  }

  /* Session list inside popup */
  .tv-sessions {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .tv-session {
    padding: 11px 15px;
    border-top: 1px solid #E8F0EE;
  }

  .tv-sess-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
  }

  .tv-sess-name {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--ink-dark);
    line-height: 1.25;
  }

  .tv-sess-meta {
    font-size: 11px;
    color: var(--ink-soft);
    margin-top: 2px;
    font-variant-numeric: tabular-nums;
  }

  .tv-actions {
    display: flex;
    align-items: center;
    gap: 7px;
    padding-top: 2px;
  }

  .tv-tags {
    display: flex;
    gap: 5px;
    margin-top: 7px;
  }

  .tv-tag {
    font-size: 10px;
    font-weight: 600;
    color: var(--ink-mid);
    background: #EDF4F3;
    padding: 2px 7px;
    border-radius: 3px;
  }

  /* Expanded native Chrome tab group tree (authentic store-3-expanded.png) */
  .tv-tree {
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px dashed #DCE7E5;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .tv-win-label {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 10.5px;
    font-weight: 600;
    color: var(--ink-soft);
  }

  .tv-group-row {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 2px;
  }

  .tv-group-pill {
    font-size: 10px;
    font-weight: 700;
    color: var(--teal-ink);
    background: var(--teal-pale);
    padding: 2px 7px;
    border-radius: 4px;
  }

  .tv-group-count {
    font-size: 10px;
    color: var(--ink-soft);
  }

  .tv-tab-list {
    display: flex;
    flex-direction: column;
    gap: 4.5px;
    padding-left: 10px;
    margin-left: 3px;
    border-left: 1px solid #9ADBD3;
  }

  .tv-tab-solo {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 11.5px;
    color: var(--ink-dark);
    padding-left: 13px;
    margin-top: 2px;
  }

  .tv-tab-row {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 11.5px;
    color: var(--ink-dark);
  }

  .tv-fav {
    width: 14px;
    height: 14px;
    border-radius: 3px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 8.5px;
    font-weight: 700;
    color: #FFFFFF;
    flex-shrink: 0;
  }

  .tv-pin {
    margin-left: auto;
    font-size: 9.5px;
    font-weight: 600;
    color: var(--teal-ink);
    background: var(--teal-pale);
    padding: 1px 5px;
    border-radius: 3px;
  }

  .tv-foot {
    padding: 10px 15px;
    border-top: 1px solid #E6EFED;
    background: #FAFDFC;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .tv-foot-note {
    font-size: 11px;
    font-weight: 600;
    color: var(--teal-ink);
  }

  .tv-save-btn {
    background: var(--teal);
    color: #FFFFFF;
    font-size: 12px;
    font-weight: 700;
    padding: 7px 14px;
    border-radius: 5px;
    letter-spacing: -0.01em;
  }

  /* ==================== RIGHT COLUMN: CRASH RECOVERY + DAILY BACKUP ==================== */
  .side-stack {
    display: flex;
    flex-direction: column;
    gap: 14px;
    min-width: 0;
  }

  .recovery-panel {
    background: var(--paper);
    border: 1px solid var(--paper-edge);
    border-radius: 10px;
    padding: 15px 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    min-width: 0;
  }

  .panel-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
  }

  .panel-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: var(--ink-dark);
  }

  .panel-cadence {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    color: var(--teal-ink);
  }

  .auto-row {
    background: var(--paper-soft);
    border-radius: 6px;
    padding: 9px 11px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .auto-name {
    font-size: 12px;
    font-weight: 700;
    color: var(--ink-dark);
    font-variant-numeric: tabular-nums;
  }

  .auto-meta {
    font-size: 10.5px;
    color: var(--ink-soft);
    margin-top: 2px;
  }

  .auto-restore {
    font-size: 11px;
    font-weight: 700;
    color: var(--teal-ink);
    background: var(--teal-pale);
    padding: 4px 9px;
    border-radius: 4px;
    flex-shrink: 0;
  }

  .panel-foot {
    font-size: 11px;
    line-height: 1.38;
    color: var(--ink-mid);
  }

  /* Daily Downloads JSON Backup artifact card (dark archival ledger) */
  .backup-ledger {
    flex: 1;
    background: var(--vault-deep);
    color: var(--vault-ink);
    border-radius: 10px;
    padding: 15px 15px 13px 15px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 9px;
    min-width: 0;
    overflow: hidden;
  }

  .backup-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .backup-title {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 14.5px;
    font-weight: 700;
    color: var(--vault-ink);
  }

  .backup-badge {
    font-size: 10.5px;
    font-weight: 600;
    color: var(--teal-bright);
  }

  .backup-path {
    background: var(--vault-surface);
    border-radius: 5px;
    padding: 7px 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 8.8px;
    letter-spacing: -0.02em;
    font-weight: 500;
    color: #9EE9E0;
    line-height: 1.35;
    white-space: nowrap;
  }

  .json-preview {
    background: #071315;
    border-radius: 5px;
    padding: 10px 11px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    line-height: 1.55;
    color: #C7E4E1;
  }

  .jk { color: #7CC8C0; }
  .jv { color: #F5FAFA; font-weight: 600; }
  .jb { color: #14B8A6; font-weight: 600; }

  .backup-foot {
    font-size: 11px;
    color: var(--vault-muted);
    display: flex;
    justify-content: space-between;
  }

  /* Bottom stage caption */
  .stage-foot {
    padding: 0 2px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 500;
    color: var(--ink-mid);
  }

  .stage-foot strong {
    color: var(--ink-dark);
    font-weight: 700;
  }
</style>
</head>
<body>
  <div class="canvas">
    <!-- LEFT EDITORIAL COLUMN -->
    <aside class="editorial">
      <header class="brand-row">
        <div class="brand-lockup">
          <svg class="brand-mark" viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
            <rect x="6" y="6" width="116" height="116" rx="26" fill="#0D9488"/>
            <rect x="28" y="72" width="72" height="12" rx="3" fill="#FFFFFF" opacity="0.4"/>
            <rect x="24" y="55" width="80" height="12" rx="3" fill="#FFFFFF" opacity="0.65"/>
            <rect x="20" y="38" width="88" height="12" rx="3" fill="#FFFFFF" opacity="0.95"/>
            <path d="M64 62 L64 73 M56 73 L72 73 M51 73 L51 87 L77 87 L77 73 L51 73 Z" stroke="#FFFFFF" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span class="brand-name">TabVault Pro</span>
        </div>
        <span class="brand-meta">Chrome Extension</span>
      </header>

      <section class="hero-block">
        <h1>Save every Chrome<br />tab group locally.</h1>
        <p class="hero-lead">
          Local-first tab session manager with native Chrome tab group restore, 15-minute crash recovery, and daily Downloads JSON backup.
        </p>
      </section>

      <section class="license-strip" aria-label="Lifetime license pricing">
        <div class="license-price">$29</div>
        <div class="license-copy">
          <span class="license-title">Lifetime Pro License</span>
          <span class="license-sub">One-time purchase · Gumroad VAT invoice</span>
        </div>
        <div class="license-key"></div>
      </section>

      <section class="spec-grid" aria-label="Key capabilities">
        <div class="spec-cell">
          <span class="spec-k">Unlimited sessions</span>
          <span class="spec-v">Workspaces &amp; automatic session snapshots</span>
        </div>
        <div class="spec-cell">
          <span class="spec-k">Native tab groups</span>
          <span class="spec-v">Preserves names, colors, pinned &amp; collapsed</span>
        </div>
        <div class="spec-cell">
          <span class="spec-k">15-min autosave</span>
          <span class="spec-v">Plus window-close crash recovery snapshots</span>
        </div>
        <div class="spec-cell">
          <span class="spec-k">Daily JSON backup</span>
          <span class="spec-v">Downloads folder copy survives reinstalls</span>
        </div>
      </section>

      <footer class="editorial-foot">
        <span><strong>100% Local</strong> Chrome storage · Zero account</span>
        <span>Activation PDF included</span>
      </footer>
    </aside>

    <!-- RIGHT PRODUCT SHOWCASE STAGE -->
    <main class="stage">
      <div class="browser-frame" data-ui="true">
        <!-- Authentic Chrome Tab Strip with Native Tab Groups -->
        <div class="chrome-tabs">
          <div class="win-dots" aria-hidden="true">
            <span class="win-dot"></span>
            <span class="win-dot"></span>
            <span class="win-dot"></span>
          </div>

          <div class="pinned-tab" title="Pinned tab">
            <svg width="11" height="11" viewBox="0 0 16 16" fill="none" aria-hidden="true">
              <path d="M9.5 2.5L13.5 6.5L10.2 9.8L10.8 12.2L8.6 10L4.5 14L6 9.8L3.8 7.6L6.2 8.2L9.5 2.5Z" fill="#0D9488"/>
            </svg>
          </div>

          <div class="tab-group g-teal">
            <span class="group-chip teal">Research</span>
            <div class="ctab active">
              <span class="ctab-dot" style="background:#0D9488;"></span>
              Chrome MV3 Docs
            </div>
            <div class="ctab inactive">
              <span class="ctab-dot" style="background:#1D5FA7;"></span>
              SQLite WAL Notes
            </div>
            <div class="ctab inactive">
              <span class="ctab-dot" style="background:#3B5559;"></span>
              Benchmarks
            </div>
          </div>

          <div class="tab-group g-blue">
            <span class="group-chip blue">Client Ops</span>
            <div class="ctab inactive">
              <span class="ctab-dot" style="background:#2563EB;"></span>
              Q4 Roadmap
            </div>
          </div>
        </div>

        <!-- Chrome Omnibox & Extension Toolbar -->
        <div class="chrome-bar">
          <div class="omnibox">
            <span>developer.chrome.com/docs/extensions/reference/api/tabGroups</span>
            <span class="omni-tag">Local MV3</span>
          </div>
          <div class="ext-action">
            <svg width="18" height="18" viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
              <rect x="6" y="6" width="116" height="116" rx="26" fill="#0D9488"/>
              <rect x="28" y="72" width="72" height="12" rx="3" fill="#FFFFFF" opacity="0.45"/>
              <rect x="24" y="55" width="80" height="12" rx="3" fill="#FFFFFF" opacity="0.72"/>
              <rect x="20" y="38" width="88" height="12" rx="3" fill="#FFFFFF"/>
            </svg>
            <span class="ext-action-label">14 saved</span>
          </div>
        </div>

        <!-- Real Extension Popup + Crash Recovery & Local JSON Backup -->
        <div class="viewport-body">
          <!-- TabVault Pro Extension Popup -->
          <section class="tv-popup" aria-label="TabVault Pro extension popup">
            <div class="tv-head">
              <div class="tv-head-left">
                <svg width="28" height="28" viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                  <rect x="6" y="6" width="116" height="116" rx="26" fill="#0D9488"/>
                  <rect x="28" y="72" width="72" height="12" rx="3" fill="#FFFFFF" opacity="0.45"/>
                  <rect x="24" y="55" width="80" height="12" rx="3" fill="#FFFFFF" opacity="0.7"/>
                  <rect x="20" y="38" width="88" height="12" rx="3" fill="#FFFFFF"/>
                </svg>
                <div>
                  <div class="tv-title">TabVault</div>
                  <div class="tv-sub">14 sessions · 2 workspaces</div>
                </div>
              </div>
              <span class="tv-pro-tag">Pro Lifetime</span>
            </div>

            <div class="tv-workspaces">
              <span class="ws-item active">All</span>
              <span class="ws-item">Research</span>
              <span class="ws-item">Client Ops</span>
            </div>

            <div class="tv-seg">
              <div class="tv-seg-btn active">Saved (14)</div>
              <div class="tv-seg-btn">Autosaves (10)</div>
            </div>

            <div class="tv-sessions">
              <article class="tv-session">
                <div class="tv-sess-top">
                  <div>
                    <div class="tv-sess-name">Thesis research</div>
                    <div class="tv-sess-meta">6 tabs in 1 window · 12 mins ago</div>
                  </div>
                  <div class="tv-actions" aria-hidden="true">
                    <svg width="14" height="14" viewBox="0 0 16 16" fill="none">
                      <path d="M4.5 3.2L12.5 8L4.5 12.8V3.2Z" stroke="#0D9488" stroke-width="1.6" stroke-linejoin="round"/>
                    </svg>
                    <svg width="14" height="14" viewBox="0 0 16 16" fill="none">
                      <rect x="3" y="3" width="10" height="10" rx="2" stroke="#637E82" stroke-width="1.5"/>
                    </svg>
                  </div>
                </div>
                <div class="tv-tags">
                  <span class="tv-tag">research</span>
                  <span class="tv-tag">docs</span>
                </div>

                <div class="tv-tree">
                  <div class="tv-win-label">
                    <span>Window 1 (6 tabs)</span>
                    <span>Snapshot saved</span>
                  </div>
                  <div class="tv-group-row">
                    <span class="tv-group-pill">Sources</span>
                    <span class="tv-group-count">3 grouped tabs</span>
                  </div>
                  <div class="tv-tab-list">
                    <div class="tv-tab-row">
                      <span class="tv-fav" style="background:#0D9488;">C</span>
                      <span>Chrome Extensions MV3 Docs</span>
                      <span class="tv-pin">Pinned</span>
                    </div>
                    <div class="tv-tab-row">
                      <span class="tv-fav" style="background:#1D5FA7;">D</span>
                      <span>Distributed Systems Notes</span>
                    </div>
                    <div class="tv-tab-row">
                      <span class="tv-fav" style="background:#2F4F4F;">S</span>
                      <span>SQLite WAL Performance</span>
                    </div>
                  </div>
                  <div class="tv-tab-solo">
                    <span class="tv-fav" style="background:#C26B08;">P</span>
                    <span>Playwright Testing Guide</span>
                  </div>
                </div>
              </article>

              <article class="tv-session">
                <div class="tv-sess-top">
                  <div>
                    <div class="tv-sess-name">Client Ops — Q4 Launch</div>
                    <div class="tv-sess-meta">9 tabs in 2 windows · 2 tab groups · 2 hrs ago</div>
                  </div>
                  <div class="tv-actions" aria-hidden="true">
                    <svg width="14" height="14" viewBox="0 0 16 16" fill="none">
                      <path d="M4.5 3.2L12.5 8L4.5 12.8V3.2Z" stroke="#0D9488" stroke-width="1.6" stroke-linejoin="round"/>
                    </svg>
                  </div>
                </div>
              </article>
            </div>

            <div class="tv-foot">
              <span class="tv-foot-note">Unlimited sessions active</span>
              <span class="tv-save-btn">+ Save Session</span>
            </div>
          </section>

          <!-- Right Column: Crash Recovery + Daily Downloads JSON Backup -->
          <div class="side-stack">
            <section class="recovery-panel" aria-label="Automatic crash recovery">
              <div class="panel-head">
                <span class="panel-title">Crash Recovery</span>
                <span class="panel-cadence">Every 15m</span>
              </div>

              <div class="auto-row">
                <div>
                  <div class="auto-name">Autosave · 14:30</div>
                  <div class="auto-meta">6 tabs · 1 group · 5m ago</div>
                </div>
                <span class="auto-restore">Restore</span>
              </div>

              <div class="auto-row">
                <div>
                  <div class="auto-name">Closed window · 14:12</div>
                  <div class="auto-meta">4 tabs · 2 groups · 23m ago</div>
                </div>
                <span class="auto-restore">Restore</span>
              </div>

              <p class="panel-foot">
                Background autosaves &amp; window-close snapshots run automatically without touching your current tabs.
              </p>
            </section>

            <section class="backup-ledger" aria-label="Daily Downloads JSON backup">
              <div class="backup-head">
                <span class="backup-title">Daily JSON Backup</span>
                <span class="backup-badge">Local disk</span>
              </div>

              <div class="backup-path">Downloads/TabVault/tabvault-backup-latest.json</div>

              <pre class="json-preview">{
  <span class="jk">"sessions"</span>: <span class="jv">14</span>, <span class="jk">"tabGroups"</span>: <span class="jv">5</span>,
  <span class="jk">"autosaveEveryMin"</span>: <span class="jv">15</span>,
  <span class="jk">"cloudUpload"</span>: <span class="jb">false</span>
}</pre>

              <div class="backup-foot">
                <span>Survives Chrome reinstall</span>
                <span>1-click Import</span>
              </div>
            </section>
          </div>
        </div>
      </div>

      <footer class="stage-foot">
        <span><strong>No cloud lock-in</strong>, no monthly subscription</span>
        <span>Light, Dark &amp; System themes · Chrome Web Store</span>
      </footer>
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
    tmp_dir = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "tabvault_pro_cover_build"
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
