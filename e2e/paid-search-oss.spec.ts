// Free paid-search-neg-keyword-cro-pack starter page: metadata, structured data,
// working relative file links, Gumroad attribution, dark mode and no overflow at every width.
// @live reads the shipped static pages only and submits nothing.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/oss/paid-search-neg-keyword-cro-pack/'
const PACK = 'https://benthepythondev.gumroad.com/l/bdogoth'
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

test.describe('Free paid search negative keyword and CRO starter', () => {
  test('@live page answers 200 with canonical metadata, one h1 and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('negkw-ops: paid search waste CLI for Google Ads')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('negkw-ops')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack/')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /recommends negative keywords/)
    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect(byType.get('SoftwareApplication').offers.price).toBe('0')
    expect(byType.get('HowTo').step).toHaveLength(3)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(5)
    expect(await page.locator('details').count()).toBe(5)
    expect(errors).toEqual([])
  })

  test('@live commands, sample counts and the $69 pack attribution are on the screen', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('body').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 negkw_ops.py negatives examples/sample_search_terms.csv')
    expect(text).toContain('accepted": 21')
    expect(text).toContain('exact_candidates": 11')
    expect(text).toContain('rows_read": 22')
    expect(text).toContain('warnings_count": 2')
    expect(text).toContain('22 rows')
    expect(text).toContain('$1,494.00')
    expect(text).toContain('$910.00')
    expect(text).toContain('2.31 days')
    expect(text).toContain('$10,851.00')
    expect(text).toContain('Exact recommendations')
    expect(text).toContain('Phrase recommendations')
    const buy = page.locator('.cta-panel a.btn-primary')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${PACK.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?utm_source=github_oss`))
    await expect(buy).toContainText('$69')
    await expect(page.locator('a.btn-secondary[href*="listingrail.com/packs/paid-search-negative-keyword-cro-pack/"]').last()).toBeVisible()
    for (const href of ['README.md', 'negkw_ops.py', 'SKILL.md', 'llms.txt', 'attrib.js', 'examples/sample_search_terms.csv', 'examples/existing_negatives.txt', 'examples/sample_landing.html', 'LICENSE', 'fonts/ibm-plex-sans-latin-400-normal.woff2', 'fonts/ibm-plex-mono-latin-400-normal.woff2']) {
      const response = await page.request.get(new URL(href, page.url()).toString())
      expect(response.status(), href).toBe(200)
    }
  })

  test('@live GTM and first-party attribution forward gclid and UTMs to Gumroad links', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(`${PAGE}?gclid=qa_gclid_123&utm_source=google&utm_medium=cpc&utm_campaign=qa_test&utm_term=negative+keywords&utm_content=ad_a`)
    const stored = await page.evaluate(() => JSON.parse(localStorage.getItem('lr_touch') || '{}'))
    expect(stored.gclid).toBe('qa_gclid_123')
    expect(stored.utm_source).toBe('google')
    expect(stored.utm_campaign).toBe('qa_test')
    const html = await page.content()
    expect(html).toContain('GTM-PQG7BMFT')
    const forwarded = await page.evaluate(() => {
      const link = document.querySelector('a[data-gumroad-checkout]') as HTMLAnchorElement
      link.addEventListener('click', (event) => event.preventDefault(), { capture: true })
      link.click()
      return link.href
    })
    expect(forwarded).toContain('gclid=qa_gclid_123')
    expect(forwarded).toContain('utm_source=google')
    expect(forwarded).toContain('utm_medium=cpc')
    expect(forwarded).toContain('utm_campaign=qa_test')
    expect(forwarded).toContain('utm_term=negative+keywords')
    expect(forwarded).toContain('utm_content=ad_a')
    expect(errors).toEqual([])
  })

  test('@live the layout has no sideways overflow and no broken images at every width and theme', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    for (const colorScheme of ['light', 'dark'] as const) {
      await page.emulateMedia({ colorScheme })
      for (const width of [375, 390, 430, 768, 1024, 1440]) {
        await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
        expect(await page.evaluate(() => document.documentElement.scrollWidth), `overflow at ${width} ${colorScheme}`).toBeLessThanOrEqual(width)
        const broken = await page.evaluate(() => [...document.images].filter((img) => !img.complete || img.naturalWidth === 0).length)
        expect(broken, `broken images at ${width} ${colorScheme}`).toBe(0)
        // Tables scroll inside their wrapper, not the page.
        const tableOverflow = await page.evaluate(() => Math.max(0, ...[...document.querySelectorAll('.table-wrap')].map((el) => el.getBoundingClientRect().right - window.innerWidth)))
        expect(tableOverflow, `table escapes viewport at ${width} ${colorScheme}`).toBeLessThanOrEqual(1)
      }
      await page.setViewportSize({ width: 1440, height: 900 })
      await shot(page, `paid-search-oss-1440-${colorScheme}`)
      await page.setViewportSize({ width: 390, height: 844 })
      await shot(page, `paid-search-oss-390-${colorScheme}`)
    }
    await page.emulateMedia({ colorScheme: 'light' })
    expect(errors).toEqual([])
  })
})
