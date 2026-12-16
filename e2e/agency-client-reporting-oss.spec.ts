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
    await page.emulateMedia({ colorScheme: 'dark' })
    await shot(page, 'agency-client-reporting-oss-390-dark')
    await page.setViewportSize({ width: 1440, height: 900 })
    await shot(page, 'agency-client-reporting-oss-1440-dark')
    await page.emulateMedia({ colorScheme: 'light' })
    expect(errors).toEqual([])
  })

  test('@live the page links to the buyer guide and public source', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    await expect(page.locator('a[href*="listingrail.com/packs/agency-client-kpi-alerting/"]')).toHaveCount(1)
    await expect(page.locator('a[href*="github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/agency-client-reporting-pack"]')).not.toHaveCount(0)
    expect(errors).toEqual([])
  })

  test('@live self-hosted typography and dark mode tokens are applied', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    await page.evaluate(() => document.fonts.ready)
    const light = await page.evaluate(() => {
      const h1 = document.querySelector('h1') as HTMLElement
      const body = getComputedStyle(document.body)
      return {
        headingFont: getComputedStyle(h1).fontFamily,
        bodyFont: body.fontFamily,
        background: body.backgroundColor,
      }
    })
    expect(light.headingFont).toContain('Space Grotesk')
    expect(light.bodyFont).toContain('IBM Plex Sans')
    expect(light.background).toBe('rgb(237, 242, 248)')
    await page.emulateMedia({ colorScheme: 'dark' })
    const dark = await page.evaluate(() => {
      const body = getComputedStyle(document.body)
      return { background: body.backgroundColor, color: body.color }
    })
    expect(dark.background).toBe('rgb(11, 18, 32)')
    expect(dark.color).toBe('rgb(232, 238, 247)')
    await page.emulateMedia({ colorScheme: 'light' })
    expect(errors).toEqual([])
  })

  test('@live table row headers stay sentence case and alert state badges do not wrap', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    await page.setViewportSize({ width: 768, height: 900 })
    const rowHeader = page.locator('#compare tbody th[scope=row]').first()
    const thead = page.locator('#compare thead th').first()
    const styles = await rowHeader.evaluate((el, head) => {
      const row = getComputedStyle(el)
      const headEl = document.querySelector(head) as HTMLElement
      return {
        transform: row.textTransform,
        background: row.backgroundColor,
        headBackground: getComputedStyle(headEl).backgroundColor,
      }
    }, '#compare thead th')
    expect(styles.transform).toBe('none')
    expect(styles.background).not.toBe(styles.headBackground)
    const stateCell = page.locator('#states tbody td code').filter({ hasText: 'NO_DATA' })
    await expect(stateCell).toHaveCount(1)
    const stateStyle = await stateCell.evaluate((el) => {
      const style = getComputedStyle(el)
      const rect = el.getBoundingClientRect()
      return { whiteSpace: style.whiteSpace, height: rect.height, lineHeight: parseFloat(style.lineHeight || '0') }
    })
    expect(stateStyle.whiteSpace).toBe('nowrap')
    expect(stateStyle.height).toBeLessThanOrEqual(30)
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(768)
    expect(errors).toEqual([])
  })

  test('@live paid attribution is captured and forwarded to every Gumroad CTA', async ({ page }) => {
    const errors = watchErrors(page)
    const probe = 'qa-probe-123'
    await page.goto(`${PAGE}?gclid=${probe}&utm_source=qa_source&utm_campaign=qa_camp`)
    const links = page.locator('a[href*="benthepythondev.gumroad.com"]')
    const count = await links.count()
    expect(count).toBeGreaterThanOrEqual(3)
    const hrefs = await links.evaluateAll((els) => els.map((el) => el.getAttribute('href') || ''))
    for (const href of hrefs) {
      expect(href).toContain(`gclid=${probe}`)
      expect(href).toContain('utm_source=qa_source')
      expect(href).toContain('utm_campaign=qa_camp')
    }
    const events = await page.evaluate(() => ((window as unknown as { dataLayer?: any[] }).dataLayer) || [])
    expect(events.some((e) => e && e.event === 'pricing_view' && e.gclid === probe)).toBe(true)
    await page.evaluate(() => {
      const link = document.querySelector('a[href*="benthepythondev.gumroad.com"]') as HTMLAnchorElement
      link.addEventListener('click', (event) => event.preventDefault())
      link.click()
    })
    const after = await page.evaluate(() => ((window as unknown as { dataLayer?: any[] }).dataLayer) || [])
    expect(after.some((e) => e && e.event === 'checkout_start' && e.gclid === probe)).toBe(true)
    expect(errors).toEqual([])
  })
})
