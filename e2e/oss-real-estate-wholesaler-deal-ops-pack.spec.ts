import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/real-estate-wholesaler-deal-ops-pack/'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  const file = `${name}-${page.viewportSize()!.width}.png`
  await page.screenshot({ path: path.join(SHOTS, file), fullPage: true })
}

test.describe('Real Estate Wholesaler Deal Pipeline starter page', () => {
  test('@live landing page answers 200 with metadata and JSON-LD', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 })
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Wholesaler Deal Pipeline CLI, Free 70% Rule Analyzer')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('Wholesaler Deal Pipeline CLI')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/real-estate-wholesaler-deal-ops-pack/')
    await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', 'https://benthepythondev00.github.io/real-estate-wholesaler-deal-ops-pack/og.png')
    const desc = await page.locator('meta[name=description]').getAttribute('content')
    expect(desc).toContain('70% rule')
    expect((desc ?? '').length).toBeLessThanOrEqual(160)
    const graph = await page.locator('script[type="application/ld+json"]').evaluate((el) => JSON.parse(el.textContent ?? '{}'))
    const types = graph['@graph'].map((node: { '@type': string }) => node['@type']).sort()
    expect(types).toEqual(['BreadcrumbList', 'FAQPage', 'SoftwareApplication', 'SoftwareSourceCode'])
    const app = graph['@graph'].find((node: { '@type': string }) => node['@type'] === 'SoftwareApplication')
    expect(app.offers.price).toBe('89.00')
    expect(app.offers.url).toBe('https://benthepythondev.gumroad.com/l/jlyufu')
    await shot(page, 'wholesaler-landing')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'wholesaler-landing')
  })

  test('@live h1 stays within two lines and the page has no sideways overflow at four widths', async ({ page }) => {
    for (const width of [1440, 1024, 768, 390]) {
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      await page.goto(PAGE)
      const h1 = page.locator('h1')
      const lines = await h1.evaluate((el) => {
        const style = getComputedStyle(el)
        const rect = el.getBoundingClientRect()
        return Math.round(rect.height / parseFloat(style.lineHeight))
      })
      expect(lines, `h1 at ${width}px`).toBeLessThanOrEqual(2)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
      expect(overflow, `horizontal overflow at ${width}px`).toBeLessThanOrEqual(1)
      if (width === 390 || width === 1440) await shot(page, 'wholesaler-layout')
    }
  })

  test('@live calculator computes the 70% rule by hand for working, negative and invalid inputs', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(PAGE)
    const body = page.locator('main').innerText()
    expect(await body).toContain('Maximum allowable offer')
    expect(await page.locator('.flag-list li').count()).toBe(7)
    expect(await page.locator('.flag-list').innerText()).toContain('Negative spread')
    expect(await page.locator('.flag-list').innerText()).toContain('negative_spread')

    await expect(page.locator('#out-mao')).toHaveText('$132,000')
    await expect(page.locator('#out-spread')).toHaveText('$12,000')
    await expect(page.locator('#out-equity')).toHaveText('$90,000')
    await expect(page.locator('#out-verdict')).toContainText('Deal works under the 70% rule with a $12,000 spread.')

    await page.locator('#calc-arv').fill('200000')
    await page.locator('#calc-repairs').fill('20000')
    await page.locator('#calc-fee').fill('10000')
    await page.locator('#calc-price').fill('90000')
    await expect(page.locator('#out-mao')).toHaveText('$110,000')
    await expect(page.locator('#out-spread')).toHaveText('$20,000')
    await expect(page.locator('#out-equity')).toHaveText('$80,000')
    await expect(page.locator('#out-verdict')).toContainText('Deal works under the 70% rule with a $20,000 spread.')
    await shot(page, 'wholesaler-calculator')

    await page.locator('#calc-price').fill('130000')
    await expect(page.locator('#out-mao')).toHaveText('$110,000')
    await expect(page.locator('#out-spread')).toHaveText('-$20,000')
    await expect(page.locator('#out-verdict')).toContainText('Above the 70% ceiling by $20,000. Renegotiate or pass.')
    await expect(page.locator('#out-verdict')).toHaveClass(/bad/)

    await page.locator('#calc-arv').fill('0')
    await expect(page.locator('#out-mao')).toHaveText('n/a')
    await expect(page.locator('#out-spread')).toHaveText('n/a')
    await expect(page.locator('#out-equity')).toHaveText('n/a')
    await expect(page.locator('#out-verdict')).toHaveText('Enter an ARV and contract price above 0 with repairs and fee at 0 or more.')
    await expect(page.locator('#out-verdict')).toHaveClass(/bad/)

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    await expect(page.locator('#out-mao')).toHaveText('$132,000')
    await shot(page, 'wholesaler-calculator')
  })

  test('@live FAQ disclosures open and close', async ({ page }) => {
    await page.goto(PAGE)
    const faq = page.locator('details')
    await expect(faq).toHaveCount(5)
    const second = faq.nth(1)
    await expect(second).not.toHaveAttribute('open', '')
    await second.locator('summary').click()
    await expect(second).toHaveAttribute('open', '')
    await expect(second.locator('p')).toContainText('deal_id')
    await expect(second.locator('p')).toContainText('last_contact_date')
    await second.locator('summary').click()
    await expect(second).not.toHaveAttribute('open', '')
    await expect(faq.nth(3).locator('p')).toContainText('$89')
    await expect(faq.nth(4).locator('p')).toContainText('MIT licensed')
  })

  test('@live checkout links keep gclid and utm and fire checkout_start', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(`${PAGE}?gclid=probe123&utm_source=newsletter&utm_medium=email&utm_campaign=wholesaler`)
    const links = await page.locator('a[data-cta]').all()
    expect(links.length).toBeGreaterThanOrEqual(4)
    for (const link of links) {
      const href = await link.getAttribute('href')
      for (const key of ['gclid=probe123', 'utm_source=newsletter', 'utm_medium=email', 'utm_campaign=wholesaler']) {
        expect(href, key).toContain(key)
      }
    }
    const loaded = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer)
    const view = loaded.find((item) => item.event === 'pricing_view')
    expect(view?.product).toBe('real-estate-wholesaler-deal-ops-pack')
    expect(String(view?.price)).toBe('89')
    expect(view?.gclid).toBe('probe123')

    await page.evaluate(() => {
      document.addEventListener('click', (event) => event.preventDefault(), true)
      ;(window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer = []
    })
    await page.locator('a[data-cta="buy-nav"]').click()
    const pushed = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, string>> }).dataLayer)
    const start = pushed.find((item) => item.event === 'checkout_start' && item.cta === 'buy-nav')
    expect(start).toBeTruthy()
    expect(start?.gclid).toBe('probe123')
    expect(String(start?.price)).toBe('89')

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    const navCta = page.locator('a[data-cta="buy-nav"]')
    await expect(navCta).toBeInViewport()
    const box = await navCta.boundingBox()
    expect(box).not.toBeNull()
    expect(box!.y).toBeGreaterThanOrEqual(0)
    expect(box!.y + box!.height).toBeLessThanOrEqual(844)
  })

  test('@live developer files render as separate lines and every linked asset answers 200', async ({ page }) => {
    await page.goto(PAGE)
    const block = page.locator('pre.code-block')
    await expect(block).toHaveCount(1)
    const text = await block.innerText()
    const lines = text.split('\n').filter((line) => line.trim() !== '')
    expect(lines.length).toBe(3)
    expect(lines[0]).toContain('python3 deal_pipeline.py serve')
    expect(lines[1]).toContain('curl -sS http://127.0.0.1:8765/deals')
    expect(lines[2]).toContain('curl -sS http://127.0.0.1:8765/summary')
    for (const target of ['/real-estate-wholesaler-deal-ops-pack/llms.txt', '/real-estate-wholesaler-deal-ops-pack/og.png', '/favicon.ico']) {
      const res = await page.request.get(target)
      expect(res.status(), target).toBe(200)
    }
  })
})
