import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import site_index_check as sic  # noqa: E402

URL = "https://gettideline.app/reads/apps-to-track-pmdd.html"
ORIGIN = "https://gettideline.app"
KEY = "fda2ecb878d8bf3b4623253db1c14aaa"
ROBOTS = f"User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\n"
SITEMAP = f"<urlset><url><loc>{URL}</loc></url></urlset>"
LONG_TEXT = "Daily ratings, a cycle view, a two-cycle report and privacy terms, in plain words. " * 4


def page(text: str = LONG_TEXT, head: str = "") -> str:
    return f"<html><head>{head}</head><body><p>{text}</p></body></html>"


def healthy_fetch(**overrides):
    pages = {
        URL: (200, {"Content-Type": "text/html; charset=utf-8"},
              page(head=f'<link rel="canonical" href="{URL}">').encode()),
        f"{ORIGIN}/robots.txt": (200, {"Content-Type": "text/plain"}, ROBOTS.encode()),
        f"{ORIGIN}/sitemap.xml": (200, {"Content-Type": "application/xml"}, SITEMAP.encode()),
        f"{ORIGIN}/reads/": (200, {}, f'<a href="apps-to-track-pmdd.html">read</a>'.encode()),
        f"{ORIGIN}/reads": (404, {}, b"not found"),
        f"{ORIGIN}/": (200, {}, b"<p>home</p>"),
        f"{ORIGIN}/{KEY}.txt": (200, {"Content-Type": "text/plain"}, KEY.encode()),
    }
    pages.update(overrides)

    def fetch(url):
        if url not in pages:
            raise AssertionError(f"unexpected request: {url}")
        return pages[url]

    return fetch


class TestSiteIndexCheck(unittest.TestCase):
    def test_healthy_page_passes_every_check(self):
        audit = sic.check(URL, key=KEY, fetch=healthy_fetch())
        self.assertTrue(audit["audit_passed"], audit["failing_checks"])
        self.assertEqual(audit["canonical"], URL)
        self.assertTrue(audit["sitemap"]["found"])
        self.assertEqual(audit["inbound_links"]["pages"], {f"{ORIGIN}/reads/": 1})
        self.assertTrue(audit["indexnow_key"]["served"])
        self.assertGreaterEqual(audit["body_text_chars"], sic.MIN_BODY_TEXT)

    def test_meta_noindex_fails(self):
        head = '<meta name="robots" content="noindex,follow">'
        audit = sic.check(URL, fetch=healthy_fetch(**{URL: (200, {}, page(head=head).encode())}))
        self.assertFalse(audit["audit_passed"])
        self.assertIn("no_noindex", audit["failing_checks"])

    def test_x_robots_noindex_fails(self):
        audit = sic.check(URL, fetch=healthy_fetch(**{URL: (200, {"X-Robots-Tag": "noindex"}, page().encode())}))
        self.assertIn("no_noindex", audit["failing_checks"])

    def test_foreign_canonical_fails(self):
        head = '<link rel="canonical" href="https://gettideline.app/reads/index.html">'
        audit = sic.check(URL, fetch=healthy_fetch(**{URL: (200, {}, page(head=head).encode())}))
        self.assertIn("self_canonical", audit["failing_checks"])

    def test_robots_disallow_fails(self):
        robots = "User-agent: *\nDisallow: /reads/\n"
        audit = sic.check(URL, fetch=healthy_fetch(**{f"{ORIGIN}/robots.txt": (200, {}, robots.encode())}))
        self.assertIn("robots_allows_path", audit["failing_checks"])
        self.assertIn("in_sitemap", audit["failing_checks"])

    def test_url_absent_from_sitemap_fails(self):
        other = f"<urlset><url><loc>{ORIGIN}/reads/other.html</loc></url></urlset>"
        audit = sic.check(URL, fetch=healthy_fetch(**{f"{ORIGIN}/sitemap.xml": (200, {}, other.encode())}))
        self.assertFalse(audit["sitemap"]["found"])
        self.assertIn("in_sitemap", audit["failing_checks"])

    def test_sitemap_index_is_followed_one_level(self):
        index = f"<sitemapindex><sitemap><loc>{ORIGIN}/reads-sitemap.xml</loc></sitemap></sitemapindex>"
        fetch = healthy_fetch(**{f"{ORIGIN}/sitemap.xml": (200, {}, index.encode()),
                                 f"{ORIGIN}/reads-sitemap.xml": (200, {}, SITEMAP.encode())})
        audit = sic.check(URL, fetch=fetch)
        self.assertEqual(audit["sitemap"]["found"], True)
        self.assertEqual(audit["sitemap"]["sitemap"], f"{ORIGIN}/reads-sitemap.xml")
        self.assertEqual(audit["sitemap"]["sitemaps_read"], 2)

    def test_directory_page_counts_links_from_its_parent_not_itself(self):
        dir_url = f"{ORIGIN}/monitors/alerts/"
        sitemap = f"<urlset><url><loc>{dir_url}</loc></url></urlset>"
        fetch = healthy_fetch(**{
            dir_url: (200, {}, page(head=f'<link rel="canonical" href="{dir_url}">').encode()),
            f"{ORIGIN}/sitemap.xml": (200, {}, sitemap.encode()),
            f"{ORIGIN}/monitors/": (200, {}, b'<a href="/monitors/alerts/">alerts</a>'),
            f"{ORIGIN}/monitors": (404, {}, b"nope"),
            f"{ORIGIN}/": (200, {}, b'<a href="/monitors/alerts/">one</a><a href="/monitors/alerts/">two</a>'),
        })
        audit = sic.check(dir_url, fetch=fetch)
        self.assertTrue(audit["audit_passed"], audit["failing_checks"])
        self.assertEqual(audit["inbound_links"]["pages"], {f"{ORIGIN}/monitors/": 1, f"{ORIGIN}/": 2})

    def test_directory_page_with_only_self_links_fails(self):
        dir_url = f"{ORIGIN}/monitors/alerts/"
        sitemap = f"<urlset><url><loc>{dir_url}</loc></url></urlset>"
        fetch = healthy_fetch(**{
            dir_url: (200, {}, page(head=f'<link rel="canonical" href="{dir_url}">'
                                          f'<a href="{dir_url}">self</a>').encode()),
            f"{ORIGIN}/sitemap.xml": (200, {}, sitemap.encode()),
            f"{ORIGIN}/monitors/": (404, {}, b"nope"),
            f"{ORIGIN}/monitors": (404, {}, b"nope"),
            f"{ORIGIN}/": (200, {}, b"<p>home</p>"),
        })
        audit = sic.check(dir_url, fetch=fetch)
        self.assertEqual(audit["inbound_links"]["count"], 0)
        self.assertIn("internal_links", audit["failing_checks"])

    def test_no_inbound_links_fails(self):
        fetch = healthy_fetch(**{
            f"{ORIGIN}/reads/": (200, {}, b"<p>nothing here</p>"),
            f"{ORIGIN}/reads": (404, {}, b"nope"),
        })
        audit = sic.check(URL, fetch=fetch)
        self.assertEqual(audit["inbound_links"]["count"], 0)
        self.assertIn("internal_links", audit["failing_checks"])

    def test_extensionless_parent_catalog_counts_as_internal_link(self):
        pack_url = f"{ORIGIN}/store/packs/revops-icp-enrichment-mcp-pack"
        sitemap = f"<urlset><url><loc>{pack_url}</loc></url></urlset>"
        fetch = healthy_fetch(**{
            pack_url: (200, {}, page(head=f'<link rel="canonical" href="{pack_url}">').encode()),
            f"{ORIGIN}/sitemap.xml": (200, {}, sitemap.encode()),
            f"{ORIGIN}/store/packs/": (200, {}, b"<html><body><div id='root'></div></body></html>"),
            f"{ORIGIN}/store/packs": (200, {}, b'<a href="/store/packs/revops-icp-enrichment-mcp-pack">pack</a>'),
            f"{ORIGIN}/": (200, {}, b"<p>home</p>"),
        })
        audit = sic.check(pack_url, fetch=fetch)
        self.assertTrue(audit["audit_passed"], audit["failing_checks"])
        self.assertEqual(audit["inbound_links"]["pages"], {f"{ORIGIN}/store/packs": 1})

    def test_site_root_counts_links_from_its_other_sitemap_pages(self):
        root = f"{ORIGIN}/"
        sub = f"{ORIGIN}/monitors/rent-drops/"
        sitemap = f"<urlset><url><loc>{root}</loc></url><url><loc>{sub}</loc></url></urlset>"
        fetch = healthy_fetch(**{
            root: (200, {}, page(head=f'<link rel="canonical" href="{root}">').encode()),
            f"{ORIGIN}/sitemap.xml": (200, {}, sitemap.encode()),
            sub: (200, {}, f'<a href="/">home</a><a href="/">pricing</a>'.encode()),
        })
        audit = sic.check(root, fetch=fetch)
        self.assertTrue(audit["audit_passed"], audit["failing_checks"])
        self.assertEqual(audit["inbound_links"]["pages"], {sub: 2})

    def test_site_root_without_links_from_its_pages_fails(self):
        root = f"{ORIGIN}/"
        sub = f"{ORIGIN}/monitors/rent-drops/"
        sitemap = f"<urlset><url><loc>{root}</loc></url><url><loc>{sub}</loc></url></urlset>"
        fetch = healthy_fetch(**{
            root: (200, {}, page(head=f'<link rel="canonical" href="{root}">').encode()),
            f"{ORIGIN}/sitemap.xml": (200, {}, sitemap.encode()),
            sub: (200, {}, b"<p>no link home</p>"),
        })
        audit = sic.check(root, fetch=fetch)
        self.assertEqual(audit["inbound_links"]["count"], 0)
        self.assertIn("internal_links", audit["failing_checks"])

    def test_ping_is_sent_only_when_the_host_serves_the_key(self):
        sent = []

        class R:
            status = 200

            def read(self):
                return b""

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def post(req, timeout=20):
            sent.append(req.data)
            return R()

        ok = sic.indexnow(URL, KEY, healthy_fetch(), post=post)
        self.assertTrue(ok["submitted"])
        self.assertEqual(len(sent), 1)
        self.assertIn(b"gettideline.app", sent[0])

        missing = healthy_fetch(**{f"{ORIGIN}/{KEY}.txt": (404, {}, b"not found")})
        refused = sic.indexnow(URL, KEY, missing, post=post)
        self.assertFalse(refused["submitted"])
        self.assertEqual(len(sent), 1)


SHOP = "https://benthepythondev.gumroad.com"
LISTING = f"{SHOP}/l/dkonga"
NOV_INDEX = "https://public-files.gumroad.com/sitemap/products/monthly/2026/11/sitemap.xml.gz"
NOV_SHARD = "https://public-files.gumroad.com/sitemap/products/monthly/2026/11/sitemap9.xml.gz"


def shop_fetch(**overrides):
    """A seller subdomain whose robots.txt names no sitemap, and an apex that names a dated product sitemap."""
    pages = {
        LISTING: (200, {"Content-Type": "text/html; charset=utf-8"},
                  page(head=f'<link rel="canonical" href="{LISTING}">').encode()),
        f"{SHOP}/robots.txt": (200, {}, b"User-agent: *\nDisallow: /purchases/\n"),
        "https://gumroad.com/robots.txt": (200, {}, f"User-agent: *\nDisallow: /purchases/\n\nSitemap: {NOV_INDEX}\n".encode()),
        NOV_INDEX: (200, {}, f"<sitemapindex><sitemap><loc>{NOV_SHARD}</loc></sitemap></sitemapindex>".encode()),
        NOV_SHARD: (200, {}, f"<urlset><url><loc>{LISTING}</loc></url></urlset>".encode()),
        f"{SHOP}/l/": (404, {}, b"nope"),
        f"{SHOP}/l": (404, {}, b"nope"),
        f"{SHOP}/": (200, {}, f'<a href="{LISTING}?layout=profile">book</a>'.encode()),
    }
    pages.update(overrides)

    def fetch(url):
        if url not in pages:
            raise AssertionError(f"unexpected request: {url}")
        return pages[url]

    return fetch


class TestSellerSubdomainStore(unittest.TestCase):
    def test_seller_subdomain_reads_the_apex_robots_sitemaps(self):
        audit = sic.check(LISTING, fetch=shop_fetch())
        self.assertTrue(audit["sitemap"]["found"], audit["sitemap"])
        self.assertEqual(audit["sitemap"]["sitemap"], NOV_SHARD)
        self.assertNotIn("in_sitemap", audit["failing_checks"])

    def test_profile_link_with_a_query_string_counts_as_internal(self):
        audit = sic.check(LISTING, fetch=shop_fetch())
        self.assertEqual(audit["inbound_links"]["pages"], {f"{SHOP}/": 1})
        self.assertTrue(audit["audit_passed"], audit["failing_checks"])

    def test_parent_catalog_without_trailing_slash_counts_as_internal(self):
        pack_url = "https://getfeedrail.com/store/packs/remote-jobs-mcp-pack"
        origin = "https://getfeedrail.com"
        pages = {
            pack_url: (200, {"Content-Type": "text/html; charset=utf-8"},
                       page(head=f'<link rel="canonical" href="{pack_url}">').encode()),
            f"{origin}/robots.txt": (200, {}, f"User-agent: *\nAllow: /\nSitemap: {origin}/store/sitemap.xml\n".encode()),
            f"{origin}/store/sitemap.xml": (200, {}, f"<urlset><url><loc>{pack_url}</loc></url></urlset>".encode()),
            f"{origin}/store/packs/": (200, {}, b"<html><body><div id='root'></div></body></html>"),
            f"{origin}/store/packs": (200, {}, b'<html><body><a href="/store/packs/remote-jobs-mcp-pack">Pack</a></body></html>'),
            f"{origin}/": (200, {}, b"<html><body>home</body></html>"),
        }
        audit = sic.check(pack_url, fetch=lambda u: pages[u])
        self.assertTrue(audit["audit_passed"], audit["failing_checks"])
        self.assertEqual(audit["inbound_links"]["pages"], {f"{origin}/store/packs": 1})


if __name__ == "__main__":
    unittest.main()
