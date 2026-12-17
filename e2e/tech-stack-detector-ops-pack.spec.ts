import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/tech-stack-detector-ops-pack/'
const LANDING = 'https://benthepythondev00.github.io/tech-stack-detector-ops-pack/'
const STORE = 'https://benthepythondev.gumroad.com/l/ntqopa'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage: true })
}

test.describe('Tech Stack Detector Ops Pack landing page', () => {
  test('@live answers 200 with one title, one h1 and the store price', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 1000 })
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Tech Stack Detector Ops Pack, n8n Change Review Kit, $99')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('Tech Stack Detector Ops Pack')
    await expect(page.locator('.eyebrow, .card, .step-num, .pack-box')).toHaveCount(0)
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', LANDING)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('a[data-cta="buy-hero"]')).toHaveAttribute('href', new RegExp(STORE.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')))
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', `${LANDING}og.png`)
    await expect(page.locator('.ledger')).toContainText('+10% from 100.00')
    await expect(page.locator('.ledger')).toContainText('-25.45% from 110.00')
    await shot(page, 'tech-stack-detector-ops-pack-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'tech-stack-detector-ops-pack-390')
  })

  test('@live the change detector runs the default sample and threshold changes', async ({ page }) => {
    await page.goto(PAGE)
    await expect(page.locator('#out-detect-summary')).toHaveText('8 material changes across 4 records at 10%')
    await expect(page.locator('#out-detect-rows tr')).toHaveCount(8)
    await expect(page.locator('#out-detect-rows tr').first()).toContainText('...0001')
    await expect(page.locator('#out-detect-rows tr').first()).toContainText('+10%')
    await expect(page.locator('#out-detect-rows tr').nth(1)).toContainText('-25.45%')
    await expect(page.locator('#out-detect-error')).toBeHidden()

    await page.locator('#demo-threshold').fill('20')
    await expect(page.locator('#out-detect-summary')).toHaveText('4 material changes across 4 records at 20%')
    await expect(page.locator('#out-detect-rows tr')).toHaveCount(4)
    await expect(page.locator('#out-detect-rows tr').first()).toContainText('-25.45%')

    await page.locator('#demo-threshold').fill('30')
    await expect(page.locator('#out-detect-summary')).toHaveText('No material changes at 30% across 4 records')
    await expect(page.locator('#out-detect-rows tr')).toHaveCount(1)
    await expect(page.locator('#out-detect-rows tr')).toContainText('No changes meet this threshold.')

    await page.locator('#demo-threshold').fill('10')
    await page.locator('#demo-csv').fill(
      'id,metric_value,currency,captured_at\n' +
      'a,100,USD,2026-12-01T09:00:00Z\n' +
      'a,200,USD,2026-12-01T09:00:00Z\n'
    )
    await expect(page.locator('#out-detect-error')).toBeVisible()
    await expect(page.locator('#out-detect-error')).toContainText('Conflicting observations at one time')
    await expect(page.locator('#out-detect-summary')).toHaveText('The CSV needs a fix')

    await page.locator('#demo-csv').fill(
      'id,metric_value,currency,captured_at\n' +
      'a,0,USD,2026-12-01T09:00:00Z\n'
    )
    await expect(page.locator('#out-detect-error')).toContainText('positive metric_value')
  })

  test('@live the ROI calculator matches the spreadsheet formulas', async ({ page }) => {
    await page.goto(PAGE)
    await expect(page.locator('#out-hours')).toHaveText('10')
    await expect(page.locator('#out-net')).toHaveText('$600')
    await expect(page.locator('#out-roi-verdict')).toContainText('$600 a month after $50')

    await page.locator('#roi-records').fill('1200')
    await page.locator('#roi-rate').fill('80')
    await page.locator('#roi-minutes').fill('2')
    await page.locator('#roi-cost').fill('100')
    await expect(page.locator('#out-hours')).toHaveText('40')
    await expect(page.locator('#out-net')).toHaveText('$3,100')
    await expect(page.locator('#out-roi-verdict')).toContainText('$3,100 a month')

    await page.locator('#roi-minutes').fill('0')
    await page.locator('#roi-cost').fill('50')
    await expect(page.locator('#out-hours')).toHaveText('0')
    await expect(page.locator('#out-net')).toHaveText('-$50')
    await expect(page.locator('#out-roi-verdict')).toContainText('exceeds modeled labor savings by $50')

    await page.locator('#roi-records').fill('-1')
    await expect(page.locator('#out-hours')).toHaveText('n/a')
    await expect(page.locator('#out-net')).toHaveText('n/a')
    await expect(page.locator('#out-roi-verdict')).toHaveText('Enter non-negative numbers for all four inputs.')
  })

  test('@live the code block keeps lines and identifies do not break', async ({ page }) => {
    await page.goto(PAGE)
    const code = page.locator('.code-block')
    await expect(code).toHaveCount(1)
    const text = await code.innerText()
    expect(text).toContain('"change_percent": 10')
    expect(text).toContain('"change_percent": -25.45')
    const whiteSpace = await code.evaluate((el) => getComputedStyle(el).whiteSpace)
    expect(['pre', 'pre-wrap', 'break-spaces']).toContain(whiteSpace)
  })

  test('@live store links keep gclid and utm parameters from the visit', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=probe123&utm_source=hn&utm_medium=social&utm_campaign=launch&utm_term=ops&utm_content=hero`)
    const href = await page.locator('a[data-cta="buy-hero"]').getAttribute('href')
    expect(href).toContain(STORE)
    expect(href).toContain('gclid=probe123')
    expect(href).toContain('utm_source=hn')
    expect(href).toContain('utm_campaign=launch')
    expect(href).toContain('utm_term=ops')
    expect(href).toContain('utm_content=hero')
    const layer = await page.evaluate(() => (window as unknown as { dataLayer?: Array<Record<string, unknown>> }).dataLayer ?? [])
    const view = layer.find((event) => event.event === 'pricing_view')
    expect(view).toBeTruthy()
    expect(view?.product).toBe('tech-stack-detector-ops-pack')
    expect(view?.price).toBe(99)
    expect(view?.gclid).toBe('probe123')
    await page.evaluate(() => {
      const link = document.querySelector('a[data-cta="buy-hero"]') as HTMLAnchorElement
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
    const graph = JSON.parse(blocks[0])['@graph'] as Array<Record<string, any>>
    const app = graph.find((node) => node['@type'] === 'SoftwareApplication')
    expect(app).toBeTruthy()
    expect(Number(app?.offers.price) * 100).toBe(9900)
    expect(app?.offers.priceCurrency).toBe('USD')
    expect(app?.offers.url).toBe(STORE)
    expect(app?.url).toBe(LANDING)
    const faq = graph.find((node) => node['@type'] === 'FAQPage')
    const visible = await page.locator('.faq details summary').allInnerTexts()
    expect(faq?.mainEntity).toHaveLength(visible.length)
    for (const entry of faq?.mainEntity ?? []) {
      expect(visible.map((text) => text.trim())).toContain(entry.name)
    }
  })

  test('the page renders cleanly at desktop and mobile widths', async ({ page }) => {
    for (const width of [1440, 1024, 768, 390, 375]) {
      await page.setViewportSize({ width, height: 900 })
      await page.goto(PAGE)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
      expect(overflow).toBe(false)
      await expect(page.locator('.hero h1')).toBeVisible()
      await expect(page.locator('#detect-calc')).toBeVisible()
      await expect(page.locator('#roi-calc')).toBeVisible()
    }
  })

  test('the page adapts to dark mode at desktop and mobile widths', async ({ browser }) => {
    for (const width of [1440, 390]) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, colorScheme: 'dark' })
      const page = await context.newPage()
      await page.goto(PAGE)
      const background = await page.evaluate(() => getComputedStyle(document.body).backgroundColor)
      const [r, g, b] = (background.match(/\d+/g) ?? []).map(Number)
      expect(r + g + b).toBeLessThan(200)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
      expect(overflow).toBe(false)
      await expect(page.locator('h1')).toBeVisible()
      await expect(page.locator('#detect-calc')).toBeVisible()
      await context.close()
    }
  })
})
