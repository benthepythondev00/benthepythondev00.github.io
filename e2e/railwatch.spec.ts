// The RailWatch API reference: it renders at every width, and the request checker answers with the
// same rules the endpoint applies. Deterministic on purpose: one page load per width, no control sweep
// (the shared crawler's sweep reloads a page once per control, which this long reference does not need).
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const ROUTE = '/railwatch/'
const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

function watch(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (m) => { if (m.type() === 'error') errors.push(`console: ${m.text().slice(0, 200)}`) })
  page.on('pageerror', (e) => errors.push(`page: ${e.message.slice(0, 200)}`))
  return errors
}

async function open(page: Page, width: number) {
  await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
  await page.goto(ROUTE)
  await page.waitForLoadState('networkidle').catch(() => {})
}

for (const width of [1440, 768, 390, 375]) {
  test(`renders at ${width}px without sideways scroll or console errors`, async ({ page }) => {
    const errors = watch(page)
    await open(page, width)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('h1')).toHaveText('RailWatch HTTP API')
    const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
    expect(over, `scrolls sideways by ${over}px`).toBeLessThanOrEqual(1)
    const broken = await page.evaluate(() => Array.from(document.querySelectorAll('img'))
      .filter((i) => i.complete && i.naturalWidth === 0).length)
    expect(broken).toBe(0)
    const unfilled = await page.evaluate(() => (document.body.innerText.match(/\{\w+\}|\bundefined\b|\bNaN\b/g) ?? []).join(','))
    expect(unfilled, 'unfilled text in the page').toBe('')
    fs.mkdirSync(shots, { recursive: true })
    await page.screenshot({ path: path.join(shots, `railwatch-${width}.png`), fullPage: false })
    expect(errors).toEqual([])
  })
}

test('every in-page link points at a section that exists', async ({ page }) => {
  await open(page, 1440)
  const missing = await page.evaluate(() => Array.from(document.querySelectorAll('a[href^="#"]'))
    .map((a) => (a.getAttribute('href') || '').slice(1))
    .filter((id) => id && !document.getElementById(id)))
  expect(missing).toEqual([])
  const targets = await page.evaluate(() => Array.from(document.querySelectorAll('.rail a[href^="#"]'))
    .map((a) => (a.textContent || '').trim()))
  expect(targets.length).toBeGreaterThanOrEqual(10)
})

test('the request checker applies the endpoint rules in its order', async ({ page }) => {
  await open(page, 1440)
  const verdict = page.locator('#verdict')
  const curl = page.locator('#curl-out')

  // a valid body on a new free account
  await expect(verdict).toContainText('Accepted')
  await expect(curl).toContainText('alerts.listingrail.com/v1/watches')

  // the vertical is checked before the email, as the API does
  await page.locator('#c-vertical').fill('nope')
  await expect(verdict).toContainText('HTTP 400')
  await expect(verdict).toContainText("Unknown vertical 'nope'")
  await page.locator('#c-vertical').fill('real-estate-rent-drops')

  // an empty query is a 400 with the API's own sentence
  await page.locator('#c-query').fill('')
  await expect(verdict).toContainText('Please enter a target URL, city, SKU, or domain to monitor.')
  await page.locator('#c-query').fill('austin-tx 2br under 2000')

  // a bad address
  await page.locator('#c-email').fill('not-an-address')
  await expect(verdict).toContainText('Please enter a valid email address.')
  await page.locator('#c-email').fill('you@example.com')

  // a webhook needs a target, and the channel itself needs Pro
  await page.locator('#c-channel').selectOption('webhook')
  await expect(verdict).toContainText("Please provide a destination target for channel 'webhook'.")
  await page.locator('#c-target').fill('https://hooks.example.com/railwatch')
  await expect(verdict).toContainText("Channel 'webhook' requires Pro ($49/mo) or higher.")

  // a 15-minute interval is under the free minimum
  await page.locator('#c-channel').selectOption('email')
  await page.locator('#c-interval').fill('15')
  await expect(verdict).toContainText('Check interval 15m requires a higher plan (Free Trial minimum is 360m).')

  // a short signing secret is the first thing the API rejects
  await page.locator('#c-channel').selectOption('webhook')
  await page.locator('#c-target').fill('https://hooks.example.com/railwatch')
  await page.locator('#c-secret').fill('short')
  await expect(verdict).toContainText('channel_secret must be 16 to 256 characters with no spaces.')

  // and back to a body the API accepts
  await page.locator('#c-channel').selectOption('email')
  await page.locator('#c-interval').fill('360')
  await expect(verdict).toContainText('Accepted')
  const body = await curl.textContent()
  expect(body).toContain('"filters":{"min_drop_pct":8}')
})

test('the copy buttons answer', async ({ page, context }) => {
  await context.grantPermissions(['clipboard-read', 'clipboard-write'])
  await open(page, 1440)
  const button = page.locator('.code button[data-copy]').first()
  await button.click()
  await expect(button).toHaveText('Copied')
  const copied = await page.evaluate(() => navigator.clipboard.readText())
  expect(copied).toContain('curl -s https://alerts.listingrail.com/v1/verticals')
})
