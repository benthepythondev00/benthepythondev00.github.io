import { expect, test } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/notion-templates/competitor-price-stock-map-violation-ops-pack/'
const CHECKOUT = 'https://benthepythondev.gumroad.com/l/kiqny'
const SHOTS = process.env.SCREENSHOT_DIR || path.join(process.env.TMPDIR || 'test-results', 'notion-map-qa')

test.describe('Free Notion MAP Violation & Stockout Tracker', () => {
  test('@live serves indexable metadata, tested 24-row ledger, classifier and all downloads', async ({ page }) => {
    const errors: string[] = []
    page.on('console', (msg) => { if (msg.type() === 'error') errors.push(msg.text()) })
    page.on('pageerror', (err) => errors.push(String(err)))

    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'index,follow')
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute(
      'href',
      'https://benthepythondev00.github.io/notion-templates/competitor-price-stock-map-violation-ops-pack/'
    )
    await expect(page.locator('#sample-ledger tbody tr')).toHaveCount(24)
    await expect(page.locator('a[data-cta="buy-hero"]')).toHaveAttribute('href', CHECKOUT)

    await page.locator('#rc-price').fill('42.5')
    await page.locator('#rc-stock').selectOption('false')
    await page.locator('#rc-currency').fill('eur')
    await expect(page.locator('#rc-gap')).toHaveText('-46.5')
    await expect(page.locator('#rc-signal')).toHaveText('rival_out_of_stock_opportunity')
    await page.locator('#rc-floor').fill('50')
    await page.locator('#rc-price').fill('50')
    await page.locator('#rc-stock').selectOption('true')
    await page.locator('#rc-currency').fill('usd')
    await expect(page.locator('#rc-gap')).toHaveText('0')
    await expect(page.locator('#rc-signal')).toHaveText('compliant_in_stock')
    await page.locator('#rc-price').fill('0')
    await expect(page.locator('#rc-error')).toContainText('Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd')

    for (const asset of [
      PAGE + 'competitor-map-violation-notion-template.zip',
      PAGE + 'rival-price-watch-sample.csv',
      PAGE + 'start-here.md',
      PAGE + 'custom-agent-map-watch.md',
      PAGE + 'llms.txt',
      PAGE + 'og.png',
      PAGE + 'style.css',
      PAGE + 'rule.js',
      PAGE + 'app.js',
      PAGE + 'attrib.js',
      '/favicon.ico',
    ]) {
      const aRes = await page.request.get(asset)
      expect(aRes.status(), asset).toBe(200)
    }

    await page.setViewportSize({ width: 1440, height: 900 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)).toBe(false)
    fs.mkdirSync(SHOTS, { recursive: true })
    await page.screenshot({ path: path.join(SHOTS, 'notion-map-1440.png'), fullPage: false })
    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)).toBe(false)
    await page.screenshot({ path: path.join(SHOTS, 'notion-map-390.png'), fullPage: false })
    expect(errors).toEqual([])
  })

  test('@live propagates gclid and utm parameters to every Gumroad checkout link', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=probe999&utm_source=google&utm_medium=cpc&utm_campaign=map_template&utm_term=map&utm_content=kit`)
    await page.evaluate(() => {
      document.addEventListener('click', (event) => event.preventDefault(), true)
      ;(window as unknown as { dataLayer: Array<Record<string, unknown>> }).dataLayer = []
    })
    const links = await page.locator('a[data-gumroad-checkout]').evaluateAll(
      (els) => els.map((el) => ({ href: (el as HTMLAnchorElement).href, cta: el.getAttribute('data-cta') }))
    )
    expect(links.length).toBeGreaterThanOrEqual(4)
    for (const link of links) {
      expect(link.href).toContain(CHECKOUT)
      expect(link.href).toContain('gclid=probe999')
      expect(link.href).toContain('utm_source=google')
      expect(link.href).toContain('utm_medium=cpc')
      expect(link.href).toContain('utm_campaign=map_template')
      expect(link.href).toContain('utm_term=map')
      expect(link.href).toContain('utm_content=kit')
    }
    await page.locator('a[data-cta="buy-hero"]').click()
    const dl = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, unknown>> }).dataLayer)
    const start = dl.find((ev) => ev.event === 'checkout_start' && ev.cta === 'buy-hero')
    expect(start).toBeTruthy()
    expect(start?.gclid).toBe('probe999')
    expect(String(start?.price)).toBe('99')
  })
})
