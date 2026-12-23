import { test as base } from '@playwright/test'

export const test = base.extend({
  page: async ({ page, baseURL }, use) => {
    if (baseURL && ['127.0.0.1', 'localhost', '[::1]'].includes(new URL(baseURL).hostname)) {
      const origin = new URL(baseURL).origin
      await page.route(url => url.origin === 'https://apify.com' && /^\/benthepythondev\/[a-z0-9-]+\/?$/.test(url.pathname), async route => {
        const request = route.request()
        if (new URL(page.url()).origin !== origin || !request.isNavigationRequest() || request.method() !== 'GET') {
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
          'Access-Control-Allow-Origin': origin,
          'Access-Control-Allow-Credentials': 'true',
        } })
      })
    }
    await use(page)
  },
})
