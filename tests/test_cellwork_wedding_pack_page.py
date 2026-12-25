"""Tests for the Cellwork Wedding Budget & Planning Suite Listingrail SSR buyer
page (/packs/cellwork-wedding-suite/), setup guide (/guide/), 2:3 Pinterest
visual catalog, ungated Excel starter, Markdown twin, hub, sitemap, and deploy wiring.
"""
from __future__ import annotations

import csv
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from PIL import Image

from scripts.build_cellwork_wedding_pinterest_assets import (
    CANONICAL,
    DHASH_MIN_DISTANCE,
    EXISTING_COVER_DHASHES,
    GTM_ID,
    GUIDE_CANONICAL,
    GUMROAD_URL,
    MAX_WEBP_BYTES,
    MD_TWIN,
    OUT_DIR,
    OWNED_STARTER_GUIDE_URL,
    PIN_SPECS,
    PNG_SIZE,
    PRICE_STR,
    PRICE_USD,
    SLUG,
    STARTER_FILENAME,
    TABS_ENGLISH,
    WEBP_SIZE,
    dhash,
    hamming,
    verify_artifacts,
)
from scripts.deploy_packs_to_listingrail import (
    LLMS_BLOCK,
    MD_TWIN_SLUGS,
    PACK_SLUGS,
    expected_live_urls,
)

ROOT = Path(__file__).resolve().parents[1]


def _extract_jsonld(html_text: str) -> dict:
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
    assert m, "missing JSON-LD script block"
    return json.loads(m.group(1))


def test_verify_artifacts_passes():
    assert verify_artifacts(OUT_DIR) == []


def test_product_page_jsonld_rich_pins_and_brief_facts():
    html_text = (OUT_DIR / "index.html").read_text(encoding="utf-8")

    # Canonical, robots, GTM, attribution, and Gumroad checkout
    assert f'<link rel="canonical" href="{CANONICAL}">' in html_text
    assert '<meta name="robots" content="index,follow">' in html_text
    assert '<meta name="pinterest-rich-pin" content="true">' in html_text
    assert GTM_ID in html_text
    assert 'src="../packs.js"' in html_text
    assert GUMROAD_URL in html_text
    assert "data-gumroad-checkout" in html_text
    assert f'data-pack-price="{PRICE_USD}"' in html_text
    assert STARTER_FILENAME in html_text
    assert OWNED_STARTER_GUIDE_URL in html_text
    assert "api/public/capture/widget.js" in html_text

    # Open Graph Product Rich Pin tags
    for needle in (
        'property="og:type" content="product"',
        f'property="og:url" content="{CANONICAL}"',
        f'property="product:price:amount" content="{PRICE_STR}"',
        'property="product:price:currency" content="USD"',
        'property="og:availability" content="instock"',
        'property="product:availability" content="instock"',
        'property="product:condition" content="new"',
        'property="product:brand" content="Cellwork"',
        'property="og:image:width" content="1400"',
        'property="og:image:height" content="2100"',
    ):
        assert needle in html_text, f"missing {needle}"

    # Brief facts: $39, 14 tabs, 225 formulas, 100-page A4 PDF EN+DE, 60-day guarantee, license, comparison
    for fact in (
        "$39",
        "14 linked tabs",
        "225",
        "100-page A4",
        "English",
        "German",
        "60-day money-back guarantee",
        "Personal &amp; single-business license",
        "Vertex42",
        "The Knot",
        "Zola",
        "Tiller",
        "$79",
        "https://www.pinterest.com/pin/create/button/",
    ):
        assert fact in html_text, f"missing brief fact {fact!r}"

    for tab_name, _ in TABS_ENGLISH:
        assert tab_name in html_text, f"missing tab {tab_name}"

    # Anti-slop / compliance checks
    assert "benthepythondev00.github.io" not in html_text
    assert "AggregateRating" not in html_text
    assert '"@type":"Review"' not in html_text
    assert "\u2014" not in html_text
    assert "\u2013" not in html_text

    # JSON-LD Product, Offer, FAQPage, BreadcrumbList, ImageObject
    doc = _extract_jsonld(html_text)
    assert doc["@context"] == "https://schema.org"
    graph = {node["@type"]: node for node in doc["@graph"]}
    assert {"Product", "FAQPage", "BreadcrumbList", "ImageObject"}.issubset(graph.keys())
    product = graph["Product"]
    assert product["offers"]["@type"] == "Offer"
    assert product["offers"]["price"] == PRICE_STR
    assert product["offers"]["priceCurrency"] == "USD"
    assert product["offers"]["url"] == GUMROAD_URL
    assert product["offers"]["availability"] == "https://schema.org/InStock"
    assert len(graph["FAQPage"]["mainEntity"]) >= 5
    assert graph["BreadcrumbList"]["itemListElement"][-1]["item"] == CANONICAL


def test_guide_page_jsonld_and_article_rich_pin():
    html_text = (OUT_DIR / "guide" / "index.html").read_text(encoding="utf-8")

    assert f'<link rel="canonical" href="{GUIDE_CANONICAL}">' in html_text
    assert '<meta name="robots" content="index,follow">' in html_text
    assert '<meta name="pinterest-rich-pin" content="true">' in html_text
    assert 'property="og:type" content="article"' in html_text
    assert f'property="og:url" content="{GUIDE_CANONICAL}"' in html_text
    assert 'property="article:author" content="Ben (benthepythondev)"' in html_text
    assert GTM_ID in html_text
    assert 'src="../../packs.js"' in html_text
    assert GUMROAD_URL in html_text
    assert STARTER_FILENAME in html_text
    assert OWNED_STARTER_GUIDE_URL in html_text
    assert "benthepythondev00.github.io" not in html_text
    assert "\u2014" not in html_text
    assert "\u2013" not in html_text

    doc = _extract_jsonld(html_text)
    graph = {node["@type"]: node for node in doc["@graph"]}
    assert {"Article", "BreadcrumbList", "ImageObject"}.issubset(graph.keys())
    assert "HowTo" not in graph
    assert graph["Article"]["mainEntityOfPage"] == GUIDE_CANONICAL
    assert graph["BreadcrumbList"]["itemListElement"][-1]["item"] == GUIDE_CANONICAL


def test_starter_workbook_is_valid_ooxml_xlsx():
    xlsx = OUT_DIR / STARTER_FILENAME
    assert xlsx.is_file()
    assert zipfile.is_zipfile(xlsx)
    with zipfile.ZipFile(xlsx) as zf:
        assert zf.testzip() is None
        names = set(zf.namelist())
        assert "xl/workbook.xml" in names
        assert "xl/worksheets/sheet1.xml" in names
        assert not any("vba" in n.lower() or "externalLinks" in n for n in names)


def test_three_pins_are_2x3_crisp_fast_webp_and_visually_distinct():
    hashes: list[tuple[str, str]] = []
    for spec in PIN_SPECS:
        png = OUT_DIR / f"{spec['stem']}.png"
        webp = OUT_DIR / f"{spec['stem']}.webp"
        assert png.is_file()
        assert webp.is_file()
        assert webp.stat().st_size <= MAX_WEBP_BYTES
        with Image.open(png) as im:
            assert im.size == PNG_SIZE
        with Image.open(webp) as im:
            assert im.size == WEBP_SIZE
        h = dhash(png)
        hashes.append((spec["stem"], h))
        for sib_name, sib_hash in EXISTING_COVER_DHASHES.items():
            assert hamming(h, sib_hash) >= DHASH_MIN_DISTANCE, f"{spec['stem']} too close to {sib_name}"
    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            assert hamming(hashes[i][1], hashes[j][1]) >= DHASH_MIN_DISTANCE


def test_pinterest_catalog_feeds_valid():
    with (OUT_DIR / "pinterest-catalog.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 3
    for row in rows:
        assert row["price"] == f"{PRICE_STR} USD"
        assert row["availability"] == "in stock"
        assert row["brand"] == "Cellwork"
        assert row["link"].startswith(CANONICAL)
        assert row["image_link"].startswith(CANONICAL)
        assert row["image_link"].endswith(".png")

    xml_root = ET.parse(OUT_DIR / "catalog.xml").getroot()
    assert len(xml_root.findall("./channel/item")) == 3

    catalog = json.loads((OUT_DIR / "pinterest-catalog.json").read_text(encoding="utf-8"))
    assert catalog["slug"] == SLUG
    assert catalog["priceUsd"] == PRICE_USD
    assert catalog["canonicalUrl"] == CANONICAL
    assert catalog["guideUrl"] == GUIDE_CANONICAL
    assert len(catalog["pins"]) == 3


def test_hub_sitemap_llms_books_and_deploy_wiring():
    assert SLUG in PACK_SLUGS
    assert SLUG in MD_TWIN_SLUGS
    assert CANONICAL in LLMS_BLOCK
    assert GUMROAD_URL in LLMS_BLOCK
    assert CANONICAL in expected_live_urls()
    assert f"https://listingrail.com/packs/{SLUG}.md" in expected_live_urls()

    md_text = MD_TWIN.read_text(encoding="utf-8")
    assert CANONICAL in md_text
    assert GUIDE_CANONICAL in md_text
    assert GUMROAD_URL in md_text
    assert "benthepythondev00.github.io" not in md_text

    sitemap_text = (ROOT / "packs" / "sitemap-packs.xml").read_text(encoding="utf-8")
    llms_text = (ROOT / "packs" / "llms.txt").read_text(encoding="utf-8")
    hub_html = (ROOT / "packs" / "index.html").read_text(encoding="utf-8")
    hub_md = (ROOT / "packs" / "index.md").read_text(encoding="utf-8")
    books_md = (ROOT / "books" / "cellwork-wedding-suite.md").read_text(encoding="utf-8")

    assert CANONICAL in sitemap_text
    assert GUIDE_CANONICAL in sitemap_text
    assert CANONICAL in llms_text
    assert CANONICAL in hub_html
    assert GUIDE_CANONICAL in hub_html
    assert CANONICAL in hub_md
    assert CANONICAL in books_md
    assert GUIDE_CANONICAL in books_md
