// The client report a buyer of the pack ships to their own client. The page is static, so these run
// against whatever the last build wrote; every figure is checked against the CSV the same folder
// carries, added up here rather than read from the page.
import { expect, test, type Page } from '@playwright/test'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const REPORT = '/products/agency-client-reporting-pack/report/'
const SAMPLE = '/products/agency-client-reporting-pack/agency-client-reporting-pack_sample_300.csv'

async function snap(page: Page, flow: string, step: number) {
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await page.screenshot({ path: path.join(shots, `${flow}-${step}-${width}.png`), fullPage: false })
  }
  await page.setViewportSize({ width: 1440, height: 900 })
}

type Row = { date: string; client: string; channel: string; impressions: number; clicks: number; cost: number; leads: number; revenue: number }

/** The pack's own CSV, added up here: the known answer every screen figure is held against. */
async function csv(page: Page): Promise<Row[]> {
  const response = await page.request.get(SAMPLE)
  expect(response.status(), 'the sample CSV the report is built from').toBe(200)
  const lines = (await response.text()).trim().split(/\r?\n/)
  const head = lines[0].split(',')
  const at = (name: string) => head.indexOf(name)
  return lines.slice(1).map((line) => {
    const cells = line.split(',')
    return {
      date: cells[at('date')], client: cells[at('client')], channel: cells[at('channel')],
      impressions: Number(cells[at('impressions')]), clicks: Number(cells[at('clicks')]),
      cost: Number(cells[at('cost_usd')]), leads: Number(cells[at('conversions')]),
      revenue: Number(cells[at('revenue_usd')]),
    }
  })
}

const money = (value: number) => `$${value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
const sum = (rows: Row[], key: 'cost' | 'leads' | 'revenue') => rows.reduce((total, row) => total + row[key], 0)

async function kpis(page: Page) {
  const values = await page.locator('.stat-value').allTextContents()
  const notes = await page.locator('.stat-note').allTextContents()
  return { values, notes }
}

let errors: string[] = []

test.beforeEach(async ({ page }) => {
  errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
  await page.goto(REPORT)
})

test('@live first visit: the month is on the page and every figure is the CSV, added up', async ({ page }) => {
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('November 2026 client report')
  const rows = await csv(page)
  expect(rows.length).toBe(300)
  const { values } = await kpis(page)
  expect(values).toEqual([
    money(sum(rows, 'cost')),
    sum(rows, 'leads').toLocaleString('en-US'),
    money(sum(rows, 'cost') / sum(rows, 'leads')),
    money(sum(rows, 'revenue')),
  ])
  await expect(page.locator('.alert:visible')).toHaveCount(5)
  await expect(page.locator('#client-rows .row[data-client]')).toHaveCount(5)
  const footerText = (await page.locator('footer.foot').innerText()).trim()
  expect(footerText).not.toMatch(/\.(csv|json)\b/i)
  expect(footerText).not.toMatch(/[a-z0-9]+_[a-z0-9]+/i)
  await expect(page.locator('footer.foot code')).toHaveCount(0)
  await snap(page, 'first-visit', 1)
})

test('@live the client picker shows that client alone, to the cent', async ({ page }) => {
  const rows = await csv(page)
  await page.selectOption('#client', 'Halcyon Fitness')
  const mine = rows.filter((row) => row.client === 'Halcyon Fitness')
  const { values, notes } = await kpis(page)
  expect(values[0]).toBe(money(sum(mine, 'cost')))
  expect(values[1]).toBe(sum(mine, 'leads').toLocaleString('en-US'))
  expect(values[2]).toBe(money(sum(mine, 'cost') / sum(mine, 'leads')))
  expect(notes[2]).toContain('$28.00 target')
  await expect(page.locator('.alert:visible')).toHaveCount(2)
  await expect(page.locator('#client-rows .row.is-selected')).toHaveAttribute('data-client', 'Halcyon Fitness')
  await expect(page.locator('#bars .bar.is-current')).toHaveCount(7)
  await snap(page, 'client-picker', 2)
})

test('@live the alert the report leads with carries the same cost per lead as the figure above it', async ({ page }) => {
  await page.selectOption('#client', 'Halcyon Fitness')
  const { values } = await kpis(page)
  const headline = await page.locator('.alert:visible .alert-main b').first().textContent()
  expect(headline).toContain(values[2])
  const finding = await page.locator('[data-k="finding"]').textContent()
  expect(finding).toContain('Halcyon Fitness')
})

test('the alert filter and the search each change what a person sees', async ({ page }) => {
  await page.getByRole('button', { name: /^High/ }).click()
  await expect(page.locator('.alert:visible')).toHaveCount(2)
  await expect(page.locator('.alert:visible .pill')).toHaveText(['High', 'High'])
  await page.getByRole('button', { name: /^All/ }).click()
  await expect(page.locator('.alert:visible')).toHaveCount(5)

  await page.fill('#search', 'blue')
  await expect(page.locator('#client-rows .row[data-client]:visible')).toHaveCount(1)
  await page.fill('#search', 'no such client')
  await expect(page.locator('#client-rows .row[data-client]:visible')).toHaveCount(0)
  await expect(page.locator('#rows-empty')).toBeVisible()
  await snap(page, 'search', 3)
  await page.fill('#search', '')
})

test('the definitions panel names every measure behind the figures', async ({ page }) => {
  await expect(page.locator('#defs')).toBeHidden()
  await page.getByRole('button', { name: 'How these numbers are worked out' }).click()
  await expect(page.locator('#defs')).toBeVisible()
  await expect(page.locator('#defs tbody tr')).toHaveCount(5)
  await expect(page.locator('#defs')).toContainText('spend ÷ leads')
  const rules = page.locator('.rules li')
  await expect(rules).toHaveCount(6)
  await expect(rules.first()).toContainText('15%')
  await snap(page, 'definitions', 4)
})

test('the report prints and reads without a script: the default view is in the markup', async ({ page, browser }) => {
  const noJs = await browser.newContext({ javaScriptEnabled: false })
  const plain = await noJs.newPage()
  await plain.goto(REPORT)
  await expect(plain.getByRole('heading', { level: 1 })).toHaveText('November 2026 client report')
  const rows = await csv(page)
  const values = await plain.locator('.stat-value').allTextContents()
  expect(values[0]).toBe(money(sum(rows, 'cost')))
  await expect(plain.locator('.alert')).toHaveCount(5)
  await noJs.close()
  expect(errors).toEqual([])
})

test('every flow left the console clean', async ({ page }) => {
  await page.selectOption('#client', 'Verde Landscaping')
  await expect(page.locator('[data-k="finding"]')).toContainText('Verde Landscaping')
  expect(errors).toEqual([])
})

test('@live zero-lead alert spend equals the exact sum of the leadless days in the CSV', async ({ page }) => {
  const rows = await csv(page)
  const gap = rows.filter((r) => r.client === 'Northwind Dental' && (r.date === '2026-11-18' || r.date === '2026-11-19'))
  const expectedSpend = money(sum(gap, 'cost'))
  await page.selectOption('#client', 'Northwind Dental')
  const detail = await page.locator('.alert:visible .alert-detail').first().textContent()
  expect(detail).toContain(expectedSpend)
  expect(await page.locator('[data-k="finding"]').textContent()).toContain(expectedSpend)
})

test('chart target line stays inside the plot and the chart card aligns flush across every client view', async ({ page }) => {
  const views = ['all', 'Northwind Dental', 'Halcyon Fitness', 'Marlow & Finch', 'Verde Landscaping', 'Bluebird Bakery']
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    for (const view of views) {
      await page.selectOption('#client', view)
      const bars = await page.locator('#bars').boundingBox()
      const refline = await page.locator('#refline').boundingBox()
      const chip = await page.locator('.ref-chip').boundingBox()
      const chartCard = await page.locator('figure.chart').boundingBox()
      const stats = await page.locator('.stats').boundingBox()
      const alerts = await page.locator('.alerts').boundingBox()
      expect(bars && refline && chip && chartCard && stats && alerts, `${view} @ ${width}px boxes`).toBeTruthy()
      expect(refline!.y, `${view} @ ${width}px refline top`).toBeGreaterThanOrEqual(bars!.y - 1)
      expect(refline!.y + refline!.height, `${view} @ ${width}px refline bottom`).toBeLessThanOrEqual(bars!.y + bars!.height + 1)
      expect(chip!.y, `${view} @ ${width}px ref-chip top`).toBeGreaterThanOrEqual(bars!.y - 1)
      expect(chip!.y + chip!.height, `${view} @ ${width}px ref-chip bottom`).toBeLessThanOrEqual(bars!.y + bars!.height + 1)
      expect(Math.abs(chartCard!.x - stats!.x), `${view} @ ${width}px chart left flush with stats`).toBeLessThanOrEqual(1)
      expect(Math.abs(chartCard!.x - alerts!.x), `${view} @ ${width}px chart left flush with alerts`).toBeLessThanOrEqual(1)
      if (width <= 900) {
        expect(Math.abs((chartCard!.x + chartCard!.width) - (alerts!.x + alerts!.width)), `${view} @ ${width}px chart right flush on mobile`).toBeLessThanOrEqual(1)
      }
      if (view === 'Northwind Dental' || view === 'Bluebird Bakery' || view === 'Marlow & Finch') {
        const slug = view.toLowerCase().replace(/[^a-z0-9]+/g, '-')
        await page.screenshot({ path: path.join(shots, `view-${slug}-${width}.png`), fullPage: true })
      }
    }
  }
  await page.setViewportSize({ width: 1440, height: 900 })
  expect(errors).toEqual([])
})
