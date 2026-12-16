import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/ecom-catalog-pricing-pack/'
const CONFIG = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'config', 'ecom-catalog-pricing-pack.json'), 'utf8'))
const PREVIEW = fs.readFileSync(path.join(__dirname, '..', 'data', 'ecom-catalog-pricing-pack', 'preview.csv'), 'utf8')
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const rows = PREVIEW.trim().split('\n').slice(1).map((line) => {
  // One CSV line, quoted product names included.
  const cells: string[] = []
  let cell = ''
  let quoted = false
  for (const ch of line) {
    if (ch === '"') quoted = !quoted
    else if (ch === ',' && !quoted) { cells.push(cell); cell = '' }
    else cell += ch
  }
  cells.push(cell)
  return cells
})

const frame = (page: Page) => page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(null)))))

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await frame(page)
  const file = path.join(SHOTS, `${name}.png`)
  for (let attempt = 1; ; attempt++) {
    // Headless Chromium can refuse a full-page capture before a resized viewport is composited; retry briefly.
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

test.describe('E-Commerce Competitor Pricing & SKU Audit Pack page', () => {
  test('@live answers 200 with one title, one h1 and the price the store charges', async ({ page }) => {
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle(new RegExp(`SKU Audit Pack, \\$${CONFIG.priceUsd}`))
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('Every SKU, one price gap.')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://listingrail.com/packs/ecommerce-competitor-pricing-sku-audit/')
    await expect(page.locator('.priceline b')).toHaveText(`$${CONFIG.priceUsd}`)
    await expect(page.locator('a[data-cta="buy-top"]')).toHaveAttribute('href', new RegExp(`^${CONFIG.checkoutUrl.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`))
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', 'https://benthepythondev00.github.io/ecom-catalog-pricing-pack/og.png')
    await shot(page, 'flow-landing-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'flow-landing-390')
  })

  test('@live the sample table on the screen is the committed preview rows', async ({ page }) => {
    await page.goto(PAGE)
    const table = page.locator('.sheet table')
    await expect(table.locator('tbody tr')).toHaveCount(5)
    for (let i = 0; i < 5; i++) {
      const cells = (await table.locator('tbody tr').nth(i).locator('td').allInnerTexts()).map((text) => text.trim())
      // Visual order: SKU, rival, rival price, our price, gap %, margin %, below MAP.
      expect(cells).toEqual([rows[i][0], rows[i][4], rows[i][5], rows[i][6], rows[i][11], rows[i][9], rows[i][13]])
    }
    await expect(page.locator('.sheet-head')).toContainText(`first 5 of ${CONFIG.datasetRows}`)
  })

  test('@live the calculator computes the sheet arithmetic, not a fixed answer', async ({ page }) => {
    await page.goto(PAGE)
    await expect(page.locator('#o-gap')).toHaveText(`${rows[0][11]}%`)
    await expect(page.locator('#o-margin')).toHaveText(`${rows[0][9]}%`)
    await expect(page.locator('#o-verdict')).toHaveText(rows[0][13])
    await expect(page.locator('#o-line')).toContainText('cheaper than the rival')
    await shot(page, 'flow-calculator-1440')

    const set = async (id: string, value: string) => page.locator(`#${id}`).fill(value)
    await set('our', '10')
    await set('rival', '12')
    await set('cost', '4')
    await set('map', '9')
    // Hand arithmetic: gap (10 - 12) / 12 = -16.7%, margin (10 - 4) / 10 = 60.0%, 10 is not below 9.
    await expect(page.locator('#o-gap')).toHaveText('-16.7%')
    await expect(page.locator('#o-margin')).toHaveText('60.0%')
    await expect(page.locator('#o-verdict')).toHaveText('no')
    await expect(page.locator('#o-line')).toContainText('$1.00 above the MAP floor')

    await set('map', '11')
    await expect(page.locator('#o-verdict')).toHaveText('yes')
    await expect(page.locator('#o-line')).toContainText('$1.00 under the MAP floor')

    await set('rival', '0')
    await expect(page.locator('#o-line')).toContainText('above zero')
    // The old numbers must not sit under a message that says they cannot be computed.
    await expect(page.locator('#o-gap')).toHaveText('n/a')
    await expect(page.locator('#o-margin')).toHaveText('n/a')
    await expect(page.locator('#o-verdict')).toHaveText('n/a')

    await set('our', '20')
    await set('rival', '16')
    await set('cost', '5')
    await set('map', '21')
    // Hand arithmetic: gap (20 - 16) / 16 = +25.0%, margin (20 - 5) / 20 = 75.0%, under the $21 floor.
    // The sheet writes a positive gap as "25.0", so the page must not add a plus sign of its own.
    await expect(page.locator('#o-gap')).toHaveText('25.0%')
    await expect(page.locator('#o-margin')).toHaveText('75.0%')
    await expect(page.locator('#o-verdict')).toHaveText('yes')
    await expect(page.locator('#o-line')).toContainText('$1.00 under the MAP floor')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'flow-calculator-390')
  })

  test('@live every price, row count and guarantee on the page comes from the canonical config', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain(`$${CONFIG.priceUsd}`)
    expect(text).toContain(`${CONFIG.datasetRows} sample rows`)
    expect(text).toContain(`${CONFIG.guaranteeDays}-day money-back guarantee`)
    expect(text).toContain(CONFIG.supportEmail)
    expect(text).not.toMatch(/verified in code|pre-wired|live market prices/i)
    expect(text).toMatch(/generated sample data/i)
    // The comparison prices and their dated read are on the page, next to their sources.
    expect(text).toContain('$99 to $399 per month')
    expect(text).toContain('9 December 2026')
    for (const key of ['prisync', 'priceva', 'repricer']) {
      await expect(page.locator(`a[href="${CONFIG.sources[key]}"]`).first()).toHaveCount(1)
    }
    // The three store links and the FAQ are real links and details.
    await expect(page.locator('a[data-cta]')).toHaveCount(3)
    await expect(page.locator('details')).toHaveCount(6)
  })

  test('@live the checkout keeps gclid and utm, fires checkout_start, and sits in the mobile viewport', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=probe123&utm_source=newsletter&utm_medium=email&utm_campaign=audit`)
    for (const link of await page.locator('a[data-cta]').all()) {
      const href = await link.getAttribute('href')
      for (const key of ['gclid=probe123', 'utm_source=newsletter', 'utm_medium=email', 'utm_campaign=audit']) {
        expect(href).toContain(key)
      }
    }
    const loaded = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer)
    const view = loaded.find((item) => item.event === 'pricing_view')
    expect(view?.product).toBe(CONFIG.slug)
    expect(String(view?.price)).toBe(String(CONFIG.priceUsd))

    // Stop the navigation, keep the page's own listener, then click the hero CTA.
    await page.evaluate(() => {
      document.addEventListener('click', (event) => event.preventDefault(), true)
      ;(window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer = []
    })
    await page.locator('a[data-cta="buy-top"]').click()
    const pushed = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer)
    const start = pushed.find((item) => item.event === 'checkout_start' && item.cta === 'buy-top')
    expect(start).toBeTruthy()
    expect(start?.gclid).toBe('probe123')
    expect(String(start?.price)).toBe(String(CONFIG.priceUsd))

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    const cta = page.locator('a[data-cta="buy-top"]')
    const box = await cta.boundingBox()
    expect(box).not.toBeNull()
    expect(box!.y).toBeGreaterThanOrEqual(0)
    expect(box!.y + box!.height).toBeLessThanOrEqual(844)
    await expect(cta).toBeInViewport()
  })

  test('@live the assets a cold visitor follows answer 200', async ({ page }) => {
    await page.goto(PAGE)
    for (const target of ['/ecom-catalog-pricing-pack/llms.txt', '/ecom-catalog-pricing-pack/og.png', '/favicon.ico']) {
      const res = await page.request.get(target)
      expect(res.status(), target).toBe(200)
    }
    const llms = await (await page.request.get('/ecom-catalog-pricing-pack/llms.txt')).text()
    expect(llms).toContain(`$${CONFIG.priceUsd}`)
    expect(llms).toContain(CONFIG.checkoutUrl)
  })
})
