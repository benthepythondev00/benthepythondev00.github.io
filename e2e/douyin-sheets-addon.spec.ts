import { test, expect } from '@playwright/test';

const ROUTE = '/sheets-addons/douyin-video-downloader-ops-pack/';

test.describe('Douyin Clip Export Readiness Google Sheets Add-on page', () => {
  test('desktop interactive simulator, attribution, and legal routes', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(`${ROUTE}?gclid=test_gclid_123&utm_source=sheets_qa&utm_medium=e2e`);

    await expect(page.locator('h1')).toContainText('Audit clip export readiness inside Google Sheets');
    await expect(page.locator('#statReady')).toHaveText('1');
    await expect(page.locator('#statFormat')).toHaveText('1');
    await expect(page.locator('#statExcluded')).toHaveText('1');

    // Change CLIP-02 format from flv to mp4 -> export_ready count becomes 2
    await page.locator('select[aria-label="Format for CLIP-02"]').selectOption('mp4');
    await expect(page.locator('#statReady')).toHaveText('2');
    await expect(page.locator('#statFormat')).toHaveText('0');

    // Switch to 6 edge-case clips
    await page.locator('#btnExtended').click();
    await expect(page.locator('#simBody tr')).toHaveCount(6);
    await expect(page.locator('#statBlocked')).toHaveText('1');

    // Verify outbound offer link preserves gclid and utm_source
    const offerHref = await page.locator('a[data-offer-link]').first().getAttribute('href');
    expect(offerHref).toContain('https://benthepythondev.gumroad.com/l/uandnc');
    expect(offerHref).toContain('gclid=test_gclid_123');
    expect(offerHref).toContain('utm_source=sheets_qa');

    // No horizontal overflow
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(overflow).toBe(false);
    expect(errors).toEqual([]);

    // Legal pages return 200 and render H1
    for (const sub of ['privacy.html', 'terms.html', 'support.html']) {
      const resp = await page.goto(`${ROUTE}${sub}`);
      expect(resp?.status()).toBe(200);
      await expect(page.locator('h1')).toBeVisible();
    }
  });

  test('mobile 390px layout has zero horizontal overflow', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(ROUTE);
    await expect(page.locator('h1')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(overflow).toBe(false);
  });
});
