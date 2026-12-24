import { test, expect } from '@playwright/test'
import path from 'node:path'
import fs from 'node:fs'

const route = '/spreadsheets/wedding-budget-spreadsheet/'
const shots = process.env.SCREENSHOT_DIR || 'test-results/screens'
const suite = JSON.parse(fs.readFileSync('config/cellwork-wedding-suite.json', 'utf8'))
test.beforeEach(async ({ page }) => {
  await page.setExtraHTTPHeaders({ 'X-IE-Probe': '1' })
  await page.route('https://www.googletagmanager.com/**', req => req.fulfill({body: ''}))
  await page.route('**/api/public/capture', req => req.abort())
})

for (const width of [1440, 390]) {
  test(`@live wedding starter download, preview and suite at ${width}`, async ({ page }) => {
    await page.setViewportSize({width, height: width === 390 ? 844 : 900})
    expect((await page.goto(route))?.status()).toBe(200)
    await expect(page.getByRole('heading', {level: 1})).toHaveText('Free wedding budget spreadsheet')
    await expect(page.locator('.limit td')).toHaveText(['$6,800', '$15,000', '$0'])
    await expect(page.locator('tbody tr').nth(2)).toContainText('−$850')
    const buy = page.locator('header [data-buy]')
    await expect(buy).toBeInViewport()
    await expect(buy).toContainText('$' + suite.priceUsd + ' once')
    expect(new URL((await buy.getAttribute('href'))!).searchParams.get('utm_campaign')).toBe('wedding_budget')
    const excel = page.locator('a[download]')
    await expect(excel).toBeInViewport()
    await page.screenshot({path: path.join(shots, `wedding-starter-open-${width}.png`), fullPage: true})
    const [download] = await Promise.all([page.waitForEvent('download'), excel.click()])
    expect(download.suggestedFilename()).toBe('cellwork-wedding-budget.xlsx')
    expect(await download.failure()).toBeNull()
    await page.locator('a[href="#sheets"]').click()
    await expect(page.locator('#sheets')).toBeInViewport()
    await page.screenshot({path: path.join(shots, `wedding-starter-import-${width}.png`)})
    await expect(page.locator('.buy-band a')).toHaveAttribute('href', new RegExp('^' + suite.checkoutUrl))
    expect(await page.evaluate(() => (window as any).dataLayer.map((item:any) => item.event))).toEqual(expect.arrayContaining(['starter_download', 'sheets_instructions']))
  })
}

test('wedding starter passes attribution to the correct store even without storage', async ({page}) => {
  await page.addInitScript(() => Object.defineProperty(window, 'sessionStorage', { get() { throw Error('disabled') } }))
  await page.setViewportSize({width:390,height:844})
  await page.goto(route + '?gclid=test&utm_source=qa&utm_campaign=probe')
  const buy = page.locator('header [data-buy]')
  await page.route(suite.checkoutUrl + '**', r => r.fulfill({status: 204}))
  const [request] = await Promise.all([page.waitForRequest(suite.checkoutUrl + '**'), buy.click()])
  const link = new URL(request.url())
  expect(link.origin + link.pathname).toBe(suite.checkoutUrl)
  expect(Object.fromEntries(link.searchParams)).toMatchObject({gclid:'test',utm_source:'qa',utm_campaign:'probe'})
  expect(await page.evaluate(() => (window as any).dataLayer.some((item:any) => item.event === 'suite_click'))).toBe(true)
})

test('wedding starter fits intermediate screens and dark mode', async ({ page }) => {
  for (const width of [375, 390, 430, 768, 1024, 1440]) {
    const dark = width === 390 || width === 1440
    await page.emulateMedia({colorScheme: dark ? 'dark' : 'light'})
    await page.setViewportSize({width, height: 844})
    await page.goto(route)
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
    await page.screenshot({path: path.join(shots, `wedding-starter-${width}${dark ? '-dark' : ''}.png`), fullPage:true})
  }
})

test('production download counts use one anonymous visit and exclude URL data', async ({page, baseURL}) => {
  const events: Record<string, unknown>[] = []
  const endpoint = 'https://income.146-59-68-85.nip.io/api/funnel/step'
  // Serve the local page under the production origin without contacting the live site.
  await page.route('https://listingrail.com/**', async r => {
    const source = new URL(r.request().url())
    const response = await r.fetch({url: new URL(source.pathname, baseURL).href})
    await r.fulfill({response})
  })
  await page.route(endpoint, async r => {
    if (r.request().method() === 'POST') events.push(r.request().postDataJSON())
    await r.fulfill({status: 204, headers: {
      'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'X-IE-Probe',
    }})
  })
  await page.goto('https://listingrail.com' + route + '?gclid=private')
  await page.locator('a[download]').click()
  await expect.poll(() => events.length).toBe(2)
  expect(events[0].session_id).toBeTruthy()
  expect(events[1]).toEqual({
    product: 'cellwork-wedding-suite', session_id: events[0].session_id,
    step: 'starter_download', step_order: 2,
  })
  expect(JSON.stringify(events)).not.toContain('private')
})
