"""Tests for Threads User Posts Ops Pack Pinterest Rich Pins, 2:3 visual
search catalog mockups, ungated 12-row sample CSV mirror, CSV/XML/JSON feeds,
and quota-safe Zernio syndication script.
"""
from __future__ import annotations

import csv
import html
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from PIL import Image

from scripts.build_threads_user_posts_pinterest_assets import (
    BRAND,
    CANONICAL,
    DHASH_MIN_DISTANCE,
    EXISTING_COVER_DHASHES,
    GTM_ID,
    GUIDE_CANONICAL,
    GUMROAD_URL,
    MAX_WEBP_BYTES,
    MD_TWIN,
    OUT_DIR,
    PIN_SPECS,
    PNG_SIZE,
    PRICE_STR,
    PRICE_USD,
    SAMPLE_FILENAME,
    SLUG,
    WEBP_SIZE,
    build_sample_csv_text,
    compute_playbook_roi,
    CONFIG,
    _cover_html,
    CSV_TEXT,
    PROCESS_CODE,
    SAMPLE_CODE,
    build_product_html,
    build_guide_html,
    build_markdown_twin,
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
from scripts.syndicate_threads_user_posts_pinterest import (
    build_zernio_pin_payload,
    load_catalog,
    next_open_schedule_iso,
    select_board,
    validate_article_rich_pin_html,
    validate_product_rich_pin_html,
)


def test_verify_artifacts_passes():
    assert verify_artifacts(OUT_DIR) == []


def test_owned_pages_match_the_reviewed_v2_release():
    product = build_product_html()
    guide = build_guide_html()
    assert product == (OUT_DIR / "index.html").read_text()
    assert guide == (OUT_DIR / "guide/index.html").read_text()
    assert build_markdown_twin() == MD_TWIN.read_text()
    assert SAMPLE_CODE in product and PROCESS_CODE in product
    report = product.split('<pre id="code-output">')[1].split('</pre>')[0]
    assert json.loads(html.unescape(report)) == CONFIG["sampleExpectedOutput"]
    for page in [product, guide, MD_TWIN.read_text()]:
        assert CONFIG["workflowFilename"] in page
        assert CONFIG["refreshArchive"]["name"] in page
        assert "5,195 bytes" in page and "original" in page
        assert all(field in page for field in CONFIG["datasetColumns"])
    for page in [product, guide, MD_TWIN.read_text(), *(p.read_text() for p in OUT_DIR.glob("*catalog*"))]:
        for old in ("5.91 KB", "60-day", "25.45%", "Flag material changes", "metric_value", "threads-demo-1"):
            assert old not in page


def test_release_covers_use_redacted_examples_and_verified_terms():
    hero, preview = _cover_html(False), _cover_html(True)
    for result in CONFIG["sampleExpectedOutput"]:
        assert result["post_id"] in hero
    for markup in (hero, preview):
        assert f"${PRICE_USD} once" in markup
        for stale in ("60-day", "PST-8921", "@alice_demo", "@bob_demo", "Flag material changes", "metric_value"):
            assert stale not in markup
    assert CONFIG["sampleNodeName"] in preview
    assert "2 results" in preview


def test_roi_starts_with_no_assumed_savings():
    defaults = compute_playbook_roi()
    assert defaults["net_monthly_savings_usd"] == 0
    assert defaults["year1_net_after_pack_usd"] == -PRICE_USD
    roi = compute_playbook_roi(monthly_records=600, minutes_saved=1, monthly_cost=50)
    assert roi["hours_saved_per_month"] == 10.0
    assert roi["net_monthly_savings_usd"] == 600.0
    assert roi["payback_days"] == 2.95
    assert roi["year1_net_after_pack_usd"] == 7141.0


def test_product_and_article_rich_pin_metadata_and_jsonld_valid():
    product_html = (OUT_DIR / "index.html").read_text(encoding="utf-8")
    article_html = (OUT_DIR / "guide" / "index.html").read_text(encoding="utf-8")

    assert validate_product_rich_pin_html(product_html) == []
    assert validate_article_rich_pin_html(article_html) == []

    for html_text in (product_html, article_html):
        assert GTM_ID in html_text
        assert GUMROAD_URL in html_text
        assert "data-gumroad-checkout" in html_text
        assert f'data-pack-price="{PRICE_USD}"' in html_text
        assert "benthepythondev00.github.io" not in html_text
        assert "AggregateRating" not in html_text
        assert '"@type": "Review"' not in html_text
        assert "\u2014" not in html_text
        assert "\u2013" not in html_text
        assert "https://www.pinterest.com/pin/create/button/" in html_text

    assert 'src="../packs.js"' in product_html
    assert 'src="../../packs.js"' in article_html
    assert "/api/public/capture/widget.js" in product_html


def test_sample_csv_mirror_matches_exact_schema():
    mirrored = OUT_DIR / SAMPLE_FILENAME
    assert mirrored.is_file()
    assert mirrored.read_text(encoding="utf-8") == build_sample_csv_text()
    with mirrored.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 12
    assert rows == list(csv.DictReader(CSV_TEXT.splitlines()))[:12]
    assert list(rows[0]) == CONFIG["datasetColumns"]
    assert rows[0]["post_id"] == "POST-101"
    assert rows[1] == rows[2]


def test_three_pins_are_2x3_crisp_fast_webp_and_visually_distinct():
    hashes: list[tuple[str, str]] = []
    for spec in PIN_SPECS:
        png = OUT_DIR / f"{spec['stem']}.png"
        webp = OUT_DIR / f"{spec['stem']}.webp"
        assert png.is_file()
        assert webp.is_file()
        assert webp.stat().st_size <= MAX_WEBP_BYTES, f"{webp.name} too large: {webp.stat().st_size}"
        with Image.open(png) as im:
            assert im.size == PNG_SIZE
            assert round(im.size[0] / im.size[1], 4) == round(2 / 3, 4)
        with Image.open(webp) as im:
            assert im.size == WEBP_SIZE
        dh = dhash(png)
        for existing_name, existing_dh in EXISTING_COVER_DHASHES.items():
            assert hamming(dh, existing_dh) >= DHASH_MIN_DISTANCE, f"{png.name} vs {existing_name}"
        for prev_name, prev_dh in hashes:
            assert hamming(dh, prev_dh) >= DHASH_MIN_DISTANCE, f"{png.name} vs {prev_name}"
        hashes.append((png.name, dh))


def test_catalog_feeds_csv_xml_json_and_markdown_twin():
    with (OUT_DIR / "pinterest-catalog.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 3
    for row in rows:
        assert row["price"] == f"{PRICE_STR} USD"
        assert row["availability"] == "in stock"
        assert row["condition"] == "new"
        assert row["brand"] == BRAND
        assert row["link"].startswith(CANONICAL)
        assert row["image_link"].startswith(CANONICAL)

    xml_root = ET.fromstring((OUT_DIR / "catalog.xml").read_text(encoding="utf-8"))
    items = xml_root.findall("./channel/item")
    assert len(items) == 3

    manifest = load_catalog()
    assert manifest["slug"] == SLUG
    assert manifest["priceUsd"] == PRICE_USD
    assert manifest["gumroadUrl"] == GUMROAD_URL
    assert len(manifest["pins"]) == 3

    md = MD_TWIN.read_text(encoding="utf-8")
    assert CANONICAL in md
    assert GUIDE_CANONICAL in md
    assert GUMROAD_URL in md
    assert "benthepythondev00.github.io" not in md


def test_deploy_and_discovery_registration():
    assert SLUG in PACK_SLUGS
    assert SLUG in MD_TWIN_SLUGS
    assert CANONICAL in LLMS_BLOCK
    urls = expected_live_urls()
    assert CANONICAL in urls
    assert f"https://listingrail.com/packs/{SLUG}.md" in urls

    sitemap = (OUT_DIR.parent / "sitemap-packs.xml").read_text(encoding="utf-8")
    assert f"<loc>{CANONICAL}</loc>" in sitemap
    assert f"<loc>{GUIDE_CANONICAL}</loc>" in sitemap

    llms = (OUT_DIR.parent / "llms.txt").read_text(encoding="utf-8")
    assert CANONICAL in llms


def test_zernio_quota_scheduling_and_board_selection():
    now = datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc)
    counts = {"2026-12-18": 3, "2026-12-19": 1}
    assert next_open_schedule_iso(counts, now=now) == "2026-12-19T01:00:00Z"

    board = select_board([{"id": "1", "name": "Profile"}, {"id": "2", "name": "Social Ops Automation"}])
    assert board is not None and board["id"] == "2"

    board_fallback = select_board([{"id": "10", "name": "Mandala"}, {"id": "11", "name": "Profile"}])
    assert board_fallback is not None and board_fallback["id"] == "11"

    pin = load_catalog()["pins"][0]
    p_now = build_zernio_pin_payload(pin, "acc1", "b1", remaining_today=2, counts_by_day={}, now=now)
    assert p_now["publishNow"] is True
    assert "scheduledFor" not in p_now

    p_sched = build_zernio_pin_payload(pin, "acc1", "b1", remaining_today=0, counts_by_day=counts, now=now)
    assert p_sched["publishNow"] is False
    assert p_sched["scheduledFor"] == "2026-12-19T01:00:00Z"
    assert p_sched["timezone"] == "UTC"
