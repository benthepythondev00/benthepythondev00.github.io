"""Tests for the Listingrail /packs/ owned-domain AEO buyer-guide hub."""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.build_packs_hub import EXTRA_GUIDES, GTM_ID, OUT_DIR, PACKS, SITE_ORIGIN, build
from scripts.deploy_packs_to_listingrail import (
    LLMS_SECTION_START,
    merge_llms_txt,
    merge_sitemap_index,
)

EXPECTED_GUMROAD_URLS = {
    "https://benthepythondev.gumroad.com/l/vqblwh",
    "https://benthepythondev.gumroad.com/l/rdpjif",
    "https://benthepythondev.gumroad.com/l/ncfbzg",
    "https://benthepythondev.gumroad.com/l/bcqxup",
    "https://benthepythondev.gumroad.com/l/eueaqv",
    "https://benthepythondev.gumroad.com/l/noheb",
    "https://benthepythondev.gumroad.com/l/scekld",
    "https://benthepythondev.gumroad.com/l/oncwp",
    "https://benthepythondev.gumroad.com/l/cjbfx",
    "https://benthepythondev.gumroad.com/l/wycmc",
    "https://benthepythondev.gumroad.com/l/wbpri",
    "https://benthepythondev.gumroad.com/l/opwcmp",
    "https://benthepythondev.gumroad.com/l/bdogoth",
}


def _extract_jsonld(html_text: str) -> list[dict]:
    blocks = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S
    )
    assert blocks, "Expected at least one JSON-LD script block"
    return [json.loads(b) for b in blocks]


def test_build_generates_all_pages_and_assets():
    files = build()
    assert len(files) == 32  # css, js, index, 13 guides, 13 md twins, index.md, llms.txt, sitemap-packs.xml
    assert (OUT_DIR / "index.html").is_file()
    assert (OUT_DIR / "packs.css").is_file()
    assert (OUT_DIR / "packs.js").is_file()
    assert (OUT_DIR / "llms.txt").is_file()
    assert (OUT_DIR / "sitemap-packs.xml").is_file()
    for p in PACKS:
        assert (OUT_DIR / p.slug / "index.html").is_file()


def test_all_thirteen_live_gumroad_urls_present_and_verified():
    actual = {p.gumroad_url for p in PACKS}
    assert actual == EXPECTED_GUMROAD_URLS

    index_html = (OUT_DIR / "index.html").read_text(encoding="utf-8")
    llms_txt = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
    for url in EXPECTED_GUMROAD_URLS:
        assert url in index_html
        assert url in llms_txt


def test_every_html_page_has_gtm_attribution_canonical_and_clean_jsonld():
    pages: list[tuple[Path, str]] = [(OUT_DIR / "index.html", f"{SITE_ORIGIN}/packs/")]
    for p in PACKS:
        pages.append((OUT_DIR / p.slug / "index.html", f"{SITE_ORIGIN}/packs/{p.slug}/"))

    for path, expected_canonical in pages:
        text = path.read_text(encoding="utf-8")
        assert GTM_ID in text, f"Missing GTM container on {path}"
        assert f'<link rel="canonical" href="{expected_canonical}">' in text
        assert 'href="https://listingrail.com/packs/llms.txt"' in text
        expected_md = (
            f"{SITE_ORIGIN}/packs/index.md"
            if path.parent == OUT_DIR
            else f"{SITE_ORIGIN}/packs/{path.parent.name}.md"
        )
        assert f'<link rel="alternate" type="text/markdown" href="{expected_md}"' in text
        assert "data-gumroad-checkout" in text

        # Verify clean JSON-LD: zero bare Product schema without reviews
        jsonlds = _extract_jsonld(text)
        types: list[str] = []
        for obj in jsonlds:
            graph = obj.get("@graph", [obj])
            for node in graph:
                t = node.get("@type")
                if isinstance(t, list):
                    types.extend(t)
                elif isinstance(t, str):
                    types.append(t)
        assert "Product" not in types, f"Bare Product schema forbidden on {path}"
        assert "FAQPage" in types, f"FAQPage schema required on {path}"
        assert "BreadcrumbList" in types, f"BreadcrumbList required on {path}"
        if path.parent != OUT_DIR:
            assert "SoftwareApplication" in types, f"SoftwareApplication required on {path}"


def test_js_has_first_party_gclid_and_utm_capture():
    js = (OUT_DIR / "packs.js").read_text(encoding="utf-8")
    for param in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
        assert param in js
    assert "lr_touch" in js


def test_sitemap_xml_valid_and_complete():
    xml_text = (OUT_DIR / "sitemap-packs.xml").read_text(encoding="utf-8")
    root = ET.fromstring(xml_text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = {el.text for el in root.findall("sm:url/sm:loc", ns)}
    expected = (
        {f"{SITE_ORIGIN}/packs/"}
        | {f"{SITE_ORIGIN}/packs/{p.slug}/" for p in PACKS}
        | {f"{SITE_ORIGIN}/packs/{g['slug']}/" for g in EXTRA_GUIDES}
    )
    assert locs == expected


def test_llms_txt_links_extra_apify_guide():
    llms_txt = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
    for g in EXTRA_GUIDES:
        assert f"{SITE_ORIGIN}/packs/{g['slug']}/" in llms_txt
        assert g["checkout_url"] in llms_txt


def test_deploy_merge_helpers_are_idempotent():
    sample_llms = "# Listingrail\n\n## Optional\n- [Compare](https://listingrail.com/compare/)\n"
    once = merge_llms_txt(sample_llms)
    twice = merge_llms_txt(once)
    assert once == twice
    assert LLMS_SECTION_START in once
    assert "https://listingrail.com/packs/" in once
    assert "## Optional" in once

    sample_sm = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        '  <sitemap><loc>https://listingrail.com/sitemap-pages.xml</loc></sitemap>\n'
        '</sitemapindex>\n'
    )
    sm_once = merge_sitemap_index(sample_sm)
    sm_twice = merge_sitemap_index(sm_once)
    assert sm_once == sm_twice
    assert "https://listingrail.com/sitemap-packs.xml" in sm_once


def test_best_buy_pack_page_links_live_actor_and_verified_facts():
    slug = "best-best-buy-price-change-monitor-ops-n8n-workflow-template"
    page = (OUT_DIR / slug / "index.html").read_text(encoding="utf-8")
    assert "https://apify.com/benthepythondev/bestbuy-scraper" in page
    assert "https://benthepythondev.gumroad.com/l/opwcmp" in page
    assert "155 total users" in page
    assert "43 monthly active users" in page
    assert "$3.20 per 1,000 results" in page
    assert "5,000 SKUs over 90 days" in page
    assert "onlyChanges" in page and "monitorId" in page
    assert "https://n8n.io/workflows/5219-automated-competitor-price-monitoring-with-bright-data-and-n8n/" in page
    llms = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
    assert f"https://listingrail.com/packs/{slug}/" in llms
    sitemap = (OUT_DIR / "sitemap-packs.xml").read_text(encoding="utf-8")
    assert f"https://listingrail.com/packs/{slug}/" in sitemap


def test_markdown_twins_exist_and_are_unique():
    import hashlib

    md_files = [OUT_DIR / "index.md"] + [OUT_DIR / f"{p.slug}.md" for p in PACKS]
    assert len(md_files) == 14
    hashes = set()
    for path in md_files:
        assert path.is_file(), f"Missing Markdown twin {path}"
        text = path.read_text(encoding="utf-8")
        assert len(text) > 3000, f"Thin Markdown twin {path}"
        hashes.add(hashlib.sha256(text.encode()).hexdigest())
    assert len(hashes) == 14, "Markdown twins must be unique per product"


def test_each_pack_markdown_twin_is_complete_and_attributed():
    from scripts.build_packs_hub import attributed_checkout

    for p in PACKS:
        text = (OUT_DIR / f"{p.slug}.md").read_text(encoding="utf-8")
        assert f"# {p.name}" in text
        assert f"${p.price_usd}" in text
        assert attributed_checkout(p.gumroad_url) in text
        assert "utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles" in text
        assert f"{SITE_ORIGIN}/packs/{p.slug}/" in text
        assert p.csv_filename in text
        assert p.workflow_filename in text
        assert p.faqs[0][0] in text
        assert "## FAQ" in text
        assert "## How to set it up and use it" in text
        assert "## Tradeoffs and limits" in text
        assert "## Honest comparison" in text
        assert "https://benthepythondev.gumroad.com/" in text
        # Target asset must not point buyers at the deindexed GitHub Pages host.
        assert "benthepythondev00.github.io" not in text


def test_llms_txt_and_index_md_link_every_twin():
    llms = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
    index_md = (OUT_DIR / "index.md").read_text(encoding="utf-8")
    assert f"Markdown index: {SITE_ORIGIN}/packs/index.md" in llms
    assert f"{SITE_ORIGIN}/packs/" in index_md
    for p in PACKS:
        assert f"Markdown twin: {SITE_ORIGIN}/packs/{p.slug}.md" in llms
        assert f"{SITE_ORIGIN}/packs/{p.slug}.md" in index_md
        assert p.gumroad_url in index_md
        assert p.name in index_md
