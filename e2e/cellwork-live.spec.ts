// The four live Cellwork listings and the three calculators, checked as a logged-out visitor. The
// listing links are read-only; no form is submitted and no checkout is started.
import { expect, test } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const SITE = 'https://benthepythondev00.github.io'
const REPO = path.join(__dirname, '..')
const LISTINGS = [
  {
    key: 'bundle',
    url: 'https://benthepythondev.gumroad.com/l/cellwork-all-three-suite',
    title: /Cellwork .* Complete Cellwork 3-Suite Collection/i,
    price: '$79',
    calculator: '/cellwork/calculators/wedding-budget/',
  },
  {
    key: 'wedding',
    url: 'https://benthepythondev.gumroad.com/l/cellwork-wedding-suite',
    title: /Cellwork .* Wedding Budget & Planning Suite/i,
    price: '$39',
    calculator: '/cellwork/calculators/wedding-budget/',
  },
  {
    key: 'bookkeeping',
    url: 'https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite',
    title: /Cellwork .* Small Business & Trade Bookkeeping Suite/i,
    price: '$29',
    calculator: '/cellwork/calculators/trade-profit/',
  },
  {
    key: 'debt',
    url: 'https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite',
    title: /Cellwork .* Debt Snowball & Annual Family Finance Suite/i,
    price: '$29',
    calculator: '/cellwork/calculators/debt-snowball/',
  },
] as const

const repoFile = (url: string) => path.join(REPO, new URL(url).pathname, 'index.html')

/** A bot wall (403/429) is not a dead page; a 5xx, a 404 or no answer is. */
const dead = (status: number) => status === 0 || status === 404 || status === 410 || status >= 500

test('@live every Cellwork listing shows its price, the guarantee and a working free calculator', async ({ page, request }) => {
  test.setTimeout(240_000)
  let checked = 0
  let walled = 0
  for (const listing of LISTINGS) {
    const res = await page.goto(listing.url, { waitUntil: 'domcontentloaded' })
    // Gumroad can answer rapid visits with a 403/429 bot wall; that is not a dead listing.
    if (res?.status() === 403 || res?.status() === 429) {
      // Headless Chromium can hit the wall while a plain read of the same public listing still
      // answers; verify the server-rendered facts there, and count the wall only if that fails too.
      const plain = await request.get(listing.url, { maxRedirects: 5 })
      if (plain.status() === 403 || plain.status() === 429) {
        walled += 1
        continue
      }
      expect(plain.status(), `${listing.key} plain read`).toBe(200)
      const html = (await plain.text()).replace(/&amp;/g, '&')
      expect(html, `${listing.key} title`).toMatch(listing.title)
      expect(html, `${listing.key} price`).toContain(listing.price)
      expect(html, `${listing.key} guarantee`).toContain('60-day money-back guarantee')
      expect(html, `${listing.key} calculator link`).toContain(listing.calculator)
      expect(html, `${listing.key} product image`).toContain('public-files.gumroad.com')
      checked += 1
      continue
    }
    expect(res?.status(), listing.key).toBe(200)
    checked += 1
    await expect(page).toHaveTitle(listing.title, { timeout: 30_000 })
    await expect(page.locator('body')).toContainText(listing.price, { timeout: 30_000 })
    await expect(page.locator('body')).toContainText('60-day money-back guarantee', { timeout: 30_000 })

    // The cover Gumroad serves is a real image, not the placeholder or a broken URL.
    await expect.poll(
      () => page.evaluate(() =>
        Array.from(document.images).filter((i) => i.currentSrc.includes('public-files.gumroad.com') && i.naturalWidth > 0).length),
      { timeout: 30_000, message: `${listing.key} shows a product image` },
    ).toBeGreaterThan(0)

    // The copy promises a free calculator. It must be a page this repo ships, and answer when deployed.
    const links = await page.locator('a[href*="/calculators/"], a[href*="nip.io"]').evaluateAll((els) =>
      [...new Set(els.map((e) => (e as HTMLAnchorElement).href))])
    const calculator = links.filter((href) => href.includes(listing.calculator))
    expect(calculator, `${listing.key} links its free calculator`).toHaveLength(1)
    for (const href of calculator) {
      if (href.startsWith(SITE)) {
        expect(fs.existsSync(repoFile(href)), `${href} is in the repo`).toBeTruthy()
      } else {
        const answer = await request.get(href)
        expect(dead(answer.status()), `${href} answered ${answer.status()}`).toBeFalsy()
      }
    }

    await page.setViewportSize({ width: 390, height: 844 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth), listing.key).toBeLessThanOrEqual(1)
  }
  expect(checked + walled, 'every Cellwork listing was readable or bot-walled').toBe(LISTINGS.length)
  if (checked === 0) {
    test.info().annotations.push({ type: 'bot-wall', description: `Gumroad returned 403/429 for all ${walled} Cellwork listings` })
  }
})

test('@live the three calculators answer the numbers a visitor can check by hand', async ({ page }) => {
  await page.goto('/cellwork/calculators/wedding-budget/')
  await expect(page.locator('#left')).toHaveText('$1,400')
  await expect(page.locator('#planned')).toHaveText('$20,600')

  await page.goto('/cellwork/calculators/trade-profit/')
  await expect(page.locator('#margin')).toHaveText('32.5%')
  await expect(page.locator('#target-price')).toHaveText('$4,600')

  await page.goto('/cellwork/calculators/debt-snowball/')
  await expect(page.locator('#months')).toHaveText('27')
  await expect(page.locator('#interest')).toHaveText('$2,127')
  await expect(page.locator('#order li')).toHaveCount(3)
})
