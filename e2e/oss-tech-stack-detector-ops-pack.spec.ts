// Free oss-tech-stack-detector-ops-pack starter page: metadata, structured data,
// self-hosted type, dark mode, attribution, interactive sample scan inspector,
// working file links, Gumroad attribution and no overflow at every width.
// @live reads the shipped static page only and submits nothing.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/oss/tech-stack-detector-ops-pack/'
const PACK = 'https://benthepythondev.gumroad.com/l/ntqopa'
const STARTER = 'https://github.com/benthepythondev00/oss-tech-stack-detector-ops-pack'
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

test.describe('Free Tech Stack Detector Ops Pack CLI starter', () => {
  test('@live page answers 200 with canonical metadata, one h1 and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Free Website Tech Stack Detector CLI | stack-ops')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toContainText('tech stack detection')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/oss/tech-stack-detector-ops-pack/')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /tech stack/)
    await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex,follow')
    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect(byType.get('WebPage').url).toBe('https://benthepythondev00.github.io/oss/tech-stack-detector-ops-pack/')
    expect(byType.get('SoftwareApplication').offers.price).toBe('0')
    expect(byType.get('SoftwareApplication').license).toBe('https://opensource.org/license/mit')
    expect(byType.get('SoftwareApplication').codeRepository).toBe(STARTER)
    expect(byType.get('HowTo').step).toHaveLength(3)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(7)
    await expect(page.locator('details')).toHaveCount(7)
    expect(errors).toEqual([])
  })

  test('@live commands, sample counts and the $99 pack attribution are on the screen', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 stack_ops.py scan examples/sample_sites.json --out out')
    expect(text).toContain('"detections_count": 61')
    expect(text).toContain('sites_read": 9')
    expect(text).toContain('sites_scanned": 8')
    expect(text).toContain('warnings_count": 1')
    expect(text).toContain('61 detections')
    expect(text).toContain('5 changes across 3 domains')
    expect(text).toContain('22 technologies unchanged')
    expect(text).toContain('$455.00')
    expect(text).toContain('5.98 days')
    expect(text).toContain('$5,949.00')
    const buy = page.locator('.cta-band a.btn-primary')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${PACK.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?`))
    await expect(buy).toContainText('$99')
    await expect(buy).toHaveAttribute('data-gumroad', '')
    await expect(page.locator(`a.btn-secondary[href="${STARTER}"]`).last()).toBeVisible()
    const heroCta = page.locator('.hero a.btn-primary')
    await expect(heroCta).toBeVisible()
    const box = await heroCta.boundingBox()
    expect(box).not.toBeNull()
    expect(box!.y).toBeLessThan(700)
    for (const href of [
      'llms.txt', 'sample_scan.json', 'sample_review.json', 'attrib.js', 'review.js', 'og.png',
      'fonts/space-grotesk-var.woff2', 'fonts/ibm-plex-sans-var.woff2', 'fonts/jetbrains-mono-var.woff2',
    ]) {
      const response = await page.request.get(new URL(href, page.url()).toString())
      expect(response.status(), href).toBe(200)
    }
  })

  test('@live interactive sample scan inspector filters and shows detected technologies', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    const rows = page.locator('#sample-list button.insp-row')
    await expect(rows).toHaveCount(8)
    const detail = page.locator('#inspector-detail')
    await expect(detail.locator('h3')).toContainText('northwind-roasters.example')
    await expect(detail).toContainText('7 technologies')
    await expect(detail).toContainText('WordPress')
    await expect(detail).toContainText('v6.5')
    await expect(detail).toContainText('dns:')
    await page.locator('#sample-list button[data-domain="harbor-health.example"]').click()
    await expect(detail.locator('h3')).toContainText('harbor-health.example')
    await expect(detail).toContainText('Apache')
    await expect(detail).toContainText('v2.4.58')
    await expect(detail).toContainText('DocuSign')
    await page.locator('#sample-search').fill('Hotjar')
    await expect(rows).toHaveCount(1)
    await expect(page.locator('#sample-count')).toContainText('Showing 1 of 8 scanned sites')
    await page.locator('#sample-search').fill('WordPress')
    await expect(rows).toHaveCount(1)
    await expect(page.locator('#sample-list')).toContainText('northwind-roasters.example')
    await page.locator('#sample-search').fill('zzzz')
    await expect(page.locator('#sample-list')).toContainText('No sample sites match this filter.')
    await expect(detail).toContainText('No matching site')
    await page.locator('#sample-search').fill('')
    await expect(rows).toHaveCount(8)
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
    const views = await page.evaluate(() => (window.dataLayer || []).filter((e: any) => e.event === 'pricing_view'))
    expect(views.length).toBeGreaterThan(0)
    expect(views[0].session_id).toBeTruthy()
    expect(views[0].gclid).toBe('test_gclid_123')
    expect(views[0].utm_campaign).toBe('qa_test')
    expect(views[0].product).toBe('tech-stack-detector-ops-pack')
    expect(views[0].price).toBe(99)
    await hero.evaluate((el) => el.addEventListener('click', (event) => event.preventDefault()))
    await hero.click()
    const starts = await page.evaluate(() => (window.dataLayer || []).filter((e: any) => e.event === 'checkout_start'))
    expect(starts.length).toBeGreaterThan(0)
    expect(starts[0].session_id).toBe(views[0].session_id)
    expect(starts[0].gclid).toBe('test_gclid_123')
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
    await shot(page, 'tech-stack-detector-ops-oss-1440-dark')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'tech-stack-detector-ops-oss-390-dark')
    expect(errors).toEqual([])
  })

  test('@live code block keeps commands on separate lines and the layout has no overflow or broken images', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    const code = page.locator('.code-block')
    await expect(code).toHaveCount(1)
    const text = await code.innerText()
    const commands = text.split('\n').map((line) => line.trim()).filter((line) => line.startsWith('$'))
    expect(commands).toHaveLength(3)
    expect(commands[0]).toContain('stack_ops.py serve examples/sample_sites.json --port 8765')
    expect(commands[1]).toContain('/summary')
    expect(commands[2]).toContain('/technologies')
    const whiteSpace = await code.evaluate((el) => getComputedStyle(el).whiteSpace)
    expect(['pre', 'pre-wrap', 'break-spaces']).toContain(whiteSpace)
    for (const width of [375, 390, 430, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      expect(await page.evaluate(() => document.documentElement.scrollWidth), `overflow at ${width}`).toBeLessThanOrEqual(width)
      const broken = await page.evaluate(() => [...document.images].filter((img) => !img.complete || img.naturalWidth === 0).length)
      expect(broken, `broken images at ${width}`).toBe(0)
      await shot(page, `tech-stack-detector-ops-oss-${width}`)
    }
    const unfilled = (await page.locator('body').innerText()).match(/\{\w+\}|\bundefined\b|\bNaN\b/g) ?? []
    expect(unfilled).toEqual([])
    expect(errors).toEqual([])
  })
})
