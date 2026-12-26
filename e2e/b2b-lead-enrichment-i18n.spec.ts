// B2B enrichment coverage review (manual kit) localized buyer pages:
// static HTML pages for en/de/es/fr/pt-BR/ja/ko. @live tests only read relative URLs,
// never submit a form and never follow a checkout link to Gumroad.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const BASE = '/i18n-b2b-lead-enrichment-ops-pack/'
const SITE = 'https://benthepythondev00.github.io'
const PRODUCT = 'https://benthepythondev.gumroad.com/l/rdpjif'
const UTM = 'utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content='
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

const LOCALE_ORDER = ['en', 'de', 'es', 'fr', 'pt-BR', 'ja', 'ko'] as const
type Locale = (typeof LOCALE_ORDER)[number]
const DIRS: Record<Locale, string> = {
  en: 'en',
  de: 'de',
  es: 'es',
  fr: 'fr',
  'pt-BR': 'pt-br',
  ja: 'ja',
  ko: 'ko',
}
const LOCALE_DATA: Record<string, any> = JSON.parse(
  fs.readFileSync(path.join(process.cwd(), 'i18n-b2b-lead-enrichment-ops-pack', 'locales.json'), 'utf8'),
)
const STORE_DATA: Record<string, any> = JSON.parse(
  fs.readFileSync(path.join(process.cwd(), 'i18n-b2b-lead-enrichment-ops-pack', 'store-listings.json'), 'utf8'),
)

const routeFor = (code: Locale) => (code === 'en' ? BASE : `${BASE}${DIRS[code]}/`)
const urlFor = (code: Locale) => `${SITE}${routeFor(code)}`
const checkoutFor = (code: Locale) =>
  code === 'en' ? `${PRODUCT}?${UTM}en` : STORE_DATA[code].checkout_url

function watchErrors(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console: ${msg.text()}`)
  })
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`))
  page.on('response', (res) => {
    if (res.status() >= 400) errors.push(`${res.status()} ${res.url()}`)
  })
  return errors
}

const frame = (page: Page) =>
  page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(null)))))

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await frame(page)
  const file = path.join(SHOTS, `${name}.png`)
  for (let attempt = 1; ; attempt++) {
    try {
      await page.screenshot({ path: file, fullPage: true })
      break
    } catch (e) {
      if (attempt === 4) throw e
      await page.waitForTimeout(400 * attempt)
      await frame(page)
    }
  }
}

const stripSpace = (text: string) => text.replace(/[\s\u00a0\u202f]+/g, '')
const digits = (text: string) => text.replace(/[\s.,\u00a0\u202f]/g, '')

test.describe('B2B enrichment manual kit localized buyer pages', () => {
  for (const code of LOCALE_ORDER) {
    test(`@live ${code} buyer page has canonical metadata, sample, hreflang mesh and tracked CTA`, async ({ page }) => {
      const errors = watchErrors(page)
      const loc = LOCALE_DATA[code]
      const route = routeFor(code)
      const res = await page.goto(route)
      expect(res?.status()).toBe(200)
      await page.evaluate(() => document.fonts.ready)

      await expect(page).toHaveTitle(loc.meta_title)
      await expect(page.locator('html')).toHaveAttribute('lang', loc.hreflang)
      await expect(page.locator('meta[name="description"]')).toHaveAttribute('content', loc.meta_description)
      await expect(page.locator('link[rel="canonical"]')).toHaveAttribute('href', urlFor(code))
      await expect(page.locator('link[rel="alternate"][hreflang]')).toHaveCount(8)
      for (const other of LOCALE_ORDER) {
        await expect(page.locator(`link[rel="alternate"][hreflang="${other}"]`)).toHaveAttribute('href', urlFor(other))
      }
      await expect(page.locator('link[rel="alternate"][hreflang="x-default"]')).toHaveAttribute('href', urlFor('en'))
      await expect(page.locator('h1')).toHaveCount(1)
      await expect(page.locator('meta[property="og:url"]')).toHaveAttribute('content', urlFor(code))

      // Visible reciprocal language switcher links to all seven pages and marks the current one.
      const langLinks = await page.locator('nav.lang-switch a[hreflang]').evaluateAll((links) =>
        links.map((link) => ({
          hreflang: link.getAttribute('hreflang'),
          path: new URL((link as HTMLAnchorElement).href).pathname,
          current: link.getAttribute('aria-current'),
        })),
      )
      expect(langLinks.map((item) => item.hreflang).sort()).toEqual([...LOCALE_ORDER].sort())
      for (const item of langLinks) {
        expect(item.path).toBe(routeFor(item.hreflang as Locale))
        expect(item.current === 'page').toBe(item.hreflang === code)
      }

      // Visible buyer terms, $129 price, manual-kit limits and Partner list 1 sample.
      const bodyText = (await page.locator('body').innerText()).replace(/\s+/g, ' ')
      const flatBody = stripSpace(bodyText)
      expect(digits(bodyText)).toContain('129')
      expect(digits(bodyText)).toContain('1000')
      expect(digits(bodyText)).toContain('500')
      expect(bodyText).toContain('Partner list 1')
      expect(bodyText).toContain('START-HERE')
      expect(bodyText).toContain('review_workflow.json')
      expect(bodyText).toContain('expected.csv')
      expect(bodyText).toContain('observations.csv')
      expect(bodyText).toMatch(/10\s?%/)
      expect(bodyText).toMatch(/\+20\s?%/)
      expect(bodyText).toMatch(/-25\s?%/)
      for (const expected of [loc.price_display, loc.cta_label, loc.hero_notes, loc.honest_limits, ...loc.whats_inside]) {
        expect(flatBody).toContain(stripSpace(expected))
      }
      for (const faq of loc.faqs) {
        expect(flatBody).toContain(stripSpace(faq.q))
        expect(flatBody).toContain(stripSpace(faq.a))
      }
      const sampleTable = page.locator('table').filter({ hasText: '400' }).first()
      await expect(sampleTable).toBeVisible()
      const sampleText = (await sampleTable.innerText()).replace(/\s+/g, ' ')
      for (const fact of ['400', '480', '360', '+20', '-25', '0']) {
        expect(sampleText).toContain(fact)
      }

      // Embedded JSON-LD graph is complete and has no bare Product entity.
      const ldBlocks = await page.locator('script[type="application/ld+json"]').allTextContents()
      expect(ldBlocks).toHaveLength(1)
      const graph = JSON.parse(ldBlocks[0])['@graph']
      const byType = new Map<string, any>(graph.map((node: any) => [node['@type'], node]))
      expect(new Set(byType.keys())).toEqual(new Set(['WebPage', 'SoftwareApplication', 'FAQPage', 'HowTo', 'BreadcrumbList']))
      expect(byType.get('SoftwareApplication').offers.price).toBe('129')
      expect(byType.get('SoftwareApplication').offers.priceCurrency).toBe('USD')
      expect(byType.get('SoftwareApplication').offers.url).toBe(checkoutFor(code))
      expect(byType.get('FAQPage').mainEntity).toHaveLength(5)
      expect(byType.get('HowTo').step).toHaveLength(4)
      for (const node of graph) expect(node.inLanguage).toBe(loc.hreflang)

      // Every checkout link carries the tracked Gumroad URL for this locale.
      const checkoutHrefs = await page.locator('a[data-gumroad]').evaluateAll((links) =>
        links.map((link) => (link as HTMLAnchorElement).href),
      )
      expect(checkoutHrefs.length).toBeGreaterThan(0)
      for (const href of checkoutHrefs) expect(href).toBe(checkoutFor(code))

      // Every local link and asset on the page resolves with HTTP 200.
      const localHrefs = await page.evaluate(() => {
        const urls = new Set<string>()
        for (const el of Array.from(document.querySelectorAll('a[href], link[href], script[src], img[src]'))) {
          const raw = el.getAttribute('href') || el.getAttribute('src') || ''
          if (!raw || raw.startsWith('#')) continue
          const url = new URL(raw, location.href)
          if (url.origin !== location.origin) continue
          if (url.pathname === location.pathname && !url.search) continue
          urls.add(url.toString())
        }
        return Array.from(urls)
      })
      for (const href of localHrefs) {
        const response = await page.request.get(href)
        expect(response.status(), href).toBe(200)
      }

      // No sideways overflow at any tested width, including dark mode on phone and desktop.
      for (const width of [375, 390, 430, 768, 1024, 1440]) {
        await page.setViewportSize({ width, height: width < 500 ? 844 : 900 })
        expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
      }
      for (const width of [390, 1440]) {
        await page.emulateMedia({ colorScheme: 'dark' })
        await page.setViewportSize({ width, height: width < 500 ? 844 : 900 })
        expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
      }
      await page.emulateMedia({ colorScheme: 'light' })

      // Phone layout: the primary checkout CTA is inside the viewport and not clipped, controls are tappable.
      await page.setViewportSize({ width: 390, height: 844 })
      await page.evaluate(() => window.scrollTo(0, 0))
      await page.evaluate(() => document.fonts.ready)
      const ctaBoxes = await page.locator('a[data-gumroad]').evaluateAll((links) =>
        links.map((link) => {
          const el = link as HTMLElement
          const rect = el.getBoundingClientRect()
          const style = getComputedStyle(el)
          return {
            left: rect.left,
            top: rect.top,
            right: rect.right,
            bottom: rect.bottom,
            width: rect.width,
            height: rect.height,
            visible: style.visibility !== 'hidden' && style.display !== 'none' && rect.width > 0 && rect.height > 0,
            hit:
              document.elementFromPoint(
                Math.min(window.innerWidth - 1, Math.max(0, rect.left + rect.width / 2)),
                Math.min(window.innerHeight - 1, Math.max(0, rect.top + rect.height / 2)),
              )?.closest('a[data-gumroad]') === el,
          }
        }),
      )
      const visibleCta = ctaBoxes.find(
        (box) => box.visible && box.top >= 0 && box.bottom <= 844 && box.left >= 0 && box.right <= 390 && box.hit,
      )
      expect(visibleCta, `${code} has no checkout CTA visible above the fold at 390px`).toBeTruthy()
      expect(visibleCta!.height).toBeGreaterThanOrEqual(44)
      const smallControls = await page.evaluate(() => {
        const small: string[] = []
        for (const el of Array.from(document.querySelectorAll('a[href], button, summary, input, select, textarea'))) {
          const html = el as HTMLElement
          const rect = html.getBoundingClientRect()
          const style = getComputedStyle(html)
          if (style.display === 'none' || style.visibility === 'hidden' || rect.width === 0 || rect.height === 0) continue
          if (rect.height < 24 || rect.width < 24) small.push(`${html.tagName.toLowerCase()} ${(html.textContent || '').trim().slice(0, 30)} ${rect.width}x${rect.height}`)
        }
        return small
      })
      expect(smallControls, `${code} phone controls under 24px`).toEqual([])

      // Screenshots for visual review at desktop and phone widths.
      await page.setViewportSize({ width: 390, height: 844 })
      await shot(page, `b2b-lead-enrichment-${DIRS[code]}-390`)
      await page.setViewportSize({ width: 1440, height: 900 })
      await shot(page, `b2b-lead-enrichment-${DIRS[code]}-1440`)
      expect(errors).toEqual([])
    })
  }

  test('@live attribution captures gclid/utm, decorates checkout links and emits pricing_view and checkout_start', async ({ page }) => {
    const errors = watchErrors(page)
    const route = routeFor('de')
    const query = '?gclid=qa-gclid-1&utm_source=qa_source&utm_medium=qa_med&utm_campaign=qa_camp&utm_term=qa_term&utm_content=qa_content'
    await page.goto(route + query)

    const captured = await page.evaluate(() => (window as any).IEAttrib?.get?.())
    expect(captured).toMatchObject({
      gclid: 'qa-gclid-1',
      utm_source: 'qa_source',
      utm_medium: 'qa_med',
      utm_campaign: 'qa_camp',
      utm_term: 'qa_term',
      utm_content: 'qa_content',
    })

    const hrefs = await page.locator('a[data-gumroad]').evaluateAll((links) =>
      links.map((link) => (link as HTMLAnchorElement).href),
    )
    expect(hrefs.length).toBeGreaterThan(0)
    for (const href of hrefs) {
      const url = new URL(href)
      expect(url.hostname).toBe('benthepythondev.gumroad.com')
      expect(url.searchParams.get('gclid')).toBe('qa-gclid-1')
      expect(url.searchParams.get('utm_source')).toBe('qa_source')
      expect(url.searchParams.get('utm_medium')).toBe('qa_med')
      expect(url.searchParams.get('utm_campaign')).toBe('qa_camp')
      expect(url.searchParams.get('utm_term')).toBe('qa_term')
      expect(url.searchParams.get('utm_content')).toBe('qa_content')
    }

    const events = await page.evaluate(() => (window as any).dataLayer || [])
    const pricingView = events.find((event: any) => event.event === 'pricing_view')
    expect(pricingView).toMatchObject({
      event: 'pricing_view',
      locale: 'de',
      product: 'b2b-lead-enrichment-ops-pack',
      price: 129,
      currency: 'USD',
      gclid: 'qa-gclid-1',
      utm_source: 'qa_source',
    })
    expect(typeof pricingView.session_id).toBe('string')

    await page.evaluate(() => {
      document.querySelectorAll('a[data-gumroad]').forEach((link) => {
        link.addEventListener('click', (event) => event.preventDefault(), { capture: true })
      })
    })
    await page.locator('a[data-gumroad]').first().click()
    const afterClick = await page.evaluate(() => (window as any).dataLayer || [])
    const checkoutStart = afterClick.find((event: any) => event.event === 'checkout_start')
    expect(checkoutStart).toMatchObject({
      event: 'checkout_start',
      locale: 'de',
      product: 'b2b-lead-enrichment-ops-pack',
      price: 129,
      currency: 'USD',
      session_id: pricingView.session_id,
      gclid: 'qa-gclid-1',
    })

    // Attribution persists to a later page view without query params on the same origin.
    await page.goto(route)
    const persisted = await page.evaluate(() => (window as any).IEAttrib?.get?.())
    expect(persisted).toMatchObject({ gclid: 'qa-gclid-1', utm_source: 'qa_source', utm_campaign: 'qa_camp' })
    const persistedHref = await page.locator('a[data-gumroad]').first().getAttribute('href')
    expect(persistedHref).toContain('gclid=qa-gclid-1')
    expect(persistedHref).toContain('utm_source=qa_source')
    expect(errors).toEqual([])
  })

  test('@live attribution keeps URL-query fallback working when cookies and storage are blocked', async ({ browser }) => {
    const context = await browser.newContext()
    await context.addInitScript(() => {
      try {
        Object.defineProperty(document, 'cookie', { configurable: true, get: () => '', set: () => {} })
      } catch {}
      try {
        Storage.prototype.setItem = function () {
          throw new Error('storage blocked')
        }
        Storage.prototype.getItem = function () {
          return null
        }
      } catch {}
    })
    const page = await context.newPage()
    const errors = watchErrors(page)
    await page.goto(routeFor('ja') + '?gclid=cookie-blocked&utm_source=blocked_source&utm_campaign=blocked_camp')
    const captured = await page.evaluate(() => (window as any).IEAttrib?.get?.())
    expect(captured).toMatchObject({
      gclid: 'cookie-blocked',
      utm_source: 'blocked_source',
      utm_campaign: 'blocked_camp',
    })
    const href = await page.locator('a[data-gumroad]').first().getAttribute('href')
    expect(href).toContain('gclid=cookie-blocked')
    expect(href).toContain('utm_source=blocked_source')
    const pricingView = await page.evaluate(
      () => ((window as any).dataLayer || []).find((event: any) => event.event === 'pricing_view'),
    )
    expect(pricingView?.gclid).toBe('cookie-blocked')
    expect(errors).toEqual([])
    await context.close()
  })
})
