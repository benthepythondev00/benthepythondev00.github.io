import { expect, test } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/notion-templates/vintage-audio-flip-ledger/'
const CHECKOUT = 'https://benthepythondev.gumroad.com/l/hhxapg'
const SHOTS = process.env.SCREENSHOT_DIR || path.join(process.env.TMPDIR || 'test-results', 'notion-flip-qa')

test.describe('Free Notion Vintage Audio Flip Ledger & Parts-Bin Template', () => {
  test('@live serves indexable metadata, tested sample databases, calculator and downloads', async ({ page }) => {
    const errors: string[] = []
    page.on('console', (msg) => { if (msg.type() === 'error') errors.push(msg.text()) })
    page.on('pageerror', (err) => errors.push(String(err)))

    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'index,follow')
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute(
      'href',
      'https://benthepythondev00.github.io/notion-templates/vintage-audio-flip-ledger/'
    )
    await expect(page.locator('#sample-ledger tbody tr')).toHaveCount(25)
    await expect(page.locator('#parts-table tbody tr')).toHaveCount(9)
    await expect(page.locator('#inspection-table tbody tr')).toHaveCount(12)
    await expect(page.locator('a[data-cta="buy-hero"]')).toHaveAttribute('href', CHECKOUT)
    await expect(page.locator('#fc-expected')).toHaveText('-394.57')
    await expect(page.locator('#fc-worst')).toHaveText('-1034.57')
    await expect(page.locator('#fc-verdict')).toHaveText('WALK AWAY')

    for (const [id, value] of [
      ['fc-resale', '460'], ['fc-ship', '80'], ['fc-fees', '44.72'], ['fc-sp', '92.40'],
      ['fc-parts', '12'], ['fc-hours', '2'], ['fc-rate', '75'], ['fc-reserve', '90'],
      ['fc-target', '120'], ['fc-asking', '30'], ['fc-paid', '30'], ['fc-sale', '455'],
    ]) {
      await page.locator(`#${id}`).fill(value)
    }
    await expect(page.locator('#fc-expected')).toHaveText('120.88')
    await expect(page.locator('#fc-worst')).toHaveText('30.88')
    await expect(page.locator('#fc-verdict')).toHaveText('BUY')
    await expect(page.locator('#fc-net')).toHaveText('355.88')
    await expect(page.locator('#fc-hourly')).toHaveText('177.94')

    await page.locator('#fc-asking').fill('30.88')
    await expect(page.locator('#fc-verdict')).toHaveText('BUY')
    await page.locator('#fc-asking').fill('30.89')
    await expect(page.locator('#fc-verdict')).toHaveText('NEGOTIATE')
    await page.locator('#fc-asking').fill('120.89')
    await expect(page.locator('#fc-verdict')).toHaveText('WALK AWAY')
    await page.locator('#fc-breaker').check()
    await expect(page.locator('#fc-verdict')).toHaveText('DEAL-BREAKER')
    await page.locator('#fc-breaker').uncheck()
    await page.locator('#fc-parts').fill('-1')
    await expect(page.locator('#fc-error')).toContainText('Enter non-negative numbers for all cost fields and a resale target above 0.')

    for (const asset of [
      PAGE + 'vintage-audio-flip-ledger-notion-template.zip',
      PAGE + 'start-here.md',
      PAGE + 'custom-agent-bench-watch.md',
      PAGE + 'fee-shipping-reference.md',
      PAGE + 'flip-ledger-sample.csv',
      PAGE + 'parts-bin-cost-presets.csv',
      PAGE + 'inspection-log-checklist.csv',
      PAGE + 'hidden-fault-reserves.csv',
      PAGE + 'channel-fees.csv',
      PAGE + 'usps-2026-retail-rates.csv',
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
    await page.goto(PAGE)
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)).toBe(false)
    fs.mkdirSync(SHOTS, { recursive: true })
    await page.screenshot({ path: path.join(SHOTS, 'desktop-1440.png'), fullPage: false })
    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)).toBe(false)
    await page.screenshot({ path: path.join(SHOTS, 'mobile-390.png'), fullPage: false })
    expect(errors).toEqual([])
  })

  test('@live propagates gclid and utm parameters to every Gumroad checkout link', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=probe999&utm_source=google&utm_medium=cpc&utm_campaign=flip_template&utm_term=flip&utm_content=kit`)
    await page.evaluate(() => {
      document.addEventListener('click', (event) => event.preventDefault(), true)
      const w = window as unknown as { dataLayer: Array<Record<string, unknown>> }
      w.dataLayer = (w.dataLayer || []).slice()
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
      expect(link.href).toContain('utm_campaign=flip_template')
      expect(link.href).toContain('utm_term=flip')
      expect(link.href).toContain('utm_content=kit')
    }
    await page.locator('a[data-cta="buy-hero"]').click()
    const dl = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, unknown>> }).dataLayer)
    const view = dl.find((ev) => ev.event === 'template_view')
    expect(view).toBeTruthy()
    const start = dl.find((ev) => ev.event === 'checkout_start' && ev.cta === 'buy-hero')
    expect(start).toBeTruthy()
    expect(start?.gclid).toBe('probe999')
    expect(String(start?.price)).toBe('9')
    expect(start?.product).toBe('vintage-audio-flip-ledger')
  })
})
