// Crypto Intelligence Ops Pack landing page: price, links, calculator math and
// checkout attribution are checked against the shipped page. @live reads only
// and never submits a form or leaves the page.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/crypto-intelligence-ops-pack/'
const LANDING = 'https://benthepythondev00.github.io/crypto-intelligence-ops-pack/'
const GUMROAD = 'https://benthepythondev.gumroad.com/l/gkjhpr'
const STARTER = 'https://github.com/benthepythondev00/crypto-intelligence-ops-pack-starter'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage: true })
}

async function setField(page: Page, id: string, value: string) {
  await page.locator(`#${id}`).fill(value)
}

test.describe('Crypto Intelligence Ops Pack page', () => {
  test('@live first visit shows the free CLI, the $59 pack and real links', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 })
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Crypto Intelligence CLI, Free Market Snapshot Analyzer')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('Crypto snapshot audit')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', LANDING)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', `${LANDING}og.png`)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('$59')
    expect(text).toContain('60-day money-back guarantee')
    expect(text).toContain('12 fictional assets')
    for (const cta of ['buy-nav', 'buy-pack', 'buy-faq', 'buy-footer']) {
      await expect(page.locator(`a[data-cta="${cta}"]`)).toHaveAttribute('href', new RegExp(`^${GUMROAD.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?`))
    }
    for (const file of ['openapi-3.1.json', 'postman_collection.json', 'SKILL.md', 'context7.json', 'apis.json']) {
      await expect(page.locator(`a[href$="${file}"]`)).toHaveCount(1)
    }
    await expect(page.locator(`a[href="${STARTER}"]`).first()).toBeVisible()
    for (const id of ['#calculator', '#snapshot-calc', '#calc-price', '#out-liquid', '#out-verdict']) {
      await expect(page.locator(id)).toHaveCount(1)
    }
    await shot(page, 'flow-landing-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    await expect(page.locator('a[data-cta="buy-nav"]')).toBeInViewport()
    await expect(page.locator('a[data-cta="buy-pack"]')).toBeVisible()
    await shot(page, 'flow-landing-390')
  })

  test('@live calculator renders the CLI formulas and updates on input', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(PAGE)
    // Default numbers match examples/snapshot.csv row CR-1001.
    await expect(page.locator('#out-liquid')).toHaveText('7.5%')
    await expect(page.locator('#out-drawdown')).toHaveText('-53.8%')
    await expect(page.locator('#out-mcap')).toHaveText('0.0%')
    await expect(page.locator('#out-verdict')).toContainText('No flags at default thresholds.')
    await shot(page, 'flow-calculator-1440')

    // Hand arithmetic for CR-1003: 180000 / 42000000 = 0.4%, (0.42 - 1.8) / 1.8 = -76.7%.
    await setField(page, 'calc-price', '0.42')
    await setField(page, 'calc-mcap', '42000000')
    await setField(page, 'calc-vol', '180000')
    await setField(page, 'calc-supply', '100000000')
    await setField(page, 'calc-ath', '1.8')
    await expect(page.locator('#out-liquid')).toHaveText('0.4%')
    await expect(page.locator('#out-drawdown')).toHaveText('-76.7%')
    await expect(page.locator('#out-mcap')).toHaveText('0.0%')
    await expect(page.locator('#out-verdict')).toContainText('thin_liquidity, deep_drawdown')

    // 50,000,000 reported against 42,000,000 implied is a 19.0% discrepancy.
    await setField(page, 'calc-mcap', '50000000')
    await expect(page.locator('#out-mcap')).toHaveText('19.0%')
    await expect(page.locator('#out-verdict')).toContainText('mcap_mismatch')

    await page.setViewportSize({ width: 390, height: 844 })
    await page.reload()
    await expect(page.locator('#out-liquid')).toHaveText('7.5%')
    await expect(page.locator('#out-verdict')).toContainText('No flags at default thresholds.')
    await shot(page, 'flow-calculator-390')
  })

  test('@live calculator invalid input clears old numbers and says how to recover', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(PAGE)
    await setField(page, 'calc-price', '')
    await expect(page.locator('#out-liquid')).toHaveText('n/a')
    await expect(page.locator('#out-drawdown')).toHaveText('n/a')
    await expect(page.locator('#out-mcap')).toHaveText('n/a')
    await expect(page.locator('#out-verdict')).toContainText('Enter a price, market cap, supply and all-time high above 0')
    await expect(page.locator('#out-verdict')).toHaveClass(/bad/)
    await shot(page, 'flow-calc-invalid-1440')

    await setField(page, 'calc-price', '120')
    await setField(page, 'calc-vol', '0')
    await expect(page.locator('#out-liquid')).toHaveText('0.0%')
    await expect(page.locator('#out-verdict')).toContainText('thin_liquidity')

    await setField(page, 'calc-vol', '-1')
    await expect(page.locator('#out-liquid')).toHaveText('n/a')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'flow-calc-invalid-390')
  })

  test('@live checkout keeps gclid and utm and the mobile CTA stays in the viewport', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(`${PAGE}?gclid=probe123&utm_source=newsletter&utm_medium=email&utm_campaign=audit`)
    const loaded = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer)
    const view = loaded.find((item) => item.event === 'pricing_view')
    expect(view?.product).toBe('crypto-intelligence-ops-pack')
    expect(String(view?.price)).toBe('59')
    for (const link of await page.locator('a[data-cta]').all()) {
      const href = await link.getAttribute('href')
      for (const key of ['gclid=probe123', 'utm_source=newsletter', 'utm_medium=email', 'utm_campaign=audit']) {
        expect(href).toContain(key)
      }
    }
    await page.evaluate(() => {
      document.addEventListener('click', (event) => event.preventDefault(), true)
      ;(window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer = []
    })
    await page.locator('a[data-cta="buy-pack"]').click()
    const pushed = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer)
    const start = pushed.find((item) => item.event === 'checkout_start' && item.cta === 'buy-pack')
    expect(start).toBeTruthy()
    expect(start?.gclid).toBe('probe123')
    expect(String(start?.price)).toBe('59')
    await shot(page, 'flow-checkout-1440')

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    const cta = page.locator('a[data-cta="buy-nav"]')
    await expect(cta).toBeInViewport()
    await shot(page, 'flow-checkout-390')
  })

  test('@live assets a cold visitor follows answer 200', async ({ page }) => {
    await page.goto(PAGE)
    for (const target of ['/crypto-intelligence-ops-pack/llms.txt', '/crypto-intelligence-ops-pack/og.png', '/favicon.ico']) {
      const res = await page.request.get(target)
      expect(res.status(), target).toBe(200)
    }
    const llms = await (await page.request.get('/crypto-intelligence-ops-pack/llms.txt')).text()
    expect(llms).toContain('$59')
    expect(llms).toContain(GUMROAD)
    const og = await page.request.get('/crypto-intelligence-ops-pack/og.png')
    expect(og.headers()['content-type']).toContain('image/png')
  })

  test('@live layout stays within every viewport and in dark mode', async ({ page }) => {
    for (const width of [375, 390, 430, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      await page.goto(PAGE)
      const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
      expect(over, `sideways overflow at ${width}px by ${over}px`).toBeLessThanOrEqual(1)
      const h1 = page.locator('h1')
      const h1Box = await h1.boundingBox()
      const h1Line = await h1.evaluate((el) => parseFloat(getComputedStyle(el).lineHeight))
      expect(h1Box!.height, `h1 should stay within two lines at ${width}px`).toBeLessThanOrEqual(h1Line * 2.25)
      const code = await page.locator('pre.code-block').evaluate((el) => {
        const style = getComputedStyle(el)
        return { wrap: style.whiteSpace, overflow: el.scrollWidth - el.clientWidth }
      })
      expect(code.wrap).toBe('pre-wrap')
      expect(code.overflow).toBeLessThanOrEqual(1)
    }
    for (const width of [390, 1440]) {
      await page.emulateMedia({ colorScheme: 'dark' })
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      await page.goto(PAGE)
      const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
      expect(over, `dark mode sideways overflow at ${width}px by ${over}px`).toBeLessThanOrEqual(1)
      await shot(page, `look-${width}-dark`)
    }
  })
})
