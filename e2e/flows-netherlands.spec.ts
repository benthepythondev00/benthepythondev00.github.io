// Real user flows & truth checks for the Netherlands IND-sponsor Kennismigrant jobs test page.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const ROUTE = '/jobs-in-netherlands/'

async function snap(page: Page, flow: string, step: number) {
  fs.mkdirSync(shots, { recursive: true })
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await page.screenshot({ path: path.join(shots, `${flow}-${step}-${width}.png`), fullPage: false })
  }
  await page.setViewportSize({ width: 1440, height: 900 })
}

let errors: string[] = []

test.beforeEach(async ({ page }) => {
  errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
})

test.afterEach(async () => {
  expect(errors, 'console or page errors').toEqual([])
})

test('@live first visit renders 2026 IND thresholds, verified KvK badges, and live sample jobs', async ({ page }) => {
  await page.goto(ROUTE)
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Dutch IND-sponsor jobs')
  await expect(page.locator('#active-summary')).toContainText('€5,942/mo')
  const count = await page.locator('.job-row:visible').count()
  expect(count).toBeGreaterThanOrEqual(30)
  // Verify real KvK number and direct https apply link on first row
  const first = page.locator('.job-row:visible').first()
  await expect(first.locator('.kvk')).toContainText(/KvK \d{8}/)
  await expect(first.locator('a.apply-link')).toHaveAttribute('href', /^https:\/\//)
  await snap(page, 'nl-first-visit', 1)
})

test('age-band switcher recalculates threshold badges and pass counts accurately', async ({ page }) => {
  await page.goto(ROUTE)
  // Default 30+ (€5,942/mo): Vandebron Senior Data Analyst (€5,400-€6,000/mo) crosses the bar
  const vda = page.locator('.job-row[data-id="vandebron-senior-data-analyst"]')
  await expect(vda.locator('[data-role="badge"]')).toContainText('Range crosses 30+')
  const pass30 = Number(await page.locator('#m-pass').textContent())

  // Switch to Under 30 (€4,357/mo): €5,400/mo now passes (+€1,043/mo)
  await page.locator('button[data-band="hsm_under_30"]').click()
  await expect(page.locator('#active-summary')).toContainText('€4,357/mo')
  await expect(vda.locator('[data-role="badge"]')).toContainText('Passes <30 (+€1,043/mo)')
  const passU30 = Number(await page.locator('#m-pass').textContent())
  expect(passU30).toBeGreaterThan(pass30)

  // Switch to Zoekjaar (€3,122/mo): TicketSwap Account Manager (€42,000/yr ÷ 12.96 = €3,241/mo) now passes
  await page.locator('button[data-band="hsm_reduced"]').click()
  await expect(page.locator('#active-summary')).toContainText('€3,122/mo')
  const tsam = page.locator('.job-row[data-id="ticketswap-account-manager-belgium-france"]')
  await expect(tsam.locator('[data-role="badge"]')).toContainText('Passes Zoekjaar (+€119/mo)')

  // Toggle holiday allowance off (÷12 instead of ÷12.96): €42,000 / 12 = €3,500/mo (+€378/mo)
  await page.locator('#annual-incl-hol').uncheck()
  await expect(tsam.locator('[data-role="badge"]')).toContainText('Passes Zoekjaar (+€378/mo)')
  await snap(page, 'nl-age-bands', 1)
})

test('filters, search, and empty state work cleanly', async ({ page }) => {
  await page.goto(ROUTE)
  await page.selectOption('#status-filter', 'pass')
  const statuses = await page.locator('.job-row:visible').evaluateAll((els) => els.map((e) => (e as HTMLElement).dataset.status))
  expect(statuses.length).toBeGreaterThan(0)
  expect(new Set(statuses)).toEqual(new Set(['pass']))

  await page.fill('#q', 'zzzz-nonexistent-role')
  await expect(page.locator('#empty-state')).toBeVisible()
  await page.click('#empty-reset')
  await expect(page.locator('#empty-state')).toBeHidden()
  expect(await page.locator('.job-row:visible').count()).toBeGreaterThanOrEqual(30)
})

test('waitlist form validates email, persists across reload, and carries gclid/utm attribution', async ({ page }) => {
  await page.goto(`${ROUTE}?gclid=test_gclid_99&utm_source=reddit&utm_campaign=nl_hsm_test`)
  await page.locator('#waitlist-form button[type="submit"]').click()
  await expect(page.locator('#wl-error')).toBeVisible()

  await page.fill('#wl-email', 'applicant@example.com')
  await page.selectOption('#wl-band', 'hsm_under_30')
  await page.fill('#wl-role', 'Data Engineer, Amsterdam')
  await page.check('input[name="plan"][value="paid_9eur_instant"]')
  await page.locator('#waitlist-form button[type="submit"]').click()

  await expect(page.locator('#wl-done')).toBeVisible()
  const href = decodeURIComponent((await page.locator('#wl-mailto').getAttribute('href')) || '')
  expect(href).toContain('WEB-NL-HSM-WAITLIST hsm_under_30')
  expect(href).toContain('applicant@example.com')
  expect(href).toContain('€9/mo instant daily alert')
  expect(href).toContain('gclid=test_gclid_99')
  expect(href).toContain('utm_source=reddit')
  await snap(page, 'nl-waitlist', 1)

  // Truth check: reload preserves saved waitlist state
  await page.reload()
  await expect(page.locator('#wl-email')).toHaveValue('applicant@example.com')
  await expect(page.locator('#wl-done')).toBeVisible()
})

test('2026 IND threshold table stacks cleanly on 390px mobile without horizontal scroll', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto(ROUTE)
  const wrap = page.locator('#thresholds .table-wrap')
  await wrap.scrollIntoViewIfNeeded()
  const overflow = await wrap.evaluate((el) => el.scrollWidth - el.clientWidth)
  expect(overflow, 'mobile threshold table should not overflow horizontally').toBeLessThanOrEqual(1)
  await page.screenshot({ path: path.join(shots, 'nl-thresholds-mobile-390.png'), fullPage: false })
})
