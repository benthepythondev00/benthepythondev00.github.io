// Free b2b-recruiting-sourcing-ops-pack starter pages: metadata, structured data,
// working file links, first-party attribution, dark mode, touch targets and no
// overflow at phone and desktop widths. @live reads the shipped static pages only.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/oss/b2b-recruiting-sourcing-ops-pack/'
const HUB = '/oss/'
const PACK = 'https://benthepythondev.gumroad.com/l/ncfbzg'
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

test.describe('Free recruiting sourcing to ATS handoff starter', () => {
  test('@live page answers 200 with canonical metadata, one h1 and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Free Recruiting Sourcing to ATS Handoff CLI (Python) | B2B Ops Starter')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('Recruiting sourcing to ATS handoff')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/oss/b2b-recruiting-sourcing-ops-pack/')
    await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /duplicate-free ATS handoff/)
    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect(byType.get('SoftwareApplication').offers.price).toBe('0')
    expect(byType.get('HowTo').step).toHaveLength(3)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(5)
    await expect(page.locator('.faq-item')).toHaveCount(5)
    await expect(page.locator('details')).toHaveCount(0)
    expect(errors).toEqual([])
  })

  test('@live commands, sample counts, file links and the $79 pack attribution are on the screen', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 ats_ops.py normalize examples/sample_candidates.csv --out out')
    expect(text).toContain('"accepted": 18, "duplicates": 2')
    expect(text).toContain('rows_read": 20')
    expect(text).toContain('warnings_count": 8')
    expect(text).toContain('20 rows')
    expect(text).toContain('$1,462.50')
    expect(text).toContain('$1,591.50')
    expect(text).toContain('1.51 days')
    expect(text).toContain('$19,019.00')
    const buy = page.locator('.cta-field a.btn')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${PACK.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?utm_source=github_oss`))
    await expect(buy).toContainText('$79')
    await expect(page.locator('a[data-cta]').first()).toBeVisible()
    await expect(page.locator('a[href*="listingrail.com/packs/b2b-recruiting-sourcing-ats/"]').last()).toBeVisible()
    // Self-hosted assets and committed starter files all resolve on the static host.
    for (const href of ['../oss.css', '../attrib.js', '../fonts/newsreader.woff2', '../fonts/ibm-plex-sans.woff2',
      'ats_ops.py', 'SKILL.md', 'llms.txt', 'examples/sample_candidates.csv', 'examples/pack_schema_sample.csv', 'LICENSE']) {
      const response = await page.request.get(new URL(href, page.url()).toString())
      expect(response.status(), href).toBe(200)
    }
  })

  test('@live first-party gclid and utm capture persists and reaches every checkout link', async ({ page }) => {
    const errors = watchErrors(page)
    const query = '?gclid=qa-gclid-1&utm_source=qa_source&utm_medium=qa_med&utm_campaign=qa_camp&utm_term=qa_term&utm_content=qa_content'
    await page.goto(PAGE + query)
    const captured = await page.evaluate(() => (window as any).IEAttrib?.get?.())
    expect(captured).toMatchObject({
      gclid: 'qa-gclid-1', utm_source: 'qa_source', utm_medium: 'qa_med',
      utm_campaign: 'qa_camp', utm_term: 'qa_term', utm_content: 'qa_content',
    })
    const cookie = await page.evaluate(() => document.cookie)
    expect(cookie).toContain('ie_oss_attr=')
    const layer = await page.evaluate(() => (window as any).dataLayer || [])
    expect(layer.some((entry: any) => entry.event === 'pricing_view' && entry.gclid === 'qa-gclid-1' && entry.utm_source === 'qa_source')).toBe(true)
    const links = page.locator('a[data-cta]')
    expect(await links.count()).toBeGreaterThanOrEqual(3)
    for (let i = 0; i < (await links.count()); i++) {
      const href = await links.nth(i).getAttribute('href')
      expect(href).toContain(`${PACK}?`)
      expect(href).toContain('gclid=qa-gclid-1')
      expect(href).toContain('utm_source=qa_source')
      expect(href).toContain('utm_campaign=qa_camp')
      expect(href).not.toContain('utm_source=github_oss')
    }
    // A later page view without query params keeps the same first-party values.
    await page.goto(PAGE)
    const ctaHref = await page.locator('.cta-field a.btn').getAttribute('href')
    expect(ctaHref).toContain('gclid=qa-gclid-1')
    expect(ctaHref).toContain('utm_source=qa_source')
    // Checkout click pushes checkout_start with the same attribution.
    await page.evaluate(() => {
      const link = document.querySelector('.cta-field a.btn') as HTMLElement
      link.addEventListener('click', (event) => event.preventDefault(), { once: true })
    })
    await page.locator('.cta-field a.btn').click()
    const afterClick = await page.evaluate(() => (window as any).dataLayer || [])
    expect(afterClick.some((entry: any) => entry.event === 'checkout_start' && entry.cta === 'buy-bottom' && entry.gclid === 'qa-gclid-1')).toBe(true)
    expect(errors).toEqual([])
  })

  test('@live hub page loads GTM and attribution too and keeps captured params on its pack links', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(HUB + '?gclid=hub-gclid&utm_source=hub_source')
    expect(res?.status()).toBe(200)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('a.hub-item[href="b2b-recruiting-sourcing-ops-pack/"]')).toHaveAttribute('href', 'b2b-recruiting-sourcing-ops-pack/')
    const html = await page.content()
    expect(html).toContain('GTM-PQG7BMFT')
    const href = await page.locator('a[data-cta="hub-pack"]').getAttribute('href')
    expect(href).toContain('gclid=hub-gclid')
    expect(href).toContain('utm_source=hub_source')
    const data = JSON.parse((await page.locator('script[type="application/ld+json"]').first().textContent()) || '{}')
    expect(data['@type']).toBe('CollectionPage')
    await page.locator('a.hub-item[href="b2b-recruiting-sourcing-ops-pack/"]').click()
    await expect(page).toHaveURL(/\/oss\/b2b-recruiting-sourcing-ops-pack\/$/)
    await expect(page.locator('h1')).toContainText('Recruiting sourcing to ATS handoff')
    expect(errors).toEqual([])
  })

  test('@live dark mode renders dark tokens and mobile nav and footer links are comfortable touch targets', async ({ page }) => {
    const errors = watchErrors(page)
    await page.emulateMedia({ colorScheme: 'light' })
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(PAGE)
    const lightBg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor)
    expect(lightBg).not.toBe('rgb(0, 0, 0)')
    await shot(page, 'b2b-recruiting-oss-1440')

    await page.emulateMedia({ colorScheme: 'dark' })
    await page.reload()
    const dark = await page.evaluate(() => {
      const style = getComputedStyle(document.body)
      return { bg: style.backgroundColor, color: style.color }
    })
    expect(dark.bg).not.toBe(lightBg)
    expect(dark.bg).toBe('rgb(11, 16, 24)')
    await shot(page, 'b2b-recruiting-oss-1440-dark')

    await page.setViewportSize({ width: 390, height: 844 })
    await page.reload()
    const sizes = await page.evaluate(() => {
      const heights = (selector: string) => Array.from(document.querySelectorAll(selector))
        .map((el) => Math.round(el.getBoundingClientRect().height))
      return { nav: heights('.nav a'), foot: heights('.foot-links a') }
    })
    expect(sizes.nav.length).toBeGreaterThanOrEqual(5)
    expect(sizes.foot.length).toBeGreaterThanOrEqual(2)
    for (const height of [...sizes.nav, ...sizes.foot]) expect(height).toBeGreaterThanOrEqual(36)
    await shot(page, 'b2b-recruiting-oss-390-dark')

    await page.emulateMedia({ colorScheme: 'light' })
    await page.reload()
    await shot(page, 'b2b-recruiting-oss-390')

    await page.goto(HUB)
    await page.emulateMedia({ colorScheme: 'dark' })
    await page.reload()
    const hubSizes = await page.evaluate(() => Array.from(document.querySelectorAll('.nav a, .foot-links a'))
      .map((el) => Math.round(el.getBoundingClientRect().height)))
    for (const height of hubSizes) expect(height).toBeGreaterThanOrEqual(36)
    expect(errors).toEqual([])
  })

  test('@live the layout has no sideways overflow and no broken images at every width', async ({ page }) => {
    const errors = watchErrors(page)
    for (const route of [PAGE, HUB]) {
      await page.goto(route)
      for (const width of [375, 390, 430, 768, 1024, 1440]) {
        await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
        expect(await page.evaluate(() => document.documentElement.scrollWidth), `overflow on ${route} at ${width}`).toBeLessThanOrEqual(width)
        const broken = await page.evaluate(() => [...document.images].filter((img) => !img.complete || img.naturalWidth === 0).length)
        expect(broken, `broken images on ${route} at ${width}`).toBe(0)
      }
    }
    // Fonts really load from the repo, not a fallback-only stack.
    await page.goto(PAGE)
    const fonts = await page.evaluate(async () => {
      await document.fonts.ready
      return { newsreader: document.fonts.check('16px Newsreader'), plex: document.fonts.check('16px "IBM Plex Sans"') }
    })
    expect(fonts.newsreader).toBe(true)
    expect(fonts.plex).toBe(true)
    expect(errors).toEqual([])
  })
})
