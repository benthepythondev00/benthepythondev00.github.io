"""Unit tests for scripts/build_rent_drops.py. Synthetic fixture only; run: python -m unittest discover -s tests"""
import copy
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_rent_drops as B  # noqa: E402

D = "2026-11-26"
METHOD = {"label": "Publicly advertised asking rents and move-in specials. Not signed lease transactions, "
                   "not private rent-roll data, not pricing or legal advice.",
          "net_effective_formula": "f", "concession_value": "v", "already_net": "a", "concession_share_basis": "b",
          "bedroom_floor_n": 20, "per_bed_filter": "p", "rent_cuts": "r"}


def bucket(label, n, head=None, net=None):
    e = {"label": label, "n": n, "published": n >= 20}
    if n >= 20:
        e.update({"headline_median": head, "net_effective_median": net,
                  "headline": {"n": n, "p25": head - 100, "median": head, "p75": head + 200},
                  "rent_per_sqft_median": 2.1, "sqft_median": 700})
    return e


def locked():
    return {"weeks_collected": 1, "weeks_needed": 4, "unlocked": False, "baseline_date": None, "span_days": 0,
            "count": None, "n_matched": None, "share_pct": None, "median_cut_pct": None, "plan_cuts": None,
            "n_plans_matched": None}


def row(i, src="apartments-com", fw=8.0, asking=1500, net=1300, name="Test Place", url=None):
    return {"listing_id": f"id{i}", "source": src, "property_name": name, "city": "Testville", "zip": "78701",
            "beds": 1, "sqft": 700, "asking_rent": asking, "rent_per_sqft": 2.14,
            "concession_verified": "yes" if fw else "no", "concession_type": "free_time" if fw else "",
            "free_weeks": fw if fw else "", "already_net": "no" if fw else "", "net_effective_rent": net, "snapshot_date": D,
            "listing_url": url or f"https://www.apartments.com/test-{i}/abc{i}/"}


def full_metro():
    return {
        "slug": "testville-tx", "label": "Testville, TX", "city": "Testville", "state": "TX", "location": "Testville, TX",
        "snapshot_date": D, "n_apartments_com": 99, "n_zumper": 100, "n_priced": 199, "n_floor_plans": 900,
        "n_plans_removed_per_bed": 4,
        "concessions": {"basis": "apartments-com properties", "n_properties": 99, "n_with_specials_text": 80,
                        "n_verified": 70, "share_pct": 70.7, "kinds": {"free_time": 60, "dollar_off": 10},
                        "median_free_weeks": 8.0, "max_free_weeks": 12.0, "median_effective_discount_pct": 15.38,
                        "n_already_net": 2},
        "bedrooms": {"0": bucket("Studio", 40, 1300, 1150), "1": bucket("1BR", 300, 1500, 1320),
                     "2": bucket("2BR", 200, 1900, 1700), "3": bucket("3BR", 50, 2300, 2100)},
        "rent_per_sqft_median": 2.0,
        "zumper_spread": {"0": None, "1": {"label": "1BR", "n_apartments_com": 40, "n_zumper": 45,
                                           "apartments_com_median": 1500, "zumper_median": 1400, "spread_pct": -6.7},
                          "2": None, "3": None},
        "rent_cuts_30d": locked(),
        "sample_rows": [row(i) for i in range(18)] + [row(100 + i, src="zumper", fw=None, net="") for i in range(7)],
    }


def sparse_metro():
    m = full_metro()
    m.update({"slug": "smallton-oh", "label": "Smallton, OH", "city": "Smallton", "state": "OH",
              "location": "Smallton, OH", "n_apartments_com": 30, "n_zumper": 31, "n_priced": 61})
    m["concessions"] = {"basis": "apartments-com properties", "n_properties": 30, "n_with_specials_text": 3,
                        "n_verified": 0, "share_pct": 0.0, "kinds": {}, "median_free_weeks": None,
                        "max_free_weeks": None, "median_effective_discount_pct": None, "n_already_net": 0}
    m["bedrooms"] = {"0": bucket("Studio", 3), "1": bucket("1BR", 25, 1100, 1100), "2": bucket("2BR", 12),
                     "3": bucket("3BR", 0)}
    m["zumper_spread"] = {b: None for b in "0123"}
    return m


def snap(*metros):
    return {"snapshot_date": D, "method": METHOD, "metros": list(metros) or [full_metro(), sparse_metro()]}


def visible_text(page):
    page = re.sub(r"<script.*?</script>|<style.*?</style>|<head>.*?</head>", " ", page, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))


def jsonld(page):
    return [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]


class Validation(unittest.TestCase):
    def test_mismatched_metro_date_aborts(self):
        s = snap()
        s["metros"][1]["snapshot_date"] = "2026-11-19"
        with self.assertRaisesRegex(B.SnapshotError, "snapshot_date"):
            B.validate(s)

    def test_mismatched_sample_row_date_aborts(self):
        s = snap()
        s["metros"][0]["sample_rows"][3]["snapshot_date"] = "2026-11-19"
        with self.assertRaisesRegex(B.SnapshotError, "sample row dated"):
            B.validate(s)

    def test_unexpected_sample_field_aborts(self):
        s = snap()
        s["metros"][0]["sample_rows"][0]["agent_phone"] = "x"
        with self.assertRaisesRegex(B.SnapshotError, "unexpected fields"):
            B.validate(s)

    def test_locked_cuts_with_count_aborts(self):
        s = snap()
        s["metros"][0]["rent_cuts_30d"]["count"] = 5
        with self.assertRaisesRegex(B.SnapshotError, "locked"):
            B.validate(s)

    def test_published_bucket_below_20_aborts(self):
        s = snap()
        s["metros"][0]["bedrooms"]["0"].update({"n": 12, "published": True})
        with self.assertRaisesRegex(B.SnapshotError, "n=12"):
            B.validate(s)

    def test_missing_key_aborts(self):
        s = snap()
        del s["metros"][0]["concessions"]
        with self.assertRaisesRegex(B.SnapshotError, "concessions"):
            B.validate(s)


class Rounding(unittest.TestCase):
    def test_half_up_matches_browser_math_round(self):
        self.assertEqual(B.usd(1378.5), "$1,379")
        self.assertEqual(B.usd(1377.5), "$1,378")
        self.assertEqual(B.pct(62.5), "63%")
        self.assertEqual(B.pct(10.25, 1), "10.3%")
        self.assertEqual(B.pct(0.0), "0%")


class Summary(unittest.TestCase):
    def test_summary_word_range_full_and_sparse(self):
        for m in snap()["metros"]:
            n = B.words(B.summary_text(m, D))
            self.assertTrue(130 <= n <= 170, (m["slug"], n))

    def test_hub_summary_range(self):
        n = B.words(B.hub_summary(snap()))
        self.assertTrue(130 <= n <= 170, n)

    def test_summary_in_first_30_percent(self):
        s = snap()
        for m in s["metros"]:
            t = visible_text(B.metro_page(m, s))
            start = t.index(B.esc(B.summary_text(m, D))[:60])
            self.assertLess(start / len(t), 0.30, m["slug"])
        t = visible_text(B.hub_page(s))
        self.assertLess(t.index(B.hub_summary(s)[:60]) / len(t), 0.30)


class RedLines(unittest.TestCase):
    def setUp(self):
        self.s = snap()
        self.full = B.metro_page(self.s["metros"][0], self.s)
        self.sparse = B.metro_page(self.s["metros"][1], self.s)

    def test_held_bucket_shows_count_not_number(self):
        self.assertIn("Not shown: 3 floor plans in the sample, below the 20 needed", self.sparse)
        self.assertIn("Not shown: 12 floor plans", self.sparse)
        beds = re.search(r'<section id="bedrooms".*?</section>', self.sparse, re.S).group(0)
        studio = re.search(r"<tr class=\"held\">\s*<th scope=\"row\">Studio</th>.*?</tr>", beds, re.S).group(0)
        self.assertNotIn("$", studio)

    def test_locked_cuts_publish_no_count_anywhere(self):
        t = visible_text(self.full)
        self.assertIn("1 of 4 weekly snapshots collected", t)
        self.assertIn("December 17, 2026", t)
        self.assertNotRegex(t, r"\d+ of \d+ repeat listings")
        for o in jsonld(self.full):
            self.assertNotIn("repeat listings", json.dumps(o))

    def test_unlocked_cuts_shown(self):
        s = snap()
        s["metros"][0]["rent_cuts_30d"].update({"weeks_collected": 4, "unlocked": True, "baseline_date": "2026-10-29",
                                                "count": 17, "n_matched": 150, "share_pct": 11.3,
                                                "median_cut_pct": 3.2})
        t = visible_text(B.metro_page(s["metros"][0], s))
        self.assertIn("17 of 150 repeat listings", t)
        self.assertIn("median cut of 3.2%", t)

    def test_label_on_every_page(self):
        for page in (self.full, self.sparse, B.hub_page(self.s)):
            self.assertIn(METHOD["label"], page)
            self.assertIn("not signed lease", visible_text(page).lower())

    def test_already_net_row_accepted_and_noted(self):
        s = snap()
        r = s["metros"][0]["sample_rows"][0]
        r["already_net"], r["net_effective_rent"] = "yes", r["asking_rent"]
        B.validate(s)
        page = B.metro_page(s["metros"][0], s)
        self.assertIn("already includes the special", page)

    def test_no_already_net_note_without_such_rows(self):
        self.assertNotIn("already includes the special", self.full)

    def test_portal_text_is_escaped(self):
        s = snap()
        s["metros"][0]["sample_rows"][0]["property_name"] = '<script>alert(1)</script> & "Co"'
        page = B.metro_page(s["metros"][0], s)
        self.assertNotIn("<script>alert", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt; &amp; &quot;Co&quot;", page)

    def test_non_portal_url_not_linked(self):
        s = snap()
        s["metros"][0]["sample_rows"][0]["listing_url"] = "javascript:alert(1)"
        page = B.metro_page(s["metros"][0], s)
        self.assertNotIn("javascript:alert", page)

    def test_contact_text_blocks_build(self):
        s = snap()
        s["metros"][0]["sample_rows"][0]["property_name"] = "Call 512-555-0100"
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(B.SnapshotError, "contact-like"):
            B.build(s, Path(tmp))

    def test_spread_null_buckets_render_note(self):
        self.assertIn("Not compared: fewer than 20 listings", self.sparse)
        self.assertIn("-6.7%", self.full)

    def test_zero_share_metro_renders(self):
        t = visible_text(self.sparse)
        self.assertIn("0%", t)
        self.assertNotIn("None", t)
        self.assertNotIn("nan", t.lower().split())


class Schema(unittest.TestCase):
    def test_faq_jsonld_equals_visible_faq(self):
        s = snap()
        for m in s["metros"]:
            page = B.metro_page(m, s)
            faq = next(o for o in jsonld(page) if o["@type"] == "FAQPage")
            vis = re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", page, re.S)
            vis = [(B.html.unescape(q), B.html.unescape(a)) for q, a in vis]
            ld = [(q["name"], q["acceptedAnswer"]["text"]) for q in faq["mainEntity"]]
            self.assertEqual(vis, ld)

    def test_dataset_jsonld(self):
        s = snap()
        page = B.metro_page(s["metros"][0], s)
        ds = next(o for o in jsonld(page) if o["@type"] == "Dataset")
        self.assertEqual(ds["dateModified"], D)
        self.assertEqual(ds["distribution"][0]["contentUrl"],
                         "https://benthepythondev00.github.io/data/rent-drops/samples/testville-tx.csv")
        self.assertEqual(ds["spatialCoverage"]["name"], "Testville, TX")

    def test_one_snapshot_date_everywhere(self):
        s = snap()
        page = B.metro_page(s["metros"][0], s)
        dates = set(re.findall(r'datetime="(\d{4}-\d{2}-\d{2})"', page)) - {B.unlock_date(D, s["metros"][0]["rent_cuts_30d"])}
        self.assertEqual(dates, {D})
        self.assertNotRegex(visible_text(page), r"November (?!26, 2026)\d+, 2026")

    def test_noindex_by_default(self):
        s = snap()
        self.assertIn('<meta name="robots" content="noindex,follow"', B.metro_page(s["metros"][0], s))

    def test_hub_links_the_real_estate_mcp_server(self):
        self.assertIn('href="https://mcpize.com/mcp/real-estate-listings"', B.hub_page(snap()))

    def test_indexable_when_enabled(self):
        s = snap()
        old = B.INDEX
        try:
            B.INDEX = True
            self.assertIn('<meta name="robots" content="index,follow"', B.metro_page(s["metros"][0], s))
            self.assertIn('<meta name="robots" content="index,follow"', B.hub_page(s))
        finally:
            B.INDEX = old

    def test_article_has_no_nested_header(self):
        s = snap()
        page = B.metro_page(s["metros"][0], s)
        article = re.search(r"<article>.*?</article>", page, re.S).group(0)
        self.assertNotIn("<header", article)
        self.assertIn('id="summary"', article)
        self.assertIn('id="highlights"', article)

    def test_sitemap_xml_lists_hub_and_metros(self):
        s = snap()
        xml = B.sitemap_xml(s)
        self.assertIn("<loc>https://benthepythondev00.github.io/rent-drops/</loc>", xml)
        self.assertIn("<loc>https://benthepythondev00.github.io/rent-drops/testville-tx/</loc>", xml)
        self.assertIn("<loc>https://benthepythondev00.github.io/rent-drops/smallton-oh/</loc>", xml)
        self.assertIn(f"<lastmod>{D}</lastmod>", xml)

    def test_title_length(self):
        s = snap()
        for m in s["metros"]:
            title = re.search(r"<title>(.*?)</title>", B.metro_page(m, s)).group(1)
            self.assertTrue(15 <= len(B.html.unescape(title)) <= 70, title)


class Ctas(unittest.TestCase):
    def test_utm_tagged_ctas(self):
        s = snap()
        page = B.metro_page(s["metros"][0], s)
        self.assertIn("/feeds/?utm_source=rent_drops&amp;utm_medium=cta&amp;utm_campaign=testville-tx#real-estate", page)
        self.assertIn("https://listingrail.com/pricing/?utm_source=rent_drops&amp;utm_medium=cta&amp;utm_campaign=testville-tx", page)
        self.assertIn("https://apify.com/benthepythondev/zumper-rental-scraper?utm_source=rent_drops", page)
        self.assertIn("$199, $499 or $999 a month", page)
        self.assertIn("$10, $49 or $149 a month", page)

    def test_csv_link_and_snippet(self):
        s = snap()
        page = B.metro_page(s["metros"][0], s)
        self.assertIn('href="/data/rent-drops/samples/testville-tx.csv"', page)
        self.assertIn("&quot;location&quot;:&quot;Testville, TX&quot;", page)


class Build(unittest.TestCase):
    def test_build_writes_pages_and_drops_stale(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            stale = out / "gone-xx" / "index.html"
            stale.parent.mkdir(parents=True)
            stale.write_text("old")
            paths = B.build(snap(), out)
            self.assertEqual(len(paths), 3)
            self.assertTrue((out / "testville-tx" / "index.html").is_file())
            self.assertFalse(stale.exists())

    def test_main_errors_without_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(B.main(["--snapshot", str(Path(tmp) / "nope.json"), "--out", tmp]), 1)

    def test_neighbours_prefer_same_state(self):
        a, b = full_metro(), copy.deepcopy(full_metro())
        b.update({"slug": "other-tx", "label": "Other, TX"})
        c = sparse_metro()
        self.assertEqual([x["slug"] for x in B.neighbours(a, [a, c, b])][:1], ["other-tx"])


def zip_row(i, z="28203", fw=8.0, asking=1900, net=1608, name="South End Flats"):
    return {
        "zip": z, "property_name": f"{name} {i}", "beds": 1, "sqft": 740,
        "asking_rent": asking, "concession_text": "8 weeks free" if fw else "",
        "free_weeks": fw if fw else "", "net_effective_rent": net, "rent_per_sqft": 2.57,
        "snapshot_date": "2026-12-06", "concession_verified": "yes" if fw else "no",
        "concession_type": "free_time" if fw else "", "already_net": "no" if fw else "",
        "listing_id": f"z{i}", "listing_url": f"https://www.apartments.com/z-{i}/abc{i}/",
    }


def zip_submarket(slug="28203-south-end", name="South End / Dilworth", zips=("28203",), is_cluster=False):
    zips_list = list(zips)
    zd = " + ".join(zips_list)
    return {
        "batch": 2,
        "metro_slug": "testville-tx",
        "metro_label": "Testville, TX",
        "city": "Testville",
        "state": "TX",
        "slug": slug,
        "name": name,
        "label": f"{name} ({zd})",
        "zips": zips_list,
        "zip_display": zd,
        "is_cluster": is_cluster,
        "cluster_reason": "Explicit 2-ZIP cluster clearing 60-property floor." if is_cluster else None,
        "snapshot_date": "2026-12-06",
        "n_apartments_com": 85,
        "n_priced": 85,
        "n_floor_plans": 420,
        "n_plans_removed_per_bed": 3,
        "exact_zip_filter": {
            "strict_postal_match": True,
            "per_zip_counts": {z: 45 if is_cluster else 85 for z in zips_list},
            "n_raw_returned": 100,
            "n_cleaned_in_state": 98,
            "n_neighbor_dropped": 13,
            "exact_purity_pct": 86.7,
            "per_zip_stats": [{"zip": zips_list[0], "top_neighbor_zips_dropped": {"28209": 6, "28204": 4}}],
        },
        "concessions": {
            "basis": "apartments-com properties", "n_properties": 85, "n_with_specials_text": 30,
            "n_verified": 26, "share_pct": 30.6, "kinds": {"free_time": 24, "dollar_off": 2},
            "median_free_weeks": 8.0, "max_free_weeks": 12.0, "median_effective_discount_pct": 15.38,
            "n_already_net": 0,
        },
        "bedrooms": {
            "0": bucket("Studio", 15),
            "1": bucket("1BR", 180, 2000, 1780),
            "2": bucket("2BR", 140, 2800, 2490),
            "3": bucket("3BR", 8),
        },
        "rent_per_sqft_median": 2.42,
        "metro_spread": {
            "metro_slug": "testville-tx",
            "metro_label": "Testville, TX",
            "metro_snapshot_date": D,
            "metro_concession_share_pct": 70.7,
            "submarket_concession_share_pct": 30.6,
            "concession_share_spread_pp": -40.1,
            "metro_median_free_weeks": 8.0,
            "submarket_median_free_weeks": 8.0,
            "free_weeks_spread": 0.0,
            "metro_rent_per_sqft": 2.0,
            "submarket_rent_per_sqft": 2.42,
            "rent_per_sqft_spread": 0.42,
            "bedrooms": {
                "0": None,
                "1": {"label": "1BR", "submarket_headline": 2000, "metro_headline": 1500, "headline_diff_usd": 500,
                      "headline_diff_pct": 33.3, "submarket_net_effective": 1780, "metro_net_effective": 1320,
                      "net_effective_diff_usd": 460, "net_effective_diff_pct": 34.8},
                "2": {"label": "2BR", "submarket_headline": 2800, "metro_headline": 1900, "headline_diff_usd": 900,
                      "headline_diff_pct": 47.4, "submarket_net_effective": 2490, "metro_net_effective": 1700,
                      "net_effective_diff_usd": 790, "net_effective_diff_pct": 46.5},
                "3": None,
            },
        },
        "rent_cuts_30d": locked(),
        "sample_rows": [zip_row(i, z=zips_list[i % len(zips_list)], fw=8.0 if i < 10 else None) for i in range(25)],
        "sample_csv": f"/data/rent-drops/zips/samples/testville-tx__{slug}.csv",
    }


def zip_snap_fixture():
    return {
        "snapshot_date": "2026-12-06",
        "metro_snapshot_date": D,
        "min_exact_properties": 60,
        "batches": {
            "1": {"live_date": None, "gsc_indexed_count": 0, "gsc_total_pages": 0, "kill_switch_triggered": False},
            "2": {"depends_on_batch": 1, "min_parent_days_live": 14, "min_parent_gsc_indexed_pct": 50,
                  "indexable": False, "kill_switch_triggered": False, "sitemap": "sitemap-sunbelt-tier2-submarkets.xml"},
        },
        "method": METHOD,
        "submarkets": [
            zip_submarket(),
            zip_submarket(slug="north-hills-27609-27612", name="North Hills / Crabtree",
                          zips=("27609", "27612"), is_cluster=True),
        ],
    }


class BatchGateAndZipPages(unittest.TestCase):
    def test_batch2_gate_blocks_until_batch1_clears_14d_and_50pct_gsc(self):
        cfg = zip_snap_fixture()["batches"]
        # Default: Batch 1 not live, env disabled -> blocked
        ok, _ = B.batch_indexing_allowed(2, cfg, "2026-12-06", env_enabled=False)
        self.assertFalse(ok)
        # Even with env_enabled=True and config indexable=True, Batch 1 not live -> blocked
        cfg["2"]["indexable"] = True
        self.assertFalse(B.batch_indexing_allowed(2, cfg, "2026-12-06", env_enabled=True)[0])
        # Batch 1 live 13 days (< 14) -> blocked
        cfg["1"].update({"live_date": "2026-11-23", "gsc_indexed_count": 30, "gsc_total_pages": 50})
        self.assertFalse(B.batch_indexing_allowed(2, cfg, "2026-12-06", env_enabled=True)[0])
        # Batch 1 live 14 days, 24/50 indexed (48% < 50%) -> blocked
        cfg["1"].update({"live_date": "2026-11-22", "gsc_indexed_count": 24, "gsc_total_pages": 50})
        self.assertFalse(B.batch_indexing_allowed(2, cfg, "2026-12-06", env_enabled=True)[0])
        # Batch 1 live 14 days, 25/50 indexed (50%), kill switch triggered -> blocked
        cfg["1"].update({"gsc_indexed_count": 25, "kill_switch_triggered": True})
        self.assertFalse(B.batch_indexing_allowed(2, cfg, "2026-12-06", env_enabled=True)[0])
        # All conditions met -> allowed
        cfg["1"]["kill_switch_triggered"] = False
        self.assertTrue(B.batch_indexing_allowed(2, cfg, "2026-12-06", env_enabled=True)[0])

    def test_zip_page_schema_gtm_noindex_and_cluster_label(self):
        s = snap()
        zs = zip_snap_fixture()
        pm = s["metros"][0]
        cluster = zs["submarkets"][1]
        page = B.zip_page(cluster, zs, pm, zs["submarkets"], indexable=False)
        self.assertIn('<meta name="robots" content="noindex,follow"', page)
        self.assertIn("GTM-PQG7BMFT", page)
        self.assertIn("rent_drops_attrib", page)
        self.assertIn("Explicit 2-ZIP submarket cluster (27609 + 27612)", page)
        self.assertIn("2 months free", page)
        self.assertIn('name="units"', page)
        self.assertIn('data-out="gpr-loss"', page)
        # 3-level BreadcrumbList + Dataset + visible FAQPage
        lds = jsonld(page)
        bc = next(o for o in lds if o["@type"] == "BreadcrumbList")
        self.assertEqual(len(bc["itemListElement"]), 3)
        ds = next(o for o in lds if o["@type"] == "Dataset")
        self.assertTrue(ds["distribution"][0]["contentUrl"].endswith(".csv"))
        faq = next(o for o in lds if o["@type"] == "FAQPage")
        vis = [(B.html.unescape(q), B.html.unescape(a))
               for q, a in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", page, re.S)]
        self.assertEqual(vis, [(q["name"], q["acceptedAnswer"]["text"]) for q in faq["mainEntity"]])
        # Summary 130-170 words in first 30%
        n_words = B.words(B.zip_summary_text(cluster, zs["snapshot_date"]))
        self.assertTrue(130 <= n_words <= 170, n_words)

    def test_build_writes_zip_pages_and_parent_hub_without_batch2_sitemap(self):
        s = snap()
        zs = zip_snap_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "rent-drops"
            sm_dir = Path(tmp)
            paths = B.build(s, out, zip_snap=zs, zip_sitemap_dir=sm_dir)
            self.assertEqual(len(paths), 5)  # hub + 2 metros + 2 ZIPs
            parent_html = (out / "testville-tx" / "index.html").read_text()
            self.assertIn("Top Submarkets &amp; ZIPs in Testville, TX", parent_html)
            self.assertIn("/rent-drops/testville-tx/north-hills-27609-27612/", parent_html)
            zip_html = (out / "testville-tx" / "28203-south-end" / "index.html").read_text()
            self.assertIn('<meta name="robots" content="noindex,follow"', zip_html)
            # Batch 2 sitemap MUST NOT be emitted while Batch 1 gate is closed
            self.assertFalse((sm_dir / "sitemap-sunbelt-tier2-submarkets.xml").exists())

    def test_zip_snapshot_allows_per_batch_dates_and_pages_use_own_date(self):
        s = snap()
        zs = zip_snap_fixture()
        zs["submarkets"][1]["batch"] = 1
        zs["submarkets"][1]["snapshot_date"] = "2026-12-23"
        for row in zs["submarkets"][1]["sample_rows"]:
            row["snapshot_date"] = "2026-12-23"
        zs["snapshot_date"] = "2026-12-23"
        B.validate_zip_snapshot(zs)
        pm = s["metros"][0]
        batch1_page = B.zip_page(zs["submarkets"][1], zs, pm, zs["submarkets"], indexable=False)
        self.assertIn('datetime="2026-12-23"', batch1_page)
        self.assertEqual(next(o for o in jsonld(batch1_page) if o["@type"] == "Dataset")["dateModified"], "2026-12-23")
        batch2_page = B.zip_page(zs["submarkets"][0], zs, pm, zs["submarkets"], indexable=False)
        self.assertIn('datetime="2026-12-06"', batch2_page)
        self.assertEqual(next(o for o in jsonld(batch2_page) if o["@type"] == "Dataset")["dateModified"], "2026-12-06")
        # A date drift inside one batch is still rejected.
        drift = copy.deepcopy(zs["submarkets"][0])
        drift.update({"slug": "28204-adjacent", "snapshot_date": "2026-12-07"})
        for row in drift["sample_rows"]:
            row["snapshot_date"] = "2026-12-07"
        zs["submarkets"].append(drift)
        with self.assertRaisesRegex(B.SnapshotError, "batch 2 date"):
            B.validate_zip_snapshot(zs)

    def test_3br_only_fallback_and_singular_neighbor_grammar(self):
        s = snap()
        zs = zip_snap_fixture()
        sub = zs["submarkets"][0]
        sub["bedrooms"] = {
            "0": bucket("Studio", 0),
            "1": bucket("1BR", 2),
            "2": bucket("2BR", 13),
            "3": bucket("3BR", 33, 2500, 2400),
        }
        sub["exact_zip_filter"]["n_neighbor_dropped"] = 1
        sub["concessions"]["n_with_specials_text"] = sub["concessions"]["n_verified"] + 1
        sub["metro_spread"]["bedrooms"] = {
            "0": None,
            "1": None,
            "2": None,
            "3": {
                "label": "3BR", "submarket_headline": 2500, "metro_headline": 2300,
                "headline_diff_usd": 200, "headline_diff_pct": 8.7,
                "submarket_net_effective": 2400, "metro_net_effective": 2100,
                "net_effective_diff_usd": 300, "net_effective_diff_pct": 14.3,
            },
        }
        page = B.zip_page(sub, zs, s["metros"][0], zs["submarkets"], indexable=False)
        self.assertIn("1 neighboring-ZIP property from the portal response", page)
        self.assertNotIn("1 neighboring-ZIP properties", page)
        self.assertIn("1 adjacent-ZIP row dropped", page)
        self.assertNotIn("1 adjacent-ZIP rows dropped", page)
        self.assertIn("1 more had special text that did not name a value and was not counted.", page)
        self.assertIn("3BR net-effective vs Testville", page)
        self.assertIn("<dt>3BR net-effective</dt><dd>$2,400</dd>", page)
        self.assertIn("What is the 3BR net-effective rent in South End / Dilworth (28203)?", page)
        self.assertIn("28203 3BR median", page)
        self.assertIn('name="asking" inputmode="decimal" value="2500"', page)


class CommittedTier1Pages(unittest.TestCase):
    ROOT = Path(__file__).resolve().parent.parent
    TIER1_METROS = ("austin-tx", "phoenix-az", "denver-co", "dallas-tx", "atlanta-ga")

    def test_all_50_tier1_pages_and_5_parent_metro_hubs_committed(self):
        zsnap = json.loads((self.ROOT / "data" / "rent-drops" / "zips" / "latest.json").read_text())
        tier1 = [s for s in zsnap["submarkets"] if s["batch"] == 1]
        self.assertEqual(len(tier1), 50)
        for mslug in self.TIER1_METROS:
            parent_path = self.ROOT / "rent-drops" / mslug / "index.html"
            self.assertTrue(parent_path.is_file(), mslug)
            parent_html = parent_path.read_text()
            self.assertIn('id="submarkets"', parent_html)
            self.assertIn("Top Submarkets &amp; ZIPs in ", parent_html)
            subs = [s for s in tier1 if s["metro_slug"] == mslug]
            self.assertEqual(len(subs), 10, mslug)
            for sub in subs:
                href = f"/rent-drops/{mslug}/{sub['slug']}/"
                self.assertIn(f'href="{href}"', parent_html)
                page_path = self.ROOT / "rent-drops" / mslug / sub["slug"] / "index.html"
                self.assertTrue(page_path.is_file(), str(page_path))
                page_html = page_path.read_text()
                self.assertIn('<meta name="robots" content="noindex,follow"', page_html)
                self.assertIn("GTM-PQG7BMFT", page_html)
                self.assertIn("rent_drops_attrib", page_html)
                self.assertIn(f'datetime="{sub["snapshot_date"]}"', page_html)
                self.assertIn('id="metro-spread"', page_html)
                self.assertIn('id="calculator"', page_html)
                self.assertIn('name="units"', page_html)
                self.assertIn(f'href="{sub["sample_csv"]}"', page_html)
                self.assertIn("apartments-com-rent-monitor?utm_source=rent_drops", page_html)
                self.assertIn("/feeds/?utm_source=rent_drops", page_html)
                self.assertIn("listingrail.com/pricing/?utm_source=rent_drops", page_html)
                if sub["is_cluster"]:
                    self.assertIn("Explicit 2-ZIP submarket cluster", page_html)
                lds = jsonld(page_html)
                types = {o["@type"] for o in lds}
                self.assertEqual(types, {"Dataset", "FAQPage", "BreadcrumbList"})
                bc = next(o for o in lds if o["@type"] == "BreadcrumbList")
                self.assertEqual(len(bc["itemListElement"]), 3)


if __name__ == "__main__":
    unittest.main()
