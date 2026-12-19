"""Build the Gumroad standalone page. Default is read-only plus non-publishing preview."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SOURCE = Path(__file__).resolve().parents[1] / 'products/expired-domains-ops-pack/checker'
STORE = 'https://benthepythondev.gumroad.com'
SLUG = 'expired-domain-price-checker'
OFFER = STORE + '/l/yvjml'
PRODUCT = '/products/QluxUGz6D7bPaU89O9I6_w%3D%3D'
FIELDS = dict(slug=SLUG, title='Expired domain price checker',
              seo_title='Free Expired Domain Price Checker | CSV Watchlist',
              seo_description='Paste auction prices to compare the last two observations per domain, flag drops within budget and copy a shortlist. Try the free sample without signing in.')


def build():
    source = (SOURCE / 'page.txt').read_text()
    for name in ['style.css', 'prices.js', 'app.js']:
        key = 'STYLES' if name == 'style.css' else Path(name).stem.upper()
        source = source.replace('/* ' + key + ' */', (SOURCE / name).read_text())
    return source


def api(path, data=None):
    token = os.environ.get('GUMROAD_TOKEN') or (Path.home() / '.secrets/gumroad-token.txt').read_text().strip()
    body = urlencode(data).encode() if data else None
    headers = {'Authorization': 'Bearer ' + token, 'X-IE-Probe': '1'}
    try:
        with urlopen(Request('https://api.gumroad.com/v2' + path, body, headers), timeout=35) as response:
            result = json.load(response)
    except HTTPError as error:
        raise SystemExit(f'Gumroad {path} returned {error.code}') from None
    if not result.get('success'):
        raise SystemExit('Gumroad rejected ' + path)
    return result


def offer():
    p = api(PRODUCT)['product']
    current = {k: p.get(k) for k in ('name', 'short_url', 'published', 'currency', 'price')}
    if current != dict(name='Expired Domains Ops Pack', short_url=OFFER, published=True, currency='usd', price=5900):
        raise SystemExit('Offer differs from reviewed plan.')
    print('1 published offer, USD 59 unchanged. Sales:', p.get('sales_count'))


def indexable_store():
    request = Request(STORE + '/', headers={'X-IE-Probe': '1', 'Cache-Control': 'no-cache'})
    with urlopen(request, timeout=25) as response:
        robots = ','.join(response.headers.get_all('X-Robots-Tag', []))
        if response.status != 200 or response.url != STORE + '/':
            raise SystemExit('Storefront unavailable or redirected.')
    print('Storefront X-Robots-Tag:', robots or 'absent')
    return 'noindex' not in robots.lower() and 'none' not in robots.lower()


def run(args):
    source = build()
    if args.offline:
        if not args.output:
            raise SystemExit('Specify an output path for the local build.')
        args.output.write_text(source)
        return
    offer()
    allowed = indexable_store()
    pages = api('/pages?metadata_only=true')['pages']
    for page in pages:
        if page['slug'] == SLUG or 'expired domain' in page['title'].lower():
            raise SystemExit('Possible duplicate: ' + page['slug'] + '. No changes.')
    print(len(pages), 'standalone pages. Plan: create 1 at', STORE + '/' + SLUG)
    preview = api('/user/preview_custom_html', {'custom_html': source})
    html = preview['custom_html']
    report = preview['sanitization_report']
    print('Sanitizer:', str(report)[:350])
    if args.output:
        args.output.write_text(html)
    if any(report.get(k) for k in ('removed_tags', 'removed_attributes')) or OFFER not in html:
        raise SystemExit('Review sanitizer changes before shipping.')
    digest = hashlib.sha256(html.encode()).hexdigest()
    print('Preview SHA256', digest)
    if not args.publish:
        print('Dry run. No store mutations.')
        return
    if not allowed:
        raise SystemExit('Gumroad still excludes standalone pages from search. No changes.')
    if args.publish != digest:
        raise SystemExit('Preview changed. Re-test before publishing.')
    expected = dict(FIELDS, custom_html=html)
    created = api('/pages', dict(FIELDS, custom_html=source))['page']
    if created['slug'] != SLUG:
        raise SystemExit('Unexpected page slug. Inspect the created page.')
    saved = api('/pages/' + SLUG + '?source_only=true')['page']
    if any(saved.get(k) != v for k, v in expected.items()) or saved['url'] != STORE + '/' + SLUG:
        raise SystemExit('Published page differs from preview. Review before recording.')
    offer()
    print('Store readback matched. Verify public wrapper and embedded page:', saved['url'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--offline', action='store_true')
    mode.add_argument('--dry-run', action='store_true')
    mode.add_argument('--publish', metavar='REVIEWED_SHA256')
    parser.add_argument('--output', type=Path)
    run(parser.parse_args())
