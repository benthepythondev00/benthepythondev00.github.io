"""Tests for the Listingrail /packs/ owned-domain AEO buyer-guide hub."""
from __future__ import annotations

import csv
import html
import json
import re
import xml.etree.ElementTree as ET
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import unquote

try:
    import pytest
except ModuleNotFoundError:  # pragma: no cover - stdlib unittest discovery without pytest
    import unittest

    raise unittest.SkipTest("pytest is not installed; skipping pytest-only test_packs_hub")

from scripts.build_packs_hub import EXTRA_GUIDES, GTM_ID, OUT_DIR, PACKS, SITE_ORIGIN, build, stage_listingrail
from scripts.deploy_packs_to_listingrail import (
    LLMS_SECTION_START,
    expected_live_urls,
    merge_llms_txt,
    merge_sitemap_index,
)
from scripts.pack_examples import GUIDES, OFFERS, PROFILES, RELEASED, VERIFIED, domain_summary
from scripts.pack_cases import HISTORY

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
    assert len(files) == 6 + 2 * len(PACKS) + len(GUIDES)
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


CANDIDATES = frozenset(g.slug for g in GUIDES)


@pytest.fixture
def review(tmp_path):
    return stage_listingrail(tmp_path, CANDIDATES)


def test_worksheet_guides_have_one_route_per_checkout_and_matching_prices(review):
    # Matched to the public listings, independent of the worksheet and ZIP metadata.
    prices = {
        "iaftw": 89, "pclgsc": 119, "tmwpgw": 119, "qulzg": 99, "vsdwj": 99,
        "pmtpup": 69, "boyksz": 79, "wacqv": 59, "gkjhpr": 59, "zsrqge": 79,
        "cphqkz": 69, "umnkgs": 129, "pnjpnt": 79, "pnyxfw": 99, "kltowm": 59,
        "zookrm": 59, "fcdxen": 59, "hngpcu": 59, "uandnc": 59, "plwkgl": 59,
        "yvjml": 59, "ntqopa": 99,
    }
    assert prices.keys() == OFFERS.keys()
    assert sorted(code for g in GUIDES for code in g.uses) == sorted(prices)
    old_urls = {p.gumroad_url for p in PACKS} | {g["checkout_url"] for g in EXTRA_GUIDES}
    hub = (review / "index.html").read_text()
    for g in GUIDES:
        page = (review / g.slug / "index.html").read_text()
        md = (review / f"{g.slug}.md").read_text()
        for code in g.uses:
            offer = OFFERS[code]
            url = f"https://benthepythondev.gumroad.com/l/{code}"
            assert url not in old_urls
            link = f'href="{url}" data-gumroad-checkout data-pack-slug="{offer.slug}" data-pack-price="{prices[code]}"'
            assert page.count(link) == hub.count(link) == 1
            assert offer.preview in html.unescape(page) and offer.preview in md
            assert f"{url}?utm_source=llms_txt" in md
            assert offer.csv_name in page and offer.csv_name in md
            assert offer.slug in offer.excerpt[0]
            assert all(len(row) == 5 for row in csv.reader(offer.preview.splitlines()))


def test_worksheet_downloads_and_discovery_are_complete(review):
    slugs = [p.slug for p in PACKS] + [g["slug"] for g in EXTRA_GUIDES] + [g.slug for g in GUIDES]
    assert len(set(slugs)) == len(slugs)
    assert len({g.exercise for g in GUIDES}) == len(GUIDES)
    deploy = expected_live_urls(CANDIDATES)
    indexes = [(review / f).read_text() for f in ("index.html", "index.md", "llms.txt")]
    indexes.append(merge_llms_txt("# Listingrail", CANDIDATES))
    for g in GUIDES:
        canonical = f"{SITE_ORIGIN}/packs/{g.slug}/"
        md_url = canonical.rstrip("/") + ".md"
        page = (review / g.slug / "index.html").read_text()
        md = (review / f"{g.slug}.md").read_text()
        assert {canonical, md_url, canonical + "worksheet.csv"} <= set(deploy)
        assert all(canonical in index for index in indexes)
        assert f'rel="canonical" href="{canonical}"' in page
        assert 'name="robots" content="index,follow"' in page
        assert GTM_ID in page and md_url in page
        assert "benthepythondev00.github.io" not in page + md
        assert {item["@type"] for item in _extract_jsonld(page)[0]["@graph"]} == {
            "BreadcrumbList", "FAQPage", "Article",
        }
        assert 'href="worksheet.csv" download=' in page
        sample = (review / g.slug / "worksheet.csv").read_text()
        assert sample.strip() == g.exercise and g.exercise in md
        assert g.formula in html.unescape(page) and g.formula in md
        header, *rows = csv.reader(sample.splitlines())
        assert header[-1].startswith("expected_")
        assert len(rows) >= 3 and all(len(r) == len(header) for r in rows)
        assert all(not cell.startswith(("=", "+", "@")) for row in rows for cell in row)


def test_deadline_takes_priority_and_summary_counts_computed_outcomes(review):
    g = next(g for g in GUIDES if g.slug == "domain-and-site-inventory")
    rows = list(csv.DictReader(g.exercise.splitlines()))
    due = [r["domain"] for r in rows if int(r["days_remaining"]) <= 14]
    assert due == ["catalog.example", "shop.example"]
    assert g.result == f"{len(due)} renewal checks, 1 inventory review and 1 name comparison."
    for path in (OUT_DIR / g.slug / "index.html", review / g.slug / "index.html",
                 review / f"{g.slug}.md", review / "index.md", review / "llms.txt"):
        assert g.result in path.read_text()
    changed = g.exercise.replace("0,3,2,Renewal", "15,3,2,Inventory")
    assert domain_summary(changed) == "1 renewal check, 2 inventory reviews and 1 name comparison."
    assert domain_summary(g.exercise.replace(",7,5,5", ",14,5,5")) == g.result
    with pytest.raises(ValueError, match="shop.example"):
        domain_summary(g.exercise.replace("0,3,2,Renewal", "0,3,2,Inventory"))


def test_mirror_noindex_has_no_missing_canonical_discovery_or_raw_sidecars():
    hub = (OUT_DIR / "index.html").read_text()
    discovery = hub + "".join((OUT_DIR / f).read_text() for f in ("index.md", "llms.txt", "sitemap-packs.xml"))
    assert "Try worksheet" not in hub
    for g in GUIDES:
        path = OUT_DIR / g.slug
        page = (path / "index.html").read_text()
        assert 'name="robots" content="noindex,follow"' in page
        assert 'rel="canonical"' not in page
        assert f"/packs/{g.slug}" not in discovery + page
        assert not (path / "worksheet.csv").exists()
        assert not (OUT_DIR / f"{g.slug}.md").exists()
        data = re.search('href="data:text/csv;charset=utf-8,([^"]+)" download=', page)[1]
        assert unquote(data) == g.exercise + "\n"
        for code in g.uses:
            link = f'href="{OFFERS[code].url}" data-gumroad-checkout'
            assert page.count(link) == hub.count(link) == 1


@pytest.mark.parametrize("selected", [RELEASED, frozenset({"domain-and-site-inventory"}), CANDIDATES])
def test_staging_excludes_every_unselected_route_and_sidecar(tmp_path, selected):
    stage = stage_listingrail(tmp_path, selected)
    locs = [e.text for e in ET.parse(stage / "sitemap-packs.xml").findall(".//{*}loc")]
    assert len(set(locs)) == len(locs) == 23 + len(selected)
    discovery = [(stage / f).read_text() for f in ("index.html", "index.md", "llms.txt")]
    discovery.append(merge_llms_txt(merge_llms_txt("# Listingrail", CANDIDATES), selected))
    urls = expected_live_urls(selected)
    for slug in CANDIDATES:
        base = f"{SITE_ORIGIN}/packs/{slug}"
        active = slug in selected
        assert (stage / slug).exists() == (stage / f"{slug}.md").exists() == active
        assert (base + "/" in locs) == active
        for doc in discovery:
            assert (base + "/" in doc) == active
            if not active:
                assert base + ".md" not in doc
        for suffix in ("/", ".md", "/worksheet.csv"):
            assert (base + suffix in urls) == active
    for p in PACKS:
        assert (stage / p.slug / "index.html").read_bytes() == (OUT_DIR / p.slug / "index.html").read_bytes()
    with pytest.raises(FileExistsError):
        stage_listingrail(tmp_path, frozenset())


def test_no_release_or_in_tree_review():
    assert not RELEASED
    assert len(expected_live_urls()) == 44
    with pytest.raises(ValueError, match="outside"):
        stage_listingrail(OUT_DIR, CANDIDATES)
    with pytest.raises(ValueError, match="Unknown"):
        stage_listingrail(OUT_DIR.parent.parent, frozenset({"typo"}))


def test_article_contains_worked_example_and_verified_offer_evidence(review):
    assert PROFILES.keys() == OFFERS.keys()
    for g in GUIDES:
        page = (review / g.slug / "index.html").read_text()
        md = (review / f"{g.slug}.md").read_text()
        assert page.count("<article") == page.count("</article>") == 1
        article = html.unescape(page.split("<article>")[1].split("</article>")[0])
        for item in (g.title, g.formula, g.explanation, g.question, g.answer, "fictional", "synthetic CSV"):
            assert item in article and item in md
        contents = md.split("## Pack contents", 1)[1]
        snapshots = [json.loads(obj) for obj in re.findall(r"```json\n(.*?)\n```", contents, re.S)]
        assert len(snapshots) == len(g.uses)
        for code, sample in zip(g.uses, snapshots):
            offer, profile = OFFERS[code], PROFILES[code]
            assert sample == profile["listing"]
            assert sample["name"] == offer.name
            assert sample["offers"] == {"url": offer.url, "price": offer.price, "priceCurrency": "USD",
                                        "availability": "https://schema.org/InStock"}
            assert json.dumps(sample, indent=2, ensure_ascii=False) in article
            assert profile["checked_on"] == VERIFIED
            assert set(profile["fields"]) == set(offer.preview.splitlines()[0].split(","))
            assert len(profile["file_bytes"]) == 5
            assert profile["fields"]["captured_at"]["distinct"] == offer.rows
            ids = profile["fields"]["id"]["distinct"]
            assert (ids < offer.rows) == offer.manual
            check = f"losing {offer.rows - ids} observations" if offer.manual else f"All {ids} IDs are distinct"
            assert check in article and check in md


def test_worksheet_descriptions_and_case_boundaries(review):
    cases = {"social-profile-and-post-metrics", "stock-sentiment-intelligence-ops-pack"}
    assert len({g.description for g in GUIDES}) == 12
    for g in GUIDES:
        assert 15 <= len(g.description) <= 90
        for root in (OUT_DIR, review):
            page = (root / g.slug / "index.html").read_text()
            assert f'name="description" content="{html.escape(g.description)}"' in page
            assert f'property="og:description" content="{html.escape(g.description)}"' in page
            assert _extract_jsonld(page)[0]["@graph"][1]["description"] == g.description
            assert ('id="history"' in page) == (g.slug in cases)
        md = (review / f"{g.slug}.md").read_text()
        assert md.count("```json\n") == len(g.uses) + (g.slug in cases)


def historical_rows(review, slug, links):
    md = (review / f"{slug}.md").read_text().split("## Practice with fictional records")[0]
    sample = json.loads(re.search(r"```json\n(.*?)\n```", md, re.S)[1])
    assert "2026-12-16" in md
    for root in (OUT_DIR, review):
        page = (root / slug / "index.html").read_text()
        case = page.split('id="history"', 1)[1].split("</section>", 1)[0]
        assert "Download practice CSV" in page and 'href="#practice"' in page
        assert 'id="practice"' in page and "Practice with fictional records" in page
        assert "2026-12-16" in case and "gumroad" not in case
        assert all(link in case and link in md for link in links)
        assert json.loads(html.unescape(re.search(r"<pre[^>]*>(.*?)</pre>", case, re.S)[1])) == sample
        rows = [re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', row)
                for row in re.findall(r"<tr>(.*?)</tr>", case.split("<tbody>")[1])]
        assert [line for line in md.splitlines() if line.startswith("| ")][2:] == [
            "| " + " | ".join(row) + " |" for row in rows
        ]
    return sample, rows


def two_places(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def test_monthly_facebook_rates_and_unidentified_post_sample(review):
    sample, rows = historical_rows(review, "social-profile-and-post-metrics", [
        "https://doi.org/10.24432/C5QK55", "https://creativecommons.org/licenses/by/4.0/",
    ])
    assert sample == {"year": 2014, "posts": [
        dict(month=12, paid=0, likes=79, comments=4, shares=17, interactions=100, reach=2752, impressions=5091),
        dict(month=12, paid=0, likes=130, comments=5, shares=29, interactions=164, reach=10460, impressions=19057),
    ]}
    assert len(rows) == 12
    counts = []
    for month, (date, reach_rate, impression_rate, mean, *cells) in enumerate(rows, 1):
        assert date == f"2014-{month:02}"
        posts, actions, reach, impressions, likes, comments, shares = [int(c.replace(",", "")) for c in cells]
        assert actions == likes + comments + shares
        assert impressions >= reach > 0
        assert Decimal(reach_rate) == two_places(Decimal(100 * actions) / reach)
        assert Decimal(impression_rate) == two_places(Decimal(100 * actions) / impressions)
        assert float(mean) == HISTORY["facebook"]["months"][str(month)]["mean_per_100_reach"]
        counts.append((posts, actions, reach, impressions))
    assert list(map(sum, zip(*counts))) == [353, 66770, 4110552, 9562566]
    assert len({v for row in counts for v in row}) == 46


def test_weekly_equity_scores_and_coverage(review):
    sample, rows = historical_rows(review, "stock-sentiment-intelligence-ops-pack", [
        "https://www.gdeltproject.org/", "https://www.gdeltproject.org/about.html#termsofuse",
        "https://huggingface.co/cheruvo", "9116a2d4fb0808ab9586583337b6d563a5375aa6",
    ])
    assert set(sample) == {"ticker", "prior_utc", "latest_utc", "prior", "latest",
                           "mention_growth_pct", "index_change_points"}
    assert sample["ticker"] == "NVDA" and sample["index_change_points"] == -6.14
    assert sample["prior_utc"] == "2026-09-01 through 2026-09-07"
    assert sample["latest_utc"] == "2026-09-08 through 2026-09-14"
    assert len(rows) == len({row[0] for row in rows}) == 19
    counts, totals = set(), [0, 0]
    growing = falling = gaps = 0
    for ticker, *pairs, growth, change in rows:
        weeks = list(zip(*(pair.split(" → ") for pair in pairs)))
        assert len(weeks) == 2
        indices = []
        for i, (n, labels, days, score, index) in enumerate(weeks):
            counts.update((int(n), int(labels)))
            totals[i] += int(n)
            assert int(n) >= 30 and 0 < int(labels) <= int(n) and 1 <= int(days) <= 7
            indices.append(100 * Decimal(score) / int(n))
            assert two_places(indices[i]) == Decimal(index)
            if ticker == "NVDA":
                assert sample[("prior", "latest")[i]] == dict(mentions=int(n), sources=int(labels),
                    days_with_matches=int(days), score_sum=float(score), index=float(index))
        gaps += any(int(w[2]) < 7 for w in weeks)
        prior, latest = (int(w[0]) for w in weeks)
        assert Decimal(growth.rstrip("%")) == two_places(Decimal(100 * (latest - prior)) / prior)
        assert Decimal(change) == two_places(indices[1] - indices[0])
        growing += latest > prior
        falling += latest > prior and indices[1] < indices[0]
    assert (totals, growing, falling, gaps, len(counts)) == ([1620, 2521], 14, 7, 4, 54)


def test_stale_listing_stops_generation(monkeypatch, tmp_path):
    code = "yvjml"
    monkeypatch.setitem(PROFILES[code]["listing"]["offers"], "price", 1)
    with pytest.raises(ValueError, match="Stale listing"):
        stage_listingrail(tmp_path, frozenset({"domain-and-site-inventory"}))


def test_measurements_keep_rows_and_workflow_private(tmp_path):
    import zipfile
    from scripts.inspect_pack_samples import inspect_archive

    sample = tmp_path / "example.zip"
    offer = {"slug": "example", "rows": 4, "manual": False,
             "excerpt": [f"{i},test,1,USD,date-{i}" for i in range(3)]}
    header = "id,entity_name,metric_value,currency,captured_at"
    nodes = [{"name": name} for name in ("Schedule Trigger", "Fetch Data", "Upsert Sheet")]
    with zipfile.ZipFile(sample, "w") as archive:
        archive.writestr("example_sample_4.csv", "\n".join([header, *offer["excerpt"], "1,private,3,USD,date-3"]))
        archive.writestr("example_workflow.json", json.dumps({"active": False, "nodes": nodes}))
        for name in ("example_calculator.csv", "NOTION_TEMPLATE.md", "PLAYBOOK.md"):
            archive.writestr(name, "private")
    profile = inspect_archive(sample, offer)
    assert profile["fields"]["id"] == {"distinct": 3, "min_chars": 1, "max_chars": 1}
    assert profile["file_bytes"]["PLAYBOOK.md"] == len("private")
    assert "private" not in json.dumps(profile) and "Fetch Data" not in json.dumps(profile)
    with pytest.raises(ValueError, match="excerpt"):
        inspect_archive(sample, {**offer, "excerpt": []})


def test_publisher_dry_run_uses_only_release_set(monkeypatch):
    from scripts import deploy_packs_to_listingrail as deploy

    commands = []
    monkeypatch.setattr(deploy.sys, "argv", ["deploy", "--dry-run"])
    monkeypatch.setattr(deploy.subprocess, "check_output",
                        lambda args, **kw: "<sitemapindex></sitemapindex>" if args[-1].endswith(".xml") else "# Site")

    def inspect_sync(args, **kw):
        commands.append(args)
        stage = Path(args[-2])
        assert stage.resolve() != OUT_DIR.resolve()
        assert {file.parent.name for file in stage.glob("*/worksheet.csv")} == RELEASED
        assert not any((stage / slug).exists() for slug in CANDIDATES - RELEASED)

    monkeypatch.setattr(deploy.subprocess, "run", inspect_sync)
    deploy.main()
    assert len(commands) == 1 and commands[0][:2] == ["rsync", "-nric"]
    assert commands[0][-1] == "contabo-jump:/opt/listingrail/app/site/packs/"
