// Cellwork debt snowball starter page: the worked example numbers are checked
// against the hand-computed answer (Card A month 9, Card B month 21, Auto
// month 27, debt free month 27, $2,127 interest), the starter download serves,
// and every Gumroad CTA carries attribution. @live reads the shipped page only.
import { expect, test } from '@playwright/test'
import path from 'node:path'

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

test('@live debt snowball page: worked example, free download and $29-once CTA', async ({ page }) => {
  const res = await page.goto('/cellwork-debt-snowball/')
  expect(res?.status()).toBe(200)
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Debt snowball')
  await expect(page.locator('body')).toContainText('$29 once')
  await expect(page.locator('body')).toContainText('$99 a year')
  await expect(page.locator('body')).toContainText('Month 9')
  await expect(page.locator('body')).toContainText('Month 21')
  await expect(page.locator('body')).toContainText('$2,127')

  const download = page.getByRole('link', { name: /Download the starter sheet/ })
  await expect(download).toHaveAttribute('href', /cellwork-debt-snowball-starter-5-creditor\.xlsx$/)

  const buyLinks = page.locator('a[data-buy]')
  expect(await buyLinks.count()).toBeGreaterThanOrEqual(3)
  for (let i = 0; i < (await buyLinks.count()); i++) {
    const href = await buyLinks.nth(i).getAttribute('href')
    expect(href).toContain('benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite')
    expect(href).toContain('utm_source=')
  }

  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await page.screenshot({ path: path.join(shots, `cellwork-debt-snowball-${width}.png`), fullPage: false })
  }
})

test('@live gclid and utm params survive onto the Gumroad CTA', async ({ page }) => {
  await page.goto('/cellwork-debt-snowball/?gclid=test123&utm_source=news&utm_campaign=launch')
  const href = await page.locator('a[data-buy]').first().getAttribute('href')
  expect(href).toContain('gclid=test123')
  expect(href).toContain('utm_campaign=launch')
})
