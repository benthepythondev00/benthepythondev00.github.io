"""Tests for Douyin Video & Downloader Ops Pack Pinterest Rich Pins, 2:3 visual
search catalog mockups, ungated 12-row sample CSV mirror, CSV/XML/JSON feeds,
and quota-safe Zernio syndication script.
"""
from __future__ import annotations

import csv
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from PIL import Image

from scripts.build_douyin_video_downloader_pinterest_assets import (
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
    compute_sample_flags,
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
from scripts.syndicate_douyin_video_downloader_pinterest import (
    build_zernio_pin_payload,
    load_catalog,
    next_open_schedule_iso,
    select_board,
    validate_article_rich_pin_html,
    validate_product_rich_pin_html,
)


def test_verify_artifacts_passes():
    assert verify_artifacts(OUT_DIR) == []


def test_sample_flags_and_roi_math_match_exact_zip():
    flags = compute_sample_flags(10.0)
    assert len(flags) == 8
    assert {f["change_percent"] for f in flags} == {10.0, -25.45}
    flags_20 = compute_sample_flags(20.0)
    assert len(flags_20) == 4
    assert {f["change_percent"] for f in flags_20} == {-25.45}

    roi = compute_playbook_roi()
    assert roi["hours_saved_per_month"] == 10.0
    assert roi["net_monthly_savings_usd"] == 600.0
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


def test_sample_csv_mirror_matches_exact_schema():
    mirrored = OUT_DIR / SAMPLE_FILENAME
    assert mirrored.is_file()
    assert mirrored.read_text(encoding="utf-8") == build_sample_csv_text()
    with mirrored.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 12
    assert rows[0]["id"] == "douyin-video-downloader-ops-pack-0001"
    assert rows[0]["metric_value"] == "100.00"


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
    now = datetime(2026, 12, 17, 15, 0, tzinfo=timezone.utc)
    counts = {"2026-12-17": 4, "2026-12-18": 1}
    assert next_open_schedule_iso(counts, now=now) == "2026-12-18T01:00:00Z"

    board = select_board([{"id": "1", "name": "Profile"}, {"id": "2", "name": "Video Ops Automation"}])
    assert board is not None and board["id"] == "2"

    board_fallback = select_board([{"id": "10", "name": "Mandala"}, {"id": "11", "name": "Profile"}])
    assert board_fallback is not None and board_fallback["id"] == "11"

    pin = load_catalog()["pins"][0]
    p_now = build_zernio_pin_payload(pin, "acc1", "b1", remaining_today=2, counts_by_day={}, now=now)
    assert p_now["publishNow"] is True
    assert "scheduledFor" not in p_now

    p_sched = build_zernio_pin_payload(pin, "acc1", "b1", remaining_today=0, counts_by_day=counts, now=now)
    assert p_sched["publishNow"] is False
    assert p_sched["scheduledFor"] == "2026-12-18T01:00:00Z"
    assert p_sched["timezone"] == "UTC"


def test_v2_pages_match_reviewed_sample_and_preserve_v1():
    from scripts import build_douyin_video_downloader_pinterest_assets as build

    product = (OUT_DIR / "index.html").read_text(encoding="utf-8")
    guide = (OUT_DIR / "guide/index.html").read_text(encoding="utf-8")
    assert product == build.build_product_html()
    assert guide == build.build_guide_html()
    assert MD_TWIN.read_text(encoding="utf-8") == build.build_markdown_twin()
    assert "One ZIP means V1 only" in product
    assert "Original V1 tracker" in guide
    assert build.PACK["workflowFilename"] in guide
    assert f"{build.V2['bytes']:,}-byte V2 ZIP" in product
    assert 'id="sim-preset"' in product
    assert 'id="roi-c2"' in product
    assert "No downloader or live data" in product and "No downloader or live data" in guide
    sample = (OUT_DIR / build.CLIP_SAMPLE).read_text(encoding="utf-8")
    assert sample == build.clip_sample_csv()
    source = build.ROOT / "products" / SLUG / "v2" / f"{SLUG}_sample_400.csv"
    assert sample.splitlines() == source.read_text(encoding="utf-8").splitlines()[:4]
    for row in build.PACK["sampleExpectedOutput"]:
        assert f'data-result="{row["checklist_status"]}"' in product
        assert row["clip_id"] in product and row["clip_id"] in guide


def test_v2_seller_artwork_matches_cover_claim_policy():
    import shutil
    from scripts import audit_douyin_video_downloader_ops_pack as audit
    from scripts import build_douyin_video_downloader_pinterest_assets as build

    manifest = json.loads((build.ROOT / "data/gumroad-covers" / f"{SLUG}.json").read_text())
    assert manifest["productId"] == build.PACK["gumroadProductId"]
    assert manifest["listingUrl"] == GUMROAD_URL
    assets = {asset["role"]: asset for asset in build.PACK["coverAssets"]}
    assert manifest["pairDhashDistance"] == hamming(manifest["hero"]["dhash"], manifest["preview"]["dhash"])
    assert manifest["pairDhashDistance"] >= DHASH_MIN_DISTANCE
    for role, suffix in (("hero", ""), ("preview", "-preview")):
        path = OUT_DIR.parents[1] / "covers" / f"{SLUG}{suffix}.png"
        assert manifest[role]["path"] == assets[role]["path"] == str(path.relative_to(build.ROOT))
        assert manifest[role]["publicUrl"] == assets[role]["url"]
        assert manifest[role]["sha256"] == assets[role]["sha256"] == build.sha256_file(path)
        assert manifest[role]["bytes"] == path.stat().st_size
        assert manifest[role]["dhash"] == dhash(path)
        with Image.open(path) as image:
            assert image.format == "PNG"
            assert image.size == (1600, 900)
            image.verify()
        if shutil.which("tesseract"):
            text = audit.ocr_image(path.read_bytes())
            assert "Douyin" in text and "Excluded" in text
            assert not audit.cover_claim_findings(text)
