import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const route = '/oss-shopify-plus-margin-sku-audit-kit/'
const productUrl = 'https://benthepythondev.gumroad.com/l/rshzfi?utm_source=oss_starter&utm_medium=docs&utm_campaign=factory_bundles'

function watch(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (m) => { if (m.type() === 'error') errors.push(`console error: ${m.text()}`) })
  page.on('pageerror', (e) => errors.push(`page error: ${e.message}`))
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`${r.status()} ${r.request().method()} ${r.url()}`) })
  return errors
}

test.describe('marginop OSS starter docs', () => {
  test('renders at 1440 and 390 without errors, overflow or dead anchors', async ({ page }) => {
    const errors = watch(page)
    await page.setViewportSize({ width: 1440, height: 900 })
    const response = await page.goto(route, { waitUntil: 'networkidle' })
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

    const productLinks = page.locator(`a[href="${productUrl}"]`)
    expect(await productLinks.count()).toBeGreaterThanOrEqual(2)

    const body = await page.locator('body').innerText()
    expect(body).toContain('$41,180.50')
    expect(body).toContain('$17,377.70')
    expect(body).toContain('57.8%')
    expect(body).toContain('$972.22')
    expect(body).not.toMatch(/\{\w+\}|\bundefined\b|\bNaN\b/)

    for (const relative of ['llms.txt', 'SKILL.md']) {
      const res = await page.request.get(route + relative)
      expect(res.status()).toBe(200)
    }

    fs.mkdirSync(shots, { recursive: true })
    await page.screenshot({ path: path.join(shots, 'oss-shopify-plus-margin-sku-audit-kit-1440.png'), fullPage: true })

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(route, { waitUntil: 'networkidle' })
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
    expect(overflow).toBeLessThanOrEqual(1)
    const tiny = await page.evaluate(() => {
      const out: string[] = []
      for (const element of Array.from(document.querySelectorAll('a[href], button'))) {
        const rect = element.getBoundingClientRect()
        if (rect.width > 0 && rect.height > 0 && rect.height < 24) out.push(element.textContent || element.outerHTML)
      }
      return out
    })
    expect(tiny).toEqual([])
    await page.screenshot({ path: path.join(shots, 'oss-shopify-plus-margin-sku-audit-kit-390.png'), fullPage: true })
    expect(errors).toEqual([])
  })
})
