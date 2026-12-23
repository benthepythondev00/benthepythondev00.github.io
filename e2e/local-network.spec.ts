import { test, expect } from '@playwright/test'
import { installLocalNetwork } from './local-network'

test.beforeEach(installLocalNetwork)

for (const link of [
  {
    path: '/rent-drops/austin-tx/', width: 1440, name: 'Open on Apify',
    actor: 'zumper-rental-scraper', campaign: 'utm_source=rent_drops&utm_medium=cta&utm_campaign=austin-tx',
  },
  {
    path: '/gta-6-clipping-rates/', width: 390, name: 'Open the clip tracker',
    actor: 'clip-campaign-tracker', campaign: 'utm_source=gta-6-clipping-rates&utm_medium=site&utm_campaign=rates',
  },
]) {
  test(`check the real ${link.actor} document without executing the store app at ${link.width}px`, async ({ page }) => {
    await page.setViewportSize({ width: link.width, height: link.width === 390 ? 844 : 900 })
    await page.goto(link.path)
    const target = `https://apify.com/benthepythondev/${link.actor}?${link.campaign}`
    const button = page.getByRole('link', { name: link.name, exact: true })
    await expect(button).toHaveAttribute('href', target)
    const [response] = await Promise.all([page.waitForResponse(target), button.click()])
    expect(response.status()).toBe(200)
    expect(response.headers()['content-type']).toContain('text/plain')
    expect(await response.text()).toContain(link.actor)
    await expect(page.locator('script')).toHaveCount(0)
  })
}
