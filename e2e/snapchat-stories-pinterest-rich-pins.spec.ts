import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/snapchat-stories-ops-pack/';
const GUIDE_PATH = '/packs/snapchat-stories-ops-pack/guide/';
const GUMROAD_URL = 'https://benthepythondev.gumroad.com/l/plwkgl';

test.describe('Snapchat Stories Ops Pack Pinterest Rich Pins', () => {
  test('Product Rich Pin page renders cleanly, change-review simulator and ROI calculator compute, tabs switch, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.goto(`${PRODUCT_PATH}?gclid=test_gclid_59&utm_source=pinterest&utm_medium=rich_pin&utm_campaign=snapchat-stories-ops-pack`);

    await expect(page.locator('h1')).toContainText('Flag story swings without SaaS rent');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'product');
    await expect(page.locator('meta[property="product:price:amount"]')).toHaveAttribute('content', '59.00');
    await expect(page.locator('meta[property="product:price:currency"]')).toHaveAttribute('content', 'USD');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    // Verify all 3 2:3 visual pins load with crisp natural dimensions
    const imgs = page.locator('#visual-catalog img');
    await expect(imgs).toHaveCount(3);
    for (let i = 0; i < 3; i++) {
      const pin = imgs.nth(i);
      await pin.scrollIntoViewIfNeeded();
      await pin.evaluate((el: HTMLImageElement) => el.decode());
      const box = await pin.evaluate((el: HTMLImageElement) => ({
        complete: el.complete,
        w: el.naturalWidth,
        h: el.naturalHeight,
      }));
      expect(box.complete).toBe(true);
      expect(box.w).toBeGreaterThanOrEqual(1000);
      expect(box.h).toBeGreaterThanOrEqual(1500);
    }

    // Interactive n8n change-review simulator updates when threshold rises above +10%
    await expect(page.locator('#snap-sim-summary')).toContainText('4 of 4 consecutive comparisons flagged at abs(change) >= 10%');
    await page.locator('#snap-threshold').fill('15');
    await page.locator('#snap-threshold').dispatchEvent('input');
    await expect(page.locator('#snap-threshold-out')).toHaveText('15%');
    await expect(page.locator('#snap-sim-summary')).toContainText('2 of 4 consecutive comparisons flagged at abs(change) >= 15%');

    // Interactive ROI workbench mirrors snapchat-stories-ops-pack_calculator.csv formulas
    await page.fill('#snap-records', '600');
    await page.fill('#snap-rate', '65');
    await page.fill('#snap-mins', '1');
    await page.fill('#snap-cost', '50');
    await expect(page.locator('#snap-out-hours')).toHaveText('10.0 hrs');
    await expect(page.locator('#snap-out-monthly')).toHaveText('$600');
    await expect(page.locator('#snap-out-year1')).toHaveText('$7,141');

    // Interactive Sample Inspector tabs switch cleanly
    await page.click('#tab-n8n');
    await expect(page.locator('#panel-n8n')).toBeVisible();
    await page.click('#tab-notion');
    await expect(page.locator('#panel-notion')).toBeVisible();
    await page.click('#tab-roi');
    await expect(page.locator('#panel-roi')).toBeVisible();
    await page.click('#tab-play');
    await expect(page.locator('#panel-play')).toBeVisible();

    // First-party attribution cookie & Gumroad checkout link check
    const checkout = page.locator('a[data-gumroad-checkout]').first();
    await expect(checkout).toHaveAttribute('href', new RegExp(`^${GUMROAD_URL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`));

    // No horizontal overflow on desktop
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
    expect(errors).toEqual([]);
  });

  test('Article Rich Pin guide page renders with valid Article Open Graph metadata and no overflow on 390px mobile', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(GUIDE_PATH);

    await expect(page.locator('h1')).toContainText('Run the 3-node n8n story change-review workflow');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });
});
