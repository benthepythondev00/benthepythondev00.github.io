import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const route = '/federal-sled-grant-pipeline-ops-pack/'

function watch(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (m) => { if (m.type() === 'error') errors.push(`console error: ${m.text()}`) })
  page.on('pageerror', (e) => errors.push(`page error: ${e.message}`))
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`${r.status()} ${r.request().method()} ${r.url()}`) })
  return errors
}

async function openLocal(page: Page, width: number) {
  await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
  await page.route(/^https?:\/\/(?!127\.0\.0\.1|localhost)/, (r) => r.fulfill({ status: 200, contentType: 'text/css', body: '' }))
  const response = await page.goto(route, { waitUntil: 'networkidle' })
  expect(response?.status()).toBe(200)
}

test.describe('Federal and SLED grant pipeline OSS starter docs', () => {
  test('renders at 1440 and 390 without errors, overflow or dead anchors', async ({ page }) => {
    const errors = watch(page)
    await openLocal(page, 1440)

    await expect(page.locator('h1')).toHaveText('Federal and SLED Grant Pipeline CLI')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute(
      'content',
      'https://benthepythondev00.github.io/federal-sled-grant-pipeline-ops-pack/og.png',
    )

    const jsonLd = await page.locator('script[type="application/ld+json"]').textContent()
    const data = JSON.parse(jsonLd || '{}')
    const types = data['@graph'].map((node: { '@type': string }) => node['@type'])
    expect(types).toEqual(['BreadcrumbList', 'SoftwareSourceCode', 'SoftwareApplication', 'FAQPage'])

    const nav = page.locator('header nav a')
    for (let i = 0; i < await nav.count(); i++) {
      const href = await nav.nth(i).getAttribute('href')
      if (href?.startsWith('#')) await expect(page.locator(href)).toHaveCount(1)
    }

    const external = page.locator('a[href^="http"]')
    for (let i = 0; i < await external.count(); i++) {
      const link = external.nth(i)
      await expect(link).toHaveAttribute('target', '_blank')
      await expect(link).toHaveAttribute('rel', /noopener/)
    }

    const productLinks = page.locator('a[href^="https://benthepythondev.gumroad.com/l/cjbfx"]')
    expect(await productLinks.count()).toBeGreaterThanOrEqual(4)

    const body = await page.locator('body').innerText()
    expect(body).toContain('$7,595,000.00')
    expect(body).toContain('$4,314,000.00')
    expect(body).toContain('$2,650,000.00')
    expect(body).not.toMatch(/\{\{[^}]+\}\}|\bundefined\b|\bNaN\b/)

    const broken = await page.evaluate(() => Array.from(document.querySelectorAll('img'))
      .filter((i) => i.complete && i.naturalWidth === 0).length)
    expect(broken).toBe(0)

    fs.mkdirSync(shots, { recursive: true })
    await page.screenshot({ path: path.join(shots, 'federal-sled-grant-oss-1440.png'), fullPage: true })

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(route, { waitUntil: 'networkidle' })
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
    expect(overflow).toBeLessThanOrEqual(1)
    const tiny = await page.evaluate(() => {
      const out: string[] = []
      for (const element of Array.from(document.querySelectorAll('a[href], button, select, input'))) {
        const rect = element.getBoundingClientRect()
        if (rect.width > 0 && rect.height > 0 && rect.height < 24) out.push(element.textContent || element.outerHTML)
      }
      return out
    })
    expect(tiny).toEqual([])
    await page.screenshot({ path: path.join(shots, 'federal-sled-grant-oss-390.png'), fullPage: true })
    expect(errors).toEqual([])
  })

  test('fit-weighted calculator matches the CLI rules', async ({ page }) => {
    await openLocal(page, 1440)
    await page.locator('#calc-award').fill('250000')
    await page.locator('#calc-fit').selectOption('MEDIUM')
    await page.locator('#calc-days').fill('10')
    await expect(page.locator('#out-weighted')).toHaveText('$125,000.00')
    await expect(page.locator('#out-bucket')).toHaveText('8 to 30 days')
    await expect(page.locator('#out-flag')).toHaveText('due_30')
    await expect(page.locator('#out-verdict')).toContainText('$125,000.00')

    await page.locator('#calc-fit').selectOption('LOW')
    await page.locator('#calc-days').fill('-3')
    await expect(page.locator('#out-weighted')).toHaveText('$50,000.00')
    await expect(page.locator('#out-bucket')).toHaveText('overdue')
    await expect(page.locator('#out-flag')).toHaveText('overdue')

    await page.locator('#calc-award').fill('-1')
    await expect(page.locator('#out-weighted')).toHaveText('n/a')
    await expect(page.locator('#out-bucket')).toHaveText('n/a')
  })

  test('@live documents the starter and checkout for a logged-out visitor', async ({ page }) => {
    await page.route(/^https?:\/\/(?!127\.0\.0\.1|localhost)/, (r) => r.fulfill({ status: 200, contentType: 'text/css', body: '' }))
    await page.goto(route)
    await expect(page.locator('h1')).toHaveText('Federal and SLED Grant Pipeline CLI')
    await expect(page.locator('a[href^="https://benthepythondev.gumroad.com/l/cjbfx"]').first()).toBeVisible()
  })
})
