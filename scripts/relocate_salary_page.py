"""Build the standalone Gumroad page. Preview never mutates the storefront."""
import argparse
import base64
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'tools/relocate-me-jobs-ops-pack'
FONTS = ROOT / 'oss/relocate-me-jobs-ops-pack/fonts'
STORE = 'https://benthepythondev.gumroad.com'
SLUG = 'tool-relocate-me-jobs-ops-pack'
OFFER = STORE + '/l/pnjpnt'
TITLE = 'Salary Change Calculator for Job Postings | Compare CSV Snapshots'
DESCRIPTION = ('Compare salary increases and cuts by job ID and currency. Paste a CSV, '
               'set a review threshold and copy flagged changes. Try five fictional roles.')


def build():
    def read(name):
        return (SOURCE / name).read_text(encoding='utf-8')

    css = read('page.css')
    for key, name in [('PLEX', 'ibm-plex-sans'), ('SPACE', 'space-grotesk')]:
        font = (FONTS / (name + '-var.woff2')).read_bytes()
        css = css.replace('{{' + key + '}}', base64.b64encode(font).decode('ascii'))
    css += '\n/*' + read('OFL-ibmplexsans.txt') + read('OFL-spacegrotesk.txt') + '*/'
    sample = json.dumps(read('sample.csv')).replace('<', r'\u003c')
    fragment = (read('page.html.in').replace('{{STYLES}}', css)
                .replace('{{COMPARE}}', read('compare.js')).replace('{{APP}}', read('app.js'))
                .replace('{{SAMPLE}}', sample))
    if len(fragment) > 500000 or '{{' in fragment or OFFER not in fragment:
        raise ValueError('Check page size, markup and offer')
    return dict(title='Salary change calculator', slug=SLUG, custom_html=fragment,
                seo_title=TITLE, seo_description=DESCRIPTION)


def api(path, body=None):
    token = (Path.home() / '.secrets/gumroad-token.txt').read_text().strip()
    req = Request('https://api.gumroad.com/v2/' + path,
                  data=json.dumps(body).encode() if body is not None else None,
                  headers={'X-IE-Probe': '1', 'Authorization': 'Bearer ' + token,
                           'Content-Type': 'application/json', 'Accept': 'application/json'})
    with urlopen(req, timeout=30) as response:
        result = json.load(response)
    if not result.get('success'):
        raise SystemExit('Gumroad rejected ' + path + ': ' + str(result.get('message'))[:180])
    return result


def preflight(payload):
    product = api('products/8-ajWHxTWOxXA4KNj21m9Q==')['product']
    if (product['name'], product['short_url'], product['published'], product['currency'],
        product['price']) != ('Relocate.me Jobs Ops Pack', OFFER, True, 'usd', 7900):
        raise SystemExit('Unexpected product or price. Stop and recheck the plan.')
    if api('user/custom_html')['profile_url'].rstrip('/') != STORE:
        raise SystemExit('Wrong storefront')
    pages = api('pages?metadata_only=true')['pages']
    if any(p['slug'] == SLUG or p['title'] == payload['title'] for p in pages):
        raise SystemExit('Existing page. No overwrite.')
    headers = {'X-IE-Probe': '1'}
    with urlopen(Request(STORE + '/', headers=headers), timeout=15) as response:
        robots = ','.join(response.headers.get_all('X-Robots-Tag', []))
    try:
        with urlopen(Request(STORE + '/' + SLUG, headers=headers), timeout=15):
            raise SystemExit('Public path already in use')
    except HTTPError as exc:
        if exc.code != 404:
            raise
    preview = api('user/preview_custom_html', {'custom_html': payload['custom_html']})
    html = preview['custom_html']
    blockers = []
    if 'noindex' in robots.lower():
        blockers.append('storefront noindex')
    if preview['sanitization_report']['total_removed']:
        blockers.append('sanitizer removed markup')
    for marker in ('GTM-PQG7BMFT', '/api/public/capture/widget.js', OFFER, 'application/ld+json'):
        if marker not in html:
            blockers.append('missing ' + marker)
    print(json.dumps(dict(product=product['name'], price_usd=79, published=True,
                          sales=product['sales_count'], existing_pages=len(pages), target_status=404,
                          removed=preview['sanitization_report']['total_removed'], blockers=blockers)))
    return html, blockers


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--build', action='store_true')
    mode.add_argument('--dry-run', action='store_true')
    mode.add_argument('--apply', action='store_true', help='Create only after ship approval and all gates')
    parser.add_argument('--output', type=Path, help='Local HTML for browser review')
    args = parser.parse_args()
    payload = build()
    html = payload['custom_html']
    if not args.build:
        html, blockers = preflight(payload)
    if args.output:
        args.output.write_text('<!doctype html><html lang="en"><meta charset="utf-8">'
                               '<meta name="viewport" content="width=device-width, initial-scale=1">'
                               '<title>' + TITLE + '</title><body>' + html + '</body></html>', encoding='utf-8')
    if args.apply:
        if blockers:
            raise SystemExit('Release held. No page created.')
        page = api('pages', payload)['page']
        if page['slug'] != SLUG or api('pages/' + SLUG)['page']['custom_html'] != html:
            raise SystemExit('Page readback mismatch. Inspect before any retry.')
        print('Created. Public indexing and attribution checks still required.')


if __name__ == '__main__':
    main()
