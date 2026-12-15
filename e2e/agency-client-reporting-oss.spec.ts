// Free agency-client-reporting-pack starter page: metadata, structured data,
// working file links, Gumroad attribution and no overflow at phone and desktop widths.
// @live reads the shipped static page only and submits nothing.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/oss/agency-client-reporting-pack/'
const PACK = 'https://benthepythondev.gumroad.com/l/vqblwh'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await page.screenshot({ path: path.join(SHOTS, `${name}.png`), fullPage: true })
}

function watchErrors(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (msg) => { if (msg.type() === 'error') errors.push(`console: ${msg.text()}`) })
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`))
  page.on('response', (res) => { if (res.status() >= 400) errors.push(`${res.status()} ${res.url()}`) })
  return errors
}

test.describe('Free agency client KPI alerting starter', () => {
  test('@live page answers 200 with canonical metadata, one h1 and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Free Agency Client KPI Alerting CLI (Python) | kpi-ops Starter')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('Free agency client KPI alerting CLI')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/oss/agency-client-reporting-pack/')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /computes CPL from spend and leads/)
    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect(byType.get('SoftwareApplication').offers.price).toBe('0')
    expect(byType.get('HowTo').step).toHaveLength(3)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(5)
    expect(await page.locator('details').count()).toBe(5)
    expect(errors).toEqual([])
  })

  test('@live commands, sample counts and the $49 pack attribution are on the screen', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 kpi_ops.py evaluate examples/sample_kpis.csv --out out')
    expect(text).toContain('"accepted": 12, "breaches": 3, "duplicates": 0, "no_data": 1')
    expect(text).toContain('"rows_read": 12, "warnings_count": 1, "warns": 4')
    expect(text).toContain('12-row sample')
    expect(text).toContain('8 clients')
    expect(text).toContain('$1,841.67')
    expect(text).toContain('$1,990.67')
    expect(text).toContain('0.74 days')
    expect(text).toContain('$23,839.00')
    const buy = page.locator('.cta-band a.btn-primary')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${PACK.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?utm_source=github_oss`))
    await expect(buy).toContainText('$49')
    await expect(page.locator('a.btn-secondary[href*="listingrail.com/packs/agency-client-kpi-alerting/"]').last()).toBeVisible()
    for (const href of ['kpi_ops.py', 'README.md', 'SKILL.md', 'llms.txt', 'examples/sample_kpis.csv', 'examples/pack_schema_sample.csv', 'LICENSE']) {
      const response = await page.request.get(new URL(href, page.url()).toString())
      expect(response.status(), href).toBe(200)
    }
    expect(errors).toEqual([])
  })

  test('@live the layout has no sideways overflow and no broken images at every width', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    for (const width of [375, 390, 430, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      expect(await page.evaluate(() => document.documentElement.scrollWidth), `overflow at ${width}`).toBeLessThanOrEqual(width)
      const broken = await page.evaluate(() => [...document.images].filter((img) => !img.complete || img.naturalWidth === 0).length)
      expect(broken, `broken images at ${width}`).toBe(0)
    }
    await page.setViewportSize({ width: 1440, height: 900 })
    await shot(page, 'agency-client-reporting-oss-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'agency-client-reporting-oss-390')
    expect(errors).toEqual([])
  })

  test('@live the page links to the buyer guide and public source', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    await expect(page.locator('a[href*="listingrail.com/packs/agency-client-kpi-alerting/"]')).toHaveCount(1)
    await expect(page.locator('a[href*="github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/agency-client-reporting-pack"]')).not.toHaveCount(0)
    expect(errors).toEqual([])
  })
})
