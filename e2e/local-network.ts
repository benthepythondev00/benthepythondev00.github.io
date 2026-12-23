import type { Page } from '@playwright/test'

export async function installLocalNetwork({ page, baseURL }: { page: Page, baseURL?: string }) {
  if (!baseURL || !['127.0.0.1', 'localhost', '[::1]'].includes(new URL(baseURL).hostname)) return
  const origin = new URL(baseURL).origin
  await page.route(url => url.origin === 'https://apify.com' && /^\/benthepythondev\/[a-z0-9-]+\/?$/.test(url.pathname), async route => {
    const request = route.request()
    const source = new URL(page.url())
    if (source.origin !== origin || !/^\/(rent-drops|gta-6-clipping-rates)\//.test(source.pathname)
        || !request.isNavigationRequest() || request.method() !== 'GET') {
      return route.fallback()
    }
    // Check the real link, including HTTP errors, without running Apify's React app in the crawler.
    const response = await route.fetch({
      headers: { ...request.headers(), 'X-IE-Probe': '1' },
      maxRedirects: 0,
    })
    // The crawler reports 4xx/5xx. Reject redirects and unrelated successful documents too.
    const actorPath = new URL(request.url()).pathname.replace(/\/$/, '')
    if (response.status() < 400 && (response.status() !== 200 || !(await response.text()).includes(actorPath))) {
      throw new Error(`Unexpected actor document at ${request.url()} (HTTP ${response.status()})`)
    }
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
