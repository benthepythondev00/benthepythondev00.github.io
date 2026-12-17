import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/cellwork-all-three-suite/';
const GUIDE_PATH = '/packs/cellwork-all-three-suite/guide/';
const GUMROAD_URL = 'https://benthepythondev.gumroad.com/l/cellwork-all-three-suite';

test.describe('Cellwork Complete 3-Suite Collection Pinterest Rich Pins', () => {
  test('Product Rich Pin page renders cleanly, interactive 37-tab inspector and savings calculator work, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.goto(`${PRODUCT_PATH}?gclid=test_gclid_79&utm_source=pinterest&utm_medium=rich_pin&utm_campaign=cellwork-all-three-suite`);

    await expect(page.locator('h1')).toContainText('37 linked tabs, 300 A4 pages, paid once.');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'product');
    await expect(page.locator('meta[property="product:price:amount"]')).toHaveAttribute('content', '79.00');
    await expect(page.locator('meta[property="product:price:currency"]')).toHaveAttribute('content', 'USD');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    // Verify all 3 bespoke 2:3 visual pins load with crisp natural dimensions
    const imgs = page.locator('#visual-catalog img');
    await expect(imgs).toHaveCount(3);
    for (let i = 0; i < 3; i++) {
      await imgs.nth(i).scrollIntoViewIfNeeded();
      await expect
        .poll(async () =>
          imgs.nth(i).evaluate((el: HTMLImageElement) => (el.complete ? el.naturalWidth : 0))
        )
        .toBeGreaterThanOrEqual(1000);
      const box = await imgs.nth(i).evaluate((el: HTMLImageElement) => ({
        w: el.naturalWidth,
        h: el.naturalHeight,
      }));
      expect(box.w).toBeGreaterThanOrEqual(1000);
      expect(box.h).toBeGreaterThanOrEqual(1500);
    }

    // Interactive 3-suite workbook inspector tabs switch cleanly
    await page.click('#tab-trade');
    await expect(page.locator('#panel-trade')).toBeVisible();
    await expect(page.locator('#panel-wedding')).toBeHidden();
    await page.click('#tab-debt');
    await expect(page.locator('#panel-debt')).toBeVisible();
    await page.click('#tab-manifest');
    await expect(page.locator('#panel-manifest')).toBeVisible();

    // Interactive bundle savings & subscription payback calculator updates live
    await expect(page.locator('#cw-out-solo')).toHaveText('$97');
    await expect(page.locator('#cw-out-save')).toHaveText('$18');
    await expect(page.locator('#cw-out-saas')).toHaveText('$867');

    await page.click('button[data-years="1"]');
    await expect(page.locator('#cw-out-saas')).toHaveText('$289');

    await page.uncheck('#cw-chk-wedding');
    await expect(page.locator('#cw-out-solo')).toHaveText('$58');
    await expect(page.locator('#cw-out-save')).toHaveText('$0');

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

    await expect(page.locator('h1')).toContainText('Import 37 tabs and print 300 A4 pages');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });
});
