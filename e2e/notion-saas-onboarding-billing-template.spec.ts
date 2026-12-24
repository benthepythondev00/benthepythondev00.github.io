import { expect, test } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/notion-templates/saas-onboarding-billing-ops-pack/'
const CHECKOUT = 'https://benthepythondev.gumroad.com/l/iaftw'
const SHOTS = process.env.SCREENSHOT_DIR || path.join(process.env.TMPDIR || 'test-results', 'notion-saas-qa')

test.describe('Free Notion SaaS Onboarding & Billing Review Template', () => {
  test('@live serves indexable metadata, 18 + 5 sample ledgers, dual checker and all downloads', async ({ page }) => {
    const errors: string[] = []
    page.on('console', (msg) => { if (msg.type() === 'error') errors.push(msg.text()) })
    page.on('pageerror', (err) => errors.push(String(err)))

    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'index,follow')
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute(
      'href',
      'https://benthepythondev00.github.io/notion-templates/saas-onboarding-billing-ops-pack/'
    )
    await expect(page.locator('#review-ledger tbody tr')).toHaveCount(18)
    await expect(page.locator('#queue-ledger tbody tr')).toHaveCount(5)
    await expect(page.locator('a[data-cta="buy-hero"]')).toHaveAttribute('href', CHECKOUT)

    // Change-review checker checks
    await expect(page.locator('#cc-pct')).toHaveText('+20.00%')
    await expect(page.locator('#cc-status')).toHaveText('material_change')
    await expect(page.locator('#cc-dir')).toHaveText('increase')

    await page.locator('#cc-prev').fill('120')
    await page.locator('#cc-curr').fill('90')
    await expect(page.locator('#cc-pct')).toHaveText('-25.00%')
    await expect(page.locator('#cc-status')).toHaveText('material_change')
    await expect(page.locator('#cc-dir')).toHaveText('decrease')

    await page.locator('#cc-prev').fill('50')
    await page.locator('#cc-curr').fill('55')
    await expect(page.locator('#cc-pct')).toHaveText('+10.00%')
    await expect(page.locator('#cc-status')).toHaveText('material_change')

    await page.locator('#cc-prev').fill('0')
    await expect(page.locator('#cc-error')).toContainText('Require positive previous_value')

    // Invoice queue checker tab
    await page.locator('#tab-queue').click()
    await expect(page.locator('#qc-review')).toHaveText('EUR 1,180')
    await expect(page.locator('#qc-flag')).toHaveText('invoice_check')

    await page.locator('#qc-stage').selectOption('Provisioning')
    await expect(page.locator('#qc-review')).toHaveText('EUR 0')
    await expect(page.locator('#qc-flag')).toHaveText('provisioning_open')

    for (const asset of [
      PAGE + 'saas-onboarding-billing-notion-template.zip',
      PAGE + 'first-invoices-change-review-sample.csv',
      PAGE + 'onboarding-invoice-queue-sample.csv',
      PAGE + 'start-here.md',
      PAGE + 'custom-agent-billing-review-watch.md',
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
    await page.screenshot({ path: path.join(SHOTS, 'desktop-1440.png'), fullPage: false })

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)).toBe(false)
    await page.screenshot({ path: path.join(SHOTS, 'mobile-390.png'), fullPage: false })
    expect(errors).toEqual([])
  })

  test('@live propagates gclid and utm parameters to every Gumroad checkout link', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=probe89&utm_source=google&utm_medium=cpc&utm_campaign=saas_billing_notion&utm_term=invoice&utm_content=kit`)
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
      expect(link.href).toContain('gclid=probe89')
      expect(link.href).toContain('utm_source=google')
      expect(link.href).toContain('utm_medium=cpc')
      expect(link.href).toContain('utm_campaign=saas_billing_notion')
      expect(link.href).toContain('utm_term=invoice')
      expect(link.href).toContain('utm_content=kit')
    }
    await page.locator('a[data-cta="buy-hero"]').click()
    const dl = await page.evaluate(() => (window as unknown as { dataLayer: Array<Record<string, unknown>> }).dataLayer)
    const start = dl.find((ev) => ev.event === 'checkout_start' && ev.cta === 'buy-hero')
    expect(start).toBeTruthy()
    expect(start?.gclid).toBe('probe89')
    expect(String(start?.price)).toBe('89')
  })
})
