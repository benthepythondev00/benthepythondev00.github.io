// Real visitor flows on the three Cellwork calculators. Every number is checked against the answer
// worked out by hand from the values typed in, not only that the page rendered.
import { expect, test, type Page } from '@playwright/test'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

async function snap(page: Page, flow: string, step: number) {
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
test.afterEach(() => expect([...new Set(errors)]).toEqual([]))

test('wedding calculator: what is left after the venue and the guests, worked by hand', async ({ page }) => {
  await page.goto('/cellwork/calculators/wedding-budget/')
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('What is left after the venue and the guests')
  // The example on the page: 22,000 - (2,900 + 118 * 150) = 1,400, and 20,600 / 118 = 174.57 -> $175.
  await expect(page.locator('#planned')).toHaveText('$20,600')
  await expect(page.locator('#left')).toHaveText('$1,400')
  await expect(page.locator('#sentence')).toHaveText('You have $1,400 left of your $22,000 budget.')
  await expect(page.locator('#per-head')).toHaveText('$175')
  await snap(page, 'wedding', 1)

  // Now the numbers a visitor would type: 30,000 - (5,000 + 100 * 200) = 5,000.
  await page.fill('#budget', '30000')
  await page.fill('#guests', '100')
  await page.fill('#per-guest', '200')
  await page.fill('#fixed', '5000')
  await expect(page.locator('#planned')).toHaveText('$25,000')
  await expect(page.locator('#left')).toHaveText('$5,000')
  await expect(page.locator('#per-head')).toHaveText('$250')
  await expect(page.locator('#sentence')).toContainText('$5,000 left of your $30,000')
  await snap(page, 'wedding', 2)

  // A budget that does not cover the plan goes red and says how far over it is: 1,000 - 25,000 = -24,000.
  await page.fill('#budget', '1000')
  await expect(page.locator('#left')).toHaveText('$24,000')
  await expect(page.locator('#sentence')).toHaveText('You are $24,000 over your $1,000 budget.')
  await expect(page.locator('#left')).toHaveClass(/bad/)
  await snap(page, 'wedding', 3)
})

test('trade profit calculator: margin, cost and the price that keeps the target, worked by hand', async ({ page }) => {
  await page.goto('/cellwork/calculators/trade-profit/')
  // 4,800 price; materials 1,200 + 10% = 1,320; crew 32 * 45 = 1,440; overhead 10% of 4,800 = 480.
  // Cost 3,240, profit 1,560, margin 32.5%. Target price = (1,320 + 1,440) / (1 - 0.10 - 0.30) = 4,600.
  await expect(page.locator('#margin')).toHaveText('32.5%')
  await expect(page.locator('#sentence')).toHaveText('This job leaves $1,560 profit, a 32.5% margin.')
  await expect(page.locator('#cost')).toHaveText('$3,240')
  await expect(page.locator('#materials-out')).toHaveText('$1,320')
  await expect(page.locator('#crew-out')).toHaveText('$1,440')
  await expect(page.locator('#overhead-out')).toHaveText('$480')
  await expect(page.locator('#target-price')).toHaveText('$4,600')
  await snap(page, 'trade', 1)

  // Double the crew hours: 32 -> 64 hours is +1,440 cost, profit 120, margin 2.5% of 4,800.
  await page.fill('#hours', '64')
  await expect(page.locator('#crew-out')).toHaveText('$2,880')
  await expect(page.locator('#cost')).toHaveText('$4,680')
  await expect(page.locator('#margin')).toHaveText('2.5%')
  await expect(page.locator('#sentence')).toContainText('$120 profit, a 2.5% margin')
  await snap(page, 'trade', 2)

  // Back to 32 hours, then a job that loses money: 1,000 - (1,320 + 1,440 + 100) = -1,860.
  await page.fill('#hours', '32')
  await page.fill('#price', '1000')
  await expect(page.locator('#margin')).toHaveText('-186.0%')
  await expect(page.locator('#sentence')).toHaveText('This job loses $1,860, a -186.0% margin.')
  await expect(page.locator('#margin')).toHaveClass(/bad/)
  await snap(page, 'trade', 3)
})

test('debt snowball calculator: the payoff order and the date, worked by hand', async ({ page }) => {
  await page.goto('/cellwork/calculators/debt-snowball/')
  // The example on the page: 16,100 owed on 22/18/6.5% with 690 a month, smallest first.
  await expect(page.locator('#months')).toHaveText('27')
  await expect(page.locator('#interest')).toHaveText('$2,127')
  await expect(page.locator('#paid')).toHaveText('$18,227')
  await expect(page.locator('#payment')).toHaveText('$690')
  const in27 = new Date(new Date().getFullYear(), new Date().getMonth() + 27, 1)
  await expect(page.locator('#date')).toHaveText(in27.toLocaleDateString('en-US', { month: 'long', year: 'numeric' }))
  await expect(page.locator('#order li')).toHaveText([
    /Credit card A\s*Month 9/, /Credit card B\s*Month 21/, /Auto loan\s*Month 27/,
  ])
  await snap(page, 'debt', 1)

  // The known answer: 300 + 600 at 0%, minimums 50 and 100, extra 50. The payment is 200 a month, so
  // 900 is gone in 5 months with no interest; A (300) clears in month 3, B (600) in month 5.
  await page.locator('[data-debt]').last().locator('[data-remove]').click()
  const rows = page.locator('[data-debt]')
  await rows.nth(0).locator('[data-name]').fill('A')
  await rows.nth(0).locator('[data-balance]').fill('300')
  await rows.nth(0).locator('[data-apr]').fill('0')
  await rows.nth(0).locator('[data-min]').fill('50')
  await rows.nth(1).locator('[data-name]').fill('B')
  await rows.nth(1).locator('[data-balance]').fill('600')
  await rows.nth(1).locator('[data-apr]').fill('0')
  await rows.nth(1).locator('[data-min]').fill('100')
  await page.fill('#extra', '50')
  await expect(page.locator('#months')).toHaveText('5')
  await expect(page.locator('#interest')).toHaveText('$0')
  await expect(page.locator('#paid')).toHaveText('$900')
  await expect(page.locator('#total')).toHaveText('$900')
  await expect(page.locator('#order li')).toHaveText([/A\s*Month 3/, /B\s*Month 5/])
  await snap(page, 'debt', 2)

  // A new visitor with no debts gets a direction, not a NaN or a blank screen.
  while (await page.locator('[data-debt]').count() > 0) await page.locator('[data-debt] [data-remove]').first().click()
  await expect(page.locator('#months')).toHaveText('—')
  await expect(page.locator('#sentence')).toHaveText('Add a balance and a minimum payment to see the schedule.')
  await expect(page.locator('#order li')).toHaveCount(0)
  await snap(page, 'debt', 3)
})

test('an ad click is kept on the Gumroad link, so the sale is attributed', async ({ page }) => {
  await page.goto('/cellwork/calculators/wedding-budget/?gclid=qa123&utm_source=qa&utm_medium=test&utm_campaign=probe')
  const stored = await page.evaluate(() => window.__CELLWORK_ATTRIB__)
  expect(stored).toMatchObject({ gclid: 'qa123', utm_source: 'qa', utm_medium: 'test', utm_campaign: 'probe' })
  const buy = await page.locator('a[data-buy]').first().getAttribute('href')
  expect(buy).toContain('gclid=qa123')
  expect(buy).toContain('utm_source=cellwork_calculators') // the page's own source wins over the ad's
  const cookie = (await page.context().cookies()).find((c) => c.name === 'cellwork_gclid')
  expect(cookie?.value).toBe('qa123')
  await snap(page, 'attribution', 1)
})

test('the buy link is inside the phone viewport without scrolling', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/cellwork/calculators/trade-profit/')
  const buy = page.locator('a[data-buy]').first()
  await expect(buy).toBeVisible()
  const box = await buy.boundingBox()
  expect(box).not.toBeNull()
  expect(box!.y + box!.height).toBeLessThanOrEqual(844)
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(1)
  await snap(page, 'cta', 1)
})
