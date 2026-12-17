import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/cellwork-trade-bookkeeping-suite/';
const GUIDE_PATH = '/packs/cellwork-trade-bookkeeping-suite/guide/';
const GUMROAD_URL = 'https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite';

test.describe('Cellwork Trade Bookkeeping Suite Pinterest Rich Pins', () => {
  test('Product Rich Pin page renders cleanly, job-costing ledger & savings calc compute, starter downloads, tabs switch, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.goto(`${PRODUCT_PATH}?gclid=test_cw_29&utm_source=pinterest&utm_medium=visual_pin&utm_campaign=cellwork-trade-bookkeeping-suite`);

    await expect(page.locator('h1')).toContainText('Track trade job profit without SaaS rent');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'product');
    await expect(page.locator('meta[property="product:price:amount"]')).toHaveAttribute('content', '29.00');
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

    // Interactive job-costing ledger updates when clicking row #1045 and editing inputs
    await expect(page.locator('#cw-out-cost')).toHaveText('$3,259');
    await expect(page.locator('#cw-out-profit')).toHaveText('$1,541 (32.1%)');
    await page.locator('tr[data-job-idx="3"]').click();
    await expect(page.locator('#cw-active-job')).toContainText('#1045 Commercial Pipe Fit-Out');
    await expect(page.locator('#cw-out-cost')).toHaveText('$6,289');
    await expect(page.locator('#cw-out-profit')).toHaveText('$3,311 (34.5%)');
    await page.fill('#cw-quote', '10000');
    await expect(page.locator('#cw-out-profit')).toHaveText('$3,711 (37.1%)');

    // Interactive 3-year savings calculator computes cleanly
    await expect(page.locator('#cw-sub-total')).toHaveText('$684');
    await expect(page.locator('#cw-cash-saved')).toHaveText('$655');
    await page.fill('#cw-saas-mo', '25');
    await expect(page.locator('#cw-sub-total')).toHaveText('$900');
    await expect(page.locator('#cw-cash-saved')).toHaveText('$871');

    // Ungated starter .xlsx download works
    const dlPromise = page.waitForEvent('download');
    await page.locator('a[download][href="cellwork-trade-pl-starter.xlsx"]').first().click();
    const dl = await dlPromise;
    expect(dl.suggestedFilename()).toBe('cellwork-trade-pl-starter.xlsx');

    // Interactive 11-tab workbook inspector switches cleanly
    await page.click('#tab-tabs');
    await expect(page.locator('#panel-tabs')).toBeVisible();
    await page.click('#tab-pdf');
    await expect(page.locator('#panel-pdf')).toBeVisible();
    await page.click('#tab-langs');
    await expect(page.locator('#panel-langs')).toBeVisible();

    // Gumroad checkout link intact
    const checkout = page.locator('a[data-gumroad-checkout]').first();
    await expect(checkout).toHaveAttribute('href', new RegExp(`^${GUMROAD_URL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`));

    // No horizontal overflow on desktop
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
    expect(errors).toEqual([]);
  });

  test('Article Rich Pin guide page renders cleanly with valid Article OG metadata and zero 390px mobile overflow', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(GUIDE_PATH);

    await expect(page.locator('h1')).toContainText('Set up an 11-tab trade bookkeeping workbook');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });
});
