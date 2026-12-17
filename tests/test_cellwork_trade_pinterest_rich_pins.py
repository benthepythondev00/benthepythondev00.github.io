"""Tests for the Cellwork Small Business & Trade Bookkeeping Suite Pinterest Rich Pins,
2:3 visual search catalog mockups, ungated Excel starter mirror, CSV/XML/JSON feeds,
and quota-safe Zernio syndication script.
"""
from __future__ import annotations

import csv
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone

from PIL import Image

from scripts.build_cellwork_trade_pinterest_assets import (
    BRAND,
    CANONICAL,
    DHASH_MIN_DISTANCE,
    EXISTING_COVER_DHASHES,
    GTM_ID,
    GUIDE_CANONICAL,
    GUMROAD_BUNDLE_URL,
    GUMROAD_URL,
    MAX_WEBP_BYTES,
    MD_TWIN,
    OUT_DIR,
    PIN_SPECS,
    PNG_SIZE,
    PRICE_STR,
    PRICE_USD,
    SLUG,
    STARTER_FILENAME,
    WEBP_SIZE,
    compute_worked_ledger,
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
from scripts.syndicate_cellwork_trade_pinterest import (
    build_zernio_pin_payload,
    load_catalog,
    next_open_schedule_iso,
    select_board,
    validate_article_rich_pin_html,
    validate_product_rich_pin_html,
)


def test_verify_artifacts_passes():
    assert verify_artifacts(OUT_DIR) == []


def test_worked_ledger_math_matches_published_figures():
    ledger = compute_worked_ledger()
    assert ledger["tot_quote"] == 29250
    assert ledger["tot_mat"] == 8880
    assert ledger["tot_labor"] == 8580
    assert ledger["tot_oh"] == 2095
    assert ledger["tot_cost"] == 19555
    assert ledger["tot_profit"] == 9695
    assert ledger["total_margin"] == 33.1
    assert ledger["vat_reserve"] == 5558
    first = ledger["rows"][0]
    assert first["id"] == "#1042"
    assert first["total_cost"] == 3259
    assert first["profit"] == 1541
    assert first["margin"] == 32.1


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
        assert '"@type":"Review"' not in html_text
        assert "\u2014" not in html_text
        assert "\u2013" not in html_text
        assert "https://www.pinterest.com/pin/create/button/" in html_text

    assert GUMROAD_BUNDLE_URL in product_html
    assert 'src="../packs.js"' in product_html
    assert 'src="../../packs.js"' in article_html


def test_free_starter_workbook_is_valid_xlsx_archive():
    xlsx_path = OUT_DIR / STARTER_FILENAME
    assert xlsx_path.is_file()
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        names = set(zf.namelist())
        assert "xl/workbook.xml" in names
        assert "xl/worksheets/sheet1.xml" in names
        assert "xl/worksheets/sheet2.xml" in names
        assert "xl/worksheets/sheet3.xml" in names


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
            assert round(im.size[0] / im.size[1], 4) == round(2 / 3, 4)
        h = dhash(png)
        hashes.append((spec["stem"], h))
        for sib_name, sib_hash in EXISTING_COVER_DHASHES.items():
            assert hamming(h, sib_hash) >= DHASH_MIN_DISTANCE, f"{spec['stem']} too close to {sib_name}"

    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            assert hamming(hashes[i][1], hashes[j][1]) >= DHASH_MIN_DISTANCE


def test_pinterest_catalog_csv_xml_and_json_valid():
    csv_path = OUT_DIR / "pinterest-catalog.csv"
    with csv_path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 3
    for row in rows:
        assert row["price"] == f"{PRICE_STR} USD"
        assert row["availability"] == "in stock"
        assert row["condition"] == "new"
        assert row["brand"] == BRAND
        assert row["link"].startswith(CANONICAL)
        assert row["image_link"].startswith(CANONICAL)
        assert row["image_link"].endswith(".png")
        assert "benthepythondev00.github.io" not in row["link"]

    xml_root = ET.parse(OUT_DIR / "catalog.xml").getroot()
    items = xml_root.findall("./channel/item")
    assert len(items) == 3

    catalog = load_catalog()
    assert catalog["slug"] == SLUG
    assert catalog["priceUsd"] == PRICE_USD
    assert catalog["gumroadUrl"] == GUMROAD_URL
    assert catalog["canonicalUrl"] == CANONICAL
    assert catalog["guideUrl"] == GUIDE_CANONICAL
    assert len(catalog["pins"]) == 3


def test_hub_sitemap_llms_and_deploy_include_cellwork_rich_pin_suite():
    assert SLUG in PACK_SLUGS
    assert SLUG in MD_TWIN_SLUGS
    assert CANONICAL in LLMS_BLOCK
    assert GUMROAD_URL in LLMS_BLOCK
    assert CANONICAL in expected_live_urls()
    assert f"https://listingrail.com/packs/{SLUG}.md" in expected_live_urls()
    assert MD_TWIN.is_file()
    md_text = MD_TWIN.read_text(encoding="utf-8")
    assert CANONICAL in md_text
    assert GUIDE_CANONICAL in md_text
    assert GUMROAD_URL in md_text
    assert "benthepythondev00.github.io" not in md_text

    sitemap_text = (OUT_DIR.parent / "sitemap-packs.xml").read_text(encoding="utf-8")
    llms_text = (OUT_DIR.parent / "llms.txt").read_text(encoding="utf-8")
    assert CANONICAL in sitemap_text
    assert GUIDE_CANONICAL in sitemap_text
    assert CANONICAL in llms_text
    assert GUMROAD_URL in llms_text


def test_zernio_payload_respects_daily_cap_and_selects_bookkeeping_board():
    pin = load_catalog()["pins"][0]
    now = datetime(2026, 12, 17, 15, 0, tzinfo=timezone.utc)

    pub_now = build_zernio_pin_payload(pin, "acct-1", "board-1", remaining_today=2, now=now)
    assert pub_now["publishNow"] is True
    assert "scheduledFor" not in pub_now
    assert len(pub_now["content"]) <= 450
    assert CANONICAL in pub_now["content"]
    assert pub_now["platforms"][0]["platformSpecificData"]["link"] == pin["link"]
    assert pub_now["mediaItems"][0]["url"] == pin["imageUrl"]

    sched_next = build_zernio_pin_payload(
        pin,
        "acct-1",
        "board-1",
        remaining_today=0,
        counts_by_day={"2026-12-17": 3},
        now=now,
    )
    assert sched_next["publishNow"] is False
    assert sched_next["scheduledFor"] == "2026-12-18T01:00:00Z"
    assert sched_next["timezone"] == "UTC"

    assert next_open_schedule_iso({"2026-12-17": 3, "2026-12-18": 3}, now=now) == "2026-12-19T01:00:00Z"

    boards = [
        {"id": "b1", "name": "Mazes for Kids"},
        {"id": "b2", "name": "Profile"},
        {"id": "b3", "name": "Small Business Bookkeeping Spreadsheets"},
    ]
    assert select_board(boards)["id"] == "b3"
    assert select_board(boards[:2])["id"] == "b2"
