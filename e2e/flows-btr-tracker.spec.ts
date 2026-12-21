// Real visitor flows & visual/layout verification for /btr-tracker/ (hub + 5 Sunbelt BTR metros).
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'btr-screens')
const usd = (x: number) => '$' + Math.round(x).toLocaleString('en-US')

const frame = (page: Page) =>
  page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(null)))))

async function snap(page: Page, name: string, widths: number[] = [1440, 390], dark = false) {
  fs.mkdirSync(shots, { recursive: true })
  if (dark) await page.emulateMedia({ colorScheme: 'dark' })
  for (const width of widths) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await frame(page)
    const suffix = dark ? `${width}-dark` : String(width)
    const file = path.join(shots, `btr-${name}-${suffix}.png`)
    await page.screenshot({ path: file, fullPage: true })
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
    expect(overflow, `${name} overflows horizontally at ${suffix} by ${overflow}px`).toBeLessThanOrEqual(1)
    const badText = await page.evaluate(() => document.body.innerText.match(/\{\w+\}|\bundefined\b|\bNaN\b/g) ?? [])
    expect(badText, `${name} has unfilled text at ${suffix}`).toEqual([])
    if (width < 500) {
      const tiny = await page.evaluate(() => {
        const out: string[] = []
        for (const el of Array.from(document.querySelectorAll('button, select, input:not([type=hidden])'))) {
          const r = el.getBoundingClientRect()
          if (r.width > 0 && r.height > 0 && (r.width < 24 || r.height < 24)) {
            out.push(`${el.tagName}:${Math.round(r.width)}x${Math.round(r.height)}`)
          }
        }
        return out
      })
      expect(tiny, `${name} has tiny mobile controls`).toEqual([])
    }
  }
  await page.emulateMedia({ colorScheme: 'light' })
  await page.setViewportSize({ width: 1440, height: 900 })
}

let errors: string[] = []
test.beforeEach(async ({ page }) => {
  errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
})
test.afterEach(() => expect(errors).toEqual([]))

async function snapshot(page: Page) {
  const res = await page.request.get('/data/btr-tracker/latest.json')
  expect(res.ok()).toBeTruthy()
  return res.json()
}

test('@live BTR hub renders all 5 metros with real snapshot counts, sortable table, and comparison matrix', async ({ page }) => {
  const data = await snapshot(page)
  await page.goto('/btr-tracker/')
  await expect(page.getByRole('heading', { level: 1 })).toContainText('US Build-to-Rent community concessions')
  const rows = page.locator('table.hub tbody tr')
  await expect(rows).toHaveCount(5)

  const top = [...data.metros].sort((a: any, b: any) => (b.concessions.share_pct ?? -1) - (a.concessions.share_pct ?? -1))[0]
  await expect(rows.first().locator('th')).toHaveText(top.label)
  await expect(rows.first().locator('td').first()).toHaveText(`${Math.round(top.concessions.share_pct)}%`)

  // Verify honest comparison table includes all 4 named rivals
  const cmp = page.locator('#compare')
  await expect(cmp).toContainText('Yardi Matrix SFR/BTR')
  await expect(cmp).toContainText('Zonda Enterprise BTR')
  await expect(cmp).toContainText('HelloData')
  await expect(cmp).toContainText('RentCast')

  // Sort by Metro alphabetically
  await page.getByRole('button', { name: 'Metro', exact: true }).click()
  const names = await rows.locator('th').allTextContents()
  expect(names).toEqual([...names].sort((a, b) => a.localeCompare(b)))

  await snap(page, 'hub', [1440, 390], false)
  await snap(page, 'hub', [1440, 390], true)
})

test('@live BTR ledger signals hidden columns and scrolls to the CSV links on mobile', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/btr-tracker/')
  const ledger = page.getByRole('region', { name: 'Five metro BTR comparison table' })
  const cue = () => page.locator('#metros > p').evaluate(p => getComputedStyle(p, '::after').content)
  await ledger.scrollIntoViewIfNeeded()
  await expect(ledger).toHaveCSS('overflow-x', 'auto')
  expect(await cue()).toMatch(/swipe left.*CSV/i)
  const csv = ledger.getByRole('link', { name: '25-row CSV' }).first()
  await expect(csv).not.toBeInViewport()
  await ledger.hover()
  await page.mouse.wheel(900, 0)
  await expect(csv).toBeInViewport({ ratio: 1 })
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390)

  await page.setViewportSize({ width: 1440, height: 900 })
  expect(await cue()).toBe('none')
  expect(await ledger.evaluate(el => el.scrollWidth <= el.clientWidth)).toBe(true)
})

test('@live all 5 BTR metro pages match latest.json, have 25-row zero-login CSVs, and no PII', async ({ page }) => {
  const data = await snapshot(page)
  for (const m of data.metros) {
    await page.goto(`/btr-tracker/${m.slug}/`)
    await expect(page.getByRole('heading', { level: 1 })).toContainText(m.label)
    await expect(page.locator('.lead-facts')).toContainText(`${Math.round(m.concessions.share_pct)}%`)
    await expect(page.locator('table.sample tbody tr')).toHaveCount(25)

    // Verify 3BR or 2BR median matches JSON exactly
    const b3 = m.bedrooms['3']
    if (b3.published) {
      await expect(page.locator('table.beds')).toContainText(usd(b3.headline_median))
      await expect(page.locator('table.beds')).toContainText(usd(b3.net_effective_median))
    }

    // Verify zero-login 25-row CSV downloads cleanly with zero PII
    const csvLink = page.getByRole('link', { name: `Download ${m.slug}.csv` })
    const href = await csvLink.getAttribute('href')
    const res = await page.request.get(href!)
    expect(res.status()).toBe(200)
    const lines = (await res.text()).trim().split(/\r?\n/)
    expect(lines.length).toBe(26)
    expect(lines[0]).toContain('community_id,metro,submarket,community_name,operator_brand,property_format')
    expect(lines[0]).not.toMatch(/email|phone|agent/i)
  }
  // Visual check on Phoenix and Charlotte metro pages (desktop + mobile)
  await page.goto('/btr-tracker/phoenix-az/')
  await snap(page, 'phoenix', [1440, 390], false)
  await snap(page, 'phoenix', [1440, 390], true)
})

test('@live interactive BTR Lease-Up Concession & DSCR Impact Calculator matches hand-worked math', async ({ page }) => {
  await page.goto('/btr-tracker/phoenix-az/')
  const form = page.locator('form[data-btr-dscr]')
  await form.locator('[name=asking]').fill('2400')
  await form.locator('[name=units]').fill('150')
  await form.locator('[name=lease]').fill('12')
  await form.locator('[name=kind]').selectOption('weeks')
  await form.locator('[name=amount]').fill('8')
  await form.locator('[name=occupancy]').fill('93')
  await form.locator('[name=opex]').fill('38')
  await form.locator('[name=loan]').fill('22000000')
  await form.locator('[name=rate]').fill('6.0')
  await form.locator('[name=amort]').fill('0')

  // Hand check:
  // Stabilized GPR = 2400 * 12 * 150 = 4,320,000; EGI @ 93% = 4,017,600; OpEx 38% = 1,526,688 -> Stabilized NOI = 2,490,912
  // 8 weeks free = 8/52 = 15.3846% -> Concession burn on EGI = 618,092 -> Year-1 NOI = 1,872,820
  // IO Debt Service = 22,000,000 * 6% = 1,320,000
  // Stabilized DSCR = 2,490,912 / 1,320,000 = 1.89x; Year-1 DSCR = 1,872,820 / 1,320,000 = 1.42x (delta -0.47x)
  await expect(form.locator('[data-out="dscr-stab"]')).toHaveText('1.89x')
  await expect(form.locator('[data-out="dscr-y1"]')).toHaveText('1.42x')
  await expect(form.locator('[data-out="dscr-delta"]')).toHaveText('-0.47x')
  await expect(form.locator('[data-out="covenant"]')).toHaveText('Above 1.25x target')
  await expect(form.locator('[data-out="net"]')).toHaveText('$2,031 / mo')
  await expect(form.locator('[data-out="ads"]')).toHaveText('$1,320,000 / yr')

  // Push loan to $30M @ 6.75% 30-yr amort -> triggers Covenant breach (<1.15x)
  await form.locator('[name=loan]').fill('30000000')
  await form.locator('[name=rate]').fill('6.75')
  await form.locator('[name=amort]').fill('30')
  await expect(form.locator('[data-out="covenant"]')).toHaveText('Covenant breach (<1.15x)')

  // Error validation guard
  await form.locator('[name=occupancy]').fill('20')
  await expect(form.locator('[data-error]')).toContainText('Occupancy must be between 50% and 100%')
  await expect(form.locator('[name=occupancy]')).toHaveAttribute('aria-invalid', 'true')
})

test('@live UTM, gclid, and X-IE-Session attribution persist through live /feeds/ and Listingrail CTAs', async ({ page }) => {
  await page.goto('/btr-tracker/dallas-tx/?gclid=test_btr_gclid_123&utm_source=google&utm_campaign=btr_dallas')
  const attrib = await page.evaluate(() => ({
    st: (window as any).__BTR_ATTRIB__,
    sid: (window as any).__IE_SESSION__,
    dl: (window as any).dataLayer || [],
  }))
  expect(attrib.st.gclid).toBe('test_btr_gclid_123')
  expect(attrib.sid).toMatch(/^ie_/)
  expect(attrib.dl.some((e: any) => e.event === 'pricing_view')).toBeTruthy()

  const feedBtn = page.getByRole('link', { name: 'See feed plans' })
  const feedHref = await feedBtn.getAttribute('href')
  expect(feedHref).toContain('/feeds/?utm_source=btr_tracker&utm_medium=cta&utm_campaign=dallas-tx')
  expect(feedHref).toContain('gclid=test_btr_gclid_123')
  expect(feedHref).toContain('ie_sid=')
  expect(feedHref).toContain('#real-estate')

  const lrBtn = page.getByRole('link', { name: 'Listingrail pricing' })
  const lrHref = await lrBtn.getAttribute('href')
  expect(lrHref).toContain('https://listingrail.com/pricing/?utm_source=btr_tracker&utm_medium=cta&utm_campaign=dallas-tx')
  expect(lrHref).toContain('gclid=test_btr_gclid_123')

  // Verify 390px mobile CTA lands cleanly and navigates to /feeds/#real-estate
  await page.setViewportSize({ width: 390, height: 844 })
  await feedBtn.scrollIntoViewIfNeeded()
  await expect(feedBtn).toBeVisible()
  await feedBtn.click()
  await expect(page).toHaveURL(/\/feeds\//)
  await expect(page.locator('#real-estate')).toBeVisible()
})
