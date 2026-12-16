import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const route = '/oss-shopify-plus-margin-sku-audit-kit/'
const productBase = 'https://benthepythondev.gumroad.com/l/rshzfi'
const gtmPattern = 'https://www.googletagmanager.com/**'

function watch(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (m) => { if (m.type() === 'error') errors.push(`console error: ${m.text()}`) })
  page.on('pageerror', (e) => errors.push(`page error: ${e.message}`))
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`${r.status()} ${r.request().method()} ${r.url()}`) })
  return errors
}

async function open(page: Page, url: string) {
  await page.route(gtmPattern, (r) => r.fulfill({ status: 200, contentType: 'application/javascript', body: '' }))
  const response = await page.goto(url, { waitUntil: 'load' })
  await page.evaluate(() => document.fonts.ready)
  return response
}

test.describe('marginop OSS starter docs', () => {
  test('@live renders at 1440 and 390 without errors, overflow or dead anchors', async ({ page }) => {
    const errors = watch(page)
    await page.setViewportSize({ width: 1440, height: 900 })
    const response = await open(page, route)
    expect(response?.status()).toBe(200)

    await expect(page.locator('h1')).toHaveText('Shopify margin and SKU audit from a product CSV')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page).toHaveTitle(/marginop: Shopify Plus margin and SKU audit CLI/)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute(
      'content',
      'https://benthepythondev00.github.io/oss-shopify-plus-margin-sku-audit-kit/og.png',
    )
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute(
      'href',
      'https://benthepythondev00.github.io/oss-shopify-plus-margin-sku-audit-kit/',
    )

    const jsonLd = await page.locator('script[type="application/ld+json"]').textContent()
    const data = JSON.parse(jsonLd || '{}')
    const types = data['@graph'].map((node: { '@type': string }) => node['@type'])
    expect(types).toEqual(['SoftwareSourceCode', 'FAQPage'])

    const fontState = await page.evaluate(() => ({
      body: document.fonts.check('16px "IBM Plex Sans"'),
      display: document.fonts.check('700 40px "Space Grotesk"'),
    }))
    expect(fontState).toEqual({ body: true, display: true })

    const nav = page.locator('header nav a')
    for (let i = 0; i < await nav.count(); i++) {
      const href = await nav.nth(i).getAttribute('href')
      expect(href).toMatch(/^#[a-z]+$/)
      await expect(page.locator(href || '#')).toHaveCount(1)
    }

    const external = page.locator('a[href^="http"]')
    for (let i = 0; i < await external.count(); i++) {
      const link = external.nth(i)
      await expect(link).toHaveAttribute('target', '_blank')
      await expect(link).toHaveAttribute('rel', /noopener/)
      await expect(link).toHaveAttribute('data-qa-skip', '')
    }

    const productLinks = page.locator(`a[href^="${productBase}"]`)
    expect(await productLinks.count()).toBeGreaterThanOrEqual(2)
    for (let i = 0; i < await productLinks.count(); i++) {
      const href = await productLinks.nth(i).getAttribute('href')
      expect(href).toContain('utm_source=oss_starter')
      expect(href).toContain('utm_medium=docs')
      expect(href).toContain('utm_campaign=factory_bundles')
      expect(href).toContain('client_reference_id=')
    }

    const body = await page.locator('body').innerText()
    expect(body).toContain('$41,180.50')
    expect(body).toContain('$17,377.70')
    expect(body).toContain('57.8%')
    expect(body).toContain('$972.22')
    expect(body).toContain('Negative margin')
    expect(body).toContain('Below target margin')
    expect(body).not.toContain('below_target_margin')
    expect(body).not.toContain('negative_margin')
    expect(body).not.toContain('zero_price')
    expect(body).not.toMatch(/\{\w+\}|\bundefined\b|\bNaN\b/)

    for (const relative of ['llms.txt', 'SKILL.md']) {
      const res = await page.request.get(route + relative)
      expect(res.status()).toBe(200)
    }

    fs.mkdirSync(shots, { recursive: true })
    await page.screenshot({ path: path.join(shots, 'oss-shopify-plus-margin-sku-audit-kit-1440.png'), fullPage: true })

    await page.setViewportSize({ width: 390, height: 844 })
    await open(page, route)
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
    expect(overflow).toBeLessThanOrEqual(1)
    const tiny = await page.evaluate(() => {
      const out: string[] = []
      for (const element of Array.from(document.querySelectorAll('a[href], button, summary'))) {
        const rect = element.getBoundingClientRect()
        if (rect.width > 0 && rect.height > 0 && rect.height < 24) out.push(element.textContent || element.outerHTML)
      }
      return out
    })
    expect(tiny).toEqual([])
    await page.screenshot({ path: path.join(shots, 'oss-shopify-plus-margin-sku-audit-kit-390.png'), fullPage: true })
    expect(errors).toEqual([])
  })

  test('captures attribution from query params and forwards it to Gumroad links', async ({ page }) => {
    const errors = watch(page)
    const query = '?gclid=qa-gclid-123&utm_source=qa_source&utm_medium=qa_medium&utm_campaign=qa_campaign&utm_term=qa_term&utm_content=qa_content'
    await open(page, route + query)
    const attribution = await page.evaluate(() => {
      const links = Array.from(document.querySelectorAll('a[href*="benthepythondev.gumroad.com"]')).map((a) => (a as HTMLAnchorElement).href)
      return { links, dataLayer: (window as any).dataLayer || [], session: (window as any).__ieSessionId }
    })
    expect(attribution.session).toBeTruthy()
    expect(attribution.links.length).toBeGreaterThanOrEqual(2)
    for (const href of attribution.links) {
      expect(href).toContain('gclid=qa-gclid-123')
      expect(href).toContain('utm_source=qa_source')
      expect(href).toContain('utm_medium=qa_medium')
      expect(href).toContain('utm_campaign=qa_campaign')
      expect(href).toContain('utm_term=qa_term')
      expect(href).toContain('utm_content=qa_content')
      expect(href).toContain('client_reference_id=')
    }
    const pricingView = attribution.dataLayer.find((row: any) => row && row.event === 'pricing_view')
    expect(pricingView).toBeTruthy()
    expect(pricingView.gclid).toBe('qa-gclid-123')
    expect(pricingView.utm_source).toBe('qa_source')
    expect(pricingView.ie_session_id).toBe(attribution.session)

    await page.locator(`a[href^="${productBase}"]`).first().evaluate((el) => {
      el.addEventListener('click', (event) => event.preventDefault(), { once: true })
      ;(el as HTMLAnchorElement).click()
    })
    const starts = await page.evaluate(() => ((window as any).dataLayer || []).filter((row: any) => row && row.event === 'checkout_start'))
    expect(starts.length).toBeGreaterThanOrEqual(1)
    expect(starts[0].link_url).toContain('gclid=qa-gclid-123')
    expect(starts[0].ie_session_id).toBe(attribution.session)
    expect(errors).toEqual([])
  })

  test('reads attribution from the URL when localStorage is blocked', async ({ page }) => {
    await page.addInitScript(() => {
      Object.defineProperty(window, 'localStorage', {
        configurable: true,
        get() { throw new DOMException('blocked', 'SecurityError') },
      })
    })
    await open(page, route + '?gclid=blocked-gclid&utm_source=blocked_source')
    const state = await page.evaluate(() => {
      const links = Array.from(document.querySelectorAll('a[href*="benthepythondev.gumroad.com"]')).map((a) => (a as HTMLAnchorElement).href)
      return { links, dataLayer: (window as any).dataLayer || [], session: (window as any).__ieSessionId }
    })
    expect(state.session).toBeTruthy()
    for (const href of state.links) {
      expect(href).toContain('gclid=blocked-gclid')
      expect(href).toContain('utm_source=blocked_source')
      expect(href).toContain('utm_medium=docs')
      expect(href).toContain('utm_campaign=factory_bundles')
    }
    expect(state.dataLayer.some((row: any) => row && row.event === 'pricing_view' && row.gclid === 'blocked-gclid')).toBe(true)
  })

  test('renders all review widths and dark mode without overflow', async ({ page }) => {
    const errors = watch(page)
    fs.mkdirSync(shots, { recursive: true })
    for (const width of [375, 430, 768, 1024]) {
      await page.setViewportSize({ width, height: width < 600 ? 844 : 900 })
      await open(page, route)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
      expect(overflow, `width ${width}`).toBeLessThanOrEqual(1)
    }
    for (const [scheme, width] of [['dark', 390], ['dark', 1440]] as const) {
      await page.emulateMedia({ colorScheme: scheme })
      await page.setViewportSize({ width, height: width < 600 ? 844 : 900 })
      await open(page, route)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
      expect(overflow, `${scheme} ${width}`).toBeLessThanOrEqual(1)
      const colors = await page.evaluate(() => {
        const body = getComputedStyle(document.body)
        const heading = getComputedStyle(document.querySelector('h1') as HTMLElement)
        return { bg: body.backgroundColor, ink: body.color, heading: heading.color }
      })
      expect(colors.bg).not.toBe('rgb(241, 245, 245)')
      expect(colors.ink).not.toBe(colors.bg)
      expect(colors.heading).not.toBe(colors.bg)
      await page.screenshot({ path: path.join(shots, `oss-shopify-plus-margin-sku-audit-kit-${width}-${scheme}.png`), fullPage: true })
    }
    expect(errors).toEqual([])
  })
})
