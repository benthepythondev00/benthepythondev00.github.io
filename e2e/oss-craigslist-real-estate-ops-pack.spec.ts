// Free craigslist-real-estate-ops-pack starter page: metadata, structured data,
// working file links, self-hosted fonts, interactive sample inspector, Day-0 ad
// attribution and no overflow or clipped tables at phone and desktop widths.
// @live reads the shipped static page only and submits nothing.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/oss/craigslist-real-estate-ops-pack/'
const PACK = 'https://benthepythondev.gumroad.com/l/vsdwj'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage: true })
}

function watchErrors(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (msg) => { if (msg.type() === 'error') errors.push(`console: ${msg.text()}`) })
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`))
  page.on('response', (res) => { if (res.status() >= 400) errors.push(`${res.status()} ${res.url()}`) })
  return errors
}

test.describe('Free Craigslist real estate ops starter', () => {
  test('@live page answers 200 with noindex metadata, self-hosted fonts and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const externalFonts: string[] = []
    page.on('request', (req) => {
      if (/fonts\.(googleapis|gstatic)\.com/.test(req.url())) externalFonts.push(req.url())
    })
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Free Craigslist Real Estate Ops CLI (Python) | cl-ops Starter')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('Craigslist real estate ops')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/oss/craigslist-real-estate-ops-pack/')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /dedupe rows/)
    await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex,follow')
    const html = await page.content()
    expect(html).toContain('GTM-PQG7BMFT')
    expect(externalFonts).toEqual([])
    await page.evaluate(() => document.fonts.ready)
    const fonts = await page.evaluate(() => ({
      display: document.fonts.check('600 24px "Space Grotesk"'),
      body: document.fonts.check('400 16px "IBM Plex Sans"'),
      mono: document.fonts.check('400 13px "IBM Plex Mono"'),
    }))
    expect(fonts).toEqual({ display: true, body: true, mono: true })
    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect(byType.get('SoftwareApplication').offers.price).toBe('0')
    expect(byType.get('SoftwareApplication').name).toBe('cl-ops')
    expect(byType.get('HowTo').step).toHaveLength(3)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(5)
    await expect(page.locator('details')).toHaveCount(5)
    expect(errors).toEqual([])
  })

  test('@live sample inspector shows real row values and updates when another listing is selected', async ({ page }) => {
    await page.goto(PAGE)
    await expect(page.locator('#sample-list button[data-id]')).toHaveCount(19)
    const detail = page.locator('#inspector-detail')
    await expect(detail).toContainText('CL-1006')
    await expect(detail).toContainText('$1,650.00')
    await expect(detail).toContainText('$2,400.00')
    await expect(detail).toContainText('-31.3%')
    await expect(detail).toContainText('95 / 100')
    await page.locator('#sample-list button[data-id="CL-1007"]').click()
    await expect(detail).toContainText('CL-1007')
    await expect(detail).toContainText('-54.2%')
    await expect(detail).toContainText('100 / 100')
    await expect(detail).toContainText('possible scam')
    await page.locator('#sample-list button[data-id="CL-1001"]').click()
    await expect(detail).toContainText('+4.2%')
    await expect(detail).toContainText('Sunny 1BR in Mission')
    await expect(page.locator('#sample-list button[data-id="CL-1001"]')).toHaveAttribute('aria-pressed', 'true')
    await expect(page.locator('#sample-list button[data-id="CL-1007"]')).toHaveAttribute('aria-pressed', 'false')
  })

  test('@live commands, sample counts and the $99 pack attribution are on the screen', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 craigslist_ops.py normalize examples/sample_listings.csv --out out')
    expect(text).toContain('"accepted": 19, "deals": 1, "duplicates": 2')
    expect(text).toContain('rows_read": 21')
    expect(text).toContain('warnings_count": 4')
    expect(text).toContain('19 of 21 rows')
    expect(text).toContain('$2,400.00')
    expect(text).toContain('-31.3%')
    expect(text).toContain('-54.2%')
    expect(text).toContain('1.85 days')
    expect(text).toContain('$19,401.00')
    const buy = page.locator('.cta-band a.btn-primary')
    await expect(buy).toHaveAttribute('data-gumroad', '')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${PACK.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?utm_source=github_oss`))
    await expect(buy).toContainText('$99')
    for (const href of ['craigslist_ops.py', 'README.md', 'SKILL.md', 'llms.txt', 'examples/sample_listings.csv', 'examples/pack_schema_sample.csv', 'LICENSE', 'attrib.js', 'sample.js']) {
      const response = await page.request.get(new URL(href, page.url()).toString())
      expect(response.status(), href).toBe(200)
    }
  })

  test('@live gclid and utm params capture into first-party storage and forward to every Gumroad CTA', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=qa_probe_gclid_123&utm_source=google&utm_medium=cpc&utm_campaign=qa_test`)
    const stored = await page.evaluate(() => JSON.parse(localStorage.getItem('ie_attr') || '{}'))
    expect(stored).toMatchObject({
      gclid: 'qa_probe_gclid_123',
      utm_source: 'google',
      utm_medium: 'cpc',
      utm_campaign: 'qa_test',
    })
    const links = page.locator('a[data-gumroad]')
    expect(await links.count()).toBeGreaterThanOrEqual(3)
    for (let i = 0; i < await links.count(); i++) {
      const href = await links.nth(i).getAttribute('href')
      expect(href).toContain('gclid=qa_probe_gclid_123')
      expect(href).toContain('utm_source=google')
      expect(href).toContain('utm_campaign=qa_test')
    }
    const events = await page.evaluate(() => (window.dataLayer || []).map((e: any) => e.event))
    expect(events).toContain('pricing_view')
    await page.evaluate(() => {
      document.addEventListener('click', (e) => e.preventDefault(), { capture: true, once: true })
      ;(document.querySelector('.cta-band a.btn-primary') as HTMLAnchorElement).click()
    })
    const afterClick = await page.evaluate(() => (window.dataLayer || []).slice(-1)[0])
    expect(afterClick.event).toBe('checkout_start')
    expect(afterClick.session_id).toBeTruthy()
  })

  test('@live attribution works from the URL when localStorage is blocked', async ({ page }) => {
    await page.addInitScript(() => {
      Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked') } })
    })
    await page.goto(`${PAGE}?gclid=cookie_fallback_123&utm_source=google&utm_campaign=fallback`)
    const href = await page.locator('.cta-band a.btn-primary').getAttribute('href')
    expect(href).toContain('gclid=cookie_fallback_123')
    expect(href).toContain('utm_source=google')
    const cookie = (await page.context().cookies()).find((c) => c.name === 'ie_attr')
    expect(cookie?.value).toContain('cookie_fallback_123')
  })

  test('@live the layout has no sideways overflow, clipped tables or broken images at every width', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    for (const width of [375, 390, 430, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      expect(await page.evaluate(() => document.documentElement.scrollWidth), `overflow at ${width}`).toBeLessThanOrEqual(width)
      const clipped = await page.evaluate(() => [...document.querySelectorAll('table')].filter((table) => {
        const wrap = table.parentElement
        if (!wrap) return false
        return table.getBoundingClientRect().right > wrap.getBoundingClientRect().right + 1
      }).length)
      expect(clipped, `clipped tables at ${width}`).toBe(0)
      const broken = await page.evaluate(() => [...document.images].filter((img) => !img.complete || img.naturalWidth === 0).length)
      expect(broken, `broken images at ${width}`).toBe(0)
      const tiny = await page.evaluate((phone) => [...document.querySelectorAll('button, [role=button], [role=tab], [role=switch], select, input:not([type=hidden]), summary')].filter((el) => {
        const r = el.getBoundingClientRect()
        return r.width > 0 && r.height > 0 && (r.width < 24 || r.height < 24) && phone
      }).length, width < 500)
      expect(tiny, `tiny controls at ${width}`).toBe(0)
    }
    await page.setViewportSize({ width: 1440, height: 900 })
    await shot(page, 'craigslist-real-estate-ops-oss-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'craigslist-real-estate-ops-oss-390')
    await page.setViewportSize({ width: 375, height: 844 })
    await shot(page, 'craigslist-real-estate-ops-oss-375')
    expect(errors).toEqual([])
  })
})
