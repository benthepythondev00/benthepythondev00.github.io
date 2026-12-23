import { test as base } from '@playwright/test'

const actors = new Set([
  '/benthepythondev/zumper-rental-scraper',
  '/benthepythondev/apartments-com-rent-monitor',
])

export const test = base.extend({
  page: async ({ page, baseURL }, use) => {
    if (baseURL && ['127.0.0.1', 'localhost', '[::1]'].includes(new URL(baseURL).hostname)) {
      const rentDrops = new URL('/rent-drops/', baseURL).href
      await page.route(url => url.origin === 'https://apify.com' && actors.has(url.pathname), async route => {
        const request = route.request()
        if (!page.url().startsWith(rentDrops) || !request.isNavigationRequest() || request.method() !== 'GET') {
          return route.fallback()
        }
        // Check the real link, including HTTP errors, without running Apify's React app in the crawler.
        const response = await route.fetch({
          headers: { ...request.headers(), 'X-IE-Probe': '1' },
          maxRedirects: 0,
        })
        await route.fulfill({ response, contentType: 'text/plain; charset=utf-8' })
      })

      // The static feeds page uses sendBeacon, which cannot read the test shell's funnel overrides.
      await page.route('https://income.146-59-68-85.nip.io/feeds/event', route => {
        if (route.request().method() !== 'POST') return route.fallback()
        return route.fulfill({ status: 204, headers: {
          'Access-Control-Allow-Origin': new URL(baseURL).origin,
          'Access-Control-Allow-Credentials': 'true',
        } })
      })
    }
    await use(page)
  },
})
