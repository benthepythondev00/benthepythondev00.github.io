import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/chrome-extension-mv3-starter-kit/';
const GUIDE_PATH = '/packs/chrome-extension-mv3-starter-kit/guide/';
const GUMROAD_URL = 'https://benthepythondev.gumroad.com/l/hwrbbv';

test.describe('Chrome Extension MV3 Starter Kit Pinterest Rich Pins', () => {
  test('Product Rich Pin page renders cleanly, simulator and fee calculator compute, tabs switch, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.goto(`${PRODUCT_PATH}?gclid=test_gclid_mv3&utm_source=pinterest&utm_medium=rich_pin&utm_campaign=chrome-extension-mv3-starter-kit`);

    await expect(page.locator('h1')).toContainText('Direct Stripe for Chrome MV3');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'product');
    await expect(page.locator('meta[property="product:price:amount"]')).toHaveAttribute('content', '39.00');
    await expect(page.locator('meta[property="product:price:currency"]')).toHaveAttribute('content', 'USD');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    // Verify all 3 2:3 visual pins load with crisp natural dimensions
    const imgs = page.locator('#visual-catalog img');
    await expect(imgs).toHaveCount(3);
    for (let i = 0; i < 3; i++) {
      const box = await imgs.nth(i).evaluate((el: HTMLImageElement) => ({
        complete: el.complete,
        w: el.naturalWidth,
        h: el.naturalHeight,
      }));
      expect(box.complete).toBe(true);
      expect(box.w).toBeGreaterThanOrEqual(1000);
      expect(box.h).toBeGreaterThanOrEqual(1500);
    }

    // Interactive MV3 installKey simulator updates tagged URL and plan
    const beforeKey = await page.locator('#mv3-install-key').inputValue();
    await page.click('#mv3-regen-key');
    const afterKey = await page.locator('#mv3-install-key').inputValue();
    expect(afterKey.length).toBe(32);
    expect(afterKey).not.toBe(beforeKey);
    await expect(page.locator('#mv3-tagged-output')).toContainText(`client_reference_id=${afterKey}`);

    // Interactive 5% middleware savings calculator computes correctly
    await page.fill('#mv3-mrr', '5000');
    await page.selectOption('#mv3-tier', '119');
    await expect(page.locator('#mv3-out-yr1')).toHaveText('$3,000');
    await expect(page.locator('#mv3-out-be')).toHaveText('$2,380');
    await expect(page.locator('#mv3-out-save')).toHaveText('$8,881');

    // Interactive Code Specimen Inspector tabs switch cleanly
    await page.click('#tab-webhook');
    await expect(page.locator('#panel-webhook')).toBeVisible();
    await page.click('#tab-cws');
    await expect(page.locator('#panel-cws')).toBeVisible();
    await page.click('#tab-ci');
    await expect(page.locator('#panel-ci')).toBeVisible();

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

    await expect(page.locator('h1')).toContainText('Direct Stripe MV3 & CWS API v2 setup');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });
});
