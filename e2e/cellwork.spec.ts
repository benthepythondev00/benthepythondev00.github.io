// The three free Cellwork calculators, checked against answers worked out by hand from the suites'
// spreadsheet tabs. Screens that render are not enough: every number on the screen is compared with
// the known answer, the entered values must survive a reload, and the page must stay usable at 390px.
import { expect, test, type Page } from '@playwright/test'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const ROUTES = {
  trade: '/calculators/trade-profit/',
  debt: '/calculators/debt-snowball/',
  wedding: '/calculators/wedding-budget/',
}

async function snap(page: Page, flow: string, step: number) {
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await page.screenshot({ path: path.join(shots, `${flow}-${step}-${width}.png`), fullPage: false })
  }
  await page.setViewportSize({ width: 1440, height: 900 })
}

const out = (page: Page, name: string) => page.locator(`[data-out="${name}"]`)
const errors: string[] = []

test.beforeEach(async ({ page }) => {
  errors.length = 0
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
})

test('@live trade profit answers the workbook sample and survives a reload', async ({ page }) => {
  await page.goto(ROUTES.trade)
  // 03_Estimate_Calc with 1,800 / 25% / 24h / 38.00 / 28% / 15% / 22% / 8%, rounded per step
  await expect(out(page, 'markedMaterials')).toHaveText('$2,250.00')
  await expect(out(page, 'burdenedLabour')).toHaveText('$1,167.36')
  await expect(out(page, 'costBase')).toHaveText('$3,929.96')
  await expect(out(page, 'profit')).toHaveText('$1,108.45')
  await expect(out(page, 'marginPct')).toHaveText('22.0%')
  await expect(out(page, 'netQuote')).toHaveText('$5,038.41')
  await expect(out(page, 'tax')).toHaveText('$403.07')
  await expect(out(page, 'grossQuote')).toHaveText('$5,441.48')
  await snap(page, 'trade-sample', 1)

  await page.fill('#materials', '2000')
  // 2,000 * 1.25 = 2,500.00; labour unchanged 1,167.36; base (2,500 + 1,167.36) * 1.15 = 4,217.46;
  // 4,217.46 / 0.78 = 5,407.00; 8% tax = 432.56; client total 5,839.56; profit 1,189.54
  await expect(out(page, 'costBase')).toHaveText('$4,217.46')
  await expect(out(page, 'netQuote')).toHaveText('$5,407.00')
  await expect(out(page, 'grossQuote')).toHaveText('$5,839.56')
  await expect(out(page, 'profit')).toHaveText('$1,189.54')

  await page.reload()
  await expect(page.locator('#materials')).toHaveValue('2000')
  await expect(out(page, 'netQuote')).toHaveText('$5,407.00')
  await snap(page, 'trade-edited', 2)

  await page.getByRole('button', { name: 'Reset to the sample job' }).click()
  await expect(page.locator('#materials')).toHaveValue('1800')
  await expect(out(page, 'netQuote')).toHaveText('$5,038.41')
  expect(errors).toEqual([])
})

test('trade profit: the explanation on the page agrees with the numbers it shows', async ({ page }) => {
  await page.goto(ROUTES.trade)
  const rows = page.locator('table.formula tbody tr')
  await expect(rows).toHaveCount(6)
  const values = await rows.locator('td:last-child').allInnerTexts()
  expect(values).toEqual(['$2,250.00', '$1,167.36', '$3,929.96', '$5,038.41', '$403.07', '$5,441.48'])
  for (const value of values) await expect(page.locator('.results')).toContainText(value)
})

test('debt snowball answers the suite household and reacts to the extra payment', async ({ page }) => {
  await page.goto(ROUTES.debt)
  await expect(out(page, 'total')).toHaveText('$31,750.00')
  await expect(out(page, 'minimums')).toHaveText('$900.00')
  await expect(out(page, 'budget')).toHaveText('$1,250.00')
  await expect(out(page, 'aprPct')).toHaveText('11.72%')
  await expect(out(page, 'months')).toHaveText('30')
  await expect(out(page, 'interest')).toHaveText('$4,921.86')
  await expect(out(page, 'minMonths')).toHaveText('44')
  await expect(out(page, 'saved')).toHaveText('$2,448.42')
  await snap(page, 'debt-sample', 1)

  // 900 minimums + 500 extra = 1,400 a month: 26 months, 4,318.06 interest, 3,052.22 saved
  await page.fill('#extra', '500')
  await expect(out(page, 'budget')).toHaveText('$1,400.00')
  await expect(out(page, 'months')).toHaveText('26')
  await expect(out(page, 'interest')).toHaveText('$4,318.06')
  await expect(out(page, 'saved')).toHaveText('$3,052.22')
  await snap(page, 'debt-edited', 2)

  // a payment that cannot cover the interest is reported, never a made-up month
  await page.fill('#extra', '0')
  await page.fill('[name="minimum1"]', '1')
  await page.fill('[name="minimum2"]', '1')
  await page.fill('[name="minimum3"]', '1')
  await page.fill('[name="minimum4"]', '1')
  await page.fill('[name="minimum5"]', '1')
  await page.fill('[name="minimum6"]', '1')
  await expect(out(page, 'months')).toHaveText('never at this payment')
  expect(errors).toEqual([])
})

test('wedding budget answers the suite wedding and explains itself', async ({ page }) => {
  await page.goto(ROUTES.wedding)
  await expect(out(page, 'subtotal')).toHaveText('$31,650.00')
  await expect(out(page, 'contingencyAmount')).toHaveText('$3,165.00')
  await expect(out(page, 'total')).toHaveText('$34,815.00')
  await expect(out(page, 'remaining')).toHaveText('$315.00 over')
  await expect(out(page, 'perGuest')).toHaveText('$435.19')
  await snap(page, 'wedding-sample', 1)

  await page.fill('#target', '40000')
  await expect(out(page, 'remaining')).toHaveText('$5,185.00 left')

  // an empty guest count is a dash, not Infinity or NaN
  await page.fill('#guests', '0')
  await expect(out(page, 'perGuest')).toHaveText('—')
  const text = await page.locator('.results').innerText()
  expect(text).not.toMatch(/NaN|Infinity|undefined/)
  await snap(page, 'wedding-edited', 2)
  expect(errors).toEqual([])
})

test('mobile: the buy action is inside the first screen and the fields are thumb sized', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  for (const route of Object.values(ROUTES)) {
    await page.goto(route)
    const buy = page.locator('.mast-buy')
    await expect(buy).toBeVisible()
    const box = (await buy.boundingBox())!
    expect(box.x).toBeGreaterThanOrEqual(0)
    expect(box.x + box.width).toBeLessThanOrEqual(390.5)
    expect(box.y + box.height).toBeLessThanOrEqual(844)
    for (const input of await page.locator('input[type="number"]').all()) {
      const r = (await input.boundingBox())!
      expect(r.height).toBeGreaterThanOrEqual(24)
    }
    await page.screenshot({ path: path.join(shots, `mobile-${route.split('/')[2]}-390.png`), fullPage: false })
  }
  expect(errors).toEqual([])
})

test('attribution: gclid and utm reach the buy link, and the data layer sees the click', async ({ page }) => {
  await page.goto(`${ROUTES.trade}?gclid=qa-click&utm_source=qa&utm_campaign=qa-test`)
  for (const href of await page.locator('a[data-buy]').evaluateAll((els) => els.map((e) => (e as HTMLAnchorElement).href))) {
    expect(href).toContain('gclid=qa-click')
    expect(href).toContain('utm_source=qa')
    expect(href.startsWith('https://benthepythondev.gumroad.com/l/')).toBe(true)
  }
  const events = await page.evaluate(() => (window as unknown as { dataLayer: { event?: string }[] }).dataLayer.map((e) => e.event))
  expect(events).toContain('calculator_view')
})

test('structured data names the same product and price the page shows', async ({ page }) => {
  for (const [key, route] of Object.entries(ROUTES)) {
    await page.goto(route)
    const blocks = await page.locator('script[type="application/ld+json"]').evaluateAll((els) => els.map((e) => JSON.parse(e.textContent || '{}')))
    const product = blocks.find((b) => b['@type'] === 'Product')
    const faq = blocks.find((b) => b['@type'] === 'FAQPage')
    const expected = key === 'wedding' ? '$39' : '$29'
    expect(product.offers.price).toBe(expected === '$39' ? '39.00' : '29.00')
    await expect(page.locator('.offer .price')).toContainText(expected)
    expect(faq.mainEntity.length).toBeGreaterThanOrEqual(3)
    expect(product.url.startsWith('https://benthepythondev.gumroad.com/l/')).toBe(true)
  }
})

test('dark mode keeps the calculator readable at 1440 and 390', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'dark' })
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await page.goto(ROUTES.debt)
    await expect(out(page, 'months')).toHaveText('30')
    const ink = await page.locator('.results td').first().evaluate((e) => getComputedStyle(e).color)
    const ground = await page.locator('.sheet').evaluate((e) => getComputedStyle(e).backgroundColor)
    expect(ink).not.toBe(ground)
    await page.screenshot({ path: path.join(shots, `debt-dark-${width}.png`), fullPage: false })
  }
  expect(errors).toEqual([])
})
