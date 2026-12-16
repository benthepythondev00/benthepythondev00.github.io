// Free Creator UGC Sponsorship & Rate-Card Ops Pack starter page: metadata, structured data,
// working file links, Gumroad attribution and no overflow at phone and desktop widths.
// @live reads the shipped static page only and submits nothing.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/oss-creator-ugc-sponsorship-ops-pack/'
const PACK = 'https://benthepythondev.gumroad.com/l/scekld'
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

test.describe('Free UGC sponsorship rate-card CLI starter', () => {
  test('@live page answers 200 with canonical metadata, one h1 and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('UGC Sponsorship Rate-Card CLI: free Python tool (MIT)')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('UGC sponsorship quotes')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/oss-creator-ugc-sponsorship-ops-pack/')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /rate-card quotes/)
    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect(byType.get('SoftwareSourceCode').offers.price).toBe('0')
    expect(byType.get('HowTo').step).toHaveLength(3)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(5)
    expect(await page.locator('details').count()).toBe(5)
    expect(errors).toEqual([])
  })

  test('@live commands, sample counts and the $59 pack attribution are on the screen', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 ugc_rate_ops.py quote --deliverable video=2')
    expect(text).toContain('"accepted": 20, "duplicates": 2')
    expect(text).toContain('"rows_read": 22, "warnings_count": 11')
    expect(text).toContain('$1,521.97')
    expect(text).toContain('$760.99')
    expect(text).toContain('$1,411.40')
    expect(text).toContain('0.18 wks')
    expect(text).toContain('$16,877.80')
    expect(text).toContain('22 campaigns, 2 duplicates')
    const buy = page.locator('.cta-band a.btn-primary')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${PACK.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?utm_source=oss_starter`))
    await expect(buy).toContainText('$59')
    await expect(page.locator('a[href*="listingrail.com/packs/creator-ugc-sponsorship-rate-card/"]').last()).toBeVisible()
    for (const href of ['ugc_rate_ops.py', 'SKILL.md', 'llms.txt', 'README.md', 'LICENSE', 'examples/sample_campaigns.csv', 'examples/pack_schema_sample.csv', 'examples/sample_quote.json', 'examples/sample_report.json']) {
      const response = await page.request.get(new URL(href, page.url()).toString())
      expect(response.status(), href).toBe(200)
    }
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
    await shot(page, 'creator-ugc-oss-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'creator-ugc-oss-390')
    expect(errors).toEqual([])
  })
})
