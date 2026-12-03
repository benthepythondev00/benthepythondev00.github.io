"""The /feeds/ sample normalizers: public fields only, text cut, person names dropped on LinkedIn."""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("build_feeds_samples", os.path.join(ROOT, "scripts", "build_feeds_samples.py"))
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

CAPTURED = "2026-12-03T22:33:43Z"


class RedditRow(unittest.TestCase):
    def test_keeps_public_fields_and_subreddit(self):
        row = build.reddit_row({"id": "1yaap9k", "subreddit": "Python", "author": "silicon_turfsurfer",
                                "title": "Polars for data-heavy datasets", "content": "body text",
                                "score": 83, "num_comments": 38, "permalink": "https://www.reddit.com/r/Python/comments/1yaap9k/",
                                "created_utc": "2026-12-02T17:16:11"}, CAPTURED)
        self.assertEqual(row["platform"], "reddit")
        self.assertEqual(row["community"], "r/Python")
        self.assertEqual(row["url"], "https://www.reddit.com/r/Python/comments/1yaap9k/")
        self.assertEqual(row["score"], 83)
        self.assertEqual(row["captured_at"], CAPTURED)
        self.assertNotIn("raw", row)

    def test_cuts_long_text(self):
        row = build.reddit_row({"id": "x", "content": "a " * 400, "permalink": "https://example.com/x"}, CAPTURED)
        self.assertLessEqual(len(row["body"]), 303)


class ThreadsRow(unittest.TestCase):
    def test_maps_username_and_engagement(self):
        row = build.threads_row({"id": "3928298265058128762", "url": "https://www.threads.com/@openai/post/DaEHnWEkrN6",
                                 "username": "openai", "text": "Introducing GPT-5.6", "likes": 767, "replies": 53,
                                 "posted_at": "2026-06-26T21:34:27+00:00"}, CAPTURED)
        self.assertEqual(row["platform"], "threads")
        self.assertEqual(row["author"], "openai")
        self.assertEqual(row["score"], 767)
        self.assertEqual(row["published_at"], "2026-06-26T21:34:27Z")


class LinkedinRow(unittest.TestCase):
    def test_keeps_company_page_and_drops_person_name(self):
        company = build.linkedin_row({"id": "1", "linkedinUrl": "https://www.linkedin.com/posts/microsoft_x-1",
                                      "content": "Hello", "author": {"name": "Microsoft", "linkedinUrl": "https://www.linkedin.com/company/microsoft"},
                                      "engagement": {"reactions": 427, "comments": 29}, "postedAt": {"date": "2026-11-17T18:08:26.869Z"}}, CAPTURED)
        self.assertEqual(company["author"], "Microsoft")
        self.assertEqual(company["community"], "microsoft")
        self.assertEqual(company["score"], 427)
        person = build.linkedin_row({"id": "2", "linkedinUrl": "https://www.linkedin.com/posts/satya-2", "content": "Hello",
                                     "author": {"name": "Satya Nadella", "linkedinUrl": "https://www.linkedin.com/in/satyanadella/"}}, CAPTURED)
        self.assertEqual(person["author"], "")
        self.assertEqual(person["community"], "")


class Csv(unittest.TestCase):
    def test_header_and_rows(self):
        rows = [build.threads_row({"id": "1", "url": "https://example.com/1", "text": "x, y", "username": "a"}, CAPTURED)]
        out = build.to_csv(rows)
        self.assertTrue(out.startswith(",".join(build.COLUMNS)))
        self.assertEqual(len(out.strip().splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
