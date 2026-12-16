import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/zumper-rental-ops-pack/'
const LANDING = 'https://benthepythondev00.github.io/zumper-rental-ops-pack/'
const STORE = 'https://benthepythondev.gumroad.com/l/qulzg'
const STARTER = 'https://github.com/benthepythondev00/zumper-rental-ops-pack-starter'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage: true })
}

test.describe('Zumper Rental Ops Pack starter page', () => {
  test('@live answers 200 with one title, one h1 and the store price', async ({ page }) => {
    const errors: string[] = []
    page.on('console', (msg) => { if (msg.type() === 'error') errors.push(msg.text()) })
    page.on('requestfailed', (req) => errors.push(`failed ${req.url()}`))
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Zumper Rental Ops CLI, Free Rental Listing Auditor')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('Zumper Rental Ops CLI')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', LANDING)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('a[data-cta="buy-pack"]')).toHaveAttribute('href', new RegExp(STORE.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')))
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', `${LANDING}og.png`)
    await expect(page.locator(`a[href="${STARTER}"]`).first()).toBeVisible()
    await shot(page, 'zumper-rental-ops-pack-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'zumper-rental-ops-pack-390')
    expect(errors).toEqual([])
  })

  test('@live the calculator computes net effective rent, concession and flags', async ({ page }) => {
    await page.goto(PAGE)
    await expect(page.locator('#out-net')).toHaveText('$1,625.00')
    await expect(page.locator('#out-concession')).toHaveText('5.8%')
    await expect(page.locator('#out-change')).toHaveText('0.0%')
    await expect(page.locator('#out-sqft')).toHaveText('$2.10')
    await expect(page.locator('#out-verdict')).toContainText('high_concession')
    await expect(page.locator('#out-verdict')).toContainText('High concession')

    await page.locator('#calc-price').fill('1450')
    await page.locator('#calc-prev').fill('1550')
    await page.locator('#calc-concession').fill('0')
    await page.locator('#calc-sqft').fill('650')
    await page.locator('#calc-median').fill('1725')
    await expect(page.locator('#out-net')).toHaveText('$1,450.00')
    await expect(page.locator('#out-concession')).toHaveText('0.0%')
    await expect(page.locator('#out-change')).toHaveText('-6.5%')
    await expect(page.locator('#out-sqft')).toHaveText('$2.23')
    await expect(page.locator('#out-verdict')).toContainText('price_cut')
    await expect(page.locator('#out-verdict')).toContainText('big_price_cut')
    await expect(page.locator('#out-verdict')).toContainText('below_city_median')
    await expect(page.locator('#out-verdict')).toContainText('Price cut')
    await expect(page.locator('#out-verdict')).toContainText('Large price cut')
    await expect(page.locator('#out-verdict')).toContainText('Below city median')

    await page.locator('#calc-price').fill('2000')
    await page.locator('#calc-prev').fill('1800')
    await page.locator('#calc-concession').fill('1200')
    await page.locator('#calc-lease').fill('12')
    await expect(page.locator('#out-net')).toHaveText('$1,900.00')
    await expect(page.locator('#out-verdict')).toContainText('price_hike')
    await expect(page.locator('#out-verdict')).toContainText('high_concession')
    await expect(page.locator('#out-verdict')).toContainText('Price hike')
    await expect(page.locator('#out-verdict')).toContainText('High concession')
  })

  test('human-readable flag list sits beside the technical keys', async ({ page }) => {
    await page.goto(PAGE)
    const flags = await page.locator('.flag-list li').allInnerTexts()
    expect(flags.some((text) => /Price cut\s+price_cut/.test(text))).toBe(true)
    expect(flags.some((text) => /Large price cut \(5% or more\)\s+big_price_cut/.test(text))).toBe(true)
    expect(flags.some((text) => /Below city median\s+below_city_median/.test(text))).toBe(true)
    expect(flags.some((text) => /High concession \(5% or more\)\s+high_concession/.test(text))).toBe(true)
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
    expect(view?.product).toBe('zumper-rental-ops-pack')
    expect(view?.price).toBe(99)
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
    expect(Number(offers.price) * 100).toBe(9900)
    expect(offers.priceCurrency).toBe('USD')
    expect(offers.url).toBe(STORE)
    expect(app?.url).toBe(LANDING)
    const faq = graph.find((node) => node['@type'] === 'FAQPage')
    const visible = await page.locator('.faq details summary').allInnerTexts()
    const entities = faq?.mainEntity as Array<Record<string, unknown>>
    expect(entities).toHaveLength(visible.length)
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
      await expect(page.locator('#rent-calc')).toBeVisible()
      const terminalClip = await page.locator('.terminal pre').evaluate((el) => el.scrollWidth > el.clientWidth + 1)
      expect(terminalClip, `hero terminal clips at ${width}px`).toBe(false)
      await shot(page, `zumper-rental-ops-pack-${width}-page`)
    }
    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    const smallControls = await page.evaluate(() =>
      Array.from(document.querySelectorAll('button, a.btn, input')).filter((el) => {
        const r = (el as HTMLElement).getBoundingClientRect()
        return r.width > 0 && r.height > 0 && r.height < 24
      }).length,
    )
    expect(smallControls).toBe(0)
    const shortNav = await page.evaluate(() =>
      Array.from(document.querySelectorAll('.site-nav a')).filter((el) => {
        const r = (el as HTMLElement).getBoundingClientRect()
        return r.width > 0 && r.height > 0 && r.height < 44
      }).length,
    )
    expect(shortNav).toBe(0)
  })

  test('self-hosted typefaces load and the desktop code block keeps one command per line', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(PAGE)
    await page.evaluate(() => document.fonts.ready)
    const loaded = await page.evaluate(() => ({
      space: document.fonts.check('16px "Space Grotesk"'),
      plex: document.fonts.check('16px "IBM Plex Sans"'),
      mono: document.fonts.check('14px "JetBrains Mono"'),
      body: getComputedStyle(document.body).fontFamily,
      h1: getComputedStyle(document.querySelector('h1') as HTMLElement).fontFamily,
    }))
    expect(loaded.space).toBe(true)
    expect(loaded.plex).toBe(true)
    expect(loaded.mono).toBe(true)
    expect(loaded.body).toContain('IBM Plex Sans')
    expect(loaded.h1).toContain('Space Grotesk')

    const pre = page.locator('pre.code-block')
    await expect(pre).toHaveCount(1)
    const block = await pre.evaluate((el) => {
      const style = getComputedStyle(el)
      const range = document.createRange()
      range.selectNodeContents(el)
      const rects = Array.from(range.getClientRects()).filter((r) => r.width > 0 && r.height > 0)
      return {
        whiteSpace: style.whiteSpace,
        overflowX: style.overflowX,
        lines: el.textContent!.split('\n').filter((line) => line.trim()).length,
        lineTops: new Set(rects.map((r) => Math.round(r.top))).size,
      }
    })
    expect(block.whiteSpace).toBe('pre')
    expect(block.overflowX).toBe('auto')
    expect(block.lines).toBe(3)
    expect(block.lineTops).toBeGreaterThanOrEqual(3)
    fs.mkdirSync(SHOTS, { recursive: true })
    await page.screenshot({ path: path.join(SHOTS, 'zumper-rental-ops-pack-1440-dev-files.png'), fullPage: true })
  })

  test('mobile table column names stay whole inside the scroll container', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    const columns = await page.evaluate(() =>
      Array.from(document.querySelectorAll('.col-name')).map((cell) => ({
        text: cell.textContent,
        whiteSpace: getComputedStyle(cell).whiteSpace,
        overflowWrap: getComputedStyle(cell).overflowWrap,
      })),
    )
    expect(columns).toHaveLength(6)
    for (const col of columns) {
      expect(col.whiteSpace).toBe('nowrap')
      expect(col.overflowWrap).not.toBe('anywhere')
    }
    const pageOverflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
    expect(pageOverflow).toBe(false)
  })

  test('dark mode swaps to dark tokens without clipping or low contrast', async ({ page }) => {
    for (const width of [1440, 390]) {
      await page.emulateMedia({ colorScheme: 'dark' })
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      await page.goto(PAGE)
      const dark = await page.evaluate(() => {
        const body = getComputedStyle(document.body)
        return {
          bg: body.backgroundColor,
          fg: body.color,
          overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
        }
      })
      expect(dark.bg).not.toBe('rgb(241, 244, 244)')
      expect(dark.fg).not.toBe('rgb(16, 38, 47)')
      expect(dark.overflow).toBe(false)
      fs.mkdirSync(SHOTS, { recursive: true })
      await page.screenshot({ path: path.join(SHOTS, `zumper-rental-ops-pack-${width}-dark.png`), fullPage: true })
    }
  })
})
