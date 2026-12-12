#!/usr/bin/env python3
"""Build, verify, and upload the unique Gumroad cover for Cold Outbound Deliverability & ICP Ops Pack.

Product: Cold Outbound Deliverability & ICP Ops Pack
Gumroad ID: GZ5eFsOaUECx30yT3bZaPw==
Live URL:   https://benthepythondev.gumroad.com/l/pnyxfw

Commands:
  python3 scripts/build_cold_outbound_deliverability_icp_pack_cover.py --render
  python3 scripts/build_cold_outbound_deliverability_icp_pack_cover.py --verify
  python3 scripts/build_cold_outbound_deliverability_icp_pack_cover.py --check
  python3 scripts/build_cold_outbound_deliverability_icp_pack_cover.py --upload --cover-url https://...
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
SLUG = "cold-outbound-deliverability-icp-pack"
COVER_PATH = REPO_ROOT / "covers" / f"{SLUG}.png"
MANIFEST_PATH = REPO_ROOT / "data" / "gumroad-covers" / f"{SLUG}.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "GZ5eFsOaUECx30yT3bZaPw=="
EXTERNAL_ID = f"gumroad:{PRODUCT_ID}"
LISTING_URL = "https://benthepythondev.gumroad.com/l/pnyxfw"
PRODUCT_TITLE = "Cold Outbound Deliverability & ICP Ops Pack"
PUBLIC_COVER_URL = f"https://benthepythondev00.github.io/covers/{SLUG}.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 720
DHASH_MIN_DISTANCE = 10
PLACEHOLDER_RE = re.compile(r"assets\.gumroad\.com/images/opengraph_image\.png", re.IGNORECASE)

# Offline snapshot of all known covers across factory_cover_registry and books_cover_registry
# so CI / unit tests strictly enforce dHash distance > 10 even without engine DB access.
KNOWN_REGISTRY_DHASHES: dict[str, str] = {
    "bundle-agency-client-reporting-pack-hero": "3d31001113714575",
    "bundle-agency-client-reporting-pack-preview": "58595859595a595b",
    "bundle-b2b-lead-enrichment-ops-pack-hero": "494994d7d1912121",
    "bundle-b2b-lead-enrichment-ops-pack-preview": "8cc4843632a6a6a6",
    "bundle-b2b-recruiting-sourcing-ops-pack-hero": "617151c15143c773",
    "bundle-b2b-recruiting-sourcing-ops-pack-preview": "5d5a5a585861e040",
    "bundle-casa-it-ops-pack-hero": "695a5d57555b58c8",
    "bundle-casa-it-ops-pack-preview": "5a5a5a997b4c8cb0",
    "bundle-cold-outbound-deliverability-icp-pack-hero": "ea6a96c2d2c6a0ea",
    "bundle-cold-outbound-deliverability-icp-pack-preview": "ad893588ca6d6d51",
    "bundle-construction-takeoff-bid-ops-pack-hero": "787a7a7371710d47",
    "bundle-construction-takeoff-bid-ops-pack-preview": "5a5b5a5a58da7858",
    "bundle-creator-ugc-sponsorship-ops-pack-hero": "9aa685dadab3a696",
    "bundle-creator-ugc-sponsorship-ops-pack-preview": "e585657f25a1d151",
    "bundle-ecom-catalog-pricing-pack-hero": "1ca2e6d2da0cd692",
    "bundle-ecom-catalog-pricing-pack-preview": "535500415911786e",
    "bundle-federal-sled-grant-pipeline-pack-hero": "1ca2a6a6da8ae6a2",
    "bundle-federal-sled-grant-pipeline-pack-preview": "88889a924646c6ce",
    "bundle-fmcsa-freight-broker-intake-pack-hero": "0ca2a6d2da8caaaa",
    "bundle-fmcsa-freight-broker-intake-pack-preview": "c288c85d119bd6a6",
    "bundle-google-maps-ops-pack-hero": "18e2e6a2da8a1e9a",
    "bundle-google-maps-ops-pack-preview": "53550023599d1176",
    "bundle-legal-intake-compliance-ops-pack-hero": "635b585a895b73e2",
    "bundle-legal-intake-compliance-ops-pack-preview": "c285a52761c65e29",
    "bundle-local-seo-aeo-agency-audit-pack-hero": "3a1a5a5adad8d8da",
    "bundle-local-seo-aeo-agency-audit-pack-preview": "c28c941838244041",
    "bundle-marketplace-seller-fee-audit-pack-hero": "f2c47c4c4d8c5171",
    "bundle-marketplace-seller-fee-audit-pack-preview": "45a5a50525712301",
    "bundle-multi-portal-rental-comps-yield-kit-hero": "65c696d6d6c64161",
    "bundle-multi-portal-rental-comps-yield-kit-preview": "85a5a5a5a5a52525",
    "bundle-paid-search-neg-keyword-cro-pack-hero": "b288989aacb84a9a",
    "bundle-paid-search-neg-keyword-cro-pack-preview": "961f585a59d91aa6",
    "bundle-proptech-deal-ops-pack-hero": "3d11003191317169",
    "bundle-proptech-deal-ops-pack-preview": "c2c8d191b9255151",
    "bundle-real-estate-wholesaler-deal-ops-pack-hero": "868eaeacacacaaae",
    "bundle-real-estate-wholesaler-deal-ops-pack-preview": "a48a8a8a9a989881",
    "bundle-saas-churn-renewal-ops-pack-hero": "49498c45051d195a",
    "bundle-saas-churn-renewal-ops-pack-preview": "c288d89098249050",
    "bundle-saas-onboarding-billing-ops-pack-hero": "bc837d8cc988554f",
    "bundle-saas-onboarding-billing-ops-pack-preview": "c8888859791892b6",
    "bundle-sec-form-d-deal-flow-kit-hero": "a3a7a484a4868686",
    "bundle-sec-form-d-deal-flow-kit-preview": "d2b2b000a8951519",
    "bundle-shopify-plus-margin-sku-audit-kit-hero": "45a5a54545e52579",
    "bundle-shopify-plus-margin-sku-audit-kit-preview": "0123159d195167ee",
    "saas-1688-image-search-saas": "5189343701313128",
    "saas-2gis-places-saas": "518d353704313168",
    "saas-7timer-astro-saas": "518d353704313168",
    "saas-airbnb-search-saas": "5181353704313168",
    "saas-aliexpress-product-saas": "5189343701313128",
    "saas-amazon-bestsellers-saas": "5181343701333138",
    "saas-deezer-scraper1-saas": "6185352701113158",
    "saas-facebook-posts-saas": "b651412c2c11912c",
    "saas-facebook-posts-scraper2-saas": "5381313704253158",
    "saas-facebook-profile-saas": "5189343700313128",
    "saas-instagram-post-saas": "b651412c2c11912c",
    "saas-instagram-post-scraper3-saas": "5189353704253158",
    "saas-instagram-posts-saas": "5181313705253158",
    "saas-instagram-video-downloader-saas": "5385303705212138",
    "saas-job-search-api-indeed-linkedin-reed-seek-and": "43c1312744113158",
    "saas-listingrail-saas": "518d35370431316c",
    "saas-managed-data-feed-saas": "5181353705213128",
    "saas-remote-jobs-aggregator-saas": "6185310744113158",
    "saas-socialblade-saas": "5189353704213158",
    "saas-tiktok-scraper44-saas": "518d353f0833314c",
    "saas-yahoo-finance-saas": "418d310f0425310c",
    "saas-youtube-channel-videos-saas": "6181313e05252108",
    "saas-youtube-playlist-saas": "5981353f0425310c",
    "saas-youtube-search-results-saas": "6181313e05252108",
    "saas-youtube-shorts-saas": "b651412c2c119124",
    "saas-youtube-shorts-scraper2-saas": "5181353f0c25310c",
    "saas-youtube-video-metadata-saas": "6181313e05252108",
    "bold-easy-large-print-vector-mandala-col": "8ee0f0cce071c4c4",
    "gumroad:D68dp6QdXhRmq6cTPsKCIQ==": "9272721292a2d273",
    "large-print-maze-books-for-seniors-8-5x1": "d4ea26d4b4ca9a29",
    "large-print-maze-books-for-seniors-8-5x1--senior-book": "3b49612317192b4d",
    "large-print-maze-books-for-seniors-8-5x1--senior-medium": "1b1b195d35532bcc",
    "large-print-maze-books-for-seniors-8-5x1--vol-02": "7992baa292b21131",
    "large-print-maze-books-for-seniors-8-5x1--vol-03": "3889a9a989e90901",
    "large-print-maze-books-for-seniors-8-5x1--vol-04": "324c11616e6a6a6c",
    "large-print-maze-books-for-seniors-8-5x1--vol-05": "3ac111aaaaa6b2b2",
    "large-print-maze-books-for-seniors-8-5x1--vol-06": "308aa29a9a926f4e",
    "large-print-maze-books-for-seniors-8-5x1--vol-07": "3b2b3b5dd4d4d445",
    "large-print-maze-books-for-seniors-8-5x1--vol-08": "32a6d6d8aa36eece",
    "large-print-maze-books-for-seniors-8-5x1--vol-09": "fa6a6a6868603a38",
    "large-print-maze-books-for-seniors-8-5x1--vol-10": "926a6a6a62229a9e",
    "large-print-maze-books-for-seniors-8-5x1--vol-11": "7186969686906ece",
    "large-print-maze-books-for-seniors-8-5x1--vol-12": "322aee9ea2a09a8a",
    "large-print-maze-books-for-seniors-8-5x1--vol-13": "9293eedeb2d4b2b2",
    "large-print-maze-books-for-seniors-8-5x1--vol-14": "3282a694a2a26ece",
    "senior-book-1-easy-gumroad": "3b49612317192b4d",
}


def render_cover_html() -> str:
    """Return self-contained 1280x720 HTML/CSS for the Cold Outbound Deliverability & ICP Ops Pack cover."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1280, initial-scale=1" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Instrument+Sans:wght@500;600;700&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet" />
<style>
  :root {
    --paper: #F7F4EE;
    --paper-tint: #EFEAE0;
    --ink: #141A24;
    --ink-soft: #4A5464;
    --ink-faint: #6D7787;
    --panel-dark: #161D29;
    --panel-dark-hi: #20293A;
    --panel-dark-edge: #2F3B52;
    --panel-white: #FFFFFF;
    --rule: #DDD6C8;
    --accent: #C84B24;
    --accent-soft: #FBE9E2;
    --pine: #214E42;
    --pine-soft: #E4F1EC;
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
    color: var(--ink);
    font-family: 'Instrument Sans', 'DejaVu Sans', sans-serif;
    -webkit-font-smoothing: antialiased;
  }

  .canvas {
    width: 1280px;
    height: 720px;
    padding: 32px 52px 26px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    background:
      radial-gradient(circle at 92% 10%, rgba(200, 75, 36, 0.08) 0%, rgba(200, 75, 36, 0) 42%),
      linear-gradient(180deg, #FAF8F3 0%, #F4EFE5 100%);
  }

  /* Top editorial rail */
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 12px;
    border-bottom: 2px solid var(--ink);
  }

  .eyebrow-group {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .eyebrow-tag {
    background: var(--ink);
    color: #FAF8F3;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 6px 12px;
    border-radius: 4px;
  }

  .brand-meta {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 14px;
    font-weight: 500;
    color: var(--ink-soft);
  }

  .price-pill {
    display: flex;
    align-items: baseline;
    gap: 10px;
    background: var(--accent-soft);
    border: 1.5px solid var(--accent);
    padding: 6px 16px;
    border-radius: 999px;
  }

  .price-pill .amt {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: var(--accent);
    line-height: 1;
  }

  .price-pill .terms {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--ink);
    letter-spacing: 0.02em;
  }

  /* Hero section */
  .hero {
    display: grid;
    grid-template-columns: 1fr 296px;
    gap: 28px;
    align-items: end;
    margin-top: 14px;
    margin-bottom: 16px;
  }

  h1 {
    font-family: 'Space Grotesk', 'DejaVu Sans', sans-serif;
    font-size: 50px;
    font-weight: 700;
    line-height: 1.02;
    letter-spacing: -0.035em;
    color: var(--ink);
  }

  h1 .accent {
    color: var(--accent);
  }

  .deck {
    margin-top: 10px;
    font-size: 18px;
    line-height: 1.38;
    font-weight: 500;
    color: var(--ink-soft);
    max-width: 800px;
  }

  .hero-summary {
    background: var(--paper-tint);
    border: 1.5px solid var(--rule);
    border-left: 5px solid var(--pine);
    border-radius: 8px;
    padding: 14px 16px;
  }

  .hero-summary-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--pine);
    margin-bottom: 8px;
  }

  .hero-summary-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 5px;
    font-size: 14px;
    font-weight: 600;
    color: var(--ink);
  }

  .hero-summary-list li {
    display: flex;
    justify-content: space-between;
  }

  .hero-summary-list span {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    color: var(--ink-soft);
    font-weight: 500;
  }

  /* Lower 3-column bento artifact showcase */
  .bento {
    display: grid;
    grid-template-columns: 380px 440px 1fr;
    gap: 20px;
    flex: 1;
    min-height: 0;
  }

  .card {
    border-radius: 12px;
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  /* Col 1: Dark n8n workflow card */
  .card-workflow {
    background: var(--panel-dark);
    color: #F4F6FA;
    border: 1.5px solid var(--panel-dark-edge);
  }

  .card-kicker {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 12px;
  }

  .kicker-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.07em;
  }

  .card-workflow .kicker-label {
    color: #F29A7E;
  }

  .badge {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    font-weight: 600;
    padding: 3px 9px;
    border-radius: 4px;
  }

  .card-workflow .badge {
    background: rgba(200, 75, 36, 0.22);
    color: #FFC3B0;
    border: 1px solid rgba(200, 75, 36, 0.45);
  }

  .card-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin-bottom: 10px;
  }

  .pipeline {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-bottom: 10px;
  }

  .node {
    background: var(--panel-dark-hi);
    border: 1px solid var(--panel-dark-edge);
    border-radius: 8px;
    padding: 8px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .node-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .node-num {
    width: 24px;
    height: 24px;
    border-radius: 6px;
    background: var(--accent);
    color: #FFF;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .node-name {
    font-size: 14.5px;
    font-weight: 600;
    color: #F4F6FA;
  }

  .node-type {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    color: #9BA7BC;
  }

  .file-chip {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    padding: 7px 10px;
    border-radius: 6px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .card-workflow .file-chip {
    background: #0F141D;
    color: #C7D1E2;
    border: 1px solid #263145;
  }

  /* Col 2: White Dataset & Calculator card */
  .card-data {
    background: var(--panel-white);
    border: 1.5px solid var(--rule);
  }

  .card-data .kicker-label {
    color: var(--pine);
  }

  .card-data .badge {
    background: var(--pine-soft);
    color: var(--pine);
  }

  .schema-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    margin-bottom: 10px;
  }

  .schema-table th {
    text-align: left;
    background: var(--paper-tint);
    color: var(--ink);
    padding: 6px 8px;
    border-bottom: 1.5px solid var(--ink);
    font-weight: 600;
  }

  .schema-table td {
    padding: 5.5px 8px;
    border-bottom: 1px solid #ECE7DC;
    color: var(--ink-soft);
  }

  .schema-table td.num {
    text-align: right;
    color: var(--ink);
    font-weight: 600;
  }

  .calc-strip {
    background: var(--paper);
    border: 1px solid var(--rule);
    border-radius: 8px;
    padding: 8px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }

  .calc-strip-title {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--ink);
  }

  .calc-strip-sub {
    font-size: 12px;
    color: var(--ink-soft);
    margin-top: 2px;
  }

  .calc-tag {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    color: var(--accent);
    background: var(--accent-soft);
    padding: 4px 8px;
    border-radius: 4px;
  }

  .card-data .file-chip {
    background: var(--paper-tint);
    color: var(--ink);
    border: 1px solid var(--rule);
  }

  /* Col 3: Notion Blueprint + Playbook card */
  .card-blueprint {
    background: #FDFBF7;
    border: 1.5px solid var(--accent);
  }

  .card-blueprint .kicker-label {
    color: var(--accent);
  }

  .card-blueprint .badge {
    background: var(--accent-soft);
    color: var(--accent);
  }

  .view-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 9px;
    margin-bottom: 14px;
  }

  .view-item {
    background: #FFFFFF;
    border: 1px solid var(--rule);
    border-radius: 8px;
    padding: 9px 12px;
  }

  .view-item strong {
    display: block;
    font-size: 14px;
    color: var(--ink);
    margin-bottom: 2px;
  }

  .view-item span {
    font-size: 12.5px;
    color: var(--ink-soft);
  }

  .card-blueprint .file-chip {
    background: var(--accent-soft);
    color: #8A2E12;
    border: 1px solid rgba(200, 75, 36, 0.35);
  }

  /* Footer */
  .foot {
    margin-top: 14px;
    padding-top: 10px;
    border-top: 1px solid var(--rule);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    color: var(--ink-soft);
  }

  .foot strong {
    color: var(--ink);
  }
</style>
</head>
<body>
  <div class="canvas">
    <header class="topbar">
      <div class="eyebrow-group">
        <span class="eyebrow-tag">RevOps &amp; Outbound</span>
        <span class="brand-meta">benthepythondev · Operational Kit</span>
      </div>
      <div class="price-pill">
        <span class="amt">$99</span>
        <span class="terms">ONE-TIME · INSTANT ZIP</span>
      </div>
    </header>

    <section class="hero">
      <div>
        <h1>Cold Outbound <span class="accent">Deliverability &amp; ICP</span> Ops Pack</h1>
        <p class="deck">
          Ready-to-deploy operational kit combining an importable n8n automation workflow, 650-row structured dataset, Notion workspace blueprint, and ROI spreadsheet calculator.
        </p>
      </div>
      <aside class="hero-summary" aria-label="Included pack contents">
        <div class="hero-summary-label">5 Files in ZIP</div>
        <ul class="hero-summary-list">
          <li>n8n Workflow <span>3 nodes</span></li>
          <li>Sample Dataset <span>650 rows</span></li>
          <li>Notion Blueprint <span>3 views</span></li>
          <li>ROI Calculator <span>CSV model</span></li>
          <li>Setup Playbook <span>Markdown</span></li>
        </ul>
      </aside>
    </section>

    <main class="bento">
      <section class="card card-workflow" aria-label="Importable n8n Workflow">
        <div>
          <div class="card-kicker">
            <span class="kicker-label">Automation Pipeline</span>
            <span class="badge">n8n JSON</span>
          </div>
          <h2 class="card-title">3-Node n8n Workflow</h2>
          <div class="pipeline">
            <div class="node">
              <div class="node-left">
                <span class="node-num">1</span>
                <span class="node-name">Schedule Trigger</span>
              </div>
              <span class="node-type">cron / interval</span>
            </div>
            <div class="node">
              <div class="node-left">
                <span class="node-num">2</span>
                <span class="node-name">HTTP Data Source</span>
              </div>
              <span class="node-type">API fetch</span>
            </div>
            <div class="node">
              <div class="node-left">
                <span class="node-num">3</span>
                <span class="node-name">Google Sheets</span>
              </div>
              <span class="node-type">sync rows</span>
            </div>
          </div>
        </div>
        <div class="file-chip">*_workflow.json · 3-node n8n import</div>
      </section>

      <section class="card card-data" aria-label="Structured Sample Dataset and ROI Calculator">
        <div>
          <div class="card-kicker">
            <span class="kicker-label">Structured Data &amp; ROI</span>
            <span class="badge">650 Rows</span>
          </div>
          <h2 class="card-title">Sample Dataset + Calculator</h2>
          <table class="schema-table">
            <thead>
              <tr>
                <th>id</th>
                <th>entity_name</th>
                <th style="text-align:right">metric_value</th>
                <th>currency</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>rec_001</td>
                <td>icp_domain_pool</td>
                <td class="num">98.4</td>
                <td>USD</td>
              </tr>
              <tr>
                <td>rec_002</td>
                <td>warmup_cohort_a</td>
                <td class="num">42.0</td>
                <td>USD</td>
              </tr>
              <tr>
                <td>rec_003</td>
                <td>bounce_threshold</td>
                <td class="num">1.8</td>
                <td>USD</td>
              </tr>
            </tbody>
          </table>
          <div class="calc-strip">
            <div>
              <div class="calc-strip-title">ROI Spreadsheet Calculator</div>
              <div class="calc-strip-sub">Editable capacity &amp; monthly savings model</div>
            </div>
            <span class="calc-tag">CSV</span>
          </div>
        </div>
        <div class="file-chip">sample_650.csv · calculator.csv</div>
      </section>

      <section class="card card-blueprint" aria-label="Notion Workspace Blueprint and Playbook">
        <div>
          <div class="card-kicker">
            <span class="kicker-label">Workspace &amp; Rollout</span>
            <span class="badge">Docs</span>
          </div>
          <h2 class="card-title">Notion + Playbook</h2>
          <ul class="view-list">
            <li class="view-item">
              <strong>Notion Workspace Blueprint</strong>
              <span>Pre-structured views for tables, pipelines &amp; operational alerts</span>
            </li>
            <li class="view-item">
              <strong>Quickstart Setup Playbook</strong>
              <span>Credential wiring, column mapping &amp; schedule activation</span>
            </li>
          </ul>
        </div>
        <div class="file-chip">NOTION_TEMPLATE.md · PLAYBOOK.md</div>
      </section>
    </main>

    <footer class="foot">
      <span><strong>Instant digital ZIP delivery</strong> · Import directly into n8n, Notion &amp; Sheets</span>
      <span>benthepythondev.gumroad.com/l/pnyxfw</span>
    </footer>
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
    tmp_dir = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / f"{SLUG}_cover_build"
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
        "slug": SLUG,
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
