import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/healthcare-clinic-intake-ops-pack/'
const LANDING = 'https://benthepythondev00.github.io/healthcare-clinic-intake-ops-pack/'
const STORE = 'https://benthepythondev.gumroad.com/l/tmwpgw'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage: true })
}

test.describe('Healthcare Clinic Patient Intake Ops Pack starter page', () => {
  test('@live answers 200 with one title, one h1 and the store price', async ({ page }) => {
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Patient Intake Readiness CLI, Free Clinic Intake Scorer')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('Patient Intake Readiness CLI')
    await expect(page.locator('.eyebrow, .card, .step-num, .pack-box')).toHaveCount(0)
    await expect(page.locator('body')).not.toContainText('{intake_id}')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', LANDING)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('a[data-cta="buy-pack"]')).toHaveAttribute('href', new RegExp(STORE.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')))
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', `${LANDING}og.png`)
    await shot(page, 'healthcare-clinic-intake-ops-pack-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'healthcare-clinic-intake-ops-pack-390')
  })

  test('@live the calculator computes readiness and copay gap from the inputs', async ({ page }) => {
    await page.goto(PAGE)
    await expect(page.locator('#out-readiness')).toHaveText('85%')
    await expect(page.locator('#out-ready')).toHaveText('No')
    await expect(page.locator('#out-gap')).toHaveText('$185')
    await expect(page.locator('#out-verdict')).toContainText('referral_missing')
    await expect(page.locator('#out-verdict')).toContainText('$185')

    await page.locator('#calc-referral').check()
    await expect(page.locator('#out-readiness')).toHaveText('100%')
    await expect(page.locator('#out-ready')).toHaveText('Yes')
    await expect(page.locator('#out-verdict')).toContainText('copay_balance_due')

    await page.locator('#calc-charge').fill('35')
    await page.locator('#calc-copay').fill('35')
    await expect(page.locator('#out-gap')).toHaveText('$0')
    await expect(page.locator('#out-verdict')).toContainText('Ready for visit')

    await page.locator('#calc-consent').uncheck()
    await expect(page.locator('#out-readiness')).toHaveText('80%')
    await expect(page.locator('#out-ready')).toHaveText('No')
    await expect(page.locator('#out-verdict')).toContainText('consent_missing')

    await page.locator('#calc-consent').check()
    await page.locator('#calc-referral').check()
    await page.locator('#calc-charge').fill('100.50')
    await page.locator('#calc-copay').fill('25.25')
    await expect(page.locator('#out-gap')).toHaveText('$75.25')
    await expect(page.locator('#out-verdict')).toContainText('$75.25')
  })

  test('@live the code block keeps commands on separate lines and identifies do not break', async ({ page }) => {
    await page.goto(PAGE)
    const code = page.locator('.code-block')
    await expect(code).toHaveCount(1)
    const text = await code.innerText()
    const commands = text.split('\n').map((line) => line.trim()).filter((line) => line.startsWith('$'))
    expect(commands).toHaveLength(3)
    expect(commands[0]).toContain('intake_ops.py serve')
    expect(commands[1]).toContain('/intakes')
    expect(commands[2]).toContain('/summary')
    const whiteSpace = await code.evaluate((el) => getComputedStyle(el).whiteSpace)
    expect(['pre', 'pre-wrap', 'break-spaces']).toContain(whiteSpace)
    const codeWrap = await page.locator('.table-scroll td code').first().evaluate((el) => getComputedStyle(el).whiteSpace)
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
    expect(view?.product).toBe('healthcare-clinic-intake-ops-pack')
    expect(view?.price).toBe(119)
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
    expect(Number(app?.offers.price) * 100).toBe(11900)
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
      await expect(page.locator('#readiness-calc')).toBeVisible()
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
      await expect(page.locator('#readiness-calc')).toBeVisible()
      await context.close()
    }
  })
})
