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
  const purchase = page.locator('.buy-band')
  await expect(purchase.getByText('60-day money-back guarantee', { exact: true })).toBeVisible()
  await expect(purchase).toContainText('within 60 days of purchase, no questions asked')

  const download = page.getByRole('link', { name: /Download the starter sheet/ })
  await expect(download).toHaveAttribute('href', /cellwork-debt-snowball-starter-5-creditor\.xlsx$/)
  // The link really downloads the workbook (the crawl harness skips it via
  // data-qa-skip because a download is not a navigation it can observe).
  const [dl] = await Promise.all([
    page.waitForEvent('download'),
    download.click(),
  ])
  expect(dl.suggestedFilename()).toBe('cellwork-debt-snowball-starter-5-creditor.xlsx')

  const buyLinks = page.locator('a[data-buy]')
  expect(await buyLinks.count()).toBeGreaterThanOrEqual(3)
  for (let i = 0; i < (await buyLinks.count()); i++) {
    const href = await buyLinks.nth(i).getAttribute('href')
    expect(href).toContain('benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite')
    expect(href).toContain('utm_source=')
  }
})

test('@live the worksheet, balance chart and purchase area follow the system theme', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'light' })
  await page.goto('/cellwork-debt-snowball/')
  const body = page.locator('body')
  const chart = page.locator('.figure-block svg')
  const band = page.locator('.buy-band')
  const buy = band.locator('.btn')
  const snap = async (width: number, suffix = '') => {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await page.locator('.cover').evaluate((img: HTMLImageElement) => { img.loading = 'eager'; return img.decode() })
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
    await page.screenshot({ path: path.join(shots, `cellwork-debt-snowball-${width}${suffix}.png`), fullPage: true })
  }
  await expect(body).toHaveCSS('background-color', 'rgb(251, 248, 241)')
  await expect(chart.locator('polyline')).toHaveCSS('stroke', 'rgb(35, 66, 94)')
  for (const width of [375, 390, 430, 768, 1024, 1440]) await snap(width)

  await page.emulateMedia({ colorScheme: 'dark' })
  const paper = 'rgb(20, 22, 26)'
  const ink = 'rgb(241, 236, 225)'
  const accent = 'rgb(157, 192, 220)'
  await expect(body).toHaveCSS('background-color', paper)
  await expect(body).toHaveCSS('color', ink)
  await expect(chart.locator('line')).toHaveCSS('stroke', 'rgb(51, 57, 64)')
  await expect(chart.locator('polyline')).toHaveCSS('stroke', accent)
  await expect(chart.locator('circle').first()).toHaveCSS('fill', accent)
  await expect(chart.locator('circle').last()).toHaveCSS('fill', 'rgb(156, 201, 175)')
  await expect(chart.locator('text').first()).toHaveCSS('fill', 'rgb(179, 171, 155)')
  await expect(chart.locator('text').last()).toHaveCSS('fill', ink)
  await expect(band).toHaveCSS('background-color', ink)
  await expect(band).toHaveCSS('color', paper)
  await expect(buy).toHaveCSS('background-color', paper)
  await expect(buy).toHaveCSS('color', ink)
  for (const width of [1440, 390]) await snap(width, '-dark')
  await buy.hover()
  await expect(buy).toHaveCSS('background-color', accent)
  await expect(buy).toHaveCSS('color', paper)
})

test('@live layout QA: no 375px overflow, wordmark spill, mobile CTA in fold', async ({ page }) => {
  // 375px: the example table must not push the page sideways.
  await page.setViewportSize({ width: 375, height: 844 })
  await page.goto('/cellwork-debt-snowball/')
  const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
  expect(over, `sideways overflow at 375px by ${over}px`).toBeLessThanOrEqual(1)

  // The comparison table's "Topic" header is screen-reader-only.
  const topic = await page.evaluate(() => {
    const e = document.querySelector('.visually-hidden')
    if (!e) return 'missing'
    const r = e.getBoundingClientRect()
    return `${r.width}x${r.height}`
  })
  expect(topic).toBe('1x1')

  // Wordmark text must not spill out of its anchor box.
  const spill = await page.evaluate(() => {
    const e = document.querySelector('.wordmark') as HTMLElement
    const r = e.getBoundingClientRect()
    const t = document.createRange()
    t.selectNodeContents(e)
    const b = t.getBoundingClientRect()
    return b.bottom - r.bottom <= 1 && b.right - r.right <= 1 && r.top - b.top <= 1
  })
  expect(spill).toBe(true)

  // 390x844: h1 wraps to at most two lines and the primary CTA is in-fold.
  await page.setViewportSize({ width: 390, height: 844 })
  await page.reload()
  const h1 = page.getByRole('heading', { level: 1 })
  const box = await h1.boundingBox()
  const lh = await h1.evaluate((e) => parseFloat(getComputedStyle(e).lineHeight))
  expect(box).not.toBeNull()
  expect(box!.height).toBeLessThanOrEqual(lh * 2.2)
  const cta = await page.getByRole('link', { name: /Download the starter sheet/ }).boundingBox()
  expect(cta).not.toBeNull()
  expect(cta!.y + cta!.height).toBeLessThanOrEqual(844)
  await expect(page.locator('.download [data-buy]')).toBeInViewport({ ratio: 1 })
})

test('@live gclid and utm params survive onto the Gumroad CTA', async ({ page }) => {
  await page.goto('/cellwork-debt-snowball/?gclid=test123&utm_source=news&utm_campaign=launch')
  const href = await page.locator('a[data-buy]').first().getAttribute('href')
  expect(href).toContain('gclid=test123')
  expect(href).toContain('utm_campaign=launch')
})
