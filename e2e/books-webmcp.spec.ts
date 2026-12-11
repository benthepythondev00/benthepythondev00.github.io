import { expect, test } from '@playwright/test'

test.describe('Books WebMCP catalog & printable maze generator', () => {
  test('registers all 5 WebMCP tools on document.modelContext and executes them', async ({ page }) => {
    const errors: string[] = []
    page.on('pageerror', (err) => errors.push(err.message))
    page.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(msg.text())
    })

    // Mock W3C WebMCP document.modelContext before page scripts execute
    await page.addInitScript(() => {
      const registered: Record<string, any> = {}
      Object.defineProperty(document, 'modelContext', {
        configurable: true,
        value: {
          registerTool: async (tool: any) => {
            registered[tool.name] = tool
          },
          getTools: () => Object.values(registered),
          _registered: registered,
        },
      })
    })

    const resp = await page.goto('/books/?gclid=test_gclid_99&utm_source=google_test', {
      waitUntil: 'domcontentloaded',
    })
    expect(resp?.status()).toBe(200)

    await page.waitForFunction(() => Boolean((window as any).BooksWebMCP))

    const status = await page.evaluate(() => {
      const api = (window as any).BooksWebMCP
      const mc = (document as any).modelContext
      return {
        nativeSupported: api.nativeSupported,
        entryPoint: api.entryPoint,
        registeredNames: api.registeredNames,
        mockCount: mc.getTools().length,
      }
    })

    expect(status.nativeSupported).toBe(true)
    expect(status.entryPoint).toBe('document.modelContext')
    expect(status.mockCount).toBe(5)
    expect(status.registeredNames).toEqual([
      'search_books_catalog',
      'get_book_details',
      'recommend_book_bundle',
      'generate_sample_maze',
      'prepare_gumroad_checkout_link',
    ])

    // Execute all 5 registered tools through document.modelContext
    const results = await page.evaluate(async () => {
      const reg = (document as any).modelContext._registered
      const search = await reg.search_books_catalog.execute({
        category: 'activity-books',
        maxPriceUsd: 10,
      })
      const details = await reg.get_book_details.execute({ idOrSlug: 'jtjdk' })
      const rec = await reg.recommend_book_bundle.execute({
        audience: 'families',
        goal: 'debt payoff wedding',
        budgetUsd: 80,
      })
      const maze = await reg.generate_sample_maze.execute({
        difficulty: 'senior-large-print',
        seed: 71904,
        includeSolution: true,
      })
      const checkout = await reg.prepare_gumroad_checkout_link.execute({
        idOrSlug: 'cellwork-all-three-suite',
        utmSource: 'agent_test',
      })
      return {
        search: search.structuredContent,
        details: details.structuredContent,
        rec: rec.structuredContent,
        maze: maze.structuredContent,
        checkout: checkout.structuredContent,
      }
    })

    expect(results.search.totalMatched).toBe(8)
    expect(results.details.found).toBe(true)
    expect(results.details.product.priceUsd).toBe(4.99)
    expect(results.rec.recommendationCount).toBeGreaterThanOrEqual(1)
    expect(results.maze.solvable).toBe(true)
    expect(results.maze.solutionLength).toBeGreaterThan(10)
    expect(results.checkout.found).toBe(true)
    expect(results.checkout.requiresHumanConfirmation).toBe(true)
    expect(results.checkout.checkoutUrl).toContain('https://benthepythondev.gumroad.com/l/cellwork-all-three-suite')
    expect(results.checkout.checkoutUrl).toContain('gclid=test_gclid_99')
    expect(results.checkout.checkoutUrl).toContain('utm_source=agent_test')

    // Confirm maze SVG solution polyline rendered when tool ran
    await expect(page.locator('#maze-stage svg polyline')).toHaveCount(1)

    // Confirm first-party attribution decorated outbound Gumroad links
    const storeHref = await page.locator('.hero-actions a.btn-primary').getAttribute('href')
    expect(storeHref).toContain('gclid=test_gclid_99')
    expect(storeHref).toContain('utm_source=google_test')

    expect(errors).toEqual([])
  })

  test('renders cleanly with zero horizontal overflow at 1440px and 390px', async ({ page }) => {
    for (const vp of [
      { width: 1440, height: 900 },
      { width: 390, height: 844 },
    ]) {
      await page.setViewportSize(vp)
      const resp = await page.goto('/books/', { waitUntil: 'domcontentloaded' })
      expect(resp?.status()).toBe(200)
      await page.waitForSelector('#maze-stage svg')

      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth - document.documentElement.clientWidth
      )
      expect(overflow).toBeLessThanOrEqual(1)
    }
  })
})
