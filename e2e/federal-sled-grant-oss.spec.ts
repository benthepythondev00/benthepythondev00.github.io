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

async function openLocal(page: Page, width: number, dark = false) {
  await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
  await page.emulateMedia({ colorScheme: dark ? 'dark' : 'light' })
  await page.route(/^https?:\/\/(?!127\.0\.0\.1|localhost)/, (r) => r.fulfill({ status: 200, contentType: 'text/css', body: '' }))
  const response = await page.goto(route, { waitUntil: 'networkidle' })
  expect(response?.status()).toBe(200)
}

test.describe('Federal and SLED grant pipeline OSS starter docs', () => {
  test('renders cleanly at 1440, 1024, 768, 430, 390 and 375 in light and dark', async ({ page }) => {
    const errors = watch(page)
    fs.mkdirSync(shots, { recursive: true })

    for (const width of [1440, 1024, 768, 430, 390, 375]) {
      await openLocal(page, width)
      await expect(page.locator('h1')).toHaveText('Federal and SLED grant pipeline CLI')
      await expect(page.locator('h1')).toHaveCount(1)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
      expect(overflow, `${width}px sideways overflow`).toBeLessThanOrEqual(1)
      const broken = await page.evaluate(() => Array.from(document.querySelectorAll('img'))
        .filter((i) => i.complete && i.naturalWidth === 0).length)
      expect(broken).toBe(0)
      const body = await page.locator('body').innerText()
      expect(body).toContain('$7,595,000.00')
      expect(body).toContain('$4,314,000.00')
      expect(body).not.toMatch(/\{\{[^}]+\}\}|\bundefined\b|\bNaN\b/)
      if (width <= 560) {
        const tiny = await page.evaluate(() => {
          const out: string[] = []
          for (const element of Array.from(document.querySelectorAll('a[href], button, select, input'))) {
            const rect = element.getBoundingClientRect()
            if (rect.width > 0 && rect.height > 0 && rect.height < 24) out.push(element.textContent || element.outerHTML)
          }
          return out
        })
        expect(tiny, `${width}px tiny controls`).toEqual([])
      }
      const clipped = await page.evaluate(() => {
        const out: string[] = []
        for (const element of Array.from(document.querySelectorAll('.table-scroll, .ledger figcaption, .stat .v'))) {
          if (element.scrollWidth > element.clientWidth + 1) out.push(`${element.className || element.tagName}:${element.textContent?.trim().slice(0, 30)}`)
        }
        return out
      })
      expect(clipped, `${width}px clipped text`).toEqual([])
      await page.screenshot({ path: path.join(shots, `federal-sled-grant-oss-${width}.png`), fullPage: true })
    }

    for (const width of [1440, 390]) {
      await openLocal(page, width, true)
      const bg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor)
      expect(bg).not.toBe('rgb(244, 247, 251)')
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
      expect(overflow, `${width}px dark sideways overflow`).toBeLessThanOrEqual(1)
      await page.screenshot({ path: path.join(shots, `federal-sled-grant-oss-${width}-dark.png`), fullPage: true })
    }
    expect(errors).toEqual([])
  })

  test('metadata, JSON-LD, links and code presentation', async ({ page }) => {
    await openLocal(page, 1440)
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute(
      'content',
      'https://benthepythondev00.github.io/federal-sled-grant-pipeline-ops-pack/og.png',
    )
    const jsonLd = await page.locator('script[type="application/ld+json"]').textContent()
    const data = JSON.parse(jsonLd || '{}')
    const types = data['@graph'].map((node: { '@type': string }) => node['@type'])
    expect(types).toEqual(['BreadcrumbList', 'SoftwareSourceCode', 'SoftwareApplication', 'FAQPage'])

    const external = page.locator('a[href^="http"]')
    for (let i = 0; i < await external.count(); i++) {
      const link = external.nth(i)
      await expect(link).toHaveAttribute('target', '_blank')
      await expect(link).toHaveAttribute('rel', /noopener/)
    }
    expect(await page.locator('a[href^="https://benthepythondev.gumroad.com/l/cjbfx"]').count()).toBeGreaterThanOrEqual(4)

    const pre = page.locator('pre.code-block')
    await expect(pre).toHaveCount(1)
    const preText = await pre.innerText()
    expect(preText.split('\n').filter((line) => line.trim())).toHaveLength(3)
    const whiteSpace = await pre.evaluate((el) => getComputedStyle(el).whiteSpace)
    expect(whiteSpace).toBe('pre')
  })

  test('fit-weighted calculator matches the CLI rules and select labels do not clip', async ({ page }) => {
    await openLocal(page, 1440)
    const options = await page.locator('#calc-fit option').allTextContents()
    expect(options).toEqual(['HIGH (1.0)', 'MEDIUM (0.5)', 'LOW (0.2)'])
    const selectWidth = await page.locator('#calc-fit').evaluate((el) => el.getBoundingClientRect().width)
    expect(selectWidth).toBeGreaterThan(170)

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

    await openLocal(page, 1024)
    const selectWidth1024 = await page.locator('#calc-fit').evaluate((el) => el.getBoundingClientRect().width)
    expect(selectWidth1024).toBeGreaterThan(170)
  })

  test('@live documents the starter and checkout for a logged-out visitor', async ({ page }) => {
    await page.route(/^https?:\/\/(?!127\.0\.0\.1|localhost)/, (r) => r.fulfill({ status: 200, contentType: 'text/css', body: '' }))
    await page.goto(route)
    await expect(page.locator('h1')).toHaveText('Federal and SLED grant pipeline CLI')
    await expect(page.locator('a[href^="https://benthepythondev.gumroad.com/l/cjbfx"]').first()).toBeVisible()
  })
})
