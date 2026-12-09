#!/usr/bin/env python3
"""Build, verify, and upload the unique Gumroad cover for FocusGuard Pro — Lifetime License.

Product: FocusGuard Pro — Lifetime License (Chrome Extension: Pomodoro Timer & Break Reminder)
Gumroad ID: iD8XIN9ug8vIvldmMtPgzg==
Live URL:   https://benthepythondev.gumroad.com/l/zvmddp

Commands:
  python3 scripts/build_focusguard_pro_cover.py --render   # render 1280x720 PNG + check uniqueness
  python3 scripts/build_focusguard_pro_cover.py --verify   # verify PNG exists and passes SHA-256 / dHash checks
  python3 scripts/build_focusguard_pro_cover.py --check    # read-only check of live Gumroad og:image
  python3 scripts/build_focusguard_pro_cover.py --upload --cover-url https://...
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
COVER_PATH = REPO_ROOT / "covers" / "focusguard-pro-lifetime.png"
MANIFEST_PATH = REPO_ROOT / "data" / "gumroad-covers" / "focusguard-pro-lifetime.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "iD8XIN9ug8vIvldmMtPgzg=="
EXTERNAL_ID = f"gumroad:{PRODUCT_ID}"
LISTING_URL = "https://benthepythondev.gumroad.com/l/zvmddp"
PRODUCT_TITLE = "FocusGuard Pro — Lifetime License (Chrome Extension: Pomodoro Timer & Break Reminder)"
PUBLIC_COVER_URL = "https://benthepythondev00.github.io/covers/focusguard-pro-lifetime.png"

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
}


def render_cover_html() -> str:
    """Return self-contained 1280x720 HTML/CSS for the FocusGuard Pro Gumroad cover."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1280, initial-scale=1" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
<style>
  :root {
    --alabaster: #F6F4EE;
    --stone: #EAE6DC;
    --stone-deep: #DDD8CB;
    --ink: #12161C;
    --ink-muted: #454E5A;
    --ink-faint: #6E7682;
    --vermilion: #D9381E;
    --vermilion-bright: #EA4B2E;
    --vermilion-soft: #FDECE8;
    --amber: #E28B0A;
    --slate-bg: #10161F;
    --slate-bar: #1A2230;
    --slate-card: #151E2B;
    --slate-edge: #273345;
    --slate-muted: #93A2B7;
    --chalk: #F8FAFC;
    --white: #FFFFFF;
    --light-surface: #F4F6F9;
    --light-edge: #E1E7EF;
    --sky-tint: #EBF4FF;
    --sky-ink: #1D5FA7;
    --sage-tint: #ECF7F0;
    --sage-ink: #1C7C4A;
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
    background: var(--slate-bg);
    font-family: 'Plus Jakarta Sans', 'Liberation Sans', sans-serif;
    color: var(--ink);
    -webkit-font-smoothing: antialiased;
  }

  .canvas {
    width: 1280px;
    height: 720px;
    display: grid;
    grid-template-columns: 548px 732px;
  }

  /* ==================== LEFT EDITORIAL PANEL ==================== */
  .editorial {
    background: var(--alabaster);
    display: grid;
    grid-template-columns: 36px 1fr;
    height: 720px;
  }

  /* Braun / horology minute-scale ruler along the left spine */
  .chronometer-rail {
    background: var(--stone);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    padding: 26px 0 24px 0;
  }

  .rail-mark {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
  }

  .rail-tick {
    width: 14px;
    height: 2px;
    background: #9B9587;
  }

  .rail-tick.major {
    width: 20px;
    height: 2.5px;
    background: var(--vermilion);
  }

  .rail-num {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px;
    font-weight: 600;
    color: #6B665B;
    font-variant-numeric: tabular-nums;
  }

  .rail-num.major {
    color: var(--vermilion);
    font-weight: 700;
  }

  .editorial-body {
    padding: 36px 40px 32px 34px;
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
    gap: 12px;
  }

  .brand-icon {
    width: 36px;
    height: 36px;
    border-radius: 9px;
    background: var(--vermilion);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .brand-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 21px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ink);
  }

  .brand-platform {
    font-size: 13px;
    font-weight: 600;
    color: var(--ink-faint);
  }

  .hero-copy {
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-top: 6px;
  }

  .headline {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 52px;
    font-weight: 700;
    line-height: 0.98;
    letter-spacing: -0.038em;
    color: var(--ink);
  }

  .subcopy {
    font-size: 16.5px;
    font-weight: 500;
    line-height: 1.48;
    color: var(--ink-muted);
    max-width: 420px;
  }

  /* Price anchor bar — clean architectural block, zero gradients */
  .offer-strip {
    background: var(--ink);
    color: var(--chalk);
    border-radius: 10px;
    padding: 18px 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .offer-price-wrap {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .offer-price {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 42px;
    font-weight: 700;
    letter-spacing: -0.03em;
    color: var(--white);
    line-height: 1;
    font-variant-numeric: tabular-nums;
  }

  .offer-terms {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .offer-title {
    font-size: 15px;
    font-weight: 700;
    color: var(--white);
  }

  .offer-note {
    font-size: 12.5px;
    font-weight: 500;
    color: #AAB6C7;
  }

  .offer-bar-accent {
    width: 8px;
    height: 44px;
    border-radius: 3px;
    background: var(--vermilion-bright);
    flex-shrink: 0;
  }

  /* 2x2 capability ledger — tonal separation, zero borders or emojis */
  .spec-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .spec-cell {
    background: var(--stone);
    border-radius: 8px;
    padding: 13px 15px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .spec-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
  }

  .spec-desc {
    font-size: 12.5px;
    font-weight: 500;
    color: var(--ink-muted);
  }

  .editorial-foot {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--ink-faint);
    padding-top: 2px;
  }

  .editorial-foot strong {
    color: var(--ink);
    font-weight: 700;
  }

  /* ==================== RIGHT INSTRUMENT STAGE ==================== */
  .stage {
    background: var(--slate-bg);
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 28px 34px 24px 36px;
    overflow: hidden;
  }

  /* Subtle horological arc backdrop — crisp vector ticks, zero glow */
  .dial-backdrop {
    position: absolute;
    right: -135px;
    top: 72px;
    width: 560px;
    height: 560px;
    pointer-events: none;
    opacity: 0.085;
  }

  /* Authentic Chrome toolbar bar showing live FocusGuard badge */
  .chrome-bar {
    position: relative;
    z-index: 2;
    background: var(--slate-bar);
    border: 1px solid var(--slate-edge);
    border-radius: 10px;
    height: 48px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }

  .chrome-dots {
    display: flex;
    align-items: center;
    gap: 7px;
  }

  .chrome-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #334155;
  }

  .chrome-omnibox {
    flex: 1;
    height: 28px;
    background: #0F1520;
    border: 1px solid #243042;
    border-radius: 6px;
    padding: 0 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    color: #8E9EB3;
  }

  .chrome-omnibox-tag {
    color: #5EEAD4;
    font-size: 11px;
    font-weight: 600;
  }

  .chrome-ext-slot {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #232F42;
    border: 1px solid #354761;
    border-radius: 7px;
    padding: 5px 10px 5px 8px;
  }

  .ext-pin-icon {
    width: 22px;
    height: 22px;
    border-radius: 5px;
    background: var(--vermilion);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .ext-badge {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: var(--white);
    background: var(--vermilion);
    padding: 2px 7px;
    border-radius: 4px;
    font-variant-numeric: tabular-nums;
  }

  /* Dual real-UI composition: Dark Popup + Light Pro Weekly Stats */
  .ui-stage {
    position: relative;
    z-index: 2;
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 22px;
    margin: 18px 0 14px 0;
  }

  /* 1) Authentic FocusGuard Dark Timer Popup */
  .fg-popup {
    width: 318px;
    background: var(--slate-card);
    border: 1px solid var(--slate-edge);
    border-radius: 14px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 22px 44px rgba(2, 6, 14, 0.55);
  }

  .fg-popup-head {
    background: #1A2434;
    border-bottom: 1px solid var(--slate-edge);
    padding: 14px 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .fg-head-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .fg-mini-icon {
    width: 30px;
    height: 30px;
    border-radius: 7px;
    background: var(--vermilion);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .fg-head-title {
    font-size: 15px;
    font-weight: 700;
    color: var(--chalk);
    line-height: 1.15;
  }

  .fg-head-sub {
    font-size: 11.5px;
    font-weight: 500;
    color: var(--slate-muted);
  }

  .fg-head-icons {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .fg-icon-btn {
    width: 28px;
    height: 28px;
    border-radius: 6px;
    background: #233044;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .fg-popup-body {
    padding: 20px 20px 18px 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
  }

  .fg-mode-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: #2A191B;
    border: 1px solid #592626;
    color: #FCA5A5;
    padding: 5px 13px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 600;
  }

  .fg-mode-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--vermilion-bright);
  }

  .fg-ring-wrap {
    position: relative;
    width: 184px;
    height: 184px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .fg-ring-svg {
    position: absolute;
    inset: 0;
    width: 184px;
    height: 184px;
  }

  .fg-ring-center {
    position: relative;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
  }

  .fg-time {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 40px;
    font-weight: 700;
    letter-spacing: -0.03em;
    color: var(--white);
    line-height: 1;
    font-variant-numeric: tabular-nums;
  }

  .fg-state {
    font-size: 13px;
    font-weight: 600;
    color: var(--slate-muted);
  }

  .fg-controls {
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    justify-content: center;
  }

  .fg-btn-pause {
    background: var(--amber);
    color: #14120E;
    border-radius: 10px;
    height: 42px;
    padding: 0 22px;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
    font-weight: 700;
  }

  .fg-btn-sec {
    background: #222F42;
    border: 1px solid #304159;
    border-radius: 10px;
    width: 42px;
    height: 42px;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .fg-pro-status {
    font-size: 12px;
    font-weight: 600;
    color: #86EFAC;
  }

  .fg-popup-foot {
    border-top: 1px solid var(--slate-edge);
    background: #131B27;
    padding: 13px 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .fg-foot-label {
    font-size: 12.5px;
    font-weight: 500;
    color: var(--slate-muted);
  }

  .fg-dots {
    display: flex;
    align-items: center;
    gap: 7px;
  }

  .fg-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #2C3A4F;
  }

  .fg-dot.done {
    background: var(--vermilion-bright);
  }

  /* 2) Authentic FocusGuard Pro Weekly Statistics Panel (Light Theme) */
  .fg-stats {
    width: 322px;
    background: var(--white);
    border: 1px solid #DCE3EC;
    border-radius: 14px;
    overflow: hidden;
    color: var(--ink);
    display: flex;
    flex-direction: column;
    box-shadow: 0 22px 44px rgba(2, 6, 14, 0.45);
  }

  .stats-head {
    padding: 15px 18px 13px 18px;
    border-bottom: 1px solid var(--light-edge);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .stats-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 17px;
    font-weight: 700;
    color: var(--ink);
  }

  .stats-pro-tag {
    font-size: 11.5px;
    font-weight: 700;
    color: var(--vermilion);
    background: var(--vermilion-soft);
    padding: 3px 9px;
    border-radius: 5px;
  }

  .stats-body {
    padding: 15px 18px 17px 18px;
    display: flex;
    flex-direction: column;
    gap: 13px;
  }

  .stats-tabs {
    display: grid;
    grid-template-columns: 1fr 1fr;
    background: #EEF2F6;
    border-radius: 8px;
    padding: 3px;
  }

  .stats-tab {
    text-align: center;
    padding: 6px 0;
    font-size: 12.5px;
    font-weight: 600;
    color: #5B6777;
    border-radius: 6px;
  }

  .stats-tab.active {
    background: var(--white);
    color: var(--ink);
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08);
  }

  .kpi-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .kpi-card {
    border-radius: 10px;
    padding: 12px 13px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .kpi-card.red {
    background: var(--vermilion-soft);
  }

  .kpi-card.blue {
    background: var(--sky-tint);
  }

  .kpi-label {
    font-size: 11.5px;
    font-weight: 600;
  }

  .kpi-card.red .kpi-label {
    color: #B42914;
  }

  .kpi-card.blue .kpi-label {
    color: var(--sky-ink);
  }

  .kpi-num {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 24px;
    font-weight: 700;
    color: var(--ink);
    line-height: 1.05;
    font-variant-numeric: tabular-nums;
  }

  .chart-box {
    background: var(--light-surface);
    border-radius: 10px;
    padding: 13px 14px 11px 14px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .chart-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .chart-title {
    font-size: 12.5px;
    font-weight: 700;
    color: #334155;
  }

  .chart-meta {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    color: #64748B;
  }

  .bars {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 8px;
    align-items: end;
    height: 88px;
  }

  .bar-col {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    height: 100%;
    justify-content: flex-end;
  }

  .bar-track {
    width: 100%;
    height: 68px;
    display: flex;
    align-items: flex-end;
  }

  .bar-fill {
    width: 100%;
    border-radius: 4px 4px 2px 2px;
    background: #CBD5E1;
  }

  .bar-fill.today {
    background: var(--vermilion);
  }

  .bar-day {
    font-size: 11px;
    font-weight: 600;
    color: #64748B;
  }

  .bar-day.today {
    color: var(--vermilion);
    font-weight: 700;
  }

  .avg-box {
    background: var(--sage-tint);
    border-radius: 10px;
    padding: 12px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .avg-label {
    font-size: 11.5px;
    font-weight: 600;
    color: var(--sage-ink);
    margin-bottom: 2px;
  }

  .avg-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 18px;
    font-weight: 700;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
  }

  .avg-note {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    font-weight: 600;
    color: var(--sage-ink);
  }

  /* Bottom stage colophon */
  .stage-foot {
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12.5px;
    font-weight: 500;
    color: var(--slate-muted);
    padding-top: 2px;
  }

  .stage-foot strong {
    color: var(--chalk);
    font-weight: 600;
  }
</style>
</head>
<body>
  <div class="canvas">
    <!-- LEFT EDITORIAL PANEL -->
    <aside class="editorial">
      <div class="chronometer-rail" aria-hidden="true">
        <div class="rail-mark"><span class="rail-tick major"></span><span class="rail-num major">00</span></div>
        <div class="rail-mark"><span class="rail-tick"></span><span class="rail-num">10</span></div>
        <div class="rail-mark"><span class="rail-tick major"></span><span class="rail-num major">25</span></div>
        <div class="rail-mark"><span class="rail-tick"></span><span class="rail-num">40</span></div>
        <div class="rail-mark"><span class="rail-tick"></span><span class="rail-num">50</span></div>
        <div class="rail-mark"><span class="rail-tick major"></span><span class="rail-num major">60</span></div>
      </div>

      <div class="editorial-body">
        <header class="brand-header">
          <div class="brand-lockup">
            <div class="brand-icon" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 128 128" fill="none">
                <circle cx="64" cy="64" r="42" stroke="white" stroke-width="8" opacity="0.32" />
                <circle cx="64" cy="64" r="42" stroke="white" stroke-width="8" stroke-linecap="round"
                  stroke-dasharray="198" stroke-dashoffset="48" transform="rotate(-90 64 64)" />
                <circle cx="64" cy="64" r="11" fill="white" />
              </svg>
            </div>
            <span class="brand-name">FocusGuard Pro</span>
          </div>
          <span class="brand-platform">Chrome Extension</span>
        </header>

        <section class="hero-copy">
          <h1 class="headline">Pomodoro timer<br />built for Chrome.</h1>
          <p class="subcopy">
            Working pause, resume, and skip controls with custom 1–120 min intervals and weekly focus stats. 100% local Chrome storage, zero account.
          </p>
        </section>

        <section class="offer-strip">
          <div class="offer-price-wrap">
            <span class="offer-price">$29</span>
            <div class="offer-terms">
              <span class="offer-title">Lifetime Pro License</span>
              <span class="offer-note">Pay once, Gumroad VAT invoice</span>
            </div>
          </div>
          <div class="offer-bar-accent" aria-hidden="true"></div>
        </section>

        <section class="spec-grid">
          <div class="spec-cell">
            <span class="spec-val">Unlimited</span>
            <span class="spec-desc">Daily focus sessions</span>
          </div>
          <div class="spec-cell">
            <span class="spec-val">1–120 min</span>
            <span class="spec-desc">Custom focus &amp; breaks</span>
          </div>
          <div class="spec-cell">
            <span class="spec-val">MV3 Alarms</span>
            <span class="spec-desc">Live toolbar badge</span>
          </div>
          <div class="spec-cell">
            <span class="spec-val">100% Local</span>
            <span class="spec-desc">Zero tracking or sync</span>
          </div>
        </section>

        <footer class="editorial-foot">
          <span><strong>Manifest V3</strong> (Light, Dark &amp; System)</span>
          <span>Activation PDF included</span>
        </footer>
      </div>
    </aside>

    <!-- RIGHT INSTRUMENT STAGE -->
    <main class="stage">
      <!-- Architectural horology ring etched softly behind instruments -->
      <svg class="dial-backdrop" viewBox="0 0 400 400" fill="none" aria-hidden="true">
        <circle cx="200" cy="200" r="186" stroke="#F8FAFC" stroke-width="1.5" stroke-dasharray="3 11" />
        <circle cx="200" cy="200" r="148" stroke="#F8FAFC" stroke-width="1" />
        <line x1="200" y1="6" x2="200" y2="28" stroke="#F8FAFC" stroke-width="3" />
        <line x1="394" y1="200" x2="372" y2="200" stroke="#F8FAFC" stroke-width="3" />
        <line x1="200" y1="394" x2="200" y2="372" stroke="#F8FAFC" stroke-width="3" />
        <line x1="6" y1="200" x2="28" y2="200" stroke="#F8FAFC" stroke-width="3" />
      </svg>

      <!-- Live Chrome Toolbar Bar with pinned FocusGuard countdown badge -->
      <div class="chrome-bar" data-ui="chrome-toolbar">
        <div class="chrome-dots" aria-hidden="true">
          <span class="chrome-dot"></span>
          <span class="chrome-dot"></span>
          <span class="chrome-dot"></span>
        </div>
        <div class="chrome-omnibox">
          <span>chrome-extension://focusguard/popup</span>
          <span class="chrome-omnibox-tag">MV3 Background Alarm</span>
        </div>
        <div class="chrome-ext-slot">
          <div class="ext-pin-icon" aria-hidden="true">
            <svg width="14" height="14" viewBox="0 0 128 128" fill="none">
              <circle cx="64" cy="64" r="42" stroke="white" stroke-width="10" stroke-dasharray="198" stroke-dashoffset="48" transform="rotate(-90 64 64)" />
              <circle cx="64" cy="64" r="12" fill="white" />
            </svg>
          </div>
          <span class="ext-badge">18m</span>
        </div>
      </div>

      <!-- Authentic Product UI: Dark Mode Active Timer + Light Mode Pro Weekly Stats -->
      <div class="ui-stage">
        <article class="fg-popup" data-ui="focusguard-popup">
          <div class="fg-popup-head">
            <div class="fg-head-left">
              <div class="fg-mini-icon" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 128 128" fill="none">
                  <circle cx="64" cy="64" r="42" stroke="white" stroke-width="9" opacity="0.35" />
                  <circle cx="64" cy="64" r="42" stroke="white" stroke-width="9" stroke-linecap="round"
                    stroke-dasharray="198" stroke-dashoffset="48" transform="rotate(-90 64 64)" />
                  <circle cx="64" cy="64" r="11" fill="white" />
                </svg>
              </div>
              <div>
                <div class="fg-head-title">FocusGuard</div>
                <div class="fg-head-sub">Stay focused</div>
              </div>
            </div>
            <div class="fg-head-icons" aria-hidden="true">
              <div class="fg-icon-btn">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#CBD5E1" stroke-width="2" stroke-linecap="round">
                  <path d="M4 20h16M7 16v-5M12 16V7M17 16v-8" />
                </svg>
              </div>
              <div class="fg-icon-btn">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#CBD5E1" stroke-width="2" stroke-linecap="round">
                  <circle cx="12" cy="12" r="3" />
                  <path d="M12 2v3M12 19v3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M2 12h3M19 12h3M4.9 19.1L7 17M17 7l2.1-2.1" />
                </svg>
              </div>
            </div>
          </div>

          <div class="fg-popup-body">
            <div class="fg-mode-pill">
              <span class="fg-mode-dot"></span>
              <span>Focus Time</span>
            </div>

            <div class="fg-ring-wrap">
              <svg class="fg-ring-svg" viewBox="0 0 184 184" fill="none" aria-hidden="true">
                <circle cx="92" cy="92" r="80" stroke="#243144" stroke-width="10" />
                <circle cx="92" cy="92" r="80" stroke="#EA4B2E" stroke-width="10" stroke-linecap="round"
                  stroke-dasharray="502.65" stroke-dashoffset="126" transform="rotate(-90 92 92)" />
              </svg>
              <div class="fg-ring-center">
                <span class="fg-time">18:42</span>
                <span class="fg-state">Running</span>
              </div>
            </div>

            <div class="fg-controls">
              <div class="fg-btn-pause">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="#14120E" aria-hidden="true">
                  <rect x="5" y="4" width="5" height="16" rx="1.5" />
                  <rect x="14" y="4" width="5" height="16" rx="1.5" />
                </svg>
                <span>Pause</span>
              </div>
              <div class="fg-btn-sec" aria-hidden="true">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#CBD5E1" stroke-width="2.2">
                  <rect x="5" y="5" width="14" height="14" rx="2" />
                </svg>
              </div>
              <div class="fg-btn-sec" aria-hidden="true">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#CBD5E1" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                  <polygon points="5 4 15 12 5 20 5 4" />
                  <line x1="19" y1="5" x2="19" y2="19" />
                </svg>
              </div>
            </div>

            <div class="fg-pro-status">Unlimited Pro sessions unlocked</div>
          </div>

          <div class="fg-popup-foot">
            <span class="fg-foot-label">Sessions completed</span>
            <div class="fg-dots" aria-hidden="true">
              <span class="fg-dot done"></span>
              <span class="fg-dot done"></span>
              <span class="fg-dot done"></span>
              <span class="fg-dot"></span>
            </div>
          </div>
        </article>

        <article class="fg-stats" data-ui="focusguard-weekly-stats">
          <div class="stats-head">
            <span class="stats-title">Statistics</span>
            <span class="stats-pro-tag">Pro Weekly View</span>
          </div>

          <div class="stats-body">
            <div class="stats-tabs">
              <span class="stats-tab">Today</span>
              <span class="stats-tab active">This Week</span>
            </div>

            <div class="kpi-row">
              <div class="kpi-card red">
                <span class="kpi-label">Total Sessions</span>
                <span class="kpi-num">34</span>
              </div>
              <div class="kpi-card blue">
                <span class="kpi-label">Total Time</span>
                <span class="kpi-num">14h 10m</span>
              </div>
            </div>

            <div class="chart-box">
              <div class="chart-head">
                <span class="chart-title">Last 7 Days</span>
                <span class="chart-meta">25m sprints</span>
              </div>
              <div class="bars">
                <div class="bar-col">
                  <div class="bar-track"><div class="bar-fill" style="height: 68%"></div></div>
                  <span class="bar-day">Mon</span>
                </div>
                <div class="bar-col">
                  <div class="bar-track"><div class="bar-fill" style="height: 82%"></div></div>
                  <span class="bar-day">Tue</span>
                </div>
                <div class="bar-col">
                  <div class="bar-track"><div class="bar-fill" style="height: 55%"></div></div>
                  <span class="bar-day">Wed</span>
                </div>
                <div class="bar-col">
                  <div class="bar-track"><div class="bar-fill" style="height: 96%"></div></div>
                  <span class="bar-day">Thu</span>
                </div>
                <div class="bar-col">
                  <div class="bar-track"><div class="bar-fill" style="height: 70%"></div></div>
                  <span class="bar-day">Fri</span>
                </div>
                <div class="bar-col">
                  <div class="bar-track"><div class="bar-fill" style="height: 28%"></div></div>
                  <span class="bar-day">Sat</span>
                </div>
                <div class="bar-col">
                  <div class="bar-track"><div class="bar-fill today" style="height: 74%"></div></div>
                  <span class="bar-day today">Sun</span>
                </div>
              </div>
            </div>

            <div class="avg-box">
              <div>
                <div class="avg-label">Daily Average</div>
                <div class="avg-val">4.9 sessions/day</div>
              </div>
              <span class="avg-note">Local storage</span>
            </div>
          </div>
        </article>
      </div>

      <footer class="stage-foot">
        <span><strong>Pause, resume, or skip anytime</strong> (never locks you in break mode)</span>
        <span>Desktop alerts &amp; custom intervals</span>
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
    tmp_dir = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "focusguard_pro_cover_build"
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
