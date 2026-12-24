import { expect, test } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/'
const CHECKOUT = 'https://benthepythondev.gumroad.com/l/lnempj'
const SHOTS = process.env.SCREENSHOT_DIR || path.join(process.env.TMPDIR || 'test-results', 'notion-pet-qa')

test.describe('Free Notion Pet Portrait Print-Readiness Template', () => {
  test('@live serves indexable metadata, tested 24-row ledger, checker and all downloads', async ({ page }) => {
    const errors: string[] = []
    page.on('console', (msg) => { if (msg.type() === 'error') errors.push(msg.text()) })
    page.on('pageerror', (err) => errors.push(String(err)))

    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'index,follow')
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute(
      'href',
      'https://benthepythondev00.github.io/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/'
    )
    await expect(page.locator('#sample-ledger tbody tr')).toHaveCount(24)
    await expect(page.locator('a[data-cta="buy-hero"]')).toHaveAttribute('href', CHECKOUT)

    await expect(page.locator('#rc-ppi')).toHaveText('300')
    await expect(page.locator('#rc-status')).toHaveText('print_ready')
    await expect(page.locator('#rc-reason')).toHaveText('meets_dimension_threshold')

    await page.locator('#rc-width').fill('800')
    await page.locator('#rc-height').fill('1000')
    await expect(page.locator('#rc-ppi')).toHaveText('100')
    await expect(page.locator('#rc-status')).toHaveText('insufficient_resolution')
    await expect(page.locator('#rc-reason')).toHaveText('below_minimum_ppi')

    await page.locator('#rc-present').selectOption('false')
    await expect(page.locator('#rc-ppi')).toHaveText('-')
    await expect(page.locator('#rc-status')).toHaveText('manual_review')
    await expect(page.locator('#rc-reason')).toHaveText('absent_image')

    await page.locator('#rc-present').selectOption('true')
    await page.locator('#rc-width').fill('3200')
    await page.locator('#rc-height').fill('4000')
    await page.locator('#rc-pw').fill('16')
    await page.locator('#rc-ph').fill('20')
    await page.locator('#rc-minppi').fill('200')
    await expect(page.locator('#rc-ppi')).toHaveText('200')
    await expect(page.locator('#rc-status')).toHaveText('print_ready')

    await page.locator('#rc-pw').fill('0')
    await expect(page.locator('#rc-error')).toContainText(
      'Require order_id and positive print_width_in, print_height_in, min_ppi'
    )

    for (const asset of [
      PAGE + 'pet-portrait-print-readiness-notion-template.zip',
      PAGE + 'print-order-triage-sample.csv',
      PAGE + 'start-here.md',
      PAGE + 'custom-agent-print-triage-watch.md',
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

    await page.goto(PAGE)
    await page.setViewportSize({ width: 1440, height: 900 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)).toBe(false)
    fs.mkdirSync(SHOTS, { recursive: true })
    await page.screenshot({ path: path.join(SHOTS, 'notion-pet-1440.png'), fullPage: false })
    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)).toBe(false)
    await page.screenshot({ path: path.join(SHOTS, 'notion-pet-390.png'), fullPage: false })
    expect(errors).toEqual([])
  })

  test('@live propagates gclid and utm parameters to every Gumroad checkout link', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=probe999&utm_source=google&utm_medium=cpc&utm_campaign=pet_template&utm_term=print&utm_content=kit`)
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
      expect(link.href).toContain('utm_campaign=pet_template')
      expect(link.href).toContain('utm_term=print')
      expect(link.href).toContain('utm_content=kit')
    }
    await page.locator('a[data-cta="buy-hero"]').click()
    const dl = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, unknown>> }).dataLayer)
    const start = dl.find((ev) => ev.event === 'checkout_start' && ev.cta === 'buy-hero')
    expect(start).toBeTruthy()
    expect(start?.gclid).toBe('probe999')
    expect(String(start?.price)).toBe('79')
  })
})
