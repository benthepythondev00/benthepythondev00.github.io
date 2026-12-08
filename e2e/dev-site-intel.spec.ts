import { expect, test } from '@playwright/test'

const PAGE = '/dev-site-intel/'

test.describe('dev and site intel landing page', () => {
  test('answers 200 with its own title, canonical and one h1', async ({ page }) => {
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle(/Dev and Site Intel MCP server/)
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute('href', 'https://benthepythondev00.github.io/dev-site-intel/')
    await expect(page.locator('h1')).toHaveCount(1)
    expect(await page.locator('meta[name=description]').getAttribute('content')).toContain('MCP server for coding agents')
  })

  test('the recorded response sample switches and keeps its byte count honest', async ({ page }) => {
    await page.goto(PAGE)
    const out = page.locator('#sample-json')
    const bytes = page.locator('#sample-bytes')
    await expect(out).toContainText('fastapi.tiangolo.com')
    await expect(bytes).toContainText('833 bytes on the wire')

    await page.getByRole('button', { name: 'vercel.com' }).click()
    await expect(out).toContainText('x-vercel-id')
    await expect(bytes).toContainText('911 bytes on the wire')
    await expect(page.getByRole('button', { name: 'vercel.com' })).toHaveAttribute('aria-pressed', 'true')
    await expect(page.getByRole('button', { name: 'fastapi.tiangolo.com' })).toHaveAttribute('aria-pressed', 'false')

    await page.getByRole('button', { name: 'stripe.com' }).click()
    await expect(out).toContainText('"Nginx"')
    await expect(bytes).toContainText('840 bytes on the wire')
  })

  test('the sample matches the committed response file', async ({ page, request }) => {
    const file = await request.get('/dev-site-intel/sample-site-brief.json')
    expect(file.status()).toBe(200)
    const body = await file.json()
    expect(body.domain).toBe('fastapi.tiangolo.com')
    expect(body.tech_stack[0].signal).toContain('cf-ray')
    expect(body.github.target).toBe('fastapi/fastapi')

    await page.goto(PAGE)
    for (const key of ['domain', 'checked_at', 'signal', 'commits_30d', 'releases_30d', 'stars']) {
      await expect(page.locator('#sample-json')).toContainText(key)
    }
  })

  test('every outbound MCPize link carries its campaign tags', async ({ page }) => {
    await page.goto(PAGE)
    const links = page.locator('a[data-out]')
    expect(await links.count()).toBeGreaterThanOrEqual(3)
    for (let i = 0; i < await links.count(); i++) {
      const href = await links.nth(i).getAttribute('href')
      expect(href).toContain('mcpize.com/mcp/dev-site-intel')
      expect(href).toContain('utm_source=benthepythondev00.github.io')
      expect(href).toContain('utm_campaign=dev-site-intel')
    }
  })

  test('gclid and utm survive in first-party storage and on the checkout links', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=test-click-123&utm_source=google&utm_medium=cpc&utm_campaign=dsi-test&utm_term=mcp+server&utm_content=ad1`)
    const stored = await page.evaluate(() => JSON.parse(localStorage.getItem('ie_attr') || '{}'))
    expect(stored.gclid).toBe('test-click-123')
    expect(stored.utm_medium).toBe('cpc')
    expect(stored.utm_term).toBe('mcp server')
    const href = await page.locator('a[data-out]').first().getAttribute('href')
    expect(href).toContain('gclid=test-click-123')
    expect(href).toContain('utm_campaign=dsi-test')
    expect(href).toContain('utm_content=ad1')

    // first touch wins: a later click does not overwrite the original tags
    await page.goto(`${PAGE}?utm_source=newsletter&utm_medium=email`)
    const again = await page.evaluate(() => JSON.parse(localStorage.getItem('ie_attr') || '{}'))
    expect(again.utm_source).toBe('google')
    expect(again.utm_medium).toBe('cpc')
  })

  test('structured data parses and states the real plans and answers', async ({ page }) => {
    await page.goto(PAGE)
    const blocks = await page.locator('script[type="application/ld+json"]').allTextContents()
    expect(blocks.length).toBeGreaterThanOrEqual(1)
    const graph = JSON.parse(blocks[0])['@graph']
    const app = graph.find((n: { '@type': string }) => n['@type'] === 'SoftwareApplication')
    const prices = app.offers.map((o: { price: string }) => o.price)
    expect(prices).toEqual(['0', '9', '29'])
    expect(app.sameAs[0]).toBe('https://mcpize.com/mcp/dev-site-intel')
    const faq = graph.find((n: { '@type': string }) => n['@type'] === 'FAQPage')
    expect(faq.mainEntity.length).toBeGreaterThanOrEqual(6)
    for (const q of faq.mainEntity) {
      expect(q.acceptedAnswer.text.length).toBeGreaterThan(80)
    }
  })

  test('the machine-readable files and the social image are served', async ({ request }) => {
    for (const path of ['/dev-site-intel/llms.txt', '/dev-site-intel/sample-site-brief.json', '/dev-site-intel/sample-site-brief.png']) {
      const res = await request.get(path)
      expect(res.status(), path).toBe(200)
    }
    const llms = await (await request.get('/dev-site-intel/llms.txt')).text()
    for (const fact of ['Free 100 tool calls a month', '$9 a month for 1,000 calls', 'dev-site-intel.mcpize.run/mcp']) {
      expect(llms).toContain(fact)
    }
    const png = await request.get('/dev-site-intel/sample-site-brief.png')
    expect(png.headers()['content-type']).toContain('image/png')
  })

  test('no sideways overflow and a reachable primary action on a phone', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto(PAGE)
    const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
    expect(over).toBeLessThanOrEqual(1)
    const cta = page.getByRole('link', { name: 'Get the free 100 calls' })
    await expect(cta).toBeVisible()
    const box = await cta.boundingBox()
    expect(box!.height).toBeGreaterThanOrEqual(24)
  })
})
