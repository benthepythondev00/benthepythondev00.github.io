// Free b2b-recruiting-sourcing-ops-pack starter pages: metadata, structured data,
// working file links, Gumroad attribution and no overflow at phone and desktop widths.
// @live reads the shipped static pages only and submits nothing.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/oss/b2b-recruiting-sourcing-ops-pack/'
const HUB = '/oss/'
const PACK = 'https://benthepythondev.gumroad.com/l/ncfbzg'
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

test.describe('Free recruiting sourcing to ATS handoff starter', () => {
  test('@live page answers 200 with canonical metadata, one h1 and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Free Recruiting Sourcing to ATS Handoff CLI (Python) | B2B Ops Starter')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('Recruiting sourcing to ATS handoff')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/oss/b2b-recruiting-sourcing-ops-pack/')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /duplicate-free ATS handoff/)
    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect(byType.get('SoftwareApplication').offers.price).toBe('0')
    expect(byType.get('HowTo').step).toHaveLength(3)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(5)
    expect(await page.locator('details').count()).toBe(5)
    expect(errors).toEqual([])
  })

  test('@live commands, sample counts and the $79 pack attribution are on the screen', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 ats_ops.py normalize examples/sample_candidates.csv --out out')
    expect(text).toContain('"accepted": 18, "duplicates": 2')
    expect(text).toContain('rows_read": 20')
    expect(text).toContain('warnings_count": 8')
    expect(text).toContain('20 rows')
    expect(text).toContain('$1,462.50')
    expect(text).toContain('$1,591.50')
    expect(text).toContain('1.51 days')
    expect(text).toContain('$19,019.00')
    const buy = page.locator('.cta-band a.btn-primary')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${PACK.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?utm_source=github_oss`))
    await expect(buy).toContainText('$79')
    await expect(page.locator('a.btn-secondary[href*="listingrail.com/packs/b2b-recruiting-sourcing-ats/"]').last()).toBeVisible()
    // Relative links to the committed starter files resolve on the static host.
    for (const href of ['ats_ops.py', 'SKILL.md', 'llms.txt', 'examples/sample_candidates.csv', 'examples/pack_schema_sample.csv', 'LICENSE']) {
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
    await shot(page, 'b2b-recruiting-oss-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'b2b-recruiting-oss-390')
    expect(errors).toEqual([])
  })

  test('@live the OSS hub links to the starter and answers 200', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(HUB)
    expect(res?.status()).toBe(200)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('a.card')).toHaveAttribute('href', 'b2b-recruiting-sourcing-ops-pack/')
    const data = JSON.parse((await page.locator('script[type="application/ld+json"]').first().textContent()) || '{}')
    expect(data['@type']).toBe('CollectionPage')
    await page.locator('a.card').click()
    await expect(page).toHaveURL(/\/oss\/b2b-recruiting-sourcing-ops-pack\/$/)
    await expect(page.locator('h1')).toContainText('Recruiting sourcing to ATS handoff')
    expect(errors).toEqual([])
  })
})
