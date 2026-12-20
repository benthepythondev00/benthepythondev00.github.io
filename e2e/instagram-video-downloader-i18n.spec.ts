// Instagram Video Downloader Ops Pack localization: static Markdown, JSON-LD, hreflang
// and store listing drafts served by the site build. @live tests only read relative URLs
// and submit nothing.
import { expect, test } from '@playwright/test'
import { execFileSync } from 'node:child_process'
import path from 'node:path'

const ROOT = '/products/instagram-video-downloader-ops-pack'
const I18N = `${ROOT}/i18n`
const PRODUCT = 'https://benthepythondev.gumroad.com/l/hngpcu'
const LOCALES: Record<string, string> = {
  en: 'en',
  de: 'de',
  es: 'es',
  fr: 'fr',
  'pt-BR': 'pt-br',
  ja: 'ja',
  ko: 'ko',
}
const SLUGS = ['en', 'de', 'es', 'fr', 'pt-br', 'ja', 'ko']
const STORE_LOCALES = ['en', 'de', 'es', 'fr', 'pt-BR', 'ja', 'ko']

test.describe('Instagram Video Downloader Ops Pack localization assets', () => {
  test('@live localized landing, store listing, llms and JSON-LD files answer 200', async ({ request }) => {
    for (const slug of SLUGS) {
      const landing = await request.get(`${I18N}/landing/${slug}.md`)
      expect(landing.status(), `landing/${slug}.md`).toBe(200)
      const landingText = await landing.text()
      expect(landingText).toContain('400')
      expect(landingText).toContain('59 USD')
      expect(landingText).toContain('review_workflow.json')

      const llms = await request.get(`${I18N}/llms/${slug}.txt`)
      expect(llms.status(), `llms/${slug}.txt`).toBe(200)
      const llmsText = await llms.text()
      expect(llmsText).toContain('locale: ')
      expect(llmsText).toContain('START_HERE.md')

      const jsonld = await request.get(`${I18N}/jsonld/${slug}.json`)
      expect(jsonld.status(), `jsonld/${slug}.json`).toBe(200)
      const graph = JSON.parse(await jsonld.text())
      const nodes = new Map<string, any>(graph['@graph'].map((node: any) => [node['@type'], node]))
      expect(nodes.get('SoftwareApplication').offers.price).toBe('59')
      expect(nodes.get('SoftwareApplication').offers.priceCurrency).toBe('USD')
      expect(nodes.get('FAQPage').mainEntity).toHaveLength(5)
      expect(nodes.get('HowTo').step).toHaveLength(5)
      expect(graph['@graph'].some((node: any) => node['@type'] === 'Product')).toBe(false)
    }
    for (const locale of STORE_LOCALES) {
      const listing = await request.get(`${I18N}/store-listings/${locale}.md`)
      expect(listing.status(), `store-listings/${locale}.md`).toBe(200)
      const text = await listing.text()
      expect(text).toContain(`${PRODUCT}?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=${locale}`)
      expect(text).toContain('400')
      expect(text).not.toContain('PLAYBOOK.md')
    }
    for (const rel of ['README.md', 'llms.txt', 'i18n/README.md', 'i18n/hreflang.json', 'i18n/sitemap-hreflang.xml']) {
      const res = await request.get(`${ROOT}/${rel}`)
      expect(res.status(), rel).toBe(200)
    }
  })

  test('@live every locale states the same documented kit facts and checkout attribution', async ({ request }) => {
    const mapping = JSON.parse(await (await request.get(`${I18N}/hreflang.json`)).text())
    expect(Object.keys(mapping.alternates).sort()).toEqual(
      ['de', 'en', 'es', 'fr', 'ja', 'ko', 'pt-BR', 'x-default'].sort(),
    )
    for (const [locale, slug] of Object.entries(LOCALES)) {
      const res = await request.get(`${I18N}/landing/${slug}.md`)
      expect(res.status()).toBe(200)
      const text = await res.text()
      const checkout = `${PRODUCT}?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=${locale}`
      expect(text, locale).toContain(checkout)
      for (const fact of ['400', '10%', '+20%', '-25%', 'expected.csv', 'review_queue.csv', 'time_budget.csv', 'START_HERE.md', 'review_workflow.json', 'observations.csv', '250 USD']) {
        expect(text, `${locale} missing ${fact}`).toContain(fact)
      }
      expect(text, `${locale} em dash`).not.toContain('\u2014')
      expect(text, `${locale} en dash`).not.toContain('\u2013')
    }
    const sitemap = await (await request.get(`${I18N}/sitemap-hreflang.xml`)).text()
    expect((sitemap.match(/<url>/g) || []).length).toBe(7)
    expect((sitemap.match(/xhtml:link/g) || []).length).toBe(56)
    expect(sitemap).toContain('hreflang="pt-BR"')
    expect(sitemap).toContain('hreflang="x-default"')
  })

  test('builder and sample verifier pass against the committed files', () => {
    const root = process.cwd()
    const asset = path.join(root, 'products', 'instagram-video-downloader-ops-pack')
    const check = execFileSync('python3', ['scripts/build_i18n_docs.py', '--check'], { cwd: asset, encoding: 'utf8' })
    expect(JSON.parse(check).changed).toBe(0)
    const sample = execFileSync('python3', ['scripts/verify_sample.py'], { cwd: asset, encoding: 'utf8' })
    expect(JSON.parse(sample)).toEqual({
      rows: 4,
      flags: 2,
      flag_percents: [20.0, -25.0],
      default_net_usd: 0.0,
      example_net_usd: 250.0,
    })
  })
})
