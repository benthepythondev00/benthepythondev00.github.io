// Cellwork trade bookkeeping SSR page: free starter download, comparison
// truth checks, attribution, and the phone-viewport CTA probe.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function snap(page: Page, name: string) {
  fs.mkdirSync(shots, { recursive: true })
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await page.screenshot({ path: path.join(shots, `${name}-${width}.png`), fullPage: false })
  }
  await page.setViewportSize({ width: 1440, height: 900 })
}

let errors: string[] = []
test.beforeEach(async ({ page }) => {
  errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
})
test.afterEach(() => expect([...new Set(errors)]).toEqual([]))

test('trade bookkeeping page: answer, starter, comparison and FAQ as a visitor reads them', async ({ page }) => {
  await page.goto('/cellwork/trade-bookkeeping/')
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Trade bookkeeping for contractors')
  // Self-contained answer block is front-loaded and in the 130-170 word band.
  const answer = await page.locator('#answer').innerText()
  const words = answer.split(/\s+/).filter(Boolean).length
  expect(words).toBeGreaterThanOrEqual(130)
  expect(words).toBeLessThanOrEqual(170)
  await expect(page.locator('#answer')).toContainText('$29')
  await expect(page.locator('#answer')).toContainText('$19 per month')

  // Ungated starter: a real .xlsx download, not a checkout or a form.
  const downloadPromise = page.waitForEvent('download')
  await page.getByRole('link', { name: /Download the free starter/ }).first().click()
  const download = await downloadPromise
  expect(download.suggestedFilename()).toBe('cellwork-trade-pl-starter.xlsx')
  const viewer = page.locator('a[href*="view.officeapps.live.com/op/view.aspx?src="]')
  await expect(viewer).toBeVisible()
  await expect(viewer).toHaveAttribute('href', /cellwork-trade-pl-starter\.xlsx/)
  expect(await page.locator('a[href*="docs.google.com/spreadsheets/u/0/"]').count()).toBe(0)

  // Worked numbers a visitor can check by hand (see python truth test).
  const preview = page.locator('.preview')
  await expect(preview.locator('img')).toHaveCount(0)
  await expect(preview.locator('td')).toHaveText([
    '$48,000', '$1,200', '$49,200', '$30,600', '$18,600', '37.8%', '$6,600', '$12,000', '24.4%',
  ])
  await expect(page.locator('.facts')).toContainText('$49,200')
  await expect(page.locator('.facts')).toContainText('$12,000')
  await expect(page.locator('body')).toContainText('32.5% margin')

  // Comparison: Wave $19/$190 and Vertex42 private-use claims, sourced on-page.
  const table = page.locator('table').filter({ has: page.locator('caption', { hasText: 'compared' }) })
  await expect(table).toContainText('$19/month or $190/year')
  await expect(table).toContainText('$684')
  await expect(table).toContainText('Private use')
  expect(await page.locator('a[href="https://www.waveapps.com/pricing"]').count()).toBeGreaterThanOrEqual(1)
  expect(await page.locator('a[href*="vertex42.com/ExcelTemplates/business-budget"]').count()).toBeGreaterThanOrEqual(1)

  // FAQ objections are real page content, not JS-injected.
  await expect(page.getByRole('heading', { name: 'What happens if I break a formula?' })).toBeVisible()
  await snap(page, 'cellwork-trade-bookkeeping-1')

  // Both Gumroad CTAs present with the page's own UTM source.
  const buy = page.locator('a[data-buy][href*="cellwork-trade-bookkeeping-suite"]')
  await expect(buy.first()).toHaveAttribute('href', /utm_source=cellwork_trade_bookkeeping/)
  expect(await page.locator('a[data-buy][href*="cellwork-all-three-suite"]').count()).toBeGreaterThanOrEqual(2)
})

test('an ad click is kept on the Gumroad link on this page', async ({ page }) => {
  await page.goto('/cellwork/trade-bookkeeping/?gclid=qa123&utm_source=qa&utm_medium=test&utm_campaign=probe&utm_term=contractor%20books&utm_content=ad1')
  const stored = await page.evaluate(() => (window as unknown as { __CELLWORK_ATTRIB__: Record<string, string> }).__CELLWORK_ATTRIB__)
  expect(stored).toMatchObject({ gclid: 'qa123', utm_source: 'qa', utm_medium: 'test', utm_campaign: 'probe', utm_term: 'contractor books', utm_content: 'ad1' })
  // Captured ad UTMs must overwrite the hardcoded page UTMs on every buy link,
  // or paid attribution is silently dropped at checkout.
  const buys = page.locator('a[data-buy]')
  const count = await buys.count()
  expect(count).toBeGreaterThanOrEqual(4)
  for (let i = 0; i < count; i++) {
    const href = await buys.nth(i).getAttribute('href')
    expect(href).toContain('gclid=qa123')
    expect(href).toContain('utm_source=qa')
    expect(href).toContain('utm_medium=test')
    expect(href).toContain('utm_campaign=probe')
    expect(href).not.toContain('utm_source=cellwork_trade_bookkeeping')
  }
})

test('ad attribution survives disabled localStorage', async ({ page }) => {
  // Storage blocked (private mode / sandboxed embed): landing-URL UTMs must
  // still be applied to every buy link instead of being discarded.
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', {
      get() { throw new Error('storage disabled') },
    })
  })
  await page.goto('/cellwork/trade-bookkeeping/?gclid=qaNoStore&utm_source=nostore&utm_medium=cpc&utm_campaign=fallback')
  const stored = await page.evaluate(() => (window as unknown as { __CELLWORK_ATTRIB__: Record<string, string> }).__CELLWORK_ATTRIB__)
  expect(stored).toMatchObject({ gclid: 'qaNoStore', utm_source: 'nostore', utm_medium: 'cpc', utm_campaign: 'fallback' })
  const buys = page.locator('a[data-buy]')
  const count = await buys.count()
  expect(count).toBeGreaterThanOrEqual(4)
  for (let i = 0; i < count; i++) {
    const href = await buys.nth(i).getAttribute('href')
    expect(href).toContain('gclid=qaNoStore')
    expect(href).toContain('utm_source=nostore')
    expect(href).not.toContain('utm_source=cellwork_trade_bookkeeping')
  }
})

test('both hero CTAs are inside the phone viewport without scrolling', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/cellwork/trade-bookkeeping/')
  // The real primary buttons, not the small header text link.
  const starter = page.locator('.hero .btn.primary').first()
  await expect(starter).toBeVisible()
  const sBox = await starter.boundingBox()
  expect(sBox).not.toBeNull()
  expect(sBox!.y + sBox!.height).toBeLessThanOrEqual(844)
  const buy = page.locator('.hero .btn.buy').first()
  await expect(buy).toBeVisible()
  const bBox = await buy.boundingBox()
  expect(bBox).not.toBeNull()
  expect(bBox!.y + bBox!.height).toBeLessThanOrEqual(844)
  // The starter preview begins below the CTAs on mobile.
  await expect(page.locator('.preview')).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(1)
  await snap(page, 'cellwork-trade-bookkeeping-cta')
})

test('@live trade bookkeeping page is indexable SSR with the starter download', async ({ page }) => {
  // Relative goto: local server in the suite, the live URL after deploy.
  const res = await page.goto('/cellwork/trade-bookkeeping/', { waitUntil: 'domcontentloaded' })
  expect(res?.status()).toBe(200)
  // Raw (non-JS-rendered) copy: the answer is in the initial HTML.
  const html = await res!.text()
  expect(html).toContain('id="answer"')
  expect(html).toContain('cellwork-trade-pl-starter.xlsx')
  expect(html).toContain('GTM-PQG7BMFT')
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Trade bookkeeping')
})

test('@live online preview opens the actual starter workbook logged out', async ({ page }) => {
  await page.goto('/cellwork/trade-bookkeeping/')
  const href = await page.locator('a[href*="view.officeapps.live.com/op/view.aspx?src="]').first().getAttribute('href')
  expect(href).toContain('cellwork-trade-pl-starter.xlsx')
  // The external viewer page is not held to this page's console budget.
  page.removeAllListeners('console')
  page.removeAllListeners('pageerror')
  errors = []
  await page.goto(href!, { waitUntil: 'domcontentloaded' })
  // Pre-merge the published .xlsx URL does not exist yet and the viewer says
  // so; identity is then pinned by the href assertions above and verified
  // here once the page is live.
  await page.waitForTimeout(3000)
  test.skip((await page.title()) === 'File not found', 'starter not published yet (pre-merge)')
  await expect(page).toHaveTitle('cellwork-trade-pl-starter.xlsx')
})
