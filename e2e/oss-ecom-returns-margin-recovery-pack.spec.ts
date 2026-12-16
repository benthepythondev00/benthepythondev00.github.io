import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

// Dedicated crawl, look, screenshot, attribution and contract coverage for
// /oss-ecom-returns-margin-recovery-pack/ (e2e/routes.json is owned by open PR #113).
const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const route = '/oss-ecom-returns-margin-recovery-pack/'
const slug = 'oss-ecom-returns-margin-recovery-pack'
const productBase = 'https://benthepythondev.gumroad.com/l/cphqkz'

const LOOK_CASES: Array<{ width: number; height: number; scheme: 'light' | 'dark'; suffix: string }> = [
  { width: 1440, height: 900, scheme: 'light', suffix: '1440' },
  { width: 1024, height: 768, scheme: 'light', suffix: '1024' },
  { width: 768, height: 900, scheme: 'light', suffix: '768' },
  { width: 430, height: 844, scheme: 'light', suffix: '430' },
  { width: 390, height: 844, scheme: 'light', suffix: '390' },
  { width: 375, height: 812, scheme: 'light', suffix: '375' },
  { width: 1440, height: 900, scheme: 'dark', suffix: '1440-dark' },
  { width: 390, height: 844, scheme: 'dark', suffix: '390-dark' },
]

function watch(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (m) => { if (m.type() === 'error') errors.push(`console error: ${m.text()}`) })
  page.on('pageerror', (e) => errors.push(`page error: ${e.message}`))
  page.on('response', (r) => {
    if (r.status() >= 400 && !r.url().includes('googletagmanager.com')) {
      errors.push(`${r.status()} ${r.request().method()} ${r.url()}`)
    }
  })
  return errors
}

async function overflow(page: Page): Promise<number> {
  return page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
}

async function auditLayout(page: Page, width: number): Promise<string[]> {
  return page.evaluate((phone) => {
    const out: string[] = []
    const seen = (e: Element) => {
      const r = e.getBoundingClientRect()
      return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'
    }
    const label = (e: Element) => ((e as HTMLElement).innerText || e.getAttribute('aria-label') || e.outerHTML).trim().slice(0, 60)
    const body = document.body.innerText
    for (const hit of body.match(/\{\w+\}|\bundefined\b|\bNaN\b/g) ?? []) out.push(`unfilled text ${hit}`)
    for (const element of Array.from(document.querySelectorAll('img'))) {
      if (element.complete && element.naturalWidth === 0) out.push(`broken image ${element.getAttribute('src')}`)
    }
    for (const element of Array.from(document.querySelectorAll('td'))) {
      if (getComputedStyle(element).overflowWrap === 'anywhere') out.push(`mid-word table wrap: ${element.textContent?.slice(0, 30)}`)
    }
    for (const element of Array.from(document.querySelectorAll('.num'))) {
      if (getComputedStyle(element).whiteSpace !== 'nowrap') out.push(`numeric cell not nowrap: ${element.textContent}`)
    }
    for (const e of Array.from(document.querySelectorAll('button, a[href], [role=button]'))) {
      if (!seen(e) || !(e as HTMLElement).innerText.trim() || getComputedStyle(e).overflow !== 'visible') continue
      const r = e.getBoundingClientRect()
      const range = document.createRange()
      range.selectNodeContents(e)
      const b = range.getBoundingClientRect()
      if (b.height && (b.right > r.right + 1 || b.bottom > r.bottom + 1 || b.left < r.left - 1 || b.top < r.top - 1)) {
        out.push(`text spills out of "${label(e)}"`)
      }
    }
    if (phone) {
      for (const e of Array.from(document.querySelectorAll('button, a[href], [role=button]'))) {
        const r = e.getBoundingClientRect()
        if (seen(e) && !e.hasAttribute('data-qa-skip') && (r.width < 24 || r.height < 24)) {
          out.push(`control "${label(e)}" is ${Math.round(r.width)}x${Math.round(r.height)} px (under 24)`)
        }
      }
    }
    return out
  }, width < 500)
}

test.describe('returnops OSS starter docs', () => {
  for (const c of LOOK_CASES) {
    test(`look ${route} at ${c.width}px ${c.scheme}`, async ({ page }) => {
      const errors = watch(page)
      fs.mkdirSync(shots, { recursive: true })
      await page.emulateMedia({ colorScheme: c.scheme })
      await page.setViewportSize({ width: c.width, height: c.height })
      const response = await page.goto(route, { waitUntil: 'networkidle' })
      expect(response?.status()).toBe(200)

      await expect(page.locator('h1')).toHaveText('Returns and margin leak from two CSVs')
      await expect(page.locator('h1')).toHaveCount(1)
      await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
      await expect(page.locator('meta[property="og:image"]')).toHaveAttribute(
        'content',
        'https://benthepythondev00.github.io/oss-ecom-returns-margin-recovery-pack/og.png',
      )

      if (c.scheme === 'dark') {
        const bg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor)
        expect(bg).toBe('rgb(11, 17, 23)')
      }

      const over = await overflow(page)
      expect(over, `${route} scrolls sideways at ${c.suffix} by ${over}px`).toBeLessThanOrEqual(1)

      const broken = await auditLayout(page, c.width)
      expect(broken, `content defects at ${c.suffix}`).toEqual([])

      if (c.width >= 1024 && c.scheme === 'light') {
        const clipped = await page.evaluate(() => {
          const out: string[] = []
          for (const element of Array.from(document.querySelectorAll('pre, .table-wrap'))) {
            if (element.scrollWidth > element.clientWidth + 1) {
              out.push(`${element.className || element.tagName}: ${element.scrollWidth} > ${element.clientWidth}`)
            }
          }
          return out
        })
        expect(clipped, `clipped content at ${c.width}px`).toEqual([])
      } else if (c.width < 1024 && c.scheme === 'light') {
        const wideTables = await page.evaluate(() =>
          Array.from(document.querySelectorAll('.table-wrap table.wide')).map((t) => getComputedStyle(t).minWidth),
        )
        for (const minimum of wideTables) expect(parseInt(minimum, 10)).toBeGreaterThanOrEqual(640)
      }

      expect(errors).toEqual([])
      const shotPath = path.join(shots, `${slug}-${c.suffix}.png`)
      await page.screenshot({ path: shotPath, fullPage: true })
      expect(fs.statSync(shotPath).size).toBeGreaterThan(2000)
    })
  }

  for (const width of [1440, 390]) {
    test(`crawl ${route} interactive controls at ${width}px`, async ({ page }) => {
      const errors = watch(page)
      await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
      await page.goto(route, { waitUntil: 'networkidle' })
      const controls = page.locator('a[href]:not([data-qa-skip]), button:not([data-qa-skip])')
      const count = await controls.count()
      expect(count).toBeGreaterThanOrEqual(7)
      for (let i = 0; i < count; i++) {
        const el = controls.nth(i)
        const href = await el.getAttribute('href')
        expect(href, `control #${i} must have a target`).toBeTruthy()
        expect(href).not.toBe('#')
        await el.click()
        await page.waitForTimeout(100)
        if (href && href.startsWith('#')) {
          expect(page.url()).toContain(href)
        } else if (href === 'llms.txt') {
          expect(page.url()).toContain('/oss-ecom-returns-margin-recovery-pack/llms.txt')
          await page.goto(route, { waitUntil: 'networkidle' })
        }
      }
      expect(errors).toEqual([])
    })
  }

  test('@live forwards gclid and utm attribution to Gumroad links', async ({ page }) => {
    const errors = watch(page)
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(`${route}?gclid=qa_gclid_123&utm_source=qa_source&utm_campaign=qa_camp`, { waitUntil: 'networkidle' })

    const links = page.locator('a[data-cta]')
    expect(await links.count()).toBeGreaterThanOrEqual(2)
    for (let i = 0; i < await links.count(); i++) {
      const href = await links.nth(i).getAttribute('href')
      const url = new URL(href || '')
      expect(`${url.origin}${url.pathname}`).toBe(productBase)
      expect(url.searchParams.get('gclid')).toBe('qa_gclid_123')
      expect(url.searchParams.get('utm_source')).toBe('qa_source')
      expect(url.searchParams.get('utm_campaign')).toBe('qa_camp')
    }

    const stored = await page.evaluate(() => JSON.parse(sessionStorage.getItem('ie_attr') || '{}'))
    expect(stored.gclid).toBe('qa_gclid_123')
    expect(stored.utm_source).toBe('qa_source')

    const events = await page.evaluate(() => (window as any).dataLayer || [])
    const pricing = events.find((entry: any) => entry.event === 'pricing_view')
    expect(pricing.product).toBe('ecom-returns-margin-recovery-pack')
    expect(pricing.gclid).toBe('qa_gclid_123')
    expect(pricing.price).toBe(69)
    expect(errors).toEqual([])
  })

  test('@live keeps required page contracts and clean source rules', async ({ page }) => {
    const errors = watch(page)
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(route, { waitUntil: 'networkidle' })

    const jsonLd = await page.locator('script[type="application/ld+json"]').textContent()
    const data = JSON.parse(jsonLd || '{}')
    const types = data['@graph'].map((node: { '@type': string }) => node['@type'])
    expect(types).toEqual(['SoftwareSourceCode', 'FAQPage'])

    const nav = page.locator('header nav a[href^="#"]')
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

    const body = await page.locator('body').innerText()
    expect(body).toContain('$598.20')
    expect(body).toContain('26.83%')
    expect(body).toContain('7.26%')
    expect(body).toContain('$244.00')
    expect(body).not.toContain('No analytics or tracking on this page')

    const html = await page.content()
    expect(html).toContain('GTM-PQG7BMFT')
    expect(html).toContain('prefers-color-scheme:dark')
    expect(html).toContain('ie_attr')
    expect(html).toContain('data-cta="buy-gumroad"')
    expect(html).not.toContain('min-width:620px')
    expect(html).not.toContain('term-head i')
    expect(errors).toEqual([])
  })
})
