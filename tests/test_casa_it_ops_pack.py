"""Checks the Casa.it Ops Pack SEO/AEO metadata, owned guide page and Gumroad updater."""
from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.build_packs_hub import OUT_DIR, PACKS, render_pack_page
from scripts import update_casa_it_ops_listing as gumroad

ROOT = Path(__file__).resolve().parents[1]
CASA = next(p for p in PACKS if p.slug == "casa-it-ops")


def _jsonld(html_text: str) -> list[dict]:
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
    return [json.loads(b) for b in blocks]


def test_casa_guide_page_is_built_from_source_with_clean_metadata():
    rendered = render_pack_page(CASA)
    assert (OUT_DIR / "casa-it-ops" / "index.html").read_text(encoding="utf-8") == rendered
    title = re.search(r"<title>(.*?)</title>", rendered, re.S).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', rendered).group(1)
    assert len(title) <= 60
    assert "Italy Real Estate" in title and "n8n" in title and "Notion" in title
    assert len(desc) <= 160
    assert "Casa.it Ops Pack" in desc and "Gumroad" in desc
    assert 'https://benthepythondev.gumroad.com/l/eueaqv' in rendered


def test_casa_guide_structured_data_exposes_keywords_and_faqs():
    rendered = render_pack_page(CASA)
    nodes = []
    for block in _jsonld(rendered):
        nodes.extend(block.get("@graph", [block]))
    software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
    faq = next(n for n in nodes if n.get("@type") == "FAQPage")
    assert software["keywords"] == ", ".join(CASA.keywords)
    assert software["offers"]["price"] == "99"
    assert len(faq["mainEntity"]) >= 7
    assert any("connect live Casa.it listing data" in q["name"] for q in faq["mainEntity"])
    assert all("Product" not in str(n.get("@type")) for n in nodes)


def test_casa_guide_links_to_data_sources_and_guide():
    rendered = render_pack_page(CASA)
    for target in (
        "https://benthepythondev00.github.io/casa-it-api-alternative-python-mcp.html",
        "https://apify.com/benthepythondev/casa-it-scraper?utm_source=listingrail&utm_medium=packs_casa_it_ops",
        "https://listingrail.com/feeds/",
        "https://listingrail.com/packs/",
    ):
        assert target in rendered
    guide = (ROOT / "casa-it-api-alternative-python-mcp.html").read_text(encoding="utf-8")
    assert "https://listingrail.com/packs/casa-it-ops/" in guide
    assert "https://benthepythondev.gumroad.com/l/eueaqv" in guide


def test_casa_product_stats_match_tracked_keywords():
    stats = json.loads((ROOT / "config" / "casa-it-ops-pack.json").read_text(encoding="utf-8"))
    assert stats["keywords"] == CASA.keywords
    assert stats["seo_audit"]["status"] == "live_200"
    assert stats["checkoutUrl"] == CASA.gumroad_url
    assert stats["gumroadProductId"] == gumroad.PRODUCT_ID
    assert stats["gumroadTags"] == gumroad.TAGS
    llms = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
    assert "Tracked keywords: Casa.it n8n workflow, Casa.it Ops Pack" in llms


def test_gumroad_listing_update_copy_and_check():
    live = {
        "name": gumroad.TITLE,
        "custom_summary": gumroad.CUSTOM_SUMMARY,
        "description": gumroad.DESCRIPTION,
        "tags": gumroad.TAGS,
        "price": gumroad.PRICE_CENTS,
        "published": True,
        "files": [{"name": "casa-it-ops-pack.zip", "size": 7340}],
        "short_url": gumroad.PRODUCT_URL,
    }
    assert gumroad.findings(live) == []
    bad = dict(live, tags=["n8n workflow"], description="verified in code")
    issues = gumroad.findings(bad)
    assert any("tags are" in issue for issue in issues)
    assert any("verified in code" in issue for issue in issues)
    assert "Casa.it" in gumroad.TITLE and "n8n" in gumroad.TITLE and "Notion" in gumroad.TITLE
    assert "casa.it" in gumroad.TAGS and "n8n workflow" in gumroad.TAGS and "notion template" in gumroad.TAGS
    assert "not a live dump" in gumroad.DESCRIPTION
