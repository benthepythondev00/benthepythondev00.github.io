import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audit_store_listing as asl  # noqa: E402

LISTING = "https://benthepythondev.gumroad.com/l/cellwork-wedding-suite"
ORIGIN = "https://benthepythondev.gumroad.com"
ROBOTS = "User-agent: *\nDisallow: /purchases/\n"
# The storefront declares its product sitemaps on the apex domain, not on the seller subdomain.
APEX_ROBOTS = (
    "User-agent: *\nDisallow: /purchases/\n\n"
    f"Sitemap: {ORIGIN}/sitemap/products/monthly/2026/12/sitemap.xml.gz\n"
)
INDEX = f"<sitemapindex><sitemap><loc>{ORIGIN}/sitemap/products/monthly/2026/12/sitemap1.xml.gz</loc></sitemap></sitemapindex>"
SHARD = f"<urlset><url><loc>{LISTING}</loc></url></urlset>"
LONG_TEXT = "14 linked tabs for true-cost budget tracking, vendor bids, RSVPs, and seating charts. " * 4


def page(text: str = LONG_TEXT, head: str = "") -> str:
    return f"<html><head>{head}</head><body><p>{text}</p></body></html>"


def healthy_fetch(**overrides):
    """Map url -> (status, headers, body) with one canned response per request the audit makes."""
    pages = {
        LISTING: (200, {"Content-Type": "text/html; charset=utf-8"}, page(head=f'<link rel="canonical" href="{LISTING}" inertia="canonical">').encode()),
        f"{ORIGIN}/robots.txt": (200, {"Content-Type": "text/plain"}, ROBOTS.encode()),
        "https://gumroad.com/robots.txt": (200, {"Content-Type": "text/plain"}, APEX_ROBOTS.encode()),
        f"{ORIGIN}/": (200, {"Content-Type": "text/html"}, f'<a href="/l/cellwork-wedding-suite">x</a>'.encode()),
        f"{ORIGIN}/sitemap/products/monthly/2026/12/sitemap.xml.gz": (200, {}, INDEX.encode()),
        f"{ORIGIN}/sitemap/products/monthly/2026/12/sitemap1.xml.gz": (200, {}, SHARD.encode()),
    }
    pages.update(overrides)

    def fetch(url):
        if url not in pages:
            raise AssertionError(f"unexpected request: {url}")
        return pages[url]

    return fetch


class TestAuditStoreListing(unittest.TestCase):
    def test_healthy_listing_passes_every_check(self):
        audit = asl.audit_listing(LISTING, fetch=healthy_fetch())
        self.assertTrue(audit["audit_passed"], audit["failing_checks"])
        self.assertEqual(audit["canonical"], LISTING)
        self.assertTrue(audit["sitemap"]["found"])
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertGreaterEqual(audit["body_text_chars"], asl.MIN_BODY_TEXT)

    def test_meta_noindex_fails(self):
        head = '<meta name="robots" content="noindex,follow">'
        fetch = healthy_fetch(**{LISTING: (200, {}, page(head=head).encode())})
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertIn("no_noindex", audit["failing_checks"])

    def test_x_robots_tag_noindex_fails(self):
        fetch = healthy_fetch(**{LISTING: (200, {"X-Robots-Tag": "noindex"}, page().encode())})
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertIn("no_noindex", audit["failing_checks"])

    def test_foreign_canonical_fails(self):
        head = '<link rel="canonical" href="https://gumroad.com/l/other">'
        fetch = healthy_fetch(**{LISTING: (200, {}, page(head=head).encode())})
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertIn("self_canonical", audit["failing_checks"])

    def test_robots_disallow_fails(self):
        robots = "User-agent: *\nDisallow: /l/\n"
        fetch = healthy_fetch(**{f"{ORIGIN}/robots.txt": (200, {}, robots.encode())})
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertIn("robots_allows_path", audit["failing_checks"])
        self.assertEqual(audit["blocked_by"], "/l/")

    def test_purchases_disallow_does_not_block_products(self):
        audit = asl.audit_listing(LISTING, fetch=healthy_fetch())
        self.assertIsNone(audit["blocked_by"])

    def test_sitemap_declared_on_the_apex_domain_is_used(self):
        audit = asl.audit_listing(LISTING, fetch=healthy_fetch())
        self.assertGreaterEqual(audit["declared_sitemaps"], 1)
        self.assertTrue(audit["sitemap"]["found"])
        self.assertIn("sitemap1.xml.gz", audit["sitemap"]["sitemap"])

    def test_missing_from_sitemap_fails(self):
        shard = "<urlset><url><loc>https://benthepythondev.gumroad.com/l/other</loc></url></urlset>"
        fetch = healthy_fetch(**{f"{ORIGIN}/sitemap/products/monthly/2026/12/sitemap1.xml.gz": (200, {}, shard.encode())})
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertIn("in_store_sitemap", audit["failing_checks"])

    def test_javascript_only_page_fails_the_text_check(self):
        fetch = healthy_fetch(**{LISTING: (200, {}, page(text="").encode())})
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertIn("server_rendered_text", audit["failing_checks"])

    def test_missing_profile_link_fails(self):
        fetch = healthy_fetch(**{f"{ORIGIN}/": (200, {}, b"<html><body>nothing</body></html>")})
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertIn("profile_links_listing", audit["failing_checks"])


SEARCH = f"{ORIGIN}/products/search"
PROFILE = (
    '<html><body><script type="application/json">'
    '{"external_id":"9896915805702","sections":[{"id":"default-products"}]}'
    "</script></body></html>"
)


def search_url(start: int) -> str:
    query = asl.urllib.parse.urlencode(
        {"user_id": "9896915805702", "section_id": "default-products", "sort": "page_layout", "from": start})
    return f"{SEARCH}?{query}"


def products(page: int, total: int = 20, extra: str | None = None) -> bytes:
    entries = [{"permalink": f"p{n}", "url": f"https://benthepythondev.gumroad.com/l/p{n}"} for n in range(page, page + 9)]
    if extra:
        entries.append({"permalink": "cellwork", "url": extra})
    return ('{"total":%d,"products":[%s]}' % (total, ",".join(
        "{\"permalink\":\"%s\",\"url\":\"%s\"}" % (e["permalink"], e["url"]) for e in entries))).encode()


class TestProfilePagination(unittest.TestCase):
    """Gumroad's profile shows one page of products and loads the rest from /products/search; the
    listing on page 2 is still linked from the profile, so the audit must follow it (2026-12-09)."""

    def test_a_listing_on_the_profiles_second_page_counts_as_linked(self):
        fetch = healthy_fetch(**{
            f"{ORIGIN}/": (200, {}, PROFILE.encode()),
            search_url(0): (200, {}, products(0)),
            search_url(9): (200, {}, products(9, extra=LISTING)),
        })
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertTrue(audit["checks"]["profile_links_listing"], audit["failing_checks"])

    def test_a_listing_nowhere_on_the_profile_still_fails(self):
        fetch = healthy_fetch(**{
            f"{ORIGIN}/": (200, {}, PROFILE.encode()),
            search_url(0): (200, {}, products(0)),
            search_url(9): (200, {}, products(9)),
            search_url(18): (200, {}, products(18, total=20)),
        })
        audit = asl.audit_listing(LISTING, fetch=fetch)
        self.assertEqual(audit["profile_internal_links"], 0)
        self.assertIn("profile_links_listing", audit["failing_checks"])


class TestIndexNow(unittest.TestCase):
    def test_key_not_on_host_is_reported_not_submitted(self):
        result = asl.indexnow(LISTING, lambda url: (404, {}, b""))
        self.assertFalse(result["submitted"])
        self.assertIn("does not serve our IndexNow key", result["reason"])

    def test_key_on_host_submits_and_reads_the_status(self):
        with mock.patch.object(asl.urllib.request, "urlopen") as urlopen:
            urlopen.return_value.__enter__.return_value.status = 200
            urlopen.return_value.__enter__.return_value.read.return_value = b""
            result = asl.indexnow(LISTING, lambda url: (200, {}, asl.INDEXNOW_KEY.encode()))
        self.assertTrue(result["submitted"], result)
        self.assertEqual(result["status"], 200)
        sent = urlopen.call_args[0][0]
        self.assertEqual(sent.full_url, asl.INDEXNOW_ENDPOINT)
        self.assertIn(asl.INDEXNOW_KEY.encode(), sent.data)


if __name__ == "__main__":
    unittest.main()
