import json
import re
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from scripts import relocate_salary_page as page


class SalaryPageTests(unittest.TestCase):
    def test_build(self):
        payload = page.build()
        html = payload['custom_html']
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.+?)</script>', html)[1])
        self.assertEqual(schema['url'], page.STORE + '/' + payload['slug'])
        self.assertEqual(schema['offers']['price'], '0')
        self.assertLessEqual(len(payload['seo_title']), 70)
        self.assertLessEqual(len(payload['seo_description']), 320)
        self.assertEqual(re.findall(r'<a href="([^"]+)"', html), [page.OFFER]*2)
        self.assertNotIn('github.io', html)
        self.assertNotIn('Synthetic Recruiting Ops Record', html)

    def setUp(self):
        self.product = {'name': 'Relocate.me Jobs Ops Pack', 'short_url': page.OFFER,
                        'published': True, 'price': 7900, 'currency': 'usd', 'sales_count': 0}

    def test_existing_slug_stops_before_preview(self):
        with patch.object(page, 'api', side_effect=[
            {'product': self.product}, {'profile_url': page.STORE}, {'pages': [{'slug': page.SLUG}]}
        ]) as api, self.assertRaisesRegex(SystemExit, 'No overwrite'):
            page.preflight(page.build())
        self.assertEqual(api.call_count, 3)

    def test_sanitized_or_unindexable_page_cannot_publish(self):
        for robots, stripped in [('noindex', False), ('', True)]:
            with self.subTest(robots=robots, stripped=stripped), patch.object(page, 'urlopen') as http, \
                    patch.object(page, 'api') as api, patch.object(sys, 'argv', ['script', '--apply']):
                home = http.return_value
                home.__enter__.return_value.headers.get_all.return_value = [robots]
                http.side_effect = [home, HTTPError('url', 404, 'missing', {}, None)]
                api.side_effect = [{'product': self.product}, {'profile_url': page.STORE}, {'pages': []},
                                   {'custom_html': 'stripped' if stripped else page.build()['custom_html'],
                                    'sanitization_report': {'total_removed': 2 if stripped else 0}}]
                with self.assertRaisesRegex(SystemExit, 'Release held'):
                    page.main()
                self.assertEqual(api.call_count, 4)
                self.assertEqual(api.call_args.args[0], 'user/preview_custom_html')


if __name__ == '__main__':
    unittest.main()
