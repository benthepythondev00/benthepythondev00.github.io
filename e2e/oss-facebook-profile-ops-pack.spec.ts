import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/facebook-profile-ops-pack/'
const LANDING = 'https://benthepythondev00.github.io/facebook-profile-ops-pack/'
const STORE = 'https://benthepythondev.gumroad.com/l/kltowm'
const STARTER = 'https://github.com/benthepythondev00/oss-facebook-profile-ops-pack'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage: true })
}

test.describe('Facebook Profile Ops Pack starter page', () => {
  test('@live answers 200 with one title, one h1, the starter link and the store price', async ({ page }) => {
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Facebook Profile Audit CLI, Free Profile Ops Scorer')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('Facebook Profile Audit CLI')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', LANDING)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('a[data-cta="buy-pack"]')).toHaveAttribute('href', new RegExp(STORE.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')))
    await expect(page.locator('a[href="' + STARTER + '"]').first()).toBeVisible()
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', `${LANDING}og.png`)
    await expect(page.locator('a[href="llms.txt"]').first()).toBeVisible()
    await expect(page.locator('body')).toContainText('$59')
    await shot(page, 'facebook-profile-ops-pack-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'facebook-profile-ops-pack-390')
  })

  test('@live the calculator computes completeness, grade, engagement and flags from the inputs', async ({ page }) => {
    await page.goto(PAGE)
    await expect(page.locator('#out-score')).toHaveText('90')
    await expect(page.locator('#out-grade')).toHaveText('A')
    await expect(page.locator('#out-engagement')).toHaveText('1.46%')
    await expect(page.locator('#out-verdict')).toContainText('unverified_profile')

    await page.locator('#calc-verified').check()
    await expect(page.locator('#out-score')).toHaveText('100')
    await expect(page.locator('#out-grade')).toHaveText('A')
    await expect(page.locator('#out-verdict')).toContainText('No open flags')

    await page.locator('#calc-days').fill('60')
    await expect(page.locator('#out-score')).toHaveText('85')
    await expect(page.locator('#out-grade')).toHaveText('B')
    await expect(page.locator('#out-verdict')).toContainText('stale_profile')

    await page.locator('#calc-days').fill('120')
    await expect(page.locator('#out-score')).toHaveText('85')
    await expect(page.locator('#out-verdict')).toContainText('inactive_profile')

    await page.locator('#calc-days').fill('30')
    await expect(page.locator('#out-score')).toHaveText('100')
    await expect(page.locator('#out-verdict')).toContainText('No open flags')

    await page.locator('#calc-contact').uncheck()
    await expect(page.locator('#out-score')).toHaveText('85')
    await expect(page.locator('#out-grade')).toHaveText('B')
    await expect(page.locator('#out-verdict')).toContainText('missing_contact')

    await page.locator('#calc-contact').check()
    await page.locator('#calc-fans').fill('0')
    await expect(page.locator('#out-score')).toHaveText('80')
    await expect(page.locator('#out-grade')).toHaveText('B')
    await expect(page.locator('#out-engagement')).toHaveText('n/a')
    await expect(page.locator('#out-verdict')).toContainText('missing_followers')
    await expect(page.locator('#out-verdict')).toContainText('missing_engagement_metrics')

    await page.locator('#calc-fans').fill('18400')
    await page.locator('#calc-interactions').fill('10')
    await expect(page.locator('#out-score')).toHaveText('100')
    await expect(page.locator('#out-engagement')).toHaveText('0.05%')
    await expect(page.locator('#out-verdict')).toContainText('low_engagement')

    await page.locator('#calc-days').fill('')
    await expect(page.locator('#out-score')).toHaveText('85')
    await expect(page.locator('#out-verdict')).toContainText('no_post_date')
  })

  test('@live the code block keeps commands on separate lines', async ({ page }) => {
    await page.goto(PAGE)
    const code = page.locator('.code-block')
    await expect(code).toHaveCount(1)
    const text = await code.innerText()
    const commands = text.split('\n').map((line) => line.trim()).filter((line) => line.startsWith('$'))
    expect(commands).toHaveLength(3)
    expect(commands[0]).toContain('facebook_profile_ops.py serve')
    expect(commands[1]).toContain('/profiles')
    expect(commands[2]).toContain('/summary')
    const whiteSpace = await code.evaluate((el) => getComputedStyle(el).whiteSpace)
    expect(['pre', 'pre-wrap', 'break-spaces']).toContain(whiteSpace)
    const codeWrap = await page.locator('.table-scroll td:first-child code').first().evaluate((el) => getComputedStyle(el).whiteSpace)
    expect(codeWrap).toBe('nowrap')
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
    expect(view?.product).toBe('facebook-profile-ops-pack')
    expect(view?.price).toBe(59)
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
    const graph = JSON.parse(blocks[0])['@graph'] as Array<Record<string, any>>
    const app = graph.find((node) => node['@type'] === 'SoftwareApplication')
    expect(app).toBeTruthy()
    expect(Number(app?.offers.price) * 100).toBe(5900)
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

  test('@live llms.txt answers 200 with the free and paid paths', async ({ page }) => {
    const res = await page.goto(`${PAGE}llms.txt`)
    expect(res?.status()).toBe(200)
    const text = await page.locator('body').innerText()
    expect(text).toContain(STARTER)
    expect(text).toContain(STORE)
    expect(text).toContain('$59')
  })

  test('the page renders cleanly at desktop and mobile widths', async ({ page }) => {
    for (const width of [1440, 1024, 768, 430, 390, 375]) {
      await page.setViewportSize({ width, height: 900 })
      await page.goto(PAGE)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
      expect(overflow).toBe(false)
      await expect(page.locator('.hero h1')).toBeVisible()
      await expect(page.locator('#completeness-calc')).toBeVisible()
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
      await expect(page.locator('#completeness-calc')).toBeVisible()
      await context.close()
    }
  })
})
