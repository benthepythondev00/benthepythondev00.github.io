import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const route = '/oss-cold-outbound-deliverability-icp-pack/'
const productBase = 'https://benthepythondev.gumroad.com/l/pnyxfw'

function watch(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (m) => { if (m.type() === 'error') errors.push(`console error: ${m.text()}`) })
  page.on('pageerror', (e) => errors.push(`page error: ${e.message}`))
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`${r.status()} ${r.request().method()} ${r.url()}`) })
  return errors
}

async function overflow(page: Page): Promise<number> {
  return page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
}

test.describe('outboundops OSS starter docs', () => {
  test('renders cleanly at desktop, tablet, phone and dark mode', async ({ page }) => {
    const errors = watch(page)
    fs.mkdirSync(shots, { recursive: true })

    const lightWidths: Array<[number, number]> = [
      [1440, 900], [1024, 768], [768, 900], [430, 844], [390, 844], [375, 812],
    ]
    for (const [width, height] of lightWidths) {
      await page.emulateMedia({ colorScheme: 'light' })
      await page.setViewportSize({ width, height })
      const response = await page.goto(route, { waitUntil: 'networkidle' })
      expect(response?.status()).toBe(200)

      await expect(page.locator('h1')).toHaveText('Cold outbound deliverability and ICP fit from two CSVs')
      await expect(page.locator('h1')).toHaveCount(1)
      await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
      await expect(page.locator('meta[property="og:image"]')).toHaveAttribute(
        'content',
        'https://benthepythondev00.github.io/oss-cold-outbound-deliverability-icp-pack/og.png',
      )

      const over = await overflow(page)
      expect(over, `${route} scrolls sideways at ${width}px by ${over}px`).toBeLessThanOrEqual(1)

      const broken = await page.evaluate(() => {
        const out: string[] = []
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
        return out
      })
      expect(broken, `content defects at ${width}px`).toEqual([])

      if (width >= 1024) {
        const clipped = await page.evaluate(() => {
          const out: string[] = []
          for (const element of Array.from(document.querySelectorAll('pre, .table-wrap'))) {
            if (element.scrollWidth > element.clientWidth + 1) {
              out.push(`${element.className || element.tagName}: ${element.scrollWidth} > ${element.clientWidth}`)
            }
          }
          return out
        })
        expect(clipped, `clipped content at ${width}px`).toEqual([])
      } else {
        const wideTables = await page.evaluate(() => Array.from(document.querySelectorAll('.table-wrap table.wide')).map((t) => getComputedStyle(t).minWidth))
        for (const minimum of wideTables) expect(parseInt(minimum, 10)).toBeGreaterThanOrEqual(640)
      }

      expect(errors).toEqual([])
      await page.screenshot({ path: path.join(shots, `oss-cold-outbound-deliverability-icp-pack-${width}.png`), fullPage: true })
    }

    for (const [width, height] of [[1440, 900], [390, 844]] as Array<[number, number]>) {
      await page.emulateMedia({ colorScheme: 'dark' })
      await page.setViewportSize({ width, height })
      await page.goto(route, { waitUntil: 'networkidle' })
      const bg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor)
      expect(bg).toBe('rgb(8, 18, 17)')
      expect(await overflow(page)).toBeLessThanOrEqual(1)
      expect(errors).toEqual([])
      await page.screenshot({ path: path.join(shots, `oss-cold-outbound-deliverability-icp-pack-${width}-dark.png`), fullPage: true })
    }
  })

  test('forwards gclid and utm attribution to Gumroad links', async ({ page }) => {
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
    expect(pricing.product).toBe('cold-outbound-deliverability-icp-pack')
    expect(pricing.gclid).toBe('qa_gclid_123')
    expect(pricing.price).toBe(99)
    expect(errors).toEqual([])
  })

  test('keeps required page contracts and clean source rules', async ({ page }) => {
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
    expect(body).toContain('17 of 24')
    expect(body).toContain('95, tier A')
    expect(body).toContain('70 sends')
    expect(body).toContain('17 clean, 7 suppressed')
    expect(body).toContain('16 queued day 1, 1 below floor')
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
