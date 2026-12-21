import { readFileSync } from 'node:fs';
import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/threads-user-posts-ops-pack/';
const GUIDE_PATH = '/packs/threads-user-posts-ops-pack/guide/';
const GUMROAD_URL = 'https://benthepythondev.gumroad.com/l/fcdxen';

test.describe('Threads User Posts Ops Pack Pinterest Rich Pins', () => {
  test.beforeEach(async ({ page }) => {
    await page.setExtraHTTPHeaders({ 'X-IE-Probe': '1' });
    await page.route(/googletagmanager[.]com|api\/public\/capture\/widget.js/, route =>
      route.fulfill({ contentType: 'application/javascript', body: '' }));
  });
  for (const width of [1440, 390]) {
    test(`@live V2 report and setup guide at ${width}px`, async ({ page }, testInfo) => {
      await page.setViewportSize({ width, height: width === 390 ? 844 : 900 });
      const folder = process.env.SCREENSHOT_DIR || testInfo.outputDir;
      for (const [name, path] of [['pack', PRODUCT_PATH], ['guide', GUIDE_PATH]]) {
        const response = await page.goto(path);
        expect(response?.ok()).toBeTruthy();
        await expect(page.getByRole('heading', { level: 1 })).toContainText('Threads');
        await expect(page.locator('main')).toContainText('5,195 bytes');
        await expect(page.locator('main')).not.toContainText('60-day');
        expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
        await page.screenshot({path: `${folder}/threads-${name}-${width}.png`});
        if (name === 'pack') {
          await expect(page.locator('#sim-rows tr')).toHaveCount(2);
          await page.locator('#simulator').scrollIntoViewIfNeeded();
          await expect(page.locator('#sim-rows tr').first().locator('td').last()).toBeInViewport();
          expect(await page.locator('.sim-output .table-wrap').evaluate(el => el.scrollWidth <= el.clientWidth)).toBe(true);
          await page.screenshot({path: `${folder}/threads-report-${width}.png`});
        } else {
          expect((await page.locator('article').boundingBox())!.x).toBeGreaterThanOrEqual(16);
          await expect(page.locator('article')).toContainText('POST-102');
          await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
          await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');
        }
      }
    });
  }
  test('Product Rich Pin page renders cleanly, spine & simulator & ROI compute, sample CSV downloads, tabs switch, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.goto(`${PRODUCT_PATH}?gclid=test_th_59&utm_source=pinterest&utm_medium=visual_pin&utm_campaign=threads-user-posts-ops-pack`);

    await expect(page.locator('h1')).toContainText('See what changed in your Threads posts');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'product');
    await expect(page.locator('meta[property="product:price:amount"]')).toHaveAttribute('content', '59.00');
    await expect(page.locator('meta[property="product:price:currency"]')).toHaveAttribute('content', 'USD');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    await page.getByRole('button', { name: 'Report', exact: true }).click();
    await expect(page.locator('#baseline')).toBeHidden();
    await expect(page.locator('#hero-spine-summary')).toHaveText('2 changes, author handles removed');
    await page.getByRole('button', { name: 'Snapshots' }).click();
    await expect(page.locator('#baseline')).toBeVisible();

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

    const report = page.locator('#sim-rows');
    await expect(report.locator('tr')).toHaveCount(2);
    expect(await report.locator('td').allTextContents()).toEqual([
      'POST-101', 'Edited', 'v1 → v2', '1', 'Redacted',
      'POST-102', 'New', 'v1', '0', 'Redacted',
    ]);
    await expect(report).not.toContainText('@');
    await page.selectOption('#sim-preset', 'sample12');
    await expect(report.locator('tr')).toHaveCount(8);
    await page.selectOption('#sim-preset', 'unchanged');
    await expect(page.locator('#sim-summary')).toHaveText('No new or edited posts');
    for (const [preset, message] of [
      ['single', 'Need at least two dated post snapshots'],
      ['conflict', 'Conflicting post versions on 2026-12-19 for POST-101'],
      ['invalid', 'valid ISO edit_timestamp'],
    ]) {
      await page.selectOption('#sim-preset', preset);
      await expect(page.locator('#sim-error')).toContainText(message);
      await expect(report.locator('tr')).toHaveCount(0);
    }
    await page.selectOption('#sim-preset', 'demo');
    await expect(page.locator('#sim-error')).toBeHidden();
    await expect(report.locator('tr')).toHaveCount(2);

    await expect(page.locator('#roi-out-hours')).toHaveText('0.0');
    await expect(page.locator('#roi-out-net')).toHaveText('$0');
    await expect(page.locator('#roi-out-payback')).toHaveText('N/A');
    await expect(page.locator('#roi-out-yr1')).toHaveText('-$59');
    await page.fill('#roi-c2', '600');
    await page.fill('#roi-c4', '1');
    await page.fill('#roi-c5', '50');
    // Raw-grid ROI formula workbench matches C6 = C2*C4/60 and C7 = C6*C3-C5
    await expect(page.locator('#roi-out-hours')).toHaveText('10.0');
    await expect(page.locator('#roi-out-net')).toHaveText('$600');
    await expect(page.locator('#roi-out-payback')).toHaveText('2.95 days');
    await expect(page.locator('#roi-out-yr1')).toHaveText('$7,141');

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

    expect(readFileSync(await dl.path(), 'utf8').trim().split('\n')).toHaveLength(13);
    await page.click('#tab-output');
    const expected = JSON.parse(readFileSync('products/threads-user-posts-ops-pack/threads-user-posts-ops-pack_expected_output.json', 'utf8'));
    expect(JSON.parse(await page.locator('#code-output').innerText())).toEqual(expected);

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

  test('mobile checkout preserves campaign details without a purchase', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    const tags = 'gclid=probe&utm_source=pinterest&utm_medium=pin&utm_campaign=threads&utm_term=post&utm_content=sample';
    await page.goto(PRODUCT_PATH + '?' + tags);
    await page.goto(GUIDE_PATH);
    const link = page.locator('[data-gumroad-checkout]').first();
    await expect(link).toBeInViewport();
    await page.route(GUMROAD_URL + '**', r => r.fulfill({status: 204}));
    const request = page.waitForRequest(r => r.url().startsWith(GUMROAD_URL));
    await link.click();
    const target = new URL((await request).url());
    for (const [key, value] of new URLSearchParams(tags)) expect(target.searchParams.get(key)).toEqual(value);
  });
});
