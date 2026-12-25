// Real visitor flows on /rent-drops/. Static pages, so every number is checked against data/rent-drops/latest.json,
// the snapshot the pages were built from.
import { test, expect, type Page } from '@playwright/test'
import { installLocalNetwork } from './local-network'
import path from 'node:path'

test.beforeEach(installLocalNetwork)

const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const usd = (x: number) => '$' + Math.round(x).toLocaleString('en-US')

const frame = (page: Page) => page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(null)))))

async function snap(page: Page, flow: string, step: number) {
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: width > 500 ? 900 : 844 })
    await frame(page)
    const file = path.join(shots, `rd-${flow}-${step}-${width}.png`)
    for (let attempt = 1; ; attempt++) {
      // Headless Chromium on a loaded box can refuse a capture before the resized frame is composited; retry a little.
      try { await page.screenshot({ path: file }); break } catch (e) {
        if (attempt === 4) throw e
        await page.waitForTimeout(400 * attempt)
        await frame(page)
      }
    }
  }
  await page.setViewportSize({ width: 1440, height: 900 })
}

let errors: string[] = []
test.beforeEach(async ({ page }) => {
  errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
})
test.afterEach(() => expect(errors).toEqual([]))

async function snapshot(page: Page) {
  const res = await page.request.get('/data/rent-drops/latest.json')
  expect(res.ok()).toBeTruthy()
  return res.json()
}

test('@live hub lists every metro with its concession share and one snapshot date', async ({ page }) => {
  const data = await snapshot(page)
  await page.goto('/rent-drops/')
  await expect(page.getByRole('heading', { level: 1 })).toContainText(`${data.metros.length} US metros`)
  const rows = page.locator('table.hub tbody tr')
  await expect(rows).toHaveCount(data.metros.length)
  const top = [...data.metros].sort((a: any, b: any) => (b.concessions.share_pct ?? -1) - (a.concessions.share_pct ?? -1))[0]
  await expect(rows.first().locator('th')).toHaveText(top.label)
  await expect(rows.first().locator('td').first()).toHaveText(`${Math.round(top.concessions.share_pct)}%`)
  const dates = await page.locator('time').evaluateAll((els) => [...new Set(els.map((e) => e.getAttribute('datetime')))])
  expect(dates).toEqual([data.snapshot_date])
  await snap(page, 'hub', 1)

  await page.getByRole('button', { name: 'Metro' }).click()
  const names = await rows.locator('th').allTextContents()
  expect(names).toEqual([...names].sort((a, b) => a.localeCompare(b)))
  await snap(page, 'hub', 2)
})

test('@live metro page numbers match the snapshot and held buckets show no median', async ({ page }) => {
  const data = await snapshot(page)
  for (const m of data.metros.slice(0, 1).concat(data.metros.filter((x: any) => Object.values(x.bedrooms).some((b: any) => !b.published)).slice(0, 1))) {
    await page.goto(`/rent-drops/${m.slug}/`)
    await expect(page.getByRole('heading', { level: 1 })).toContainText(m.label)
    const rows = page.locator('table.beds tbody tr')
    for (const [i, b] of ['0', '1', '2', '3'].entries()) {
      const e = m.bedrooms[b]
      const row = rows.nth(i)
      if (e.published) {
        await expect(row.locator('td').nth(0)).toHaveText(usd(e.headline_median))
        await expect(row.locator('td').nth(1)).toHaveText(usd(e.net_effective_median))
      } else {
        await expect(row).toContainText(`Not shown: ${e.n} floor plan`)
        await expect(row).not.toContainText('$')
      }
    }
    if (m.concessions.share_pct !== null) await expect(page.locator('.share-num')).toHaveText(`${Math.round(m.concessions.share_pct)}%`)
    if (!m.rent_cuts_30d.unlocked) {
      await expect(page.locator('#rent-cuts')).toContainText(`${m.rent_cuts_30d.weeks_collected} of 4 weekly snapshots collected`)
      await expect(page.locator('#rent-cuts .cuts-num')).toHaveCount(0)
    }
    await expect(page.locator('#method')).toContainText(data.method.label)
    await snap(page, `metro-${m.slug}`, 1)
  }
})

test('@live calculator turns a special into net-effective rent, worked by hand', async ({ page }) => {
  const data = await snapshot(page)
  await page.goto(`/rent-drops/${data.metros[0].slug}/`)
  const form = page.locator('form[data-ner]')
  await form.locator('[name=asking]').fill('1500')
  await form.locator('[name=lease]').fill('12')
  await form.locator('[name=kind]').selectOption('weeks')
  await form.locator('[name=amount]').fill('6')
  await form.locator('[name=fees]').fill('250')
  // 6 weeks = 1.3846 months; 1500 * 1.3846 = 2076.92 saved; 1500 - 2076.92 / 12 = 1326.92
  await expect(form.locator('[data-out=net]')).toHaveText('$1,327')
  await expect(form.locator('[data-out=rent-saving]')).toHaveText('$2,077')
  await expect(form.locator('[data-out=total-saving]')).toHaveText('$2,327')
  await expect(form.locator('[data-out=discount]')).toHaveText('$173 a month (11.5%)')
  // (1500 - 1326.92) / 1326.92 = 13.04% rise when the special ends
  await expect(form.locator('[data-out=renewal]')).toHaveText('+13.0% ($1,500 a month)')
  await snap(page, 'calc', 1)

  await form.locator('[name=kind]').selectOption('months')
  await form.locator('[name=amount]').fill('12')
  await expect(form.locator('[data-error]')).toContainText('whole lease')
  await expect(form.locator('[name=amount]')).toHaveAttribute('aria-invalid', 'true')
  await snap(page, 'calc', 2)

  await form.locator('[name=amount]').fill('1')
  await expect(form.locator('[data-error]')).toBeHidden()
  await expect(form.locator('[data-out=net]')).toHaveText('$1,375')
})

test('@live free CSV sample downloads with no login and matches the page', async ({ page }) => {
  const data = await snapshot(page)
  const m = data.metros[0]
  await page.goto(`/rent-drops/${m.slug}/`)
  const link = page.getByRole('link', { name: `Download ${m.slug}.csv` })
  const href = await link.getAttribute('href')
  const res = await page.request.get(href!)
  expect(res.status()).toBe(200)
  const lines = (await res.text()).trim().split(/\r?\n/)
  expect(lines.length).toBe(26)
  expect(lines[0]).not.toMatch(/email|phone|agent/i)
  await expect(page.locator('table.sample tbody tr')).toHaveCount(25)
  await expect(page.locator('table.sample tbody tr').first().locator('td').nth(4)).toHaveText(usd(m.sample_rows[0].asking_rent))
})

test('@live CTAs carry UTM tags to feeds, Listingrail and Apify', async ({ page }) => {
  const data = await snapshot(page)
  const slug = data.metros[0].slug
  await page.goto(`/rent-drops/${slug}/`)
  await expect(page.getByRole('link', { name: 'See feed plans' })).toHaveAttribute('href', `/feeds/?utm_source=rent_drops&utm_medium=cta&utm_campaign=${slug}#real-estate`)
  await expect(page.getByRole('link', { name: 'Listingrail pricing' })).toHaveAttribute('href', `https://listingrail.com/pricing/?utm_source=rent_drops&utm_medium=cta&utm_campaign=${slug}`)
  await expect(page.getByRole('link', { name: 'Open on Apify' })).toHaveAttribute('href', /apify\.com\/benthepythondev\/zumper-rental-scraper\?utm_source=rent_drops/)
  await page.getByRole('link', { name: 'See feed plans' }).click()
  await expect(page).toHaveURL(/\/feeds\//)
  await expect(page.locator('#real-estate')).toBeVisible()
})

test('Austin sends the feed pageview locally with the campaign and vertical', async ({ page }) => {
  await page.goto('/rent-drops/austin-tx/')
  const [event] = await Promise.all([
    page.waitForResponse('https://income.146-59-68-85.nip.io/feeds/event'),
    page.getByRole('link', { name: 'See feed plans' }).click(),
  ])
  expect(event.status()).toBe(204)
  expect(event.request().postDataJSON()).toMatchObject({
    event: 'pageview', vertical: 'real-estate', utm_source: 'rent_drops', utm_campaign: 'austin-tx',
  })
})

async function zipSnapshot(page: Page) {
  const res = await page.request.get('/data/rent-drops/zips/latest.json')
  expect(res.ok()).toBeTruthy()
  return res.json()
}

test('@live Tier-2 Sunbelt parent metro hub links submarkets and ZIP pages enforce Batch-1 noindex gate', async ({ page }) => {
  const zdata = await zipSnapshot(page)
  const charlotteSubs = zdata.submarkets.filter((s: any) => s.metro_slug === 'charlotte-nc')
  expect(charlotteSubs.length).toBeGreaterThanOrEqual(9)

  await page.goto('/rent-drops/charlotte-nc/')
  await expect(page.locator('#submarkets h2')).toContainText('Top Submarkets & ZIPs in Charlotte, NC')
  await expect(page.locator('#submarkets table.subhub tbody tr')).toHaveCount(charlotteSubs.length)
  await snap(page, 'charlotte-hub', 1)

  // Single-ZIP page: Nashville 37203 (The Gulch / Midtown)
  const gulch = zdata.submarkets.find((s: any) => s.metro_slug === 'nashville-tn' && s.slug === '37203-gulch-midtown')
  expect(gulch).toBeTruthy()
  await page.goto('/rent-drops/nashville-tn/37203-gulch-midtown/')
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
  await expect(page.getByRole('heading', { level: 1 })).toContainText('37203')
  await expect(page.locator('.share-num')).toHaveText(`${Math.round(gulch.concessions.share_pct)}%`)
  await expect(page.locator('#metro-spread')).toContainText('Nashville, TN')
  if (!gulch.rent_cuts_30d.unlocked) {
    await expect(page.locator('#rent-cuts .cuts-num')).toHaveCount(0)
  }
  await snap(page, 'zip-nashville-37203', 1)

  // Explicit 2-ZIP cluster page: Raleigh North Hills / Crabtree (27609 + 27612)
  const northHills = zdata.submarkets.find((s: any) => s.metro_slug === 'raleigh-nc' && s.slug === 'north-hills-27609-27612')
  expect(northHills).toBeTruthy()
  await page.goto('/rent-drops/raleigh-nc/north-hills-27609-27612/')
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
  await expect(page.locator('.cluster-note')).toContainText('Explicit 2-ZIP submarket cluster (27609 + 27612)')
  await snap(page, 'zip-raleigh-cluster', 1)
})

test('@live Tier-2 ZIP underwriting burn-off calculator, 25-row Excel CSV, and UTM CTAs', async ({ page }) => {
  await page.goto('/rent-drops/charlotte-nc/28203-south-end/')
  const form = page.locator('form[data-ner]')
  await form.locator('[name=asking]').fill('2000')
  await form.locator('[name=lease]').fill('12')
  await form.locator('[name=units]').fill('100')
  await form.locator('[name=kind]').selectOption('months')
  await form.locator('[name=amount]').fill('1')
  await form.locator('[name=fees]').fill('0')
  // 1 month free on $2,000 over 12 months across 100 units: $1,833 net, $200,000/yr GPR loss, $2,200,000/yr eff GPR
  await expect(form.locator('[data-out=net]')).toHaveText('$1,833')
  await expect(form.locator('[data-out=gpr-loss]')).toContainText('$200,000 / yr')
  await expect(form.locator('[data-out=gpr-effective]')).toContainText('$2,200,000 / yr across 100 units')

  // Zero-login 25-row Excel-ready ZIP CSV sample
  const link = page.getByRole('link', { name: /Download charlotte-nc__28203-south-end\.csv/ })
  const href = await link.getAttribute('href')
  const res = await page.request.get(href!)
  expect(res.status()).toBe(200)
  const lines = (await res.text()).trim().split(/\r?\n/)
  expect(lines.length).toBe(26)
  expect(lines[0]).toContain('zip,property_name,beds,sqft,asking_rent,concession_text,free_weeks,net_effective_rent,rent_per_sqft,snapshot_date')
  expect(lines[0]).not.toMatch(/email|phone|agent/i)

  // UTM-tagged CTAs + 2-months-free annual prepaid mention
  await expect(page.locator('#get-data')).toContainText('2 months free')
  await expect(page.getByRole('link', { name: 'See feed plans' })).toHaveAttribute(
    'href',
    '/feeds/?utm_source=rent_drops&utm_medium=cta&utm_campaign=charlotte-nc-28203-south-end#real-estate',
  )
  await expect(page.getByRole('link', { name: 'Listingrail pricing' })).toHaveAttribute(
    'href',
    'https://listingrail.com/pricing/?utm_source=rent_drops&utm_medium=cta&utm_campaign=charlotte-nc-28203-south-end',
  )
})

test('@live Tier-1 Sunbelt parent metro hubs link all 50 submarkets and render exact-ZIP + 2-ZIP cluster pages', async ({ page }) => {
  const zdata = await zipSnapshot(page)
  const tier1Metros = ['austin-tx', 'phoenix-az', 'denver-co', 'dallas-tx', 'atlanta-ga']
  for (const mslug of tier1Metros) {
    const subs = zdata.submarkets.filter((s: any) => s.batch === 1 && s.metro_slug === mslug)
    expect(subs.length).toBe(10)
    await page.goto(`/rent-drops/${mslug}/`)
    await expect(page.locator('#submarkets h2')).toContainText('Top Submarkets & ZIPs')
    await expect(page.locator('#submarkets table.subhub tbody tr')).toHaveCount(10)
  }

  // Tier-1 single-ZIP page: Austin 78701 (Downtown Austin / Rainey Street)
  const austin78701 = zdata.submarkets.find((s: any) => s.metro_slug === 'austin-tx' && s.slug === '78701-downtown-rainey')
  expect(austin78701).toBeTruthy()
  await page.goto('/rent-drops/austin-tx/78701-downtown-rainey/')
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
  await expect(page.getByRole('heading', { level: 1 })).toContainText('78701')
  await expect(page.locator('.share-num')).toHaveText(`${Math.round(austin78701.concessions.share_pct)}%`)
  await expect(page.locator('#metro-spread')).toContainText('Austin, TX')
  await expect(page.locator('#rent-cuts .cuts-num')).toHaveCount(0)
  await snap(page, 'zip-austin-78701', 1)

  // Tier-1 explicit 2-ZIP cluster page: Phoenix 85003 + 85004
  const phxCluster = zdata.submarkets.find((s: any) => s.metro_slug === 'phoenix-az' && s.slug === 'downtown-phoenix-85003-85004')
  expect(phxCluster).toBeTruthy()
  await page.goto('/rent-drops/phoenix-az/downtown-phoenix-85003-85004/')
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex,follow')
  await expect(page.locator('.cluster-note')).toContainText('Explicit 2-ZIP submarket cluster (85003 + 85004)')
  await snap(page, 'zip-phoenix-cluster', 1)

  // Tier-1 3BR-only fallback page: Phoenix 85086 (1BR/2BR held < 20)
  await page.goto('/rent-drops/phoenix-az/85086-desert-ridge/')
  await expect(page.locator('.lead-facts')).toContainText('3BR net-effective')
  await expect(page.locator('#metro-spread')).toContainText('3BR net-effective vs Phoenix')
})

test('@live Tier-1 ZIP underwriting burn-off calculator, 25-row CSV, and UTM CTAs', async ({ page }) => {
  await page.goto('/rent-drops/austin-tx/78701-downtown-rainey/')
  const form = page.locator('form[data-ner]')
  await form.locator('[name=asking]').fill('2400')
  await form.locator('[name=lease]').fill('12')
  await form.locator('[name=units]').fill('150')
  await form.locator('[name=kind]').selectOption('months')
  await form.locator('[name=amount]').fill('2')
  await form.locator('[name=fees]').fill('0')
  // 2 months free on $2,400 over 12 months across 150 units: $2,000 net, $720,000/yr GPR loss, $3,600,000/yr eff GPR
  await expect(form.locator('[data-out=net]')).toHaveText('$2,000')
  await expect(form.locator('[data-out=gpr-loss]')).toContainText('$720,000 / yr')
  await expect(form.locator('[data-out=gpr-effective]')).toContainText('$3,600,000 / yr across 150 units')
  await expect(form.locator('[data-out=renewal]')).toContainText('+20.0% ($2,400 a month)')

  // Zero-login 25-row Excel-ready ZIP CSV sample
  const link = page.getByRole('link', { name: /Download austin-tx__78701-downtown-rainey\.csv/ })
  const href = await link.getAttribute('href')
  const res = await page.request.get(href!)
  expect(res.status()).toBe(200)
  const lines = (await res.text()).trim().split(/\r?\n/)
  expect(lines.length).toBe(26)
  expect(lines[0]).toContain('zip,property_name,beds,sqft,asking_rent,concession_text,free_weeks,net_effective_rent,rent_per_sqft,snapshot_date')
  expect(lines[0]).not.toMatch(/email|phone|agent/i)

  // UTM-tagged CTAs to /feeds/#real-estate, Listingrail pricing, and Apify apartments-com-rent-monitor
  await expect(page.getByRole('link', { name: 'See feed plans' })).toHaveAttribute(
    'href',
    '/feeds/?utm_source=rent_drops&utm_medium=cta&utm_campaign=austin-tx-78701-downtown-rainey#real-estate',
  )
  await expect(page.getByRole('link', { name: 'Listingrail pricing' })).toHaveAttribute(
    'href',
    'https://listingrail.com/pricing/?utm_source=rent_drops&utm_medium=cta&utm_campaign=austin-tx-78701-downtown-rainey',
  )
  await expect(page.getByRole('link', { name: 'Open on Apify' })).toHaveAttribute(
    'href',
    'https://apify.com/benthepythondev/apartments-com-rent-monitor?utm_source=rent_drops&utm_medium=cta&utm_campaign=austin-tx-78701-downtown-rainey',
  )
})
