"""Tests for the Real Estate Wholesaler Deal Pipeline Ops Pack Pinterest Rich Pin
landing page, 2:3 visual search catalog mockups, feeds, and Zernio syndication logic.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from scripts.build_wholesaler_pinterest_assets import (
    CANONICAL,
    EXISTING_COVER_DHASHES,
    GTM_ID,
    GUMROAD_URL,
    MD_TWIN,
    OUT_DIR,
    PIN_SPECS,
    SLUG,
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
from scripts.syndicate_wholesaler_pinterest import (
    build_zernio_pin_payload,
    load_catalog,
    select_board,
    validate_rich_pin_html,
)


def test_verify_artifacts_passes():
    assert verify_artifacts(OUT_DIR) == []


def test_rich_pin_html_metadata_and_jsonld_clean():
    html_text = (OUT_DIR / "index.html").read_text(encoding="utf-8")
    assert validate_rich_pin_html(html_text) == []
    assert GTM_ID in html_text
    assert 'src="../packs.js"' in html_text
    assert GUMROAD_URL in html_text
    assert 'data-gumroad-checkout' in html_text
    assert 'data-pack-price="89"' in html_text
    assert "AggregateRating" not in html_text
    assert '"@type": "Review"' not in html_text
    assert "https://www.pinterest.com/pin/create/button/" in html_text


def test_all_three_pins_are_2x3_crisp_and_visually_distinct():
    hashes: list[tuple[str, str]] = []
    for spec in PIN_SPECS:
        png = OUT_DIR / f"{spec['stem']}.png"
        webp = OUT_DIR / f"{spec['stem']}.webp"
        assert png.is_file()
        assert webp.is_file()
        assert webp.stat().st_size < 200_000, f"{webp.name} too large: {webp.stat().st_size}"
        with Image.open(png) as im:
            assert im.size == (1000, 1500)
        with Image.open(webp) as im:
            assert im.size == (1000, 1500)
        h = dhash(png)
        hashes.append((spec["stem"], h))
        for sib_name, sib_hash in EXISTING_COVER_DHASHES.items():
            assert hamming(h, sib_hash) >= 10, f"{spec['stem']} too close to {sib_name}"

    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            assert hamming(hashes[i][1], hashes[j][1]) >= 10


def test_pinterest_catalog_csv_and_json_valid():
    csv_path = OUT_DIR / "pinterest-catalog.csv"
    with csv_path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 3
    for row in rows:
        assert row["price"] == "89.00 USD"
        assert row["availability"] == "in stock"
        assert row["condition"] == "new"
        assert row["brand"] == "Listingrail"
        assert row["link"].startswith(CANONICAL)
        assert row["image_link"].startswith(CANONICAL)
        assert row["image_link"].endswith(".png")

    catalog = load_catalog()
    assert catalog["slug"] == SLUG
    assert catalog["priceUsd"] == 89
    assert catalog["gumroadUrl"] == GUMROAD_URL
    assert len(catalog["pins"]) == 3


def test_hub_sitemap_llms_and_deploy_include_wholesaler_pack():
    assert SLUG in PACK_SLUGS
    assert SLUG in MD_TWIN_SLUGS
    assert CANONICAL in LLMS_BLOCK
    assert GUMROAD_URL in LLMS_BLOCK
    assert CANONICAL in expected_live_urls()
    assert f"https://listingrail.com/packs/{SLUG}.md" in expected_live_urls()
    assert MD_TWIN.is_file()
    md_text = MD_TWIN.read_text(encoding="utf-8")
    assert CANONICAL in md_text
    assert GUMROAD_URL in md_text

    sitemap_text = (OUT_DIR.parent / "sitemap-packs.xml").read_text(encoding="utf-8")
    llms_text = (OUT_DIR.parent / "llms.txt").read_text(encoding="utf-8")
    assert CANONICAL in sitemap_text
    assert CANONICAL in llms_text
    assert GUMROAD_URL in llms_text


def test_zernio_payload_respects_daily_cap_and_never_truncates_url():
    pin = load_catalog()["pins"][0]
    ref = datetime(2026, 12, 15, 23, 0, 0, tzinfo=timezone.utc)

    p_now = build_zernio_pin_payload(pin, "acct1", "board1", remaining_today=2, now=ref)
    assert p_now["publishNow"] is True
    assert "scheduledFor" not in p_now
    assert len(p_now["content"]) <= 450
    assert CANONICAL in p_now["content"]
    assert p_now["platforms"][0]["platformSpecificData"]["link"] == pin["link"]
    assert p_now["mediaItems"][0]["url"] == pin["imageUrl"]

    p_later = build_zernio_pin_payload(pin, "acct1", "board1", remaining_today=0, now=ref)
    assert p_later["publishNow"] is False
    assert p_later["scheduledFor"] == "2026-12-16T01:00:00Z"
    assert p_later["timezone"] == "UTC"


def test_select_board_prefers_topic_else_profile():
    boards = [
        {"id": "1", "name": "Bold & Easy Mandala Coloring"},
        {"id": "2", "name": "Profile"},
    ]
    assert select_board(boards)["id"] == "2"
    boards.append({"id": "3", "name": "Real Estate Ops Templates"})
    assert select_board(boards)["id"] == "3"
