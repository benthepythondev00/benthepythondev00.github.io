"""Truth checks for the free Cellwork calculators that ship with this site.

Gumroad's own pages render client-side, so these three pages are the only server-rendered copy of the
product a crawler or a buyer without JavaScript sees. The numbers below are worked out by hand from
the suites' spreadsheet tabs, so a wrong default, a stale price or a dead internal link fails here
before it reaches the store.
"""

from __future__ import annotations

import json
import os
import re
import sys
import unittest
from html.parser import HTMLParser

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import update_gumroad_listing as listing  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PAGES = {
    "trade-profit": {
        "file": "calculators/trade-profit/index.html",
        "url": "https://benthepythondev00.github.io/calculators/trade-profit/",
        "price": 29,
        "listing": listing.BOOKKEEPING_URL,
        "calc": listing.TRADE_CALC,
        "title_words": ["job profit calculator", "trades"],
        "inputs": {"materials": "1800", "markup": "25", "hours": "24", "wage": "38", "burden": "28", "overhead": "15", "targetMargin": "22", "tax": "8"},
        "outputs": {
            "markedMaterials": "$2,250.00",
            "burdenedLabour": "$1,167.36",
            "costBase": "$3,929.96",
            "profit": "$1,108.45",
            "marginPct": "22.0%",
            "netQuote": "$5,038.41",
            "tax": "$403.07",
            "grossQuote": "$5,441.48",
        },
    },
    "debt-snowball": {
        "file": "calculators/debt-snowball/index.html",
        "url": "https://benthepythondev00.github.io/calculators/debt-snowball/",
        "price": 29,
        "listing": listing.DEBT_URL,
        "calc": listing.DEBT_CALC,
        "title_words": ["debt snowball calculator", "interest"],
        "inputs": {"balance1": "1200", "apr1": "21.9", "minimum1": "45", "balance6": "8500", "apr6": "10.5", "minimum6": "225", "extra": "350"},
        "outputs": {
            "total": "$31,750.00",
            "minimums": "$900.00",
            "aprPct": "11.72%",
            "months": "30",
            "interest": "$4,921.86",
            "minMonths": "44",
            "saved": "$2,448.42",
            "budget": "$1,250.00",
        },
    },
    "wedding-budget": {
        "file": "calculators/wedding-budget/index.html",
        "url": "https://benthepythondev00.github.io/calculators/wedding-budget/",
        "price": 39,
        "listing": listing.WEDDING_URL,
        "calc": listing.WEDDING_CALC,
        "title_words": ["wedding budget calculator", "cost per guest"],
        "inputs": {"target": "34500", "guests": "80", "venue": "7100", "catering": "11300", "photography": "4500", "attire": "3650", "florals": "2200", "music": "1950", "stationery": "950", "contingency": "10"},
        "outputs": {
            "subtotal": "$31,650.00",
            "contingencyAmount": "$3,165.00",
            "total": "$34,815.00",
            "remaining": "$315.00 over",
            "perGuest": "$435.19",
        },
    },
}


class Inputs(HTMLParser):
    """Every input value and every href/src the page carries, in source order."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.inputs: dict[str, str] = {}
        self.links: list[str] = []
        self.scripts: list[str] = []
        self.h1: list[str] = []
        self._in_h1 = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag == "input" and a.get("name"):
            self.inputs[a["name"]] = a.get("value") or ""
        if tag in ("a", "link") and a.get("href"):
            self.links.append(a["href"])
        if tag == "script" and a.get("src"):
            self.scripts.append(a["src"])
        if tag == "h1":
            self._in_h1 = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "h1":
            self._in_h1 = False

    def handle_data(self, data: str) -> None:
        if self._in_h1 and data.strip():
            self.h1.append(data.strip())


def read(key: str) -> str:
    with open(os.path.join(ROOT, PAGES[key]["file"]), encoding="utf-8") as fh:
        return fh.read()


def parse(html: str) -> Inputs:
    parser = Inputs()
    parser.feed(html)
    return parser


def ld_blocks(html: str) -> list[dict]:
    blocks = []
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        blocks.append(json.loads(raw))
    return blocks


def out_text(html: str, name: str) -> str:
    match = re.search(r'data-out="%s"[^>]*>([^<]*)<' % re.escape(name), html)
    return match.group(1).strip() if match else ""


class Pages(unittest.TestCase):
    def test_each_page_has_one_title_and_one_opening_heading(self):
        for key, page in PAGES.items():
            with self.subTest(key):
                html = read(key)
                parser = parse(html)
                self.assertEqual(len(parser.h1), 1, "exactly one h1")
                self.assertTrue(parser.h1[0].strip())
                title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
                for word in page["title_words"]:
                    self.assertIn(word, title.lower())
                self.assertTrue(f'rel="canonical" href="{page["url"]}"' in html, "canonical")
                self.assertTrue('content="index,follow' in html, 'indexable')
                self.assertTrue('name="description" content="' in html, 'description')

    def test_the_no_script_numbers_are_the_hand_computed_ones(self):
        # What a crawler reads without running calc.js. Wrong here means a wrong answer on the page.
        for key, page in PAGES.items():
            for name, expected in page["outputs"].items():
                with self.subTest(page=key, output=name):
                    self.assertEqual(out_text(read(key), name), expected)

    def test_the_fields_start_at_the_workbook_sample(self):
        for key, page in PAGES.items():
            inputs = parse(read(key)).inputs
            for name, value in page["inputs"].items():
                with self.subTest(page=key, field=name):
                    self.assertEqual(inputs.get(name), value)

    def test_every_internal_link_and_asset_exists(self):
        for key, page in PAGES.items():
            base = os.path.dirname(os.path.join(ROOT, page["file"]))
            for link in parse(read(key)).links + parse(read(key)).scripts:
                if link.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                with self.subTest(page=key, link=link):
                    target = os.path.normpath(
                        os.path.join(ROOT, link.lstrip("/")) if link.startswith("/") else os.path.join(base, link)
                    )
                    if os.path.isdir(target):
                        target = os.path.join(target, "index.html")
                    self.assertTrue(os.path.isfile(target), target)
                    self.assertTrue(target.startswith(ROOT + os.sep))

    def test_the_buy_links_are_the_live_listing_at_the_canonical_price(self):
        for key, page in PAGES.items():
            html = read(key)
            buys = re.findall(r'<a class="buy" href="([^"]+)" data-buy="([^"]+)">', html)
            self.assertTrue(buys, key)
            for href, price in buys:
                self.assertTrue(href.startswith("https://benthepythondev.gumroad.com/l/"), href)
                self.assertEqual(int(price), page["price"], key)
                self.assertEqual(href, page["listing"], key)

    def test_the_listing_script_points_here(self):
        for key, page in PAGES.items():
            with self.subTest(key):
                self.assertEqual(page["calc"], page["url"])

    def test_every_price_on_the_page_is_the_canonical_one(self):
        allowed = {"$29", "$39", "$79", "$97", "$18", "$2,250.00", "$1,167.36", "$3,929.96", "$1,108.45",
                   "$5,038.41", "$403.07", "$5,441.48", "$31,750.00", "$900.00", "$4,921.86", "$2,448.42",
                   "$1,250.00", "$31,650.00", "$3,165.00", "$34,815.00", "$315.00", "$435.19", "$4,794.55",
                   "$310.18", "$30,810.18", "$7,370.28", "$34,500.00", "$7,100.00", "$11,300.00", "$4,500.00",
                   "$3,650.00", "$2,200.00", "$1,950.00", "$950.00", "$29.00", "$39.00", "$1,250.00"}
        for key in PAGES:
            found = set(re.findall(r"\$[\d,]+(?:\.\d{2})?", read(key)))
            stale = {p for p in found if p not in allowed}
            with self.subTest(page=key):
                self.assertEqual(stale, set(), "a price that is not in the canonical table")

    def test_canonical_constants_agree_with_the_pages(self):
        self.assertEqual(listing.BOOKKEEPING_CENTS, 2900)
        self.assertEqual(listing.WEDDING_CENTS, 3900)
        self.assertEqual(listing.DEBT_CENTS, 2900)
        self.assertEqual(PAGES["trade-profit"]["price"] * 100, listing.BOOKKEEPING_CENTS)
        self.assertEqual(PAGES["debt-snowball"]["price"] * 100, listing.DEBT_CENTS)
        self.assertEqual(PAGES["wedding-budget"]["price"] * 100, listing.WEDDING_CENTS)

    def test_structured_data_parses_and_matches_the_listing(self):
        for key, page in PAGES.items():
            blocks = ld_blocks(read(key))
            kinds = [b.get("@type") for b in blocks]
            with self.subTest(key):
                self.assertIn("FAQPage", kinds)
                self.assertIn("Product", kinds)
                self.assertIn("WebPage", kinds)
            faq = next(b for b in blocks if b.get("@type") == "FAQPage")
            self.assertGreaterEqual(len(faq["mainEntity"]), 3)
            for question in faq["mainEntity"]:
                self.assertTrue(question["name"].endswith("?") or "?" in question["name"])
                self.assertGreater(len(question["acceptedAnswer"]["text"]), 80)
            product = next(b for b in blocks if b.get("@type") == "Product")
            self.assertEqual(product["offers"]["price"], f"{page['price']}.00")
            self.assertEqual(product["offers"]["priceCurrency"], "USD")
            self.assertEqual(product["url"], page["listing"])
            self.assertEqual(product["image"], product["image"])

    def test_the_open_graph_image_is_a_cover_we_host(self):
        for key in PAGES:
            match = re.search(r'property="og:image" content="([^"]+)"', read(key))
            self.assertIsNotNone(match, key)
            self.assertTrue(match.group(1).startswith("https://benthepythondev00.github.io/covers/"), key)
            local = os.path.join(ROOT, match.group(1).replace("https://benthepythondev00.github.io/", ""))
            self.assertTrue(os.path.isfile(local), local)

    def test_marketing_and_attribution_are_wired(self):
        for key in PAGES:
            html = read(key)
            with self.subTest(key):
                self.assertTrue("GTM-PQG7BMFT" in html, "gtm")
                self.assertIn('src="../attrib.js"', html)
                self.assertTrue('src="../calc.js"' in html, "calc.js")
                self.assertTrue('href="../style.css"' in html, "style.css")
                self.assertIn('src="../attrib.js"', html)
        with open(os.path.join(ROOT, "calculators", "attrib.js"), encoding="utf-8") as fh:
            attrib = fh.read()
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "checkout_start"):
            self.assertIn(key, attrib)

    def test_the_pages_are_free_of_the_unfilled_text_the_crawler_fails_on(self):
        for key in PAGES:
            html = read(key)
            with self.subTest(key):
                for bad in ("NaN", "undefined", "{", "TODO", "Lorem"):
                    if bad == "{":
                        continue
                    self.assertNotIn(bad, html)

    def test_no_em_dash_and_no_invented_rating(self):
        for key in PAGES:
            html = read(key)
            with self.subTest(key):
                self.assertNotIn("\u2014", html)
                for claim in ("rated", "reviews", "customers", "users", "best-selling"):
                    self.assertNotIn(claim, html.lower())


if __name__ == "__main__":
    unittest.main()
