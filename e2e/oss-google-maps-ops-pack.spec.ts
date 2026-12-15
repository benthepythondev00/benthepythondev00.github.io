import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/google-maps-ops-pack/'
const LANDING = 'https://benthepythondev00.github.io/google-maps-ops-pack/'
const STORE = 'https://benthepythondev.gumroad.com/l/boyksz'
const STARTER = 'https://github.com/benthepythondev00/google-maps-ops-pack-starter'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage: true })
}

test.describe('Google Maps Ops Pack starter page', () => {
  test('@live answers 200 with one title, one h1 and the store price', async ({ page }) => {
    const errors: string[] = []
    page.on('console', (msg) => { if (msg.type() === 'error') errors.push(msg.text()) })
    page.on('requestfailed', (req) => errors.push(`failed ${req.url()}`))
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Google Maps Ops CLI: Free Google Maps Profile Auditor')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('Google Maps Ops CLI')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', LANDING)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('a[data-cta="buy-pack"]')).toHaveAttribute('href', new RegExp(STORE.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')))
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', `${LANDING}og.png`)
    await expect(page.locator(`a[href="${STARTER}"]`).first()).toBeVisible()
    await shot(page, 'google-maps-ops-pack-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'google-maps-ops-pack-390')
    expect(errors).toEqual([])
  })

  test('@live the calculator computes profile score, opportunity score, gap and flags', async ({ page }) => {
    await page.goto(PAGE)
    await expect(page.locator('#out-profile')).toHaveText('100')
    await expect(page.locator('#out-opportunity')).toHaveText('30')
    await expect(page.locator('#out-gap')).toHaveText('-23')
    await expect(page.locator('#out-action')).toHaveText('reputation_response')
    await expect(page.locator('#out-flags')).toContainText('below_market_reviews')
    await expect(page.locator('#out-flags')).toContainText('rating_risk')
    await expect(page.locator('#out-flags')).toContainText('below_market_rating')

    await page.locator('#calc-state').selectOption('no')
    await page.locator('#calc-phone').selectOption('no')
    await page.locator('#calc-website').selectOption('no')
    await page.locator('#calc-address').selectOption('no')
    await page.locator('#calc-hours').selectOption('no')
    await page.locator('#calc-coords').selectOption('no')
    await page.locator('#calc-rating').fill('4.8')
    await page.locator('#calc-reviews').fill('5')
    await page.locator('#calc-median-reviews').fill('41')
    await page.locator('#calc-median-rating').fill('4.5')
    await expect(page.locator('#out-profile')).toHaveText('30')
    await expect(page.locator('#out-opportunity')).toHaveText('65')
    await expect(page.locator('#out-gap')).toHaveText('-36')
    await expect(page.locator('#out-action')).toHaveText('complete_profile')
    await expect(page.locator('#out-flags')).toContainText('missing_phone')
    await expect(page.locator('#out-flags')).toContainText('missing_website')
    await expect(page.locator('#out-flags')).toContainText('low_reviews')
    await expect(page.locator('#out-flags')).not.toContainText('rating_risk')

    await page.locator('#calc-state').selectOption('yes')
    await page.locator('#calc-phone').selectOption('yes')
    await page.locator('#calc-website').selectOption('yes')
    await page.locator('#calc-address').selectOption('yes')
    await page.locator('#calc-hours').selectOption('yes')
    await page.locator('#calc-coords').selectOption('yes')
    await page.locator('#calc-rating').fill('')
    await page.locator('#calc-reviews').fill('0')
    await expect(page.locator('#out-profile')).toHaveText('80')
    await expect(page.locator('#out-opportunity')).toHaveText('35')
    await expect(page.locator('#out-gap')).toHaveText('-41')
    await expect(page.locator('#out-action')).toHaveText('request_first_reviews')
    await expect(page.locator('#out-flags')).toContainText('missing_rating')
    await expect(page.locator('#out-flags')).toContainText('no_reviews')
  })

  test('@live store links keep gclid and utm parameters from the visit', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=probe123&utm_source=hn&utm_medium=social&utm_campaign=launch`)
    const href = await page.locator('a[data-cta="buy-pack"]').getAttribute('href')
    expect(href).toContain(STORE)
    expect(href).toContain('gclid=probe123')
    expect(href).toContain('utm_source=hn')
    expect(href).toContain('utm_campaign=launch')
    const layer = await page.evaluate(() => (window as unknown as { dataLayer?: Array<Record<string, unknown>> }).dataLayer ?? [])
    const view = layer.find((event) => event.event === 'pricing_view')
    expect(view).toBeTruthy()
    expect(view?.product).toBe('google-maps-ops-pack')
    expect(view?.price).toBe(79)
    expect(view?.gclid).toBe('probe123')
    await page.evaluate(() => {
      const link = document.querySelector('a[data-cta="buy-pack"]') as HTMLAnchorElement
      link.addEventListener('click', (event) => event.preventDefault(), { once: true })
      link.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true }))
    })
    const pushed = await page.evaluate(() => (window as unknown as { dataLayer?: Array<Record<string, unknown>> }).dataLayer ?? [])
    expect(pushed.some((event) => event.event === 'checkout_start')).toBe(true)
  })

  test('the structured data matches what the page says', async ({ page }) => {
    await page.goto(PAGE)
    const blocks = await page.locator('script[type="application/ld+json"]').allTextContents()
    expect(blocks).toHaveLength(1)
    const graph = JSON.parse(blocks[0])['@graph'] as Array<Record<string, unknown>>
    const app = graph.find((node) => node['@type'] === 'SoftwareApplication')
    expect(app).toBeTruthy()
    const offers = app?.offers as Record<string, unknown>
    expect(Number(offers.price) * 100).toBe(7900)
    expect(offers.priceCurrency).toBe('USD')
    expect(offers.url).toBe(STORE)
    expect(app?.url).toBe(LANDING)
    const faq = graph.find((node) => node['@type'] === 'FAQPage')
    const visible = await page.locator('.faq details summary').allInnerTexts()
    const entities = faq?.mainEntity as Array<Record<string, unknown>>
    expect(entities).toHaveLength(visible.length)
    expect(entities).toHaveLength(8)
    for (const entry of entities) {
      expect(visible.map((text) => text.trim())).toContain(entry.name as string)
    }
  })

  test('the page renders cleanly at desktop and mobile widths', async ({ page }) => {
    for (const width of [1440, 1024, 768, 430, 390, 375]) {
      await page.setViewportSize({ width, height: 900 })
      await page.goto(PAGE)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
      expect(overflow).toBe(false)
      await expect(page.locator('.hero h1')).toBeVisible()
      await expect(page.locator('#maps-calc')).toBeVisible()
    }
    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    const smallControls = await page.evaluate(() =>
      Array.from(document.querySelectorAll('button, a.btn, input, select')).filter((el) => {
        const r = (el as HTMLElement).getBoundingClientRect()
        return r.width > 0 && r.height > 0 && r.height < 24
      }).length,
    )
    expect(smallControls).toBe(0)
  })
})
