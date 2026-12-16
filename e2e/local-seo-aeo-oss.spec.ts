// Free Local SEO & AEO Agency Audit Pack starter page: metadata, structured data,
// working sample and developer links, Gumroad attribution, and no overflow at phone
// and desktop widths. @live reads the shipped static page only and submits nothing.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const PAGE = '/local-seo-aeo-agency-audit-pack/'
const GUMROAD = 'https://benthepythondev.gumroad.com/l/pmtpup'
const STARTER = 'https://github.com/benthepythondev00/oss-local-seo-aeo-agency-audit-pack'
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

test.describe('Local SEO & AEO Agency Audit Pack starter page', () => {
  test('@live page answers 200 with canonical metadata, one h1 and valid structured data', async ({ page }) => {
    const errors = watchErrors(page)
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle('Local SEO & AEO Audit CLI, Free Python Scorer')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('Local SEO and AEO audits you can score offline')
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/local-seo-aeo-agency-audit-pack/')
    await expect(page.locator('meta[name=description]')).toHaveAttribute('content', /scores a local business audit CSV/)
    await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex,follow')
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', 'https://benthepythondev00.github.io/local-seo-aeo-agency-audit-pack/og.png')

    const graph = await page.locator('script[type="application/ld+json"]').first().textContent()
    const data = JSON.parse(graph || '{}')
    const byType = new Map<string, any>(data['@graph'].map((node: any) => [node['@type'], node]))
    expect([...byType.keys()]).toEqual(['BreadcrumbList', 'SoftwareSourceCode', 'SoftwareApplication', 'FAQPage'])
    expect(byType.get('SoftwareSourceCode').codeRepository).toBe(STARTER)
    expect(byType.get('SoftwareApplication').offers.price).toBe('69.00')
    expect(byType.get('SoftwareApplication').offers.url).toBe(GUMROAD)
    expect(byType.get('FAQPage').mainEntity).toHaveLength(8)
    expect(await page.locator('details').count()).toBe(8)
    for (const question of byType.get('FAQPage').mainEntity) {
      expect(await page.locator('details summary', { hasText: question.name }).count(), question.name).toBe(1)
    }
    expect(errors).toEqual([])
  })

  test('@live commands, sample counts and the $69 pack attribution are on the screen', async ({ page }) => {
    await page.goto(PAGE)
    const text = (await page.locator('main').innerText()).replace(/\s+/g, ' ')
    expect(text).toContain('python3 local_audit.py audit examples/local_businesses.csv')
    expect(text).toContain('python3 local_audit.py serve examples/local_businesses.csv --port 8765')
    expect(text).toContain('67.0')
    expect(text).toContain('41.7')
    expect(text).toContain('25.3')
    expect(text).toContain('A 4')
    expect(text).toContain('$69')
    expect(text).toContain('60-day money-back guarantee')
    expect(text).not.toMatch(/\{\w+\}|\bundefined\b|\bNaN\b/)
    const buy = page.locator('.cta a.btn.light')
    await expect(buy).toHaveAttribute('href', new RegExp(`^${GUMROAD.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\?utm_source=landing_page`))
    const ctaLinks = page.locator('a[data-cta]')
    expect(await ctaLinks.count()).toBeGreaterThanOrEqual(4)
    for (let i = 0; i < await ctaLinks.count(); i++) {
      expect(await ctaLinks.nth(i).getAttribute('href')).toContain(`${GUMROAD}?utm_source=landing_page`)
      expect(await ctaLinks.nth(i).getAttribute('target')).toBe('_blank')
      expect(await ctaLinks.nth(i).getAttribute('rel')).toMatch(/noopener/)
    }

    // Relative links to committed starter files and raw GitHub files resolve.
    for (const href of ['llms.txt', 'og.png', '/favicon.ico']) {
      const response = await page.request.get(new URL(href, page.url()).toString())
      expect(response.status(), href).toBe(200)
    }
    for (const file of ['openapi-3.1.json', 'postman_collection.json', 'SKILL.md', 'context7.json', 'apis.json']) {
      const response = await page.request.get(`https://raw.githubusercontent.com/benthepythondev00/oss-local-seo-aeo-agency-audit-pack/main/${file}`)
      expect(response.status(), file).toBe(200)
    }
  })

  test('@live attribution events and internal anchors work', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(`${PAGE}?gclid=qa-probe&utm_source=qa&utm_campaign=local-seo-aeo`)
    const events = await page.evaluate(() => (window as any).dataLayer || [])
    const pricing = events.find((row: any) => row.event === 'pricing_view')
    expect(pricing).toMatchObject({ product: 'local-seo-aeo-agency-audit-pack', price: 69, currency: 'USD', gclid: 'qa-probe' })
    await page.evaluate(() => {
      const link = document.querySelector('a[data-cta="buy-hero"]') as HTMLAnchorElement
      link.addEventListener('click', (event) => event.preventDefault())
    })
    await page.locator('a[data-cta="buy-hero"]').click()
    const after = await page.evaluate(() => (window as any).dataLayer || [])
    expect(after.some((row: any) => row.event === 'checkout_start' && row.cta === 'buy-hero')).toBe(true)
    const nav = page.locator('header nav a')
    for (let i = 0; i < await nav.count(); i++) {
      const href = await nav.nth(i).getAttribute('href')
      expect(href).toMatch(/^#[a-z]+$/)
      await expect(page.locator(href || '#')).toHaveCount(1)
    }
    for (const href of await page.locator('main a[href^="http"]').evaluateAll((links) => links.map((a) => a.getAttribute('href')))) {
      expect(href).toMatch(/^https:\/\//)
    }
    expect(errors).toEqual([])
  })

  test('@live the layout has no sideways overflow, broken images or tiny controls at every width', async ({ page }) => {
    const errors = watchErrors(page)
    await page.goto(PAGE)
    for (const width of [375, 390, 430, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      expect(await page.evaluate(() => document.documentElement.scrollWidth), `overflow at ${width}`).toBeLessThanOrEqual(width + 1)
      const broken = await page.evaluate(() => [...document.images].filter((img) => !img.complete || img.naturalWidth === 0).length)
      expect(broken, `broken images at ${width}`).toBe(0)
      if (width < 500) {
        const tiny = await page.evaluate(() => {
          const out: string[] = []
          for (const el of Array.from(document.querySelectorAll('button, summary, .btn, .nav-cta, .file-links a, .foot-links a'))) {
            const rect = el.getBoundingClientRect()
            if (rect.width > 0 && rect.height > 0 && rect.height < 24) out.push(el.textContent || el.outerHTML)
          }
          return out
        })
        expect(tiny, `tiny controls at ${width}`).toEqual([])
      }
    }
    await page.setViewportSize({ width: 1440, height: 900 })
    await shot(page, 'local-seo-aeo-oss-1440')
    await page.setViewportSize({ width: 390, height: 844 })
    await shot(page, 'local-seo-aeo-oss-390')
    await page.emulateMedia({ colorScheme: 'dark' })
    await page.setViewportSize({ width: 1440, height: 900 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(1441)
    await shot(page, 'local-seo-aeo-oss-1440-dark')
    await page.setViewportSize({ width: 390, height: 844 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(391)
    await shot(page, 'local-seo-aeo-oss-390-dark')
    expect(errors).toEqual([])
  })

  test('@live visible text has no em or en dashes and no raw placeholders', async ({ page }) => {
    await page.goto(PAGE)
    const text = await page.locator('body').innerText()
    expect(text).not.toContain('\u2014')
    expect(text).not.toContain('\u2013')
    expect(text).not.toMatch(/\{\w+\}|\bundefined\b|\bNaN\b/)
  })
})
