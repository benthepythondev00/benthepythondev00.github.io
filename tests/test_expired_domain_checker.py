import unittest
from argparse import Namespace
from unittest.mock import patch

from scripts import expired_domain_checker as tool


class TestPublishing(unittest.TestCase):
    def setUp(self):
        self.html = tool.build()
        self.plan = dict(tool.FIELDS, custom_html=self.html)
        self.args = Namespace(offline=False, publish=tool.hashlib.sha256(self.html.encode()).hexdigest(), output=None)
        self.pages = []
        self.created = []

    def store(self, path, data=None):
        if path == tool.PRODUCT:
            return dict(product=dict(name='Expired Domains Ops Pack', published=True,
                                     short_url=tool.OFFER, price=5900, currency='usd'))
        if path == '/pages?metadata_only=true':
            return dict(pages=self.pages)
        if path == '/user/preview_custom_html':
            return dict(custom_html=self.html, sanitization_report={'removed_tags': [], 'removed_attributes': []})
        if path == '/pages':
            self.created.append(data)
            return dict(page=data)
        self.assertEqual(path, '/pages/' + tool.SLUG + '?source_only=true')
        return dict(page=dict(self.plan, url=tool.STORE + '/' + tool.SLUG))

    def publish(self, allowed=True):
        with patch.object(tool, 'api', self.store), patch.object(tool, 'indexable_store', return_value=allowed):
            tool.run(self.args)

    def test_refuses_unindexable_host(self):
        with self.assertRaisesRegex(SystemExit, 'excludes'):
            self.publish(False)
        self.assertFalse(self.created)

    def test_refuses_duplicate_or_changed_preview(self):
        self.pages.append(dict(slug='other', title='Expired domain price checker'))
        with self.assertRaisesRegex(SystemExit, 'duplicate'):
            self.publish()
        self.pages.clear()
        self.args.publish = 'different'
        with self.assertRaisesRegex(SystemExit, 'changed'):
            self.publish()
        self.assertFalse(self.created)

    def test_create_exactly_once_and_dry_run_never_writes(self):
        self.publish()
        self.assertEqual(self.created, [self.plan])
        self.args.publish = None
        self.publish()
        self.assertEqual(self.created, [self.plan])
