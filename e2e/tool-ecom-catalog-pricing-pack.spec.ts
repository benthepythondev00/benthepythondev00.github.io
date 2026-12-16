import { expect, test } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/tools/ecom-catalog-pricing-pack/'
const CONFIG = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'config', 'ecom-catalog-pricing-pack.json'), 'utf8'))
const SHOTS = process.env.SCREENSHOT_DIR || path.join(process.env.TMPDIR || 'test-results', 'tool-ecom-screens')

test.describe('Free SKU Pricing, Margin & MAP Audit Micro-Tool', () => {
  test('@live loads 24 canonical rows, reconciles KPIs, and has zero console errors or overflow', async ({ page }) => {
    const errors: string[] = []
    page.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(msg.text())
    })
    page.on('pageerror', (err) => errors.push(String(err)))

    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute(
      'href',
      'https://benthepythondev00.github.io/tools/ecom-catalog-pricing-pack/'
    )

    // 24 sample rows loaded and summary KPIs reconciled
    await expect(page.locator('#ledger-body tr')).toHaveCount(24)
    await expect(page.locator('#kpi-map')).toHaveText('6')
    await expect(page.locator('#kpi-squeeze')).toHaveText('1')
    await expect(page.locator('#kpi-total')).toHaveText('24 SKUs')

    // Companion assets return HTTP 200
    for (const asset of [
      '/tools/ecom-catalog-pricing-pack/llms.txt',
      '/tools/ecom-catalog-pricing-pack/sample-24-skus.csv',
      '/tools/ecom-catalog-pricing-pack/og.png',
      '/favicon.ico',
    ]) {
      const aRes = await page.request.get(asset)
      expect(aRes.status(), asset).toBe(200)
    }

    // Desktop 1440px overflow check & full-page screenshot
    await page.setViewportSize({ width: 1440, height: 900 })
    const overflowDesktop = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
    expect(overflowDesktop).toBe(false)
    fs.mkdirSync(SHOTS, { recursive: true })
    await page.screenshot({ path: path.join(SHOTS, 'tool-desktop-1440-above.png'), fullPage: false })
    await page.screenshot({ path: path.join(SHOTS, 'tool-desktop-1440-full.png'), fullPage: true })

    // Mobile 390x844 overflow check & screenshot
    await page.setViewportSize({ width: 390, height: 844 })
    const overflowMobile = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
    expect(overflowMobile).toBe(false)
    await page.screenshot({ path: path.join(SHOTS, 'tool-mobile-390-above.png'), fullPage: false })
    await page.screenshot({ path: path.join(SHOTS, 'tool-mobile-390-full.png'), fullPage: true })

    expect(errors).toEqual([])
  })

  test('@live triage filters, MAP snap simulation, custom CSV paste, and ROI calculator work live', async ({ page }) => {
    await page.goto(PAGE)

    // Filter Below MAP
    await page.locator('[data-filter-view="below_map"]').click()
    await expect(page.locator('#ledger-body tr')).toHaveCount(6)

    // Snap below-MAP SKUs to floor
    await page.locator('#btn-snap-map').click()
    await expect(page.locator('#kpi-map')).toHaveText('0')
    await expect(page.locator('#sim-status')).toContainText('6 SKUs edited')
    await expect(page.locator('#sim-status')).toContainText('+$2.05')

    // Reset restores original 6 MAP breaches
    await page.locator('#btn-reset-sim').click()
    await expect(page.locator('#kpi-map')).toHaveText('6')

    // Paste custom CSV rows
    await page.locator('#btn-toggle-import').click()
    await page.locator('#csv-paste-input').fill(
      'sku,product_name,our_price_usd,unit_cost_usd,competitor_price_usd,map_price_usd,stock_status\n' +
      'TST-1,Custom Bottle,20.00,15.00,25.00,22.00,low_stock\n' +
      'TST-2,Custom Mug,30.00,12.00,28.00,29.00,in_stock'
    )
    await page.locator('#btn-run-paste').click()
    await expect(page.locator('#ledger-body tr')).toHaveCount(2)
    await expect(page.locator('#kpi-map')).toHaveText('1')
    await expect(page.locator('#kpi-squeeze')).toHaveText('1')

    // ROI calculator updates live
    await page.locator('#roi-skus').fill('600')
    await page.locator('#roi-mins').fill('3')
    await page.locator('#roi-rate').fill('50')
    await expect(page.locator('#roi-hours')).toHaveText('30.0 hrs / mo')
    await expect(page.locator('#roi-value')).toHaveText('$1,500.00')
  })

  test('@live propagates gclid and utm to Gumroad CTAs and fires dataLayer events', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=probe999&utm_source=google&utm_medium=cpc&utm_campaign=sku_tool`)
    const ctas = await page.locator('a[data-cta]').all()
    expect(ctas.length).toBeGreaterThanOrEqual(3)
    for (const cta of ctas) {
      const href = await cta.getAttribute('href')
      expect(href).toContain(CONFIG.checkoutUrl)
      expect(href).toContain('gclid=probe999')
      expect(href).toContain('utm_source=google')
      expect(href).toContain('utm_campaign=sku_tool')
    }

    await page.evaluate(() => {
      document.addEventListener('click', (e) => e.preventDefault(), true)
      ;(window as unknown as { dataLayer: Array<Record<string, unknown>> }).dataLayer = []
    })
    await page.locator('a[data-cta="buy-pack-panel"]').click()
    const dl = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, unknown>> }).dataLayer)
    const start = dl.find((ev) => ev.event === 'checkout_start' && ev.cta === 'buy-pack-panel')
    expect(start).toBeTruthy()
    expect(start?.gclid).toBe('probe999')
    expect(String(start?.price)).toBe(String(CONFIG.priceUsd))
  })
})
