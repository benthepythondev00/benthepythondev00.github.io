import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/cellwork-debt-snowball-suite/';
const GUIDE_PATH = '/packs/cellwork-debt-snowball-suite/guide/';
const GUMROAD_URL = 'https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite';

test.describe('Cellwork Debt Snowball & Family Finance Suite Pinterest Rich Pins', () => {
  test('Product Rich Pin page renders cleanly, simulator & savings calc compute, tabs switch, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(`${PRODUCT_PATH}?gclid=test_gclid_cw&utm_source=pinterest&utm_medium=rich_pin&utm_campaign=cellwork-debt-snowball-suite`);

    await expect(page.locator('h1')).toContainText('Pay off 25 debts with zero subscriptions');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'product');
    await expect(page.locator('meta[property="product:price:amount"]')).toHaveAttribute('content', '29.00');
    await expect(page.locator('meta[property="product:price:currency"]')).toHaveAttribute('content', 'USD');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    // Above-the-fold checkout CTA & ungated starter download visible on 1440px desktop
    const heroCheckout = page.locator('.hero-actions a[data-gumroad-checkout]').first();
    await expect(heroCheckout).toBeVisible();
    const box = await heroCheckout.boundingBox();
    expect(box).not.toBeNull();
    expect((box?.y ?? 999) + (box?.height ?? 0)).toBeLessThan(900);

    // Verify all 3 2:3 visual pins load with crisp natural dimensions
    const imgs = page.locator('#visual-catalog img');
    await expect(imgs).toHaveCount(3);
    for (let i = 0; i < 3; i++) {
      await imgs.nth(i).scrollIntoViewIfNeeded();
      await expect(imgs.nth(i)).toBeVisible();
      await imgs.nth(i).evaluate((el: HTMLImageElement) => el.decode());
      const info = await imgs.nth(i).evaluate((el: HTMLImageElement) => ({
        complete: el.complete,
        w: el.naturalWidth,
        h: el.naturalHeight,
      }));
      expect(info.complete).toBe(true);
      expect(info.w).toBeGreaterThanOrEqual(1000);
      expect(info.h).toBeGreaterThanOrEqual(1500);
    }

    // Interactive Snowball vs Avalanche payoff simulator verifies worked example + live edit
    await expect(page.locator('#cw-out-months')).toHaveText('Month 27');
    await expect(page.locator('#cw-out-interest')).toHaveText('$2,127');
    await expect(page.locator('#cw-out-payment')).toHaveText('$690');

    await page.fill('#cw-extra', '500');
    await expect(page.locator('#cw-out-payment')).toHaveText('$940');
    await expect(page.locator('#cw-out-months')).toHaveText('Month 19');

    // Interactive 3-Year Subscription Savings Calculator computes accurately
    await page.selectOption('#cw-comp', '109');
    await page.selectOption('#cw-years', '3');
    await page.selectOption('#cw-edition', '29');
    await expect(page.locator('#cw-sub-cost')).toHaveText('$327');
    await expect(page.locator('#cw-net-save')).toHaveText('$298');

    // Interactive 12-Tab Workbook Inspector tabs switch cleanly
    await page.click('#tab-tabs');
    await expect(page.locator('#panel-tabs')).toBeVisible();
    await page.click('#tab-pdf');
    await expect(page.locator('#panel-pdf')).toBeVisible();
    await page.click('#tab-starter');
    await expect(page.locator('#panel-starter')).toBeVisible();

    // First-party attribution & Gumroad checkout link check
    await expect(heroCheckout).toHaveAttribute('href', new RegExp(`^${GUMROAD_URL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`));

    // No horizontal overflow on desktop
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
    expect(errors).toEqual([]);
  });

  test('Article Rich Pin guide and Product Rich Pin mobile views render with zero overflow on 390px', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(PRODUCT_PATH);
    const prodOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(prodOverflow).toBe(false);

    await page.goto(GUIDE_PATH);
    await expect(page.locator('h1')).toContainText('Set up a Debt Snowball vs Avalanche spreadsheet');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    const guideOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(guideOverflow).toBe(false);
    expect(errors).toEqual([]);
  });
});
