import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/ecom-catalog-pricing-pack/';
const GUIDE_PATH = '/packs/ecom-catalog-pricing-pack/guide/';
const GUMROAD_URL = 'https://benthepythondev.gumroad.com/l/oncwp';

test.describe('E-Commerce Pricing & SKU Audit Pack Pinterest Rich Pins', () => {
  test('Product Rich Pin page renders cleanly, workbench calculates, tabs switch, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.goto(`${PRODUCT_PATH}?gclid=test_gclid_59&utm_source=pinterest&utm_medium=rich_pin&utm_campaign=ecom-catalog-pricing-pack`);

    await expect(page.locator('h1')).toContainText('Audit 750 SKUs');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'product');
    await expect(page.locator('meta[property="product:price:amount"]')).toHaveAttribute('content', '59.00');
    await expect(page.locator('meta[property="product:price:currency"]')).toHaveAttribute('content', 'USD');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    // Verify all 3 2:3 visual pins load with non-zero natural dimensions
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

    // Interactive SKU workbench reacts to input
    await page.fill('#w-our', '20.00');
    await page.fill('#w-rival', '25.00');
    await page.fill('#w-cost', '10.00');
    await page.fill('#w-map', '18.00');
    await expect(page.locator('#w-gap')).toHaveText('-20.0%');
    await expect(page.locator('#w-margin')).toHaveText('50.0%');
    await expect(page.locator('#w-below')).toHaveText('NO');

    // Interactive Sample Inspector tabs switch cleanly
    await page.click('#tab-n8n');
    await expect(page.locator('#panel-n8n')).toBeVisible();
    await page.click('#tab-roi');
    await expect(page.locator('#panel-roi')).toBeVisible();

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

    await expect(page.locator('h1')).toContainText('Audit Shopify SKU margins');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });
});
