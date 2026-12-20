// Free arbeitsagentur-jobs-ops-pack starter page: metadata, structured data,
// self-hosted type, dark mode, attribution, interactive sample inspector,
// working file links, Gumroad attribution and no overflow at every width.
// @live reads the shipped static page only and submits nothing.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/oss/arbeitsagentur-jobs-ops-pack/'
const PACK = 'https://benthepythondev.gumroad.com/l/zepsx'
const GUIDE = 'https://listingrail.com/packs/best-arbeitsagentur-jobs-ops-n8n-workflow-template/'
const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

const frame = (page: Page) => page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(null)))))

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await frame(page)
  const file = path.join(SHOTS, `${name}.png`)
  for (let attempt = 1; ; attempt++) {
    // Headless Chromium can refuse a full-page capture before a resized viewport is composited; retry briefly.
    try {
      await page.screenshot({ path: file, fullPage: true })
      break
    } catch (e) {
      if (attempt === 4) throw e
      await page.waitForTimeout(400 * attempt)
      await frame(page)
    }
  }
}

function watchErrors(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (msg) => { if (msg.type() === 'error') errors.push(`console: ${msg.text()}`) })
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`))
  page.on('response', (res) => { if (res.status() >= 400) errors.push(`${res.status()} ${res.url()}`) })
  return errors
}

async function colors(page: Page) {
  return page.evaluate(() => {
    const body = getComputedStyle(document.body)
    return { bg: body.backgroundColor, ink: body.color, font: body.fontFamily }
  })
}

function luminance(rgb: string): number {
  const nums = (rgb.match(/\d+(?:\.\d+)?/g) || []).map(Number)
  const [r, g, b] = nums.slice(0, 3).map((v) => {
    const c = v / 255
    return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4)
  })
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}

function contrast(a: string, b: string): number {
  const la = luminance(a)
  const lb = luminance(b)
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05)
}

test.describe('Free Arbeitsagentur jobs ops CLI starter', () => {
  test('@live page answers 200 with canonical metadata, one h1 and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Free Arbeitsagentur Jobs Ops CLI (Python) | Jobs Ops Starter')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('Arbeitsagentur jobs ops')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /duplicate-free alert feed/)
    await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex,follow')
    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect(byType.get('SoftwareApplication').offers.price).toBe('0')
    expect(byType.get('SoftwareApplication').license).toBe('https://opensource.org/license/mit')
    expect(byType.get('HowTo').step).toHaveLength(3)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(5)
    expect(await page.locator('details').count()).toBe(5)
    expect(errors).toEqual([])
  })

  test('@live commands, sample counts and the $99 pack attribution are on the screen', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 job_ops.py normalize examples/sample_jobs.csv --out out')
    expect(text).toContain('"accepted": 19, "duplicates": 1')
    expect(text).toContain('rows_read": 20')
    expect(text).toContain('warnings_count": 10')
    expect(text).toContain('$1,126.67')
    expect(text).toContain('2.67 days')
    expect(text).toContain('$13,421.04')
    const buy = page.locator('.cta-band a.btn-primary')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${PACK.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?`))
    await expect(buy).toContainText('$99')
    await expect(buy).toHaveAttribute('data-gumroad', '')
    await expect(page.locator(`a.btn-secondary[href^="${GUIDE}"]`).last()).toBeVisible()
    // The free hero CTA sits above the fold on desktop.
    const heroCta = page.locator('.hero a.btn-primary')
    await expect(heroCta).toBeVisible()
    const box = await heroCta.boundingBox()
    expect(box).not.toBeNull()
    expect(box!.y).toBeLessThan(700)
    // Relative links to the committed starter files resolve on the static host.
    for (const href of [
      'job_ops.py', 'SKILL.md', 'llms.txt', 'README.md', 'attrib.js', 'sample.js',
      'examples/sample_jobs.csv', 'examples/sample_jobs.json', 'examples/sample_run.json',
      'examples/pack_schema_sample.csv', 'LICENSE',
      'fonts/space-grotesk-var.woff2', 'fonts/ibm-plex-sans-var.woff2', 'fonts/jetbrains-mono-var.woff2',
    ]) {
      const response = await page.request.get(new URL(href, page.url()).toString())
      expect(response.status(), href).toBe(200)
    }
  })

  test('@live interactive sample inspector filters and shows normalized jobs', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    const rows = page.locator('#sample-list button.insp-row')
    await expect(rows).toHaveCount(19)
    const detail = page.locator('#inspector-detail')
    await expect(detail.locator('h3')).toContainText('Senior Backend Engineer')
    await expect(detail).toContainText('72000.00 EUR')
    await page.locator('#sample-list button[data-job-id="A-1006"]').click()
    await expect(detail.locator('h3')).toContainText('Vertriebsmanager')
    await expect(detail).toContainText('not provided')
    await page.locator('#sample-search').fill('Berlin')
    await expect(rows).toHaveCount(6)
    await expect(page.locator('#sample-count')).toContainText('Showing 6 of 19 accepted jobs')
    await page.locator('#sample-search').fill('zzzz')
    await expect(page.locator('#sample-list')).toContainText('No sample jobs match this filter.')
    await page.locator('#sample-search').fill('')
    await expect(rows).toHaveCount(19)
    expect(errors).toEqual([])
  })

  test('@live attribution captures gclid and utm, forwards to CTAs and emits events', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(`${PAGE}?gclid=test_gclid_123&utm_source=google&utm_campaign=qa_test`)
    const hero = page.locator('.hero a[data-gumroad][data-cta="hero"]')
    const href = await hero.getAttribute('href')
    expect(href).toContain('gclid=test_gclid_123')
    expect(href).toContain('utm_source=google')
    expect(href).toContain('utm_campaign=qa_test')
    const guideHref = await page.locator('a[data-cta="guide"]').getAttribute('href')
    expect(guideHref).toContain('gclid=test_gclid_123')
    expect(guideHref).toContain('utm_source=google')
    const views = await page.evaluate(() => (window.dataLayer || []).filter((e: any) => e.event === 'pricing_view'))
    expect(views.length).toBeGreaterThan(0)
    expect(views[0].session_id).toBeTruthy()
    expect(views[0].gclid).toBe('test_gclid_123')
    expect(views[0].utm_campaign).toBe('qa_test')
    // Stop the navigation after the click handler emits checkout_start.
    await hero.evaluate((el) => el.addEventListener('click', (event) => event.preventDefault()))
    await hero.click()
    const starts = await page.evaluate(() => (window.dataLayer || []).filter((e: any) => e.event === 'checkout_start'))
    expect(starts.length).toBeGreaterThan(0)
    expect(starts[0].session_id).toBe(views[0].session_id)
    expect(starts[0].gclid).toBe('test_gclid_123')
    // A later visit without query parameters keeps the saved attribution.
    await page.goto(PAGE)
    const persisted = await page.locator('.hero a[data-gumroad][data-cta="hero"]').getAttribute('href')
    expect(persisted).toContain('gclid=test_gclid_123')
    expect(persisted).toContain('utm_source=google')
    expect(errors).toEqual([])
  })

  test('@live attribution falls back to the URL query when storage is blocked', async ({ page }) => {
    await page.addInitScript(() => {
      try {
        Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked') } })
      } catch (_) { /* ignore */ }
      try {
        Object.defineProperty(window, 'sessionStorage', { get() { throw new Error('blocked') } })
      } catch (_) { /* ignore */ }
      try {
        Object.defineProperty(document, 'cookie', { get() { return '' }, set() { /* blocked */ } })
      } catch (_) { /* ignore */ }
    })
    await page.goto(`${PAGE}?gclid=blocked_cookie_gclid&utm_source=google&utm_medium=cpc&utm_campaign=qa_blocked`)
    const href = await page.locator('.hero a[data-gumroad][data-cta="hero"]').getAttribute('href')
    expect(href).toContain('gclid=blocked_cookie_gclid')
    expect(href).toContain('utm_medium=cpc')
    expect(href).toContain('utm_campaign=qa_blocked')
    const views = await page.evaluate(() => (window.dataLayer || []).filter((e: any) => e.event === 'pricing_view'))
    expect(views.length).toBeGreaterThan(0)
    expect(views[0].gclid).toBe('blocked_cookie_gclid')
  })

  test('@live self-hosted fonts, dark mode tokens and contrast are real', async ({ page }) => {
    const errors = watchErrors(page)
    await page.emulateMedia({ colorScheme: 'light' })
    await page.goto(PAGE)
    const light = await colors(page)
    expect(light.font).toContain('IBM Plex Sans')
    expect(contrast(light.ink, light.bg)).toBeGreaterThanOrEqual(4.5)
    await page.emulateMedia({ colorScheme: 'dark' })
    await page.reload()
    const dark = await colors(page)
    expect(dark.bg).not.toBe(light.bg)
    expect(contrast(dark.ink, dark.bg)).toBeGreaterThanOrEqual(4.5)
    const accent = await page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--accent').trim())
    expect(accent).not.toBe('')
    await page.setViewportSize({ width: 1440, height: 900 })
    await shot(page, 'arbeitsagentur-jobs-oss-1440-dark')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'arbeitsagentur-jobs-oss-390-dark')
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
      await shot(page, `arbeitsagentur-jobs-oss-${width}`)
    }
    // Quickstart code blocks must not break URLs/paths mid-word or orphan `cd` at 390px.
    await page.setViewportSize({ width: 390, height: 844 })
    const quickstartPre = await page.evaluate(() => {
      const pres = [...document.querySelectorAll('#quickstart pre')] as HTMLElement[]
      return pres.map((pre) => ({
        whiteSpace: getComputedStyle(pre).whiteSpace,
        overflowX: getComputedStyle(pre).overflowX,
        height: pre.getBoundingClientRect().height,
      }))
    })
    expect(quickstartPre.length).toBeGreaterThanOrEqual(4)
    for (const item of quickstartPre) {
      expect(item.whiteSpace).toBe('pre')
      expect(item.overflowX).toBe('auto')
    }
    expect(quickstartPre[0].height).toBeLessThan(90)
    expect(errors).toEqual([])
  })
})
