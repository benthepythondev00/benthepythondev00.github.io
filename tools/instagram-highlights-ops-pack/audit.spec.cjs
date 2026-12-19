const {test, expect} = require('@playwright/test');
const fs = require('node:fs');
const path = require('node:path');
const dir = process.env.AUDIT_BUILD;
const host = 'https://audit.test';
const params = 'gclid=qa&utm_source=search&utm_medium=organic&utm_campaign=summer&utm_term=check&utm_content=sample';
test.use({extraHTTPHeaders:{'X-IE-Probe':'1'}});
test.beforeEach(async ({page}) => {
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    const reply = body => route.fulfill({contentType:'text/html',body});
    if (url.pathname === '/frame') return reply('<iframe title="Test" sandbox="allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox" src="/sanitized.html" style="border:0;position:fixed;inset:0;width:100%;height:100%"></iframe>');
    if (url.pathname === '/sanitized.html') return route.fulfill({
      path:path.join(dir,'sanitized.html'), contentType:'text/html',
      headers:{'Content-Security-Policy':"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src data:; connect-src 'none'"}});
    if (url.pathname === '/') return reply(fs.readFileSync(path.join(dir,'index.html'),'utf8'));
    if (['/gtm.js','/api/public/capture/widget.js'].includes(url.pathname))
      return route.fulfill({contentType:'application/javascript',body:''});
    return route.abort();
  });
});
for (const width of [1440,390]) {
  test('Gumroad preview at '+width,async ({page}) => {
    const errors=[];
    page.on('pageerror', e=>errors.push(e.message));
    await page.setViewportSize({width,height:width===390?844:900});
    await page.goto(host+'/frame');
    const f=page.frameLocator('iframe');
    await expect(f.locator('#count')).toHaveText('2 to fix, 1 to review, 1 to keep');
    await f.locator('body').evaluate(() => document.fonts.ready);
    expect(await f.locator('body').evaluate(b=>b.scrollWidth)).toBeLessThanOrEqual(width);
    await expect(f.locator('.pack')).toBeInViewport();
    await expect(f.locator('#result')).toBeHidden();
    await page.screenshot({path:path.join(dir,'review-'+width+'.png')});
    if (width === 390) {
      await f.locator('#jump').click();
      await expect(f.locator('#heading')).toBeInViewport();
      await page.screenshot({path:path.join(dir,'list-390.png')});
    }
    await f.locator('#copy').click();
    await expect(f.locator('#result')).toHaveValue(/Fix now \| Offers \| Leo.*\nFix now \| Bookings \| Maya.*\nReview \| Studio.*\nKeep \| FAQs/);
    await f.locator('#days').selectOption('60');
    await expect(f.locator('#count')).toHaveText('2 to fix, 0 to review, 2 to keep');
    await f.locator('#reset').click();
    await expect(f.locator('#copy')).toBeDisabled();
    await f.locator('#name').fill('<img src=x onerror=alert()>');
    await expect(f.locator('#list img')).toHaveCount(0);
    await f.locator('#issue').selectOption('outdated');
    await f.locator('#add').click();
    await f.locator('#name').fill('Questions');
    await f.locator('#remove').click();
    await f.locator('#undo').click();
    await expect(f.locator('#list li')).toHaveCount(2);
    await expect(f.locator('#name')).toHaveValue('Questions');
    expect(errors).toEqual([]);
  });
}
test('first-party campaign survives reload and never collects review text',async ({page})=>{
  await page.goto(host+'/?'+params);
  await page.goto(host+'/');
  await page.locator('#owner').fill('Private name');
  await page.locator('#days').selectOption('7');
  await page.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.qaText=text;}}}));
  await page.locator('#copy').click();
  expect(await page.evaluate(()=>window.qaText)).toContain('Private name');
  await expect(page.locator('#result')).toBeHidden();
  const data = await page.evaluate(()=>window.dataLayer);
  expect(data.filter(d=>d.event==='highlights_first_use')).toHaveLength(1);
  expect(JSON.stringify(data)).not.toContain('Private name');
  for(const url of await page.locator('[data-offer]').evaluateAll(links=>links.map(a=>a.href)))
    expect(url).toBe('https://benthepythondev.gumroad.com/l/jlufkn?'+params);
  expect(await page.locator('script[type="application/ld+json"]').evaluate(el=>JSON.parse(el.textContent)['@type'])).toBe('WebApplication');
  await expect(page.locator('script[src*="GTM-PQG7BMFT"]')).toHaveCount(1);
  await expect(page.locator('script[src="/api/public/capture/widget.js"]')).toHaveCount(1);
});
