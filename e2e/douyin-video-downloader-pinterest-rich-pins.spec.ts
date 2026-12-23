import fs from 'node:fs';
import path from 'node:path';
import { test, expect } from '@playwright/test';

const PRODUCT_PATH = '/packs/douyin-video-downloader-ops-pack/';
const GUIDE_PATH = '/packs/douyin-video-downloader-ops-pack/guide/';
const pack = JSON.parse(fs.readFileSync(path.join(__dirname, '../config/douyin-video-downloader-ops-pack.json'), 'utf8'));
const GUMROAD_URL = pack.checkoutUrl;
const shots = process.env.SCREENSHOT_DIR || 'test-results/screens';

test.beforeEach(async ({ page }) => {
  await page.route('https://www.googletagmanager.com/**', route => route.fulfill({ status: 204 }));
});

for (const width of [375, 390, 430, 768, 1024, 1440]) {
  test(`@live V2 sample, guide and purchase limits at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: width < 500 ? 844 : 900 });
    await page.goto(PRODUCT_PATH);
    await page.evaluate(() => document.fonts.ready);
    const checkBreadcrumb = async () => {
      const trail = page.getByRole('navigation', {name: 'Breadcrumb'});
      await expect(trail.locator('[aria-current="page"]')).toHaveCount(1);
      if (width > 600) {
        await expect(trail.locator('.pack-suffix')).toBeVisible();
        return;
      }
      await expect(trail.locator('.pack-suffix')).toBeHidden();
      const boxes = await trail.getByRole('link').evaluateAll(links => links.map(link => {
        const {width, height} = link.getBoundingClientRect();
        return {width, height};
      }));
      expect(boxes.length).toBeGreaterThanOrEqual(2);
      for (const box of boxes) {
        expect(box.width).toBeGreaterThanOrEqual(44);
        expect(box.height).toBeGreaterThanOrEqual(44);
      }
      const centers = await trail.locator(':scope > *').evaluateAll(items => items.map(item => {
        const {top, height} = item.getBoundingClientRect();
        return top + height / 2;
      }));
      expect(Math.max(...centers) - Math.min(...centers)).toBeLessThan(1);
    };
    await checkBreadcrumb();
    await expect(page.locator('.delivery')).toContainText(`$${pack.priceUsd} USD once`);
    await expect(page.locator('.delivery')).toContainText('One ZIP means V1 only');
    const checkout = page.getByRole('link', { name: 'Check files on Gumroad' });
    await expect(checkout).toBeInViewport({ ratio: 1 });
    await expect(checkout).toHaveAttribute('href', GUMROAD_URL);
    const rows = page.locator('.track');
    await expect(rows).toHaveCount(3);
    const capture = async (step: string) => {
      await page.screenshot({path: path.join(shots, `douyin-${step}-${width}.png`)});
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    };
    await capture('product');
    const inventory = page.getByRole('table', { name: 'Results for all 400 synthetic records' });
    await expect(inventory.locator('td')).toHaveText(['265', '68', '67']);
    await inventory.scrollIntoViewIfNeeded();
    await capture('inventory');
    for (const [i, reason] of ['pass all checks', 'MP4 or MOV', "owner's permission"].entries()) {
      const row = rows.nth(i);
      await expect(row).toHaveAttribute('data-result', pack.sampleExpectedOutput[i].checklist_status);
      await row.locator('summary').click();
      await expect(row.locator('p')).toBeVisible();
      await expect(row.locator('p')).toContainText(reason);
    }
    await page.locator('.clip-review').scrollIntoViewIfNeeded();
    await capture('decisions');
    await page.getByRole('link', {name: 'Read the V2 guide'}).click();
    await expect(page).toHaveURL(new RegExp(GUIDE_PATH + '$'));
    await page.evaluate(() => document.fonts.ready);
    await checkBreadcrumb();
    await expect(page.locator('main')).toContainText(pack.workflowFilename);
    await expect(page.locator('.sample-reasons dt')).toHaveText(['CLIP-01', 'CLIP-02', 'CLIP-03']);
    const sampleLink = page.getByRole('link', {name: 'Download the V2 example CSV'});
    expect(await sampleLink.evaluate(el => el.getBoundingClientRect().height)).toBeGreaterThanOrEqual(44);
    await expect(page.locator('main')).toContainText('265 export-ready clips, 68 format issues and 67 exclusions');
    await capture('guide');
    const instructions = page.getByRole('link', {name: 'Go to the V1 instructions'});
    expect(await instructions.evaluate(el => el.getBoundingClientRect().height)).toBeGreaterThanOrEqual(44);
    await instructions.click();
    await expect(page.locator('#v1')).toBeInViewport();
  });
}

test('V2 sample CSV and attributed checkout link', async ({page}) => {
  await page.goto(PRODUCT_PATH + '?gclid=qa-test&utm_source=pinterest&utm_medium=visual_pin&utm_campaign=douyin');
  const download = page.waitForEvent('download');
  await page.locator('.clip-review a[download]').click();
  const csv = fs.readFileSync(await (await download).path(), 'utf8').trim().split(/\r?\n/);
  expect(csv).toEqual(['clip_id,owner_permission,format,duration_sec,export_status',
    'CLIP-01,authorized,mp4,45,ready', 'CLIP-02,authorized,flv,30,ready', 'CLIP-03,unknown,mp4,20,ready']);
  await page.reload();
  await page.route(GUMROAD_URL + '**', route => route.fulfill({status: 204}));
  const request = page.waitForRequest(GUMROAD_URL + '**');
  await page.getByRole('link', {name: 'Check files on Gumroad'}).click();
  const target = new URL((await request).url());
  expect(Object.fromEntries(target.searchParams)).toMatchObject({
    gclid: 'qa-test', utm_source: 'pinterest', utm_medium: 'visual_pin', utm_campaign: 'douyin'
  });
});

test.describe('Douyin Video & Downloader Ops Pack Pinterest Rich Pins', () => {
  test('Product Rich Pin page renders cleanly, simulator & ROI compute, sample CSV downloads, tabs switch, and attribution propagates', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));

    await page.goto(`${PRODUCT_PATH}?gclid=test_dy_59&utm_source=pinterest&utm_medium=visual_pin&utm_campaign=douyin-video-downloader-ops-pack`);

    await expect(page.locator('h1')).toContainText('Check Douyin clips before export');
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

    // Live Change-Review Simulator computes exact flags and conflict guards
    await expect(page.locator('#sim-summary')).toHaveText('8 material changes across 4 series at 10%');
    await expect(page.locator('#sim-rows tr')).toHaveCount(8);

    await page.fill('#sim-threshold', '20');
    await expect(page.locator('#sim-summary')).toHaveText('4 material changes across 4 series at 20%');
    await expect(page.locator('#sim-rows tr')).toHaveCount(4);

    await page.selectOption('#sim-preset', 'single');
    await expect(page.locator('#sim-summary')).toHaveText('0 material changes across 1 series at 20%');

    await page.selectOption('#sim-preset', 'conflict');
    await expect(page.locator('#sim-error')).toBeVisible();
    await expect(page.locator('#sim-error')).toContainText('Conflicting observations at one time');

    await page.selectOption('#sim-preset', 'invalid');
    await expect(page.locator('#sim-error')).toContainText('positive metric_value');

    await page.selectOption('#sim-preset', 'demo3');
    await page.fill('#sim-threshold', '10');
    await expect(page.locator('#sim-summary')).toHaveText('2 material changes across 1 series at 10%');

    // Raw-grid ROI formula workbench matches C6 = C2*C4/60 and C7 = C6*C3-C5
    await expect(page.locator('#roi-out-hours')).toHaveText('10.0');
    await expect(page.locator('#roi-out-net')).toHaveText('$600');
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

    await expect(page.locator('h1')).toContainText('Douyin clip export guide');
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'article');
    await expect(page.locator('meta[name="pinterest-rich-pin"]')).toHaveAttribute('content', 'true');

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });
});
