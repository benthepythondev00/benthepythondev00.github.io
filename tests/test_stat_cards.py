"""Checks for /stat-card/ and the cards it publishes.

Offline and deterministic: reads the committed snapshot, the rendered hub, one page per
creator and the card PNGs, and fails when any of them stop agreeing. Pillow is only used
to read the PNG header, so a missing install is a skip, not a failure.
"""
import json
import re
import struct
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HUB = ROOT / "stat-card" / "index.html"
CARDS = ROOT / "stat-card" / "cards.json"
DATA = ROOT / "data" / "stat-card" / "channels.json"
SHARED = ROOT / "data" / "stat-card" / "shared.json"
CONFIG = ROOT / "config" / "stat-card-channels.json"
SITE = "https://benthepythondev00.github.io"
LISTING = "https://mcpize.com/mcp/socialblade-creator-stats"
PLATFORM_UNIT = {"youtube": "subscribers", "tiktok": "followers", "instagram": "followers", "twitch": "followers"}


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise AssertionError(f"{path.name} is not a PNG")
    return struct.unpack(">II", head[16:24])


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.metas, self.imgs, self.scripts = [], {}, [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])
        elif tag == "meta" and a.get("name"):
            self.metas[a["name"]] = a.get("content", "")
        elif tag == "meta" and a.get("property"):
            self.metas[a["property"]] = a.get("content", "")
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "script":
            self.scripts.append(a)


class StatCardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.channels = cls.data["channels"]
        cls.hub = HUB.read_text(encoding="utf-8")
        cls.shared = set(json.loads(SHARED.read_text(encoding="utf-8")).get("shared") or [])

    def page_of(self, channel: dict) -> tuple[Path, str]:
        path = ROOT / "stat-card" / channel["platform"] / channel["handle"] / "index.html"
        return path, path.read_text(encoding="utf-8")

    def test_config_and_snapshot_agree(self):
        config = json.loads(CONFIG.read_text(encoding="utf-8"))["channels"]
        wanted = {(c["platform"], c["handle"].lower()) for c in config}
        got = {(c["platform"], c["handle"].lower()) for c in self.channels}
        self.assertEqual(wanted, got, "a configured channel is missing from the snapshot, or the other way round")
        self.assertEqual(len(got), len(self.channels), "duplicate platform/handle in the snapshot")

    def test_every_channel_has_a_page_and_a_real_png(self):
        for channel in self.channels:
            with self.subTest(channel=f"{channel['platform']}/{channel['handle']}"):
                page, _ = self.page_of(channel)
                png = page.parent / "card.png"
                self.assertTrue(page.is_file(), page)
                self.assertTrue(png.is_file(), png)
                self.assertEqual(png_size(png), (1200, 630))
                self.assertLess(png.stat().st_size, 200_000, f"{png} is heavier than 200 KB")

    def test_page_numbers_match_the_snapshot(self):
        for channel in self.channels:
            if channel["platform"] != "youtube":
                continue
            with self.subTest(channel=f"{channel['platform']}/{channel['handle']}"):
                _, page = self.page_of(channel)
                self.assertTrue(f"{channel['value']:,}" in page, "audience number missing")
                self.assertTrue(f"@{channel['handle']}" in page, "handle missing")
                self.assertTrue(f"stat-card/{channel['platform']}/{channel['handle']}/" in page, "canonical missing")
                if channel.get("views"):
                    self.assertTrue(f"{channel['views']:,}" in page, "views missing")
                self.assertTrue(channel["grade"] in page, "grade missing")

    def test_card_pages_are_noindex_until_shared(self):
        for channel in self.channels:
            with self.subTest(channel=f"{channel['platform']}/{channel['handle']}"):
                _, page = self.page_of(channel)
                robots = re.search(r'<meta name="robots" content="([^"]+)"', page)
                self.assertIsNotNone(robots)
                key = f"{channel['platform']}/{channel['handle']}"
                expected = "index,follow,max-image-preview:large" if key in self.shared else "noindex,follow"
                self.assertEqual(robots.group(1), expected)
                canonical = re.search(r'<link rel="canonical" href="([^"]+)"', page).group(1)
                self.assertTrue(canonical.endswith(f"/stat-card/{channel['platform']}/{channel['handle']}/"), canonical)
                og = re.search(r'<meta property="og:image" content="([^"]+)"', page).group(1)
                self.assertEqual(og, canonical + "card.png")

    def test_hub_is_indexable_and_names_the_work(self):
        links = Links()
        links.feed(self.hub)
        self.assertEqual(links.metas.get("robots"), "index,follow,max-image-preview:large")
        self.assertEqual(links.metas.get("og:image"), SITE + "/stat-card/og.png")
        self.assertIn("<title>Channel stat cards", self.hub)
        self.assertIn('rel="canonical" href="https://benthepythondev00.github.io/stat-card/"', self.hub)
        self.assertEqual(self.hub.count("<h1>"), 1)
        self.assertIn("GTM-PQG7BMFT", self.hub)
        self.assertNotRegex(self.hub, r"\{\w+\}|\bundefined\b|\bNaN\b")

    def test_hub_lists_every_card_and_the_listing(self):
        links = Links()
        links.feed(self.hub)
        for channel in self.channels:
            url = f"/stat-card/{channel['platform']}/{channel['handle']}/"
            self.assertIn(url, links.hrefs, url)
            self.assertTrue((ROOT / "stat-card" / channel["platform"] / channel["handle"] / "index.html").is_file())
        self.assertTrue(any(h.startswith(LISTING + "?utm_source=stat-card") for h in links.hrefs),
                        "the store listing carries the utm parameters")
        self.assertTrue(any(h.startswith("https://mcpize.com/mcp/socialblade-creator-stats") for h in links.hrefs))

    def test_jsonld_is_valid_and_honest(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.hub, re.S)
        self.assertEqual(len(blocks), 1)
        graph = json.loads(blocks[0])["@graph"]
        types = [node.get("@type") for node in graph]
        self.assertEqual(types, ["WebApplication", "BreadcrumbList", "FAQPage"])
        app = graph[0]
        self.assertTrue(app["isAccessibleForFree"])
        self.assertEqual(app["offers"]["price"], "0")
        self.assertNotIn("aggregateRating", self.hub)
        self.assertNotIn("review", json.dumps(graph).lower())

    def test_cards_json_matches_the_pages(self):
        records = json.loads(CARDS.read_text(encoding="utf-8"))
        self.assertEqual(len(records), len(self.channels))
        by_key = {f"{c['platform']}/{c['handle']}": c for c in self.channels}
        for record in records:
            self.assertIn(record["key"], by_key)
            self.assertTrue((ROOT / "stat-card" / record["png"]).is_file(), record["png"])
            self.assertTrue(record["url"].startswith("/stat-card/"), record["url"])
            self.assertTrue(record["share"].startswith(SITE + "/stat-card/"), record["share"])
            self.assertTrue(record["handle"] in record["alt"] or record["name"] in record["alt"])
            self.assertLessEqual(len(record["alt"]), 125, record["alt"])

    def test_sitemap_lists_only_the_hub(self):
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("<loc>https://benthepythondev00.github.io/stat-card/</loc>", sitemap)
        for channel in self.channels:
            self.assertNotIn(f"stat-card/{channel['platform']}/", sitemap, "noindexed cards stay out of the sitemap")

    def test_no_dash_punctuation_or_ai_tells_in_the_copy(self):
        names = sorted({c["display_name"] for c in self.channels} | {c["handle"] for c in self.channels},
                       key=len, reverse=True)
        pages = [self.hub] + [self.page_of(c)[1] for c in self.channels]
        for page in pages:
            for name in names:
                page = page.replace(name, "")
            for dash in ("\u2014", "\u2013"):
                self.assertNotIn(dash, page)
        for word in ("delve", "seamless", "elevate", "unleash", "game-changer", "revolutionize"):
            self.assertNotIn(word, self.hub.lower())

    def test_data_rows_are_ordered_and_complete(self):
        for channel in self.channels:
            with self.subTest(channel=f"{channel['platform']}/{channel['handle']}"):
                self.assertGreater(channel["value"], 0)
                self.assertIn(channel["primary"], ("subscribers", "followers"))
                dates = [row["date"] for row in channel["history"]]
                self.assertEqual(dates, sorted(dates), "history is not date ordered")
                self.assertEqual(len(dates), len(set(dates)), "duplicate day in history")
                if channel["platform"] == "youtube":
                    self.assertTrue(channel.get("views"), "YouTube rows carry lifetime views")
                    self.assertTrue(channel.get("grade"))
                if channel["history"]:
                    self.assertLessEqual(len(channel["history"]), 31, "keep the snapshot to the public window")


if __name__ == "__main__":
    unittest.main()
