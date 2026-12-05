"""The retirement rule: canonical to the owned page, else noindex, and never in sitemap.xml again."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import retire_stale_copies as R  # noqa: E402

HEAD = ('<html><head><link rel="canonical" href="https://benthepythondev00.github.io/x.html">'
        '<meta name="robots" content="index,follow" /></head></html>')


class RetireHtml(unittest.TestCase):
    def test_canonical_points_at_the_owned_page(self):
        out = R.retire_html(HEAD, "https://listingrail.com/guides/x/")
        self.assertIn('<link rel="canonical" href="https://listingrail.com/guides/x/">', out)
        self.assertIn('content="index,follow"', out)

    def test_noindex_when_no_owned_page(self):
        out = R.retire_html(HEAD, None)
        self.assertIn('content="noindex,follow"', out)
        self.assertIn('href="https://benthepythondev00.github.io/x.html"', out)

    def test_noindex_is_added_when_the_page_has_no_robots_meta(self):
        out = R.retire_html('<head><link rel="canonical" href="https://benthepythondev00.github.io/x.html"></head>', None)
        self.assertIn('<meta name="robots" content="noindex,follow">', out)


class PruneSitemap(unittest.TestCase):
    XML = ('<urlset><url>\n<loc>https://benthepythondev00.github.io/api-kits/</loc>\n</url>'
           '<url>\n<loc>https://benthepythondev00.github.io/custom.html</loc>\n</url></urlset>')

    def test_retired_url_leaves_and_kept_url_stays(self):
        out = R.prune_sitemap(self.XML)
        self.assertNotIn("/api-kits/", out)
        self.assertIn("https://benthepythondev00.github.io/custom.html", out)


class KeptBoards(unittest.TestCase):
    XML = ('<urlset><url>\n<loc>https://benthepythondev00.github.io/jobs-in-germany/</loc>\n</url>'
           '<url>\n<loc>https://benthepythondev00.github.io/jobs-in-denmark/</loc>\n</url></urlset>')

    def test_both_kept_jobs_boards_stay_in_the_sitemap(self):
        self.assertEqual(R.sitemap_problems(self.XML), [])

    def test_a_batch_that_drops_a_kept_jobs_board_fails(self):
        dropped = self.XML.replace("https://benthepythondev00.github.io/jobs-in-denmark/", "")
        self.assertIn("/jobs-in-denmark/", " ".join(R.sitemap_problems(dropped)))

    def test_kept_jobs_board_pages_exist(self):
        for path in R.KEPT:
            self.assertTrue(R.page_of(path).is_file(), path)


class Rule(unittest.TestCase):
    def test_every_retired_page_exists_and_has_one_action(self):
        self.assertEqual(set(R.CANONICAL) & set(R.NOINDEX), set())
        for path in R.RETIRED:
            self.assertTrue(R.page_of(path).is_file(), path)

    def test_canonical_targets_are_on_the_owned_host(self):
        for path, url in R.CANONICAL.items():
            self.assertTrue(url.startswith("https://listingrail.com/"), path)

    def test_check_is_clean_in_this_checkout(self):
        self.assertEqual(R.problems(), [])


if __name__ == "__main__":
    unittest.main()
