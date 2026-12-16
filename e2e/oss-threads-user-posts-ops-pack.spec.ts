import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const route = '/oss-threads-user-posts-ops-pack/'
const productBase = 'https://benthepythondev.gumroad.com/l/fcdxen'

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

test.describe('threads-ops OSS starter docs', () => {
  test('@live page answers 200 with verified sample output and Gumroad links', async ({ page }) => {
    const errors = watch(page)
    await page.setViewportSize({ width: 1440, height: 900 })
    const response = await page.goto(route, { waitUntil: 'networkidle' })
    expect(response?.status()).toBe(200)

    await expect(page).toHaveTitle('threads-ops: Threads user posts CSV CLI (free, MIT)')
    await expect(page.locator('h1')).toHaveText('Audit a Threads post export from a CSV')
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute(
      'href',
      'https://benthepythondev00.github.io/oss-threads-user-posts-ops-pack/',
    )
    await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex,follow')

    const text = await page.locator('body').innerText()
    for (const value of ['16', '7,951', '1.01%', '786,500', '496.94', 'TH-1004', '3,985', 'TH-1012', '1,687', 'TH-1016', '604.00', '-25.45%', '+20.00%', '2.95 days', '$7,141.00', '$59']) {
      expect(text, value).toContain(value)
    }
    expect(text).not.toMatch(/\{\w+\}|\bundefined\b|\bNaN\b/)
    expect(text).not.toContain('\u2014')
    expect(text).not.toContain('\u2013')

    const jsonLd = await page.locator('script[type="application/ld+json"]').textContent()
    const data = JSON.parse(jsonLd || '{}')
    const types = data['@graph'].map((node: { '@type': string }) => node['@type'])
    expect(types).toEqual(['SoftwareSourceCode', 'SoftwareApplication', 'FAQPage'])
    const app = data['@graph'].find((node: { '@type': string }) => node['@type'] === 'SoftwareApplication')
    expect(app.offers.price).toBe('59.00')
    expect(app.offers.url).toBe(productBase)

    const ctas = page.locator('a[data-cta]')
    expect(await ctas.count()).toBeGreaterThanOrEqual(2)
    for (let i = 0; i < await ctas.count(); i++) {
      const link = ctas.nth(i)
      const href = await link.getAttribute('href')
      const url = new URL(href || '')
      expect(`${url.origin}${url.pathname}`).toBe(productBase)
      expect(url.searchParams.get('utm_source')).toBe('oss_starter')
      await expect(link).toHaveAttribute('target', '_blank')
      await expect(link).toHaveAttribute('rel', /noopener/)
      await expect(link).toHaveAttribute('data-qa-skip', '')
    }
    expect(errors).toEqual([])
  })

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

      const over = await overflow(page)
      expect(over, `${route} scrolls sideways at ${width}px by ${over}px`).toBeLessThanOrEqual(1)

      const broken = await page.evaluate((viewportWidth) => {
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
        const seen = (el: Element) => {
          const r = el.getBoundingClientRect()
          return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden'
        }
        for (const el of Array.from(document.querySelectorAll('p, li, td, dt, dd, h1, h2, h3, a, span, summary'))) {
          if (!seen(el) || !(el.textContent || '').trim()) continue
          const style = getComputedStyle(el)
          let bg = 'rgba(0, 0, 0, 0)'
          let node: Element | null = el
          while (node && (bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent')) {
            bg = getComputedStyle(node).backgroundColor
            node = node.parentElement
          }
          if (style.color === bg) out.push(`text same color as background: ${el.textContent?.trim().slice(0, 30)}`)
        }
        if (viewportWidth < 500) {
          for (const el of Array.from(document.querySelectorAll('a[href], button, summary, input, select'))) {
            if (!seen(el)) continue
            const r = el.getBoundingClientRect()
            if (r.height < 24 || r.width < 24) out.push(`small control ${el.textContent?.trim().slice(0, 24)} ${Math.round(r.width)}x${Math.round(r.height)}`)
          }
        }
        return out
      }, width)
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
        expect(wideTables.length).toBeGreaterThanOrEqual(2)
        for (const minimum of wideTables) expect(parseInt(minimum, 10)).toBeGreaterThanOrEqual(640)
      }

      expect(errors).toEqual([])
      await page.screenshot({ path: path.join(shots, `oss-threads-user-posts-ops-pack-${width}.png`), fullPage: true })
    }

    for (const [width, height] of [[1440, 900], [390, 844]] as Array<[number, number]>) {
      await page.emulateMedia({ colorScheme: 'dark' })
      await page.setViewportSize({ width, height })
      await page.goto(route, { waitUntil: 'networkidle' })
      const bg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor)
      expect(bg).toBe('rgb(13, 19, 27)')
      expect(await overflow(page)).toBeLessThanOrEqual(1)
      expect(errors).toEqual([])
      await page.screenshot({ path: path.join(shots, `oss-threads-user-posts-ops-pack-${width}-dark.png`), fullPage: true })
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
    expect(pricing.product).toBe('threads-user-posts-ops-pack')
    expect(pricing.gclid).toBe('qa_gclid_123')
    expect(pricing.price).toBe(59)
    expect(errors).toEqual([])
  })

  test('keeps required page contracts and clean source rules', async ({ page }) => {
    const errors = watch(page)
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(route, { waitUntil: 'networkidle' })

    const nav = page.locator('header nav a[href^="#"]')
    expect(await nav.count()).toBeGreaterThanOrEqual(4)
    for (let i = 0; i < await nav.count(); i++) {
      const href = await nav.nth(i).getAttribute('href')
      expect(href).toMatch(/^#[a-z]+$/)
      await expect(page.locator(href || '#')).toHaveCount(1)
    }

    const external = page.locator('a[href^="http"]')
    expect(await external.count()).toBeGreaterThanOrEqual(5)
    for (let i = 0; i < await external.count(); i++) {
      const link = external.nth(i)
      await expect(link).toHaveAttribute('target', '_blank')
      await expect(link).toHaveAttribute('rel', /noopener/)
      await expect(link).toHaveAttribute('data-qa-skip', '')
    }

    const html = await page.content()
    expect(html).toContain('GTM-PQG7BMFT')
    expect(html).toContain('prefers-color-scheme:dark')
    expect(html).toContain('ie_attr')
    expect(html).toContain('data-cta="buy-gumroad"')
    expect(html).not.toContain('min-width:620px')
    expect(html).not.toContain('bearerish')
    expect(html).not.toContain('No analytics or tracking on this page')
    expect(errors).toEqual([])
  })
})
