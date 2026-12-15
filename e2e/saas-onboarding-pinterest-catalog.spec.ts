import { test, expect } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const SHOTS_DIR = process.env.QA_SHOTS_DIR || ''

test.describe('SaaS Onboarding & Billing Ops Pack — Pinterest Rich Pins & Catalog', () => {
  test('desktop 1440px: renders cleanly, ROI calculator, CSV inspector, and gclid/utm attribution work', async ({ page }) => {
    const errors: string[] = []
    page.on('pageerror', (err) => errors.push(err.message))
    page.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(msg.text())
    })

    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto('/saas-onboarding-billing-ops-pack/?gclid=test_gclid_123&utm_source=pinterest&utm_medium=rich_pin&utm_campaign=qa_test', {
      waitUntil: 'networkidle',
    })

    // No horizontal overflow
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
    expect(overflow).toBeLessThanOrEqual(1)

    // Primary hero CTA visible above fold and carries attributed Gumroad storefront URL
    const heroCta = page.locator('.hero a[data-gumroad-checkout]').first()
    await expect(heroCta).toBeVisible()
    const href = await heroCta.getAttribute('href')
    expect(href).toContain('https://benthepythondev.gumroad.com/l/iaftw')
    expect(href).toContain('gclid=test_gclid_123')
    expect(href).toContain('utm_campaign=qa_test')

    // Top nav primary CTA has high contrast white text (computed rgb(255, 255, 255))
    const navCtaColor = await page.locator('.top-nav a.btn-primary').evaluate((el) => getComputedStyle(el).color)
    expect(navCtaColor).toBe('rgb(255, 255, 255)')

    // All 4 2:3 vertical pins load cleanly with natural dimensions 1400x2100
    const pinImages = page.locator('.pin-media img')
    await expect(pinImages).toHaveCount(4)
    for (let i = 0; i < 4; i++) {
      await pinImages.nth(i).scrollIntoViewIfNeeded()
      const dims = await pinImages.nth(i).evaluate((img: HTMLImageElement) => ({
        complete: img.complete,
        w: img.naturalWidth,
        h: img.naturalHeight,
      }))
      expect(dims.complete).toBe(true)
      expect(dims.w).toBe(1400)
      expect(dims.h).toBe(2100)
    }

    // Scroll back to top and optionally capture desktop screenshot
    await page.evaluate(() => window.scrollTo(0, 0))
    if (SHOTS_DIR) {
      fs.mkdirSync(SHOTS_DIR, { recursive: true })
      await page.screenshot({ path: path.join(SHOTS_DIR, 'pw-product-desktop-1440.png'), fullPage: false })
    }

    // Interactive ROI Calculator recalculates live
    await page.locator('#calc-hours').fill('10')
    await page.locator('#calc-rate').fill('100')
    await expect(page.locator('#out-hours')).toHaveText('520 hrs/yr')

    // Switch to Sample CSV tab and filter by EUR
    await page.locator('#tab-csv').click()
    await expect(page.locator('#panel-csv')).toBeVisible()
    await page.locator('#sample-currency-filter').selectOption('EUR')
    const eurRows = await page.locator('#sample-csv-body tr').count()
    expect(eurRows).toBe(2)

    // Switch to 3-node n8n JSON tab
    await page.locator('#tab-n8n').click()
    await expect(page.locator('#n8n-json-code')).toContainText('scheduleTrigger')
    await expect(page.locator('#n8n-json-code')).toContainText('googleSheets')

    expect(errors).toEqual([])
  })

  test('mobile 390px: zero horizontal overflow and above-fold CTA on product page and article guide', async ({ page }) => {
    const errors: string[] = []
    page.on('pageerror', (err) => errors.push(err.message))
    page.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(msg.text())
    })

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto('/saas-onboarding-billing-ops-pack/', { waitUntil: 'networkidle' })
    const prodOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
    expect(prodOverflow).toBeLessThanOrEqual(1)

    const heroCtaBox = await page.locator('.hero a[data-gumroad-checkout]').first().boundingBox()
    expect(heroCtaBox).not.toBeNull()
    expect((heroCtaBox?.y ?? 9999) + (heroCtaBox?.height ?? 0)).toBeLessThanOrEqual(844)

    if (SHOTS_DIR) {
      fs.mkdirSync(SHOTS_DIR, { recursive: true })
      await page.screenshot({ path: path.join(SHOTS_DIR, 'pw-product-mobile-390.png'), fullPage: false })
    }

    // Article Rich Pin guide at mobile 390px
    await page.goto('/saas-onboarding-billing-ops-pack/guide/', { waitUntil: 'networkidle' })
    const guideOverflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
    expect(guideOverflow).toBeLessThanOrEqual(1)
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article')

    if (SHOTS_DIR) {
      await page.screenshot({ path: path.join(SHOTS_DIR, 'pw-guide-mobile-390.png'), fullPage: false })
      await page.setViewportSize({ width: 1440, height: 900 })
      await page.screenshot({ path: path.join(SHOTS_DIR, 'pw-guide-desktop-1440.png'), fullPage: false })
    }

    expect(errors).toEqual([])
  })
})
