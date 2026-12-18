import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/expired-domains-ops-pack/';
const GUIDE_PATH = '/packs/expired-domains-ops-pack/guide/';
const GUMROAD_URL = 'https://benthepythondev.gumroad.com/l/yvjml';

test.describe('Expired Domains Ops Pack Pinterest Rich Pins', () => {
  test('Product Rich Pin page renders cleanly, bid tape & simulator & ROI compute, sample CSV downloads, tabs switch, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.goto(`${PRODUCT_PATH}?gclid=test_ed_59&utm_source=pinterest&utm_medium=visual_pin&utm_campaign=expired-domains-ops-pack`);

    await expect(page.locator('h1')).toContainText('Flag expired-domain swings in n8n');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'product');
    await expect(page.locator('meta[property="product:price:amount"]')).toHaveAttribute('content', '59.00');
    await expect(page.locator('meta[property="product:price:currency"]')).toHaveAttribute('content', 'USD');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    // Interactive Hero Drop-Auction Bid-Tape threshold & drops-only controls
    await expect(page.locator('#hero-tape-summary')).toHaveText('2 of 2 moves flagged at 10% threshold');
    await page.click('button[data-hero-thresh="15"]');
    await expect(page.locator('#hero-tape-summary')).toHaveText('1 of 2 moves flagged at 15% threshold');
    await expect(page.locator('#hero-badge-2')).toHaveText('+10.00% SKIP');
    await page.click('button[data-hero-thresh="10"]');
    await page.check('#hero-drops-only');
    await expect(page.locator('#hero-tape-summary')).toHaveText('1 of 2 moves flagged at 10% threshold (drops only)');
    await page.uncheck('#hero-drops-only');
    await expect(page.locator('#hero-tape-summary')).toHaveText('2 of 2 moves flagged at 10% threshold');

    // Verify all 3 2:3 visual pins load with crisp natural dimensions
    const imgs = page.locator('#visual-catalog img');
    await expect(imgs).toHaveCount(3);
    for (let i = 0; i < 3; i++) {
      await imgs.nth(i).scrollIntoViewIfNeeded();
      await page.waitForTimeout(150);
      const box = await imgs.nth(i).evaluate((el: HTMLImageElement) => ({
        complete: el.complete,
        w: el.naturalWidth,
        h: el.naturalHeight,
      }));
      expect(box.complete).toBe(true);
      expect(box.w).toBeGreaterThanOrEqual(1000);
      expect(box.h).toBeGreaterThanOrEqual(1500);
    }

    // Live 3-Node n8n Simulator computes exact flags, drop/budget filters, and conflict guards
    await expect(page.locator('#sim-summary')).toHaveText('8 material changes across 4 series at 10%');
    await expect(page.locator('#sim-rows tr')).toHaveCount(8);

    await page.fill('#sim-threshold', '20');
    await expect(page.locator('#sim-summary')).toHaveText('4 material changes across 4 series at 20%');
    await expect(page.locator('#sim-rows tr')).toHaveCount(4);

    await page.fill('#sim-threshold', '10');
    await page.selectOption('#sim-drops', 'drops');
    await expect(page.locator('#sim-rows tr')).toHaveCount(4);
    await page.fill('#sim-cap', '200');
    await expect(page.locator('#sim-rows tr')).toHaveCount(2);

    await page.selectOption('#sim-drops', 'all');
    await page.fill('#sim-cap', '0');

    await page.selectOption('#sim-preset', 'single');
    await expect(page.locator('#sim-summary')).toHaveText('0 material changes across 1 series at 10%');

    await page.selectOption('#sim-preset', 'conflict');
    await expect(page.locator('#sim-error')).toBeVisible();
    await expect(page.locator('#sim-error')).toContainText('Conflicting observations at one time');

    await page.selectOption('#sim-preset', 'invalid');
    await expect(page.locator('#sim-error')).toContainText('positive metric_value');

    await page.selectOption('#sim-preset', 'demo3');
    await expect(page.locator('#sim-summary')).toHaveText('2 material changes across 1 series at 10%');

    // Raw-grid ROI formula workbench matches C6 = C2*C4/60 and C7 = C6*C3-C5
    await expect(page.locator('#roi-out-hours')).toHaveText('10.0');
    await expect(page.locator('#roi-out-net')).toHaveText('$600');
    await expect(page.locator('#roi-out-payback')).toHaveText('2.95 days');
    await expect(page.locator('#roi-out-yr1')).toHaveText('$7,141');

    await page.click('#roi-preset-defaults');
    await expect(page.locator('#roi-out-hours')).toHaveText('0.0');
    await expect(page.locator('#roi-out-net')).toHaveText('$0');

    await page.fill('#roi-c2', '1200');
    await page.fill('#roi-c3', '80');
    await page.fill('#roi-c4', '2');
    await page.fill('#roi-c5', '100');
    await expect(page.locator('#roi-out-hours')).toHaveText('40.0');
    await expect(page.locator('#roi-out-net')).toHaveText('$3,100');

    // Ungated 12-row sample CSV downloads cleanly
    const dlPromise = page.waitForEvent('download');
    await page.locator('a[download="sample_observations.csv"]').first().click();
    const dl = await dlPromise;
    expect(dl.suggestedFilename()).toBe('sample_observations.csv');

    // ZIP Artifact Inspector tabs switch cleanly
    await page.click('#tab-csv');
    await expect(page.locator('#panel-csv')).toBeVisible();
    await page.click('#tab-notion');
    await expect(page.locator('#panel-notion')).toBeVisible();
    await page.click('#tab-roi');
    await expect(page.locator('#panel-roi')).toBeVisible();
    await page.click('#tab-playbook');
    await expect(page.locator('#panel-playbook')).toBeVisible();

    // Gumroad checkout attribution link intact
    const checkout = page.locator('a[data-gumroad-checkout]').first();
    await expect(checkout).toHaveAttribute('href', new RegExp(`^${GUMROAD_URL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`));

    // Zero desktop horizontal overflow
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
    expect(errors).toEqual([]);
  });

  test('Article Rich Pin guide renders cleanly with valid Article OG metadata and zero 390px mobile overflow', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto(GUIDE_PATH);

    await expect(page.locator('h1')).toContainText('3-node n8n expired-domain guide');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });
});
